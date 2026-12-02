# About Pawchive

[Pawchive](https://pawchive.pw/) is the only backend supported by KToolBox v1. KToolBox uses its public API to discover creators and posts, then downloads files from the dedicated Pawchive file host.

## Default endpoints

| Purpose | Default |
| --- | --- |
| Public API | `https://pawchive.pw/api/v1` |
| Creator icons and banners | `https://pawchive.pw` |
| Post files | `https://file.pawchive.pw/data/...` |

API requests never carry an account session. When configured, `downloader.session_key` is sent as the `session` cookie for ordinary file downloads only.

KToolBox automatically downloads any temporary files that Pawchive still makes available, using links provided by Pawchive. You do not need to change the file host or path prefix. These transfers do not use the configured download reverse proxy, session cookie, or byte-range resume. KToolBox can refresh an unavailable link; if no usable link remains, the task reports the failure for that file and continues processing the others.

## Supported API scope

KToolBox implements all 14 operations in the published OpenAPI document that do not require `cookieAuth`: creator and post discovery, profiles, announcements, fancards, links, post details, file-hash search, post flag status and submission, revisions, comments, and application version.

The five account-favorites operations require a signed-in Pawchive account and are intentionally excluded.

## Responsible use

Respect applicable laws, platform terms, creator rights, and storage limits. Use bounded synchronization (`--length`) and file-size limits when first testing a creator.

## Related guides

- Return to [Getting started](index.md) for a bounded first download.
- Continue with the [command guide](commands/guide.md) to download or synchronize content.
- Read the [Python API reference](api.md) when integrating `PawchiveClient` directly.
