from __future__ import annotations

import hashlib
import json
import os
import stat
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from loguru import logger
from pathvalidate import is_valid_filename

TEMPORARY_LAYOUT_DIRECTORY = ".ktoolbox-file-layout"


def layout_key(*parts: str | int | bool | None) -> str:
    return hashlib.sha256(json.dumps(parts, ensure_ascii=True).encode("ascii")).hexdigest()


def _read(path: Path) -> Any:
    if path.is_symlink() or not path.is_file():
        return None
    try:
        return json.loads(path.read_bytes())
    except (FileNotFoundError, ValueError):
        return None


def _write(path: Path, value: object) -> None:
    path.parent.mkdir(exist_ok=True)
    if path.parent.is_symlink():
        raise OSError("The temporary file layout directory is a symbolic link")
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as file:
            json.dump(value, file, sort_keys=True)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


@dataclass(frozen=True, slots=True)
class FileSlot:
    name: str
    folder: str
    guarded: bool


@dataclass(frozen=True, slots=True)
class TemporaryLayout:
    directory: Path
    key: str

    def load(self) -> dict[str, FileSlot]:
        if self.directory.is_symlink():
            return {}
        value = _read(self.directory / f"{self.key}.json")
        return (
            {
                key: FileSlot(record["name"], record["folder"], record["guarded"])
                for key, record in value.items()
                if isinstance(record, dict)
                and isinstance(record.get("name"), str)
                and is_valid_filename(record["name"])
                and isinstance(record.get("folder"), str)
                and isinstance(record.get("guarded"), bool)
            }
            if isinstance(value, dict)
            else {}
        )

    def save(self, slots: dict[str, FileSlot]) -> None:
        _write(
            self.directory / f"{self.key}.json",
            {key: {"name": slot.name, "folder": slot.folder, "guarded": slot.guarded} for key, slot in slots.items()},
        )

    def receipt(self, identity: str) -> FileReceipt:
        return FileReceipt(self.directory / f"{layout_key(self.key, identity)}.receipt")


@dataclass(frozen=True, slots=True)
class FileReceipt:
    path: Path

    def matches(self, target: Path) -> bool:
        try:
            fingerprint = _fingerprint(target)
            return (
                fingerprint is not None
                and not self.path.parent.is_symlink()
                and _read(self.path) == [target.name, fingerprint]
            )
        except OSError:
            return False

    def remember(self, target: Path) -> None:
        try:
            if (fingerprint := _fingerprint(target)) is not None:
                _write(self.path, [target.name, fingerprint])
        except OSError:
            logger.warning("Could not save verification for an output from a temporary file job")


def _fingerprint(path: Path) -> list[int] | None:
    info = path.lstat()
    if not stat.S_ISREG(info.st_mode):
        return None
    return [info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns]


def has_legacy_temporary_files(metadata: Path, identity: tuple[str, str, str, int | None]) -> bool:
    try:
        value = _read(metadata)
    except OSError:
        return False
    if (
        not isinstance(value, dict)
        or tuple(value.get(key) for key in ("service", "user", "id", "revision_id")) != identity
    ):
        return False
    attachments = value.get("attachments")
    refs = [value.get("file"), *(attachments if isinstance(attachments, list) else [])]
    return any(isinstance(ref, dict) and ref.get("deferred") and not ref.get("preview_only") for ref in refs)
