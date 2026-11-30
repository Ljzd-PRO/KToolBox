import asyncio
from collections import Counter
from collections.abc import Awaitable, Callable
from dataclasses import dataclass, field, replace
from datetime import datetime
from fnmatch import fnmatch
from os.path import lexists
from pathlib import Path
from urllib.parse import urlparse

import aiofiles  # type: ignore[import-untyped]
from loguru import logger
from pathvalidate import is_valid_filename

from ktoolbox._enum import DataStorageNameEnum, PostFileTypeEnum
from ktoolbox.action.base import ActionRet, action_error
from ktoolbox.action.fetch import FetchInterruptError, fetch_creator_posts
from ktoolbox.action.utils import (
    extract_content_images,
    filter_posts_by_date,
    filter_posts_by_keywords,
    generate_filename,
    generate_grouped_post_path,
    generate_post_path_name,
    generate_revision_path_name,
)
from ktoolbox.api.client import PawchiveClient
from ktoolbox.api.errors import PawchiveError, PawchiveNotFoundError
from ktoolbox.api.generated import FileReference, Post, Revision
from ktoolbox.api.temporary_files import protect_temporary_path
from ktoolbox.api.utils import pawchive_client_scope
from ktoolbox.blocker import BlockerContext, BlockerEngine
from ktoolbox.blocker.engine import blocker_registry, legacy_keyword_blocker
from ktoolbox.configuration import config
from ktoolbox.failures import FailureStage, StagedFailure
from ktoolbox.job import CreatorIndices, Job
from ktoolbox.job.temporary import TemporaryFile, TemporaryFileSource
from ktoolbox.job.temporary_layout import (
    TEMPORARY_LAYOUT_DIRECTORY,
    FileSlot,
    TemporaryLayout,
    has_legacy_temporary_files,
    layout_key,
)
from ktoolbox.project_config import ProjectNamingConfiguration
from ktoolbox.publication_time import PublishedTimePolicy
from ktoolbox.utils import extract_external_links, generate_msg

__all__ = ["CreatorJobGeneration", "create_job_from_post", "create_job_from_creator", "produce_jobs_from_creator"]


async def create_job_from_post(
    post: Post | Revision,
    post_path: Path,
    *,
    naming: ProjectNamingConfiguration | None = None,
    published_time: PublishedTimePolicy | None = None,
    post_dir: bool = True,
    dump_post_data: bool = True,
    download_file: bool | None = None,
    client: PawchiveClient | None = None,
) -> list[Job]:
    """
    Create a list of download job from a post data

    :param post: post data
    :param post_path: Path of the post directory, which needs to be sanitized
    :param post_dir: Whether to create post directory
    :param dump_post_data: Whether to dump post data (post.json) in post directory
    :param download_file: Whether to download the primary file (usually the cover); inherit global settings if omitted
    :raise FetchInterruptError: If fetching post content fails
    """
    naming = naming or ProjectNamingConfiguration()
    published_time = published_time or config.published_time.policy()
    original_post = post
    if post.file:
        protect_temporary_path(post.file)
    for reference in post.attachments or []:
        protect_temporary_path(reference)
    references = ([post.file] if post.file else []) + (post.attachments or [])
    has_temporary_references = False
    for reference in references:
        if _is_temporary_file(reference):
            reference.deferred = True  # The signed URL itself is excluded from post.json.
            has_temporary_references = True
    await aiofiles.os.makedirs(post_path, exist_ok=True)
    job_post = Post.model_validate(post.model_dump(mode="python"))

    # Load ``PostStructureConfiguration``
    if post_dir:
        attachments_path = post_path / naming.post_structure.attachments
        await aiofiles.os.makedirs(attachments_path, exist_ok=True)
        content_path = post_path / naming.post_structure.content
        await aiofiles.os.makedirs(content_path.parent, exist_ok=True)
        external_links_path = post_path / naming.post_structure.external_links
        await aiofiles.os.makedirs(external_links_path.parent, exist_ok=True)
    else:
        attachments_path = post_path
        content_path = None
        external_links_path = None

    metadata_path = post_path / DataStorageNameEnum.PostData.value
    legacy_temporary = metadata_path.is_file() and await asyncio.to_thread(
        has_legacy_temporary_files,
        metadata_path,
        (post.service, post.user, post.id, getattr(post, "revision_id", None)),
    )
    track_layout = has_temporary_references or legacy_temporary or (post_path / TEMPORARY_LAYOUT_DIRECTORY).is_dir()
    if dump_post_data:
        async with aiofiles.open(metadata_path, "w", encoding="utf-8") as f:
            await f.write(post.model_dump_json(indent=config.json_dump_indent))

    # Filter and create jobs for ``Post.attachment``
    jobs: list[Job] = []
    file_keys: dict[int, str] = {}
    numbered: dict[int, str] = {}
    attachment_keys = (
        Counter(_reference_key(ref, False) for ref in post.attachments or []) if track_layout else Counter()
    )
    attachment_names = Counter(ref.name for ref in post.attachments or []) if track_layout else Counter()

    def remember(job: Job, reference: FileReference, primary: bool, suffix: str | None = None) -> None:
        if not track_layout:
            return
        key = _reference_key(reference, primary)
        unique_name = bool(reference.id) or not reference.name or attachment_names[reference.name] == 1
        if key is not None and (primary or attachment_keys[key] == 1 and unique_name):
            file_keys[id(job)] = key
        if suffix is not None:
            numbered[id(job)] = suffix

    temporary_candidates: list[tuple[FileReference, str, bool]] = []
    sequential_counter = 1  # Counter for sequential filenames
    if config.job.download_attachments:
        for index, attachment in enumerate(post.attachments or [], start=1):
            if _is_temporary_file(attachment):
                name = _temporary_filename(attachment, f"temporary-{index}")
                if _included_file(name):
                    temporary_candidates.append((attachment, name, False))
                continue
            if not attachment.path:
                continue
            file_path_obj = (
                Path(attachment.name)
                if attachment.name and is_valid_filename(attachment.name)
                else Path(urlparse(attachment.path).path)
            )
            if (
                not config.job.allow_list or any(map(lambda x: fnmatch(file_path_obj.name, x), config.job.allow_list))
            ) and not any(map(lambda x: fnmatch(file_path_obj.name, x), config.job.block_list)):
                # Check if file extension should be excluded from sequential naming
                should_use_sequential = (
                    naming.sequential_filename
                    and file_path_obj.suffix.lower() not in naming.sequential_filename_excludes
                )
                if should_use_sequential:
                    basic_filename = f"{sequential_counter}{file_path_obj.suffix}"
                    sequential_counter += 1
                else:
                    basic_filename = file_path_obj.name
                alt_filename = generate_filename(post, basic_filename, naming.filename_format, published_time)
                jobs.append(
                    Job(
                        path=attachments_path,
                        alt_filename=alt_filename,
                        server_path=attachment.path,
                        type=PostFileTypeEnum.Attachment,
                        post=job_post,
                    )
                )
                remember(jobs[-1], attachment, False, file_path_obj.suffix if should_use_sequential else None)

    # Filter and create jobs for ``Post.file``
    selected_download_file = config.job.download_file if download_file is None else download_file
    if selected_download_file and post.file and _is_temporary_file(post.file):
        name = _temporary_filename(post.file, "temporary-cover")
        name = generate_filename(post, name, naming.post_structure.file, published_time)
        if _included_file(name):
            temporary_candidates.append((post.file, name, True))
    elif selected_download_file and post.file and post.file.path:
        post_file_name = (
            Path(post.file.name)
            if post.file.name and is_valid_filename(post.file.name)
            else Path(urlparse(post.file.path).path)
        )
        post_file_name = Path(generate_filename(post, post_file_name.name, naming.post_structure.file, published_time))
        if (
            not config.job.allow_list or any(map(lambda x: fnmatch(post_file_name.name, x), config.job.allow_list))
        ) and not any(map(lambda x: fnmatch(post_file_name.name, x), config.job.block_list)):
            jobs.append(
                Job(
                    path=post_path,
                    alt_filename=post_file_name.name,
                    server_path=post.file.path,
                    type=PostFileTypeEnum.File,
                    post=job_post,
                )
            )
            remember(jobs[-1], post.file, True)
    # ``post.substring`` is used to determine if the post has content, but it's only partial
    if (
        (post.content or post.substring)
        and post_dir
        and (config.job.extract_content or config.job.extract_external_links or config.job.extract_content_images)
    ):
        # If post has no content, fetch it from get_post API
        if not post.content:
            try:
                async with pawchive_client_scope(client) as api_client:
                    if isinstance(post, Revision):
                        revisions = await api_client.list_post_revisions(post.service, post.user, post.id)
                        selected_revision = next(
                            (revision for revision in revisions if revision.revision_id == post.revision_id),
                            None,
                        )
                        if selected_revision is None:
                            raise ValueError(f"Revision {post.revision_id} was not returned by Pawchive")
                        post = selected_revision
                    else:
                        post = await api_client.get_post(post.service, post.user, post.id)
            except (PawchiveError, ValueError) as error:
                logger.error(
                    generate_msg(
                        "Failed to fetch post content",
                        post_name=post.title or "Unknown",
                        post_id=post.id,
                        creator_id=post.user,
                        service=post.service,
                    )
                )
                raise FetchInterruptError(error) from error

        # If post content is still empty, skip content extraction
        if post.content:
            # Write content file
            if config.job.extract_content:
                async with aiofiles.open(content_path, "w", encoding=config.downloader.encoding) as f:
                    await f.write(post.content)

            # Extract and write external links file
            if config.job.extract_external_links:
                external_links = extract_external_links(post.content, config.job.external_link_patterns)
                if external_links:
                    async with aiofiles.open(external_links_path, "w", encoding=config.downloader.encoding) as f:
                        # Write each link on a separate line
                        for link in sorted(external_links):
                            await f.write(f"{link}\n")

            # Extract content images
            if config.job.extract_content_images:
                content_image_sources = extract_content_images(post.content)
                for image_src in content_image_sources:
                    if not image_src or not image_src.strip():
                        continue

                    # Handle relative paths by making them absolute
                    # noinspection HttpUrlsUsage
                    if image_src.startswith("/") and not image_src.startswith("//"):
                        # Relative path - construct full URL
                        image_path = image_src
                    elif image_src.startswith("http://") or image_src.startswith("https://"):
                        # Absolute URL - extract path
                        image_path = urlparse(image_src).path
                    else:
                        # Skip data URLs, protocol-relative URLs, or other non-path sources
                        continue

                    if not image_path or not image_path.strip():
                        continue

                    # Generate filename from the image path
                    image_file_path = Path(image_path)

                    # Apply "allow/block list" filtering first (before incrementing counter)
                    if naming.sequential_filename:
                        basic_filename = f"{sequential_counter + 1}{image_file_path.suffix}"
                    else:
                        basic_filename = image_file_path.name

                    alt_filename = generate_filename(post, basic_filename, naming.filename_format, published_time)

                    if (
                        not config.job.allow_list or any(map(lambda x: fnmatch(alt_filename, x), config.job.allow_list))
                    ) and not any(map(lambda x: fnmatch(alt_filename, x), config.job.block_list)):
                        # Regenerate filename with correct counter
                        should_use_sequential = (
                            naming.sequential_filename
                            and image_file_path.suffix.lower() not in naming.sequential_filename_excludes
                        )
                        if should_use_sequential:
                            basic_filename = f"{sequential_counter}{image_file_path.suffix}"
                            alt_filename = generate_filename(
                                post, basic_filename, naming.filename_format, published_time
                            )
                            sequential_counter += 1

                        jobs.append(
                            Job(
                                path=attachments_path,
                                alt_filename=alt_filename,
                                server_path=image_path,
                                type=PostFileTypeEnum.Attachment,
                                post=job_post,
                            )
                        )
                        if track_layout:
                            file_keys[id(jobs[-1])] = layout_key("inline", image_path)
                            if should_use_sequential:
                                numbered[id(jobs[-1])] = image_file_path.suffix

    if temporary_candidates:
        source = TemporaryFileSource(original_post, detail=post if post is not original_post else None)
        for reference, name, primary in temporary_candidates:
            numbered_suffix = None
            if not primary:
                suffix = Path(name).suffix
                if naming.sequential_filename and suffix.lower() not in naming.sequential_filename_excludes:
                    numbered_suffix = suffix
                    name = f"{sequential_counter}{suffix}"
                    sequential_counter += 1
                name = generate_filename(original_post, name, naming.filename_format, published_time)
            jobs.append(
                Job(
                    path=post_path if primary else attachments_path,
                    alt_filename=name,
                    server_path="",
                    type=PostFileTypeEnum.File if primary else PostFileTypeEnum.Attachment,
                    post=job_post,
                    temporary=TemporaryFile(source, reference, primary),
                )
            )
            remember(jobs[-1], reference, primary, numbered_suffix)

    if track_layout:
        await asyncio.to_thread(
            _preserve_temporary_layout,
            original_post,
            post_path,
            post_dir,
            naming,
            published_time,
            jobs,
            file_keys,
            numbered,
            bool(temporary_candidates),
            legacy_temporary,
            sequential_counter,
        )

    if any(job.temporary or job.file_receipt or job.file_output_conflict for job in jobs):
        targets = Counter(str(job.path / (job.alt_filename or "")).casefold() for job in jobs)
        reserved = {
            str(path).casefold()
            for path in (post_path / DataStorageNameEnum.PostData.value, content_path, external_links_path)
            if path is not None
        }
        for job in jobs:
            target = str(job.path / (job.alt_filename or "")).casefold()
            if targets[target] > 1 or target in reserved:
                if job.temporary:
                    job.temporary = replace(job.temporary, output_conflict=True)
                elif job.file_receipt:
                    job.file_output_conflict = True
    return jobs


def _reference_key(reference: FileReference, primary: bool) -> str | None:
    role = "cover" if primary else "attachment"
    if reference.id:
        return layout_key(role, "id", reference.id)
    if reference.name:
        return layout_key(role, "name", reference.name)
    if reference.path and not _is_temporary_file(reference):
        return layout_key(role, "path", reference.path)
    return None


def _preserve_temporary_layout(
    post: Post,
    post_path: Path,
    post_dir: bool,
    naming: ProjectNamingConfiguration,
    published_time: PublishedTimePolicy,
    jobs: list[Job],
    file_keys: dict[int, str],
    numbered: dict[int, str],
    has_temporary: bool,
    legacy_temporary: bool,
    next_number: int,
) -> None:
    directory = post_path / TEMPORARY_LAYOUT_DIRECTORY
    layout = TemporaryLayout(
        directory,
        layout_key(
            config.api.netloc,
            post.service,
            post.user,
            post.id,
            getattr(post, "revision_id", None),
            post_dir,
            naming.post_structure.file,
            naming.filename_format,
            naming.sequential_filename,
            *sorted(naming.sequential_filename_excludes),
        ),
    )
    old_slots = layout.load()
    legacy = not old_slots and legacy_temporary
    if not (has_temporary or old_slots or legacy):
        return
    unverified_layout = legacy or (
        not old_slots and any(job.alt_filename and lexists(job.path / job.alt_filename) for job in jobs)
    )

    def slot_key(folder: str, name: str) -> tuple[str, str]:
        return folder.casefold(), name.casefold()

    # A whole-folder conversion preserves attachment filenames, including reserved slots for absent files.
    attachment_folder = naming.post_structure.attachments.as_posix()
    slots = {
        identity: replace(slot, folder=attachment_folder) if slot.folder != "." else slot
        for identity, slot in old_slots.items()
    }
    occupied = {slot_key(slot.folder, slot.name) for slot in slots.values()}
    for job in jobs:
        identity = file_keys.get(id(job))
        if identity is None or job.alt_filename is None:
            if old_slots or unverified_layout:
                job.file_output_conflict = True
            continue
        folder = job.path.relative_to(post_path).as_posix()
        previous = old_slots.get(identity)
        if previous is not None:
            job.alt_filename = previous.name
        elif old_slots and slot_key(folder, job.alt_filename) in occupied:
            suffix = numbered.get(id(job))
            for _ in range(len(occupied) + 1 if suffix is not None else 0):
                candidate = generate_filename(post, f"{next_number}{suffix}", naming.filename_format, published_time)
                next_number += 1
                if slot_key(folder, candidate) not in occupied:
                    job.alt_filename = candidate
                    break
            else:
                job.file_output_conflict = True
                continue
        guarded = (
            job.temporary is not None
            or unverified_layout
            or (previous.guarded if previous is not None else lexists(job.path / job.alt_filename))
        )
        if guarded:
            job.file_receipt = layout.receipt(identity)
        if old_slots:
            occupied.add(slot_key(folder, job.alt_filename))
        slots[identity] = FileSlot(job.alt_filename, folder, guarded)
    if slots != old_slots:
        layout.save(slots)


def _is_temporary_file(reference: FileReference) -> bool:
    return not reference.preview_only and bool(reference.deferred or reference.temp_download_url)


def _included_file(name: str) -> bool:
    return (not config.job.allow_list or any(fnmatch(name, item) for item in config.job.allow_list)) and not any(
        fnmatch(name, item) for item in config.job.block_list
    )


def _temporary_filename(reference: FileReference, fallback: str) -> str:
    return reference.name if reference.name and is_valid_filename(reference.name) else fallback


@dataclass(slots=True)
class CreatorJobGeneration:
    fetched_posts: int = 0
    accepted_posts: int = 0
    accepted_post_ids: list[str] = field(default_factory=list)
    generated_jobs: int = 0
    blocked_by: dict[str, int] = field(default_factory=dict)


JobSink = Callable[[Job], Awaitable[None]]
PostFilter = Callable[[Post], bool]


async def create_job_from_creator(
    service: str,
    creator_id: str,
    path: Path,
    *,
    naming: ProjectNamingConfiguration | None = None,
    published_time: PublishedTimePolicy | None = None,
    all_pages: bool = False,
    offset: int = 0,
    length: int | None = 50,
    save_creator_indices: bool = False,
    mix_posts: bool | None = None,
    download_file: bool | None = None,
    start_time: datetime | None,
    end_time: datetime | None,
    keywords: set[str] | None = None,
    keywords_exclude: set[str] | None = None,
    post_filter: PostFilter | None = None,
    blocker_engine: BlockerEngine | None = None,
    client: PawchiveClient | None = None,
) -> ActionRet[list[Job]]:
    """
    Create a list of download job from a creator

    :param service: The service where the post is located
    :param creator_id: The ID of the creator
    :param path: The path for downloading posts, which needs to be sanitized
    :param all_pages: Fetch all posts, ``offset`` and ``length`` will be ignored if enabled
    :param offset: Result offset (or start offset)
    :param length: The number of posts to fetch
    :param save_creator_indices: Record ``CreatorIndices`` data.
    :param mix_posts: Save all files from different posts at same path, \
     ``save_creator_indices`` will be ignored if enabled
    :param download_file: Whether to download each post's primary file (usually the cover)
    :param start_time: Start time of the time range
    :param end_time: End time of the time range
    :param keywords: Set of keywords to filter posts by title (case-insensitive)
    :param keywords_exclude: Set of keywords to exclude posts by title (case-insensitive)
    :param post_filter: Optional additional typed post predicate
    :param blocker_engine: Structured blockers applied before post jobs are created
    :param client: Pawchive client to reuse across all creator requests
    """
    naming = naming or ProjectNamingConfiguration()
    published_time = published_time or config.published_time.policy()
    job_list: list[Job] = []

    async def collect(job: Job) -> None:
        job_list.append(job)

    result = await produce_jobs_from_creator(
        service,
        creator_id,
        path,
        collect,
        naming=naming,
        published_time=published_time,
        all_pages=all_pages,
        offset=offset,
        length=length,
        save_creator_indices=save_creator_indices,
        mix_posts=mix_posts,
        download_file=download_file,
        start_time=start_time,
        end_time=end_time,
        keywords=keywords,
        keywords_exclude=keywords_exclude,
        post_filter=post_filter,
        blocker_engine=blocker_engine,
        client=client,
    )
    if not result:
        return ActionRet(code=result.code, message=result.message, exception=result.exception)
    return ActionRet(data=job_list)


async def produce_jobs_from_creator(
    service: str,
    creator_id: str,
    path: Path,
    sink: JobSink,
    *,
    naming: ProjectNamingConfiguration | None = None,
    published_time: PublishedTimePolicy | None = None,
    all_pages: bool = False,
    offset: int = 0,
    length: int | None = 50,
    save_creator_indices: bool = False,
    mix_posts: bool | None = None,
    download_file: bool | None = None,
    start_time: datetime | None,
    end_time: datetime | None,
    keywords: set[str] | None = None,
    keywords_exclude: set[str] | None = None,
    post_filter: PostFilter | None = None,
    blocker_engine: BlockerEngine | None = None,
    client: PawchiveClient | None = None,
) -> ActionRet[CreatorJobGeneration]:
    """Generate and emit creator jobs as soon as each post has been processed."""
    naming = naming or ProjectNamingConfiguration()
    published_time = published_time or config.published_time.policy()
    if client is None:
        async with pawchive_client_scope(None) as api_client:
            return await produce_jobs_from_creator(
                service,
                creator_id,
                path,
                sink,
                naming=naming,
                published_time=published_time,
                all_pages=all_pages,
                offset=offset,
                length=length,
                save_creator_indices=save_creator_indices,
                mix_posts=mix_posts,
                download_file=download_file,
                start_time=start_time,
                end_time=end_time,
                keywords=keywords,
                keywords_exclude=keywords_exclude,
                post_filter=post_filter,
                blocker_engine=blocker_engine,
                client=api_client,
            )

    selected_mix_posts = naming.mix_posts if mix_posts is None else mix_posts
    active_engine = _creator_blocker_engine(blocker_engine, keywords_exclude)
    context = BlockerContext(service=service, creator_id=creator_id)
    summary = CreatorJobGeneration()
    indexed_posts: dict[str, Post] = {}
    indexed_paths: dict[str, Path] = {}

    if config.job.include_revisions:
        logger.warning(
            "`job.include_revisions` is enabled and will fetch post revisions, "
            "which may take time. Disable if not needed."
        )
    if config.job.extract_content or config.job.extract_external_links or config.job.extract_content_images:
        logger.warning("Content extraction is enabled and will inspect posts individually; disable it when not needed.")

    logger.info(f"Start fetching posts from creator {creator_id}")
    start_offset = offset - offset % 50
    skip = offset % 50
    requested_length = 50 if length is None else length
    consumed = 0

    try:
        async for page in fetch_creator_posts(
            service=service,
            creator_id=creator_id,
            offset=start_offset,
            client=client,
        ):
            for post in page:
                if skip:
                    skip -= 1
                    continue
                if not all_pages and consumed >= requested_length:
                    break
                consumed += 1
                summary.fetched_posts += 1
                if not _post_matches_filters(post, start_time, end_time, keywords, published_time):
                    continue
                if post_filter is not None and not post_filter(post):
                    continue
                if decision := await active_engine.evaluate(post, context):
                    summary.blocked_by[decision.blocker_id] = summary.blocked_by.get(decision.blocker_id, 0) + 1
                    continue

                summary.accepted_posts += 1
                summary.accepted_post_ids.append(post.id)
                post_path = _creator_post_path(post, path, selected_mix_posts, naming, published_time)
                if not selected_mix_posts and save_creator_indices:
                    indexed_posts[post.id] = post
                    indexed_paths[post.id] = generate_grouped_post_path(
                        post,
                        path,
                        naming,
                        published_time,
                    ) / generate_post_path_name(post, naming, published_time)

                try:
                    jobs = await create_job_from_post(
                        post=post,
                        post_path=post_path,
                        naming=naming,
                        published_time=published_time,
                        post_dir=not selected_mix_posts,
                        dump_post_data=not selected_mix_posts,
                        download_file=download_file,
                        client=client,
                    )
                except FetchInterruptError as error:
                    return action_error(error.error)
                await _emit_jobs(jobs, sink, summary)

                if config.job.include_revisions and not selected_mix_posts:
                    try:
                        await _emit_revision_jobs(
                            post,
                            post_path,
                            service,
                            creator_id,
                            client,
                            sink,
                            summary,
                            naming,
                            published_time,
                            download_file,
                        )
                    except FetchInterruptError as error:
                        return action_error(error.error)
            if not all_pages and consumed >= requested_length:
                break
    except FetchInterruptError as error:
        return action_error(error.error)

    if not selected_mix_posts and save_creator_indices:
        try:
            await _write_creator_indices(service, creator_id, path, indexed_posts, indexed_paths)
        except OSError as error:
            raise StagedFailure(FailureStage.index_write, error) from error
    logger.info(
        f"Creator {creator_id}: accepted {summary.accepted_posts} of {summary.fetched_posts} posts, "
        f"generated {summary.generated_jobs} jobs"
    )
    return ActionRet(data=summary)


def _creator_blocker_engine(
    blocker_engine: BlockerEngine | None,
    keywords_exclude: set[str] | None,
) -> BlockerEngine:
    active_blockers = list(blocker_engine.blockers if blocker_engine is not None else ())
    if legacy_spec := legacy_keyword_blocker(keywords_exclude or ()):
        logger.warning(
            "`job.keywords_exclude` is deprecated; migrate it to a global field-match blocker in ktoolbox.toml."
        )
        active_blockers.insert(0, blocker_registry.build(legacy_spec))
    return BlockerEngine(active_blockers)


def _post_matches_filters(
    post: Post,
    start_time: datetime | None,
    end_time: datetime | None,
    keywords: set[str] | None,
    published_time: PublishedTimePolicy,
) -> bool:
    if (start_time or end_time) and not list(filter_posts_by_date([post], start_time, end_time, published_time)):
        return False
    return not keywords or bool(list(filter_posts_by_keywords([post], keywords)))


def _creator_post_path(
    post: Post,
    path: Path,
    mix_posts: bool,
    naming: ProjectNamingConfiguration,
    published_time: PublishedTimePolicy,
) -> Path:
    if mix_posts:
        return path
    return generate_grouped_post_path(post, path, naming, published_time) / generate_post_path_name(
        post,
        naming,
        published_time,
    )


async def _emit_jobs(jobs: list[Job], sink: JobSink, summary: CreatorJobGeneration) -> None:
    for job in jobs:
        await sink(job)
        summary.generated_jobs += 1


async def _emit_revision_jobs(
    post: Post,
    post_path: Path,
    service: str,
    creator_id: str,
    client: PawchiveClient,
    sink: JobSink,
    summary: CreatorJobGeneration,
    naming: ProjectNamingConfiguration,
    published_time: PublishedTimePolicy,
    download_file: bool | None,
) -> None:
    try:
        revisions = await client.list_post_revisions(service, creator_id, post.id)
        for revision in revisions:
            revision_path = (
                post_path
                / naming.post_structure.revisions
                / generate_revision_path_name(
                    revision,
                    naming,
                    published_time,
                )
            )
            revision_jobs = await create_job_from_post(
                post=revision,
                post_path=revision_path,
                naming=naming,
                published_time=published_time,
                dump_post_data=True,
                download_file=download_file,
                client=client,
            )
            await _emit_jobs(revision_jobs, sink, summary)
    except PawchiveNotFoundError:
        return
    except PawchiveError as error:
        logger.warning(f"Failed to fetch revisions for post {post.id}: {error}")
    except FetchInterruptError as error:
        raise error


async def _write_creator_indices(
    service: str,
    creator_id: str,
    path: Path,
    posts: dict[str, Post],
    posts_path: dict[str, Path],
) -> None:
    indices = CreatorIndices(creator_id=creator_id, service=service, posts=posts, posts_path=posts_path)
    index_path = path / DataStorageNameEnum.CreatorIndicesData.value
    temporary_path = index_path.with_suffix(f"{index_path.suffix}.tmp")
    try:
        async with aiofiles.open(temporary_path, "w", encoding="utf-8") as file:
            await file.write(indices.model_dump_json(indent=config.json_dump_indent))
        await aiofiles.os.replace(temporary_path, index_path)
    finally:
        try:
            await aiofiles.os.remove(temporary_path)
        except FileNotFoundError:
            pass
