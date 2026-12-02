# KToolBox v1.1.0

The first stable release since v1.0.0 improves compatibility with existing download layouts and makes Pawchive synchronization more reliable. It includes the migration and packaging fixes from v1.1.0-beta.1 alongside the changes below.

## Added

- Add a Service-aware publication-time policy for directory and file naming, date filters, and automatic-sync fallback windows. Fanbox defaults to `Asia/Tokyo`, Patreon to `UTC`, and raw timestamps remain unchanged in `post.json` ([#390](https://github.com/Ljzd-PRO/KToolBox/issues/390)).
- Show the target timezone in WebUI and expose effective timestamps in CLI, WebUI, and MCP. Write the detected host timezone only when creating a new project; existing projects without a target setting continue to use `UTC`.
- Add opt-in `sync --skip-missing` for direct file-server HTTP 404s recorded in the current project in the past seven days. Ordinary sync still checks every candidate; a new 404 is still a failure ([#401](https://github.com/Ljzd-PRO/KToolBox/issues/401)).

## Changed

- Lead with WebUI in the multilingual documentation and keep the CLI and Python API references available.
- Support the full Python 3.10 through 3.14 range, including the optional terminal UI on Windows. Windows x86 standalone builds embed Python 3.13 and use standard `asyncio`.
- Build wheel, source archive, six standalone architecture archives, and `SHA256SUMS` from version tags. Manual branch builds no longer publish to PyPI, and WinGet uses the Windows x64 asset explicitly.

## Fixed

- Restore `.` / `./` attachment layouts in project naming and legacy migration. Keep the cover, metadata, and unrelated files in place when converting flat layouts; validate resumed or rolled-back moves after parent-directory renames ([#389](https://github.com/Ljzd-PRO/KToolBox/issues/389)).
- Normalize timezone-less publication dates before formatting paths or filtering works. Existing Kemono UTC layouts can be reused with the original templates and a UTC target; review the conversion preview before moving Pawchive directories generated with raw dates ([#390](https://github.com/Ljzd-PRO/KToolBox/issues/390)).
- Break down CLI sync failures into HTTP 404, retryable, and other failures, and identify the affected work and file in the log ([#401](https://github.com/Ljzd-PRO/KToolBox/issues/401)).
- Download available temporary Pawchive files automatically in CLI, WebUI, and scheduled tasks. Refresh unavailable links or use a permanent file when available. Preserve file identity across temporary-to-permanent transitions, and report expired files or output conflicts without overwriting existing files ([#393](https://github.com/Ljzd-PRO/KToolBox/issues/393)).
- Keep WebUI route updates synchronous so sidebar navigation and task creation render the destination without requiring a browser refresh ([#397](https://github.com/Ljzd-PRO/KToolBox/issues/397)).
- Stop an idle render loop in the WebUI naming editor, one confirmed cause of the reported WebUI slowdown ([#395](https://github.com/Ljzd-PRO/KToolBox/issues/395), [#406](https://github.com/Ljzd-PRO/KToolBox/pull/406)).
- Preserve comments at the top of `ktoolbox.toml` when saving with tomlkit 0.15.2. Empty creator, ignore-rule, and automatic-sync lists are omitted as before ([#402](https://github.com/Ljzd-PRO/KToolBox/pull/402)).
- Respect `Retry-After` on HTTP 429 and use bounded exponential backoff when it is absent. Delay new file requests made by the process without interrupting active transfers. Interactive WebUI and MCP requests report the limit instead of starting a wait longer than ten seconds ([#398](https://github.com/Ljzd-PRO/KToolBox/issues/398), [#400](https://github.com/Ljzd-PRO/KToolBox/pull/400)).
- Handle the event-loop policy deprecation when initializing optional optimized loops on Python 3.14. Keep the original startup error visible if an embedded WebUI exits early.

## Security

- Update WebUI's authentication dependencies and enforce the same minimum versions for wheel and pip installations: Authlib 1.9.3 and joserfc 1.7.6 ([#399](https://github.com/Ljzd-PRO/KToolBox/pull/399)).

**Full Changelog**: https://github.com/Ljzd-PRO/KToolBox/compare/v1.0.0...v1.1.0

**Changes since beta**: https://github.com/Ljzd-PRO/KToolBox/compare/v1.1.0-beta.1...v1.1.0

# KToolBox v1.1.0-beta.1

This beta validates the first post-v1 migration fixes before the next stable release. It focuses on publication-time correctness, legacy attachment layouts, release reliability, and clearer WebUI-first documentation.

## Added

- Add a Service-aware publication-time policy with configurable IANA target, fallback, and per-Service timezones. Fanbox defaults to `Asia/Tokyo`, Patreon defaults to `UTC`, and custom Pawchive Services can be configured independently ([#390](https://github.com/Ljzd-PRO/KToolBox/issues/390)).
- Expose effective publication timestamps and configured target timezones through CLI, WebUI, MCP, project summaries, and a compact localized WebUI app-bar indicator.
- Persist the detected host IANA timezone as `KTOOLBOX_PUBLISHED_TIME__TARGET_TIMEZONE` only when a new project is created, with a deterministic `UTC` fallback.

## Changed

- Interpret timezone-less Pawchive `published` values in their configured Service timezone before converting them to the target timezone for naming, year/month grouping, filters, automatic synchronization, and directory conversion.
- Include publication-time policies in immutable naming-layout snapshots so conversion previews can distinguish Kemono UTC layouts, legacy Pawchive raw timestamps, and current Service-aware layouts.
- Make the WebUI the primary path in README and documentation guidance, while keeping concise CLI and Python API references available.
- Package wheel, sdist, six standalone architecture archives, and `SHA256SUMS` through the tag-driven release workflow, preserving executable permissions and publishing the Python package explicitly.

## Fixed

- Restore `.` / `./` attachment-directory support in project naming, pasted ENV/TOML sources, and confirmed v0 configuration migration ([#389](https://github.com/Ljzd-PRO/KToolBox/issues/389)).
- Convert flat legacy attachments individually, including recognized revision files, while preserving covers, metadata, and unrelated files. Source and target sequential counters remain independent, and unsafe or conflicting destinations are rejected.
- Validate paused conversion journal paths across parent-directory renames so nested attachment conversions can resume or roll back safely.
- Show work-root attachments beside the cover in WebUI directory previews, including configured sequential filenames.
- Reject POSIX- and Windows-rooted naming paths consistently on every operating system.
- Correct the Python requirement to support the full Python 3.14 series rather than only Python 3.14.0, and lock `windows-curses` 2.4.2 so Windows CPython 3.14 can install the optional terminal UI.
- Update `uvloop` and `winloop` to their Python 3.14-compatible releases for standalone builds; Windows x86 executables embed Python 3.13 and use the standard `asyncio` loop because `winloop` does not publish 32-bit wheels.
- Keep the WebUI authentication stack available on Windows x86 by selecting the latest compatible `cryptography` release that still publishes verified win32 wheels.
- Preserve the original packaged-WebUI startup error when an executable exits early instead of masking it with a second read from a closed output pipe.
- Correct seven-language migration and FAQ guidance for old root-level attachment layouts and publication-time changes.

**Full Changelog**: https://github.com/Ljzd-PRO/KToolBox/compare/v1.0.0...v1.1.0-beta.1

# KToolBox v1.0.0

KToolBox v1 is a breaking release that moves the project to Pawchive as its only supported backend.

> [!WARNING]
> This first v1 release has not yet received sufficient real-world validation. Back up existing configuration and downloads, begin with a bounded task, and review the [v1.0.0 release notes and migration checklist](https://github.com/Ljzd-PRO/KToolBox/blob/v1.0.0/RELEASE_NOTES.md) before upgrading.

## Breaking changes

- Raise the minimum Python version to 3.10 and support Python 3.10 through 3.14.
- Replace the previous backend defaults with `https://pawchive.pw/api/v1`, `https://pawchive.pw`, and `https://file.pawchive.pw/data`.
- Remove the legacy `BaseAPI`, class invokers, module-level `get_*` functions, `APIRet`, and wrapped response shapes without compatibility aliases.
- Move `session_key` from API configuration to downloader configuration. It is sent only to file requests; the API client has no account session.
- Remove the old remote-request test suite and backend-specific documentation and examples.

## Pawchive API

- Add an instantiated asynchronous `PawchiveClient` implementing all 14 public OpenAPI operations.
- Explicitly exclude the five account-favorites operations protected by `cookieAuth`; public post flagging remains implemented.
- Add strict Pydantic request constraints and generated Pydantic v2 response models covering all documented and confirmed fields while preserving unknown fields.
- Add typed transport, HTTP, authentication, not-found, conflict, and response-validation exceptions.
- Retry only transport errors, `429`, and `5xx`; do not follow redirects or retry ordinary `4xx` and validation failures.
- Preserve the original Pawchive Schema, apply auditable compatibility overrides, validate the normalized OpenAPI document, and verify deterministic model generation in CI.
- Accept the observed string-or-list `tags` representation and the optional attachment `deferred` flag without weakening validation for core identity fields.

## Core and CLI

- Replace Python Fire with Cyclopts commands, direct Rich help, shell completion, conventional hyphenated options, machine-readable output, and explicit `0`/`1`/`2`/`130` exit codes.
- Add hidden compatibility aliases for the seven v0 command names with one deprecation warning per invocation.
- Add project-level `ktoolbox.toml` with an enabled/disabled creator roster, aliases, comment-preserving atomic writes, path discovery, validation, and Urwid editor support.
- Upgrade project configuration to Schema v5 with project-scoped naming, automatic-sync plans, a default output directory, and one path-generation contract shared by CLI and WebUI.
- Enable sequential attachment filenames by default so opaque Pawchive storage names are saved and displayed as readable names such as `1.png`, `2.png`, and `3.png`.
- Add extensible asynchronous post blockers with ordered global/creator scopes, recursive any/all rules, negation, safe nested field selectors, and contains/equals/regex/exists operations.
- Add multi-creator synchronization with bounded concurrent producers, fair per-creator queue rotation, streaming startup, one shared client and download pool, partial-failure summaries, and stable creator directories.
- Replace tqdm and the handwritten ANSI progress layer with Rich live progress, per-file and aggregate transfer speeds, Rich-aware logging, and deterministic plain output for non-TTY, `NO_COLOR`, and `--plain` environments.
- Inject and reuse `PawchiveClient` throughout actions, task generation, and CLI workflows.
- Resolve creator names through profile requests and use the Pawchive post-list and direct post response shapes.
- Select a requested revision from the revision list instead of calling a nonexistent detail endpoint.
- Retain resumable downloads, filters, progress reporting, metadata output, file-size limits, and optional hard-link bucket storage under the new models.
- Preserve bounded structured creator and file failures across synchronization, download workers, CLI summaries, WebUI attempts, and task events.
- Handle terminal interrupts and expected startup refusals at one global CLI boundary, with concise Loguru messages, stable exit codes, and no traceback or configuration input values.
- Allow single-work downloads, manual creator synchronization, and automatic-sync plans to override whether primary files (covers) are downloaded; expose the same choice through `--download-file` and `--no-download-file` in the CLI.

## HeroUI WebUI

- Add an optional React 19, TypeScript, Tailwind CSS v4, HeroUI v3, and Lucide management panel whose production assets are embedded in wheels and standalone builds.
- Add `ktoolbox webui [PROJECT_DIR]`, host/port/browser overrides, and `webui hash-password`; use terminal-printed `admin`/random credentials when account settings are absent and prefer configured Argon2id password hashes.
- Warn and atomically create a minimal `ktoolbox.toml` when the selected WebUI project does not have one yet.
- Add rate-limited authentication with hashed opaque sessions, strict cookies, CSRF and Origin validation, security headers, redacted configuration snapshots, and a persistent project lock.
- Make `webui/openapi.yaml` the deterministic WebUI REST contract, validate it in CI, generate TypeScript types from it, and package it in wheels and standalone builds.
- Start a curated Streamable HTTP MCP service at `/mcp` with WebUI, using password-confirmed, hashed, revocable read-only or management bearer tokens and bounded tool results.
- Add a seven-language MCP page with service status, one-time token creation, revocation, tool catalog, OpenAPI download, and ready-to-copy configurations for generic clients, Claude, Cursor, VS Code, and Codex.
- Add seven-language, responsive light/dark workflows for project overview, `.env`/`prod.env` and TOML editing, author roster, recursive blockers, Pawchive creator/post queries, revision inspection, site version, and task creation.
- Add authenticated remote filesystem pickers to every filesystem-backed WebUI path field, with localized project/host locations, breadcrumbs, search, a labelled hidden-item control, pagination, explicit directory creation, confirmed empty-directory deletion, and manual path entry.
- Generate readable form labels and descriptions in Simplified Chinese, Traditional Chinese, English, Japanese, Korean, French, and Russian from checked locale catalogs, Pydantic metadata, and English configuration docstrings; include source indicators, secret masking, typed and advanced editors, validation, diff preview, ETag conflict detection, and atomic writes.
- Add a WAL-backed SQLite queue with concurrent scheduling, resource blocking and deduplication, immutable attempts, pause/resume/stop/edit/rerun/delete actions, restart recovery, SSE replay, aggregate/per-file speeds, ETA, and structured logs.
- Make only the readable task target open details, keeping selection and lifecycle controls isolated from navigation; add explicit bulk pause, resume, stop, record deletion, and completed-sync rerun actions, plus bulk creator enable, disable, and removal.
- Add one authenticated global SSE connection for task, roster, blocker, configuration, MCP-token, and filesystem refresh across tabs, with cursor recovery, heartbeats, 10-second local-only fallback polling, draft protection, and live status controls.
- Separate file transfer outcomes from authoritative task status, serialize reporter persistence through one FIFO writer, and atomically store progress with its event so concurrent downloads cannot roll snapshots backward.
- Stabilize aggregate download speed with a five-second rolling window and file hand-off grace, expose the global speed on overview and task pages, and clear live state when work becomes terminal or interrupted.
- Keep active creator, download, and retry panels at stable responsive heights with independent scrolling, and add activity, transfer, and complete diagnostic event views that filter noise before applying result limits.
- Align task controls with backend lifecycle rules: completed tasks remain editable and deletable but cannot resume, only task targets navigate from the queue, and overview rows navigate without conflicting inline actions.
- Add ownership-aware output cleanup previews that skip symbolic links and any pre-existing, shared, or modified files.
- Rebuild HeroUI form primitives with gray-off/blue-on switches, state-correct checkboxes, centered compact list controls, continuous modal surfaces, and direct icon actions for task, creator, and blocker rows.
- Persist presentation-only task target snapshots so queues remain readable offline by post title and creator name without changing execution, deduplication, or resource locks.
- Standardize Chinese product terminology as “作品”, “平台”, and “忽略规则”, including the overview heading and the sync-all-creators control.
- Cache Pawchive profile names for creator presentation, with bounded refresh concurrency, stale-value fallback, and creator-ID fallback.
- Add locale-aware controlled sorting to task, creator, post, and recent-task views without changing scheduler order.
- Add filtered dashboard navigation and URL-persistent task and creator filters.
- Replace free-form platform fields with HeroUI ComboBoxes that provide Patreon, Pixiv, and Fanbox suggestions while accepting custom platforms.
- Enrich compact HeroUI choices with icons and restrained semantic tones, and refresh verified desktop/mobile screenshots after six-slice visual review.
- Normalize WebUI error responses with a readable `message`, sanitize validation details, and parse legacy nested error shapes without dumping JSON into toasts.
- Add browser-language detection, a persistent HeroUI language menu, locale-aware dates/numbers/sorting, translated validation and structured API errors, and seven-language configuration Schema metadata.
- Explain failed tasks with localized stages, retryability, safe field paths, and recovery guidance instead of a failure count alone.
- Increase mobile information density with a 64px workbar, 12px page spacing, a compact appearance Popover, and collapsible HeroUI MCP tool groups.
- Add typed configuration choice metadata: fixed values use icon-enhanced Select controls, recommended custom values use ComboBoxes, and internal artifact names no longer expose filesystem pickers.
- Add safe same-record reruns for completed synchronization tasks while preserving attempt and event history.
- Replace UUID-oriented cleanup warnings with readable task targets, output summaries, and expandable relative-file previews.
- Add a localized About page with version, license, runtime, author, and official resource links while omitting author email addresses.
- Render visible URLs, IP addresses, listener addresses, and URL examples with shared inline-code styling.
- Add a localized Naming Format page with separate structure/template saves, variable validation, and live directory-tree examples.
- Preserve normalized project naming revisions so old downloads can be scanned against one or several historical layouts after later configuration changes.
- Make the old-download converter reusable with project-history and pasted legacy `.env`/TOML source modes, a highlighted in-memory editor, field-level diagnostics, and the current project layout as the immutable target.
- Add a project default download location inherited by CLI, WebUI, MCP, work downloads, and automatic synchronization unless an entry supplies an explicit output; resolve relative values from the project and allow absolute host paths.
- Move old locations into a dedicated legacy-conversion tab so they cannot be mistaken for future task destinations; scan the filesystem independently of task history and preview creator, work, file, and byte counts.
- Apply selected legacy moves as persistent background conversions with an operation journal, pause/continue validation, cancellation rollback, restart recovery, lifecycle events, and empty-source cleanup.
- Detect legacy dotenv naming fields without mutating files at startup; after login, guide users through field-level comparison, explicit backed-up atomic migration, and a separate manually triggered directory scan.
- Add project-scoped automatic synchronization plans with five-field Cron or fixed intervals, IANA time zones, future-run previews, pause and immediate-run controls, per-creator checkpoints, overlap-safe work deduplication, and privacy-preserving recent-update counts.
- Allow sync tasks to create and automatically select project roster authors from the shared creator editor without leaving the task form.
- Add an opt-in browser-local NSFW mode that keeps the default interface text-only, proxies authenticated Pawchive images through same-origin validation, and adds stable creator avatars, banners, work covers, paginated galleries, and keyboard-accessible viewing without affecting downloads.

## Testing and quality

- Replace the test suite with fully offline tests using RESPX, HTTPX transports, dependency injection, and temporary filesystems; accidental sockets are blocked.
- Cover every public operation, parameter and response contract, status mapping, retry path, malformed response, schema drift report, and client lifecycle.
- Enforce 100% line and branch coverage for the handwritten API layer and WebUI authentication/configuration/scheduler core, plus at least 85% for the full project.
- Add Vitest/Testing Library and offline Playwright tests for routes, task lifecycle, desktop/mobile layouts, light/dark themes, and Axe accessibility checks.
- Add browser geometry checks and verified screenshots for single-frame tables, continuous modal actions, centered list switches, responsive tabs, readable task targets, and selected-only checkbox indicators.
- Add an eight-page mobile visual matrix with route-ready capture conditions and validated horizontal/vertical six-slice review evidence.
- Add Ruff, Mypy, warnings-as-errors, Python and TypeScript OpenAPI generation checks, Node 24 lockfile builds, wheel/PyInstaller asset checks, `compileall`, package builds, and strict seven-language documentation builds.
- Build Linux ARM64 executables on a native GitHub runner, launch every standalone package's embedded WebUI during CI, and publish direct wheel/sdist downloads, six architecture archives, and SHA-256 checksums with dedicated release notes.

## Fixes

- Accept the timestamp shape returned by Pawchive while retaining validated datetime models.
- Make local bucket capability checks use real temporary paths and clean up hard-link probes.
- Strip query strings from bucket paths, deduplicate size filtering, and account for existing temporary bytes when validating resumed transfers.
- Preserve the React MCP page on direct `GET /mcp` refreshes while routing protocol methods to the Streamable HTTP endpoint.
- Prevent `download.finished` payloads from marking their parent task complete or prematurely zeroing live speed.
- Repair stale terminal progress left by older concurrent writes and clear residual activity when restart recovery marks a task interrupted.

---

KToolBox v1 是一次不兼容升级，项目改为仅支持 Pawchive 后端。

## 破坏性变更

- 最低 Python 版本提升至 3.10，支持 Python 3.10 至 3.14。
- 默认端点替换为 `https://pawchive.pw/api/v1`、`https://pawchive.pw` 和 `https://file.pawchive.pw/data`。
- 直接删除旧 `BaseAPI`、类调用器、模块级 `get_*` 函数、`APIRet` 和包装响应结构，不提供兼容别名。
- 将 `session_key` 从 API 配置迁移到下载器配置。它只发送给文件请求；API 客户端不提供账号会话。
- 删除旧远程请求测试套件以及旧后端专属文档和示例。

## Pawchive API

- 新增实例化异步 `PawchiveClient`，实现 OpenAPI 中全部 14 个公开操作。
- 明确排除受 `cookieAuth` 保护的 5 个账号收藏操作；公开作品标记仍然实现。
- 新增严格的 Pydantic 请求约束和生成的 Pydantic v2 响应模型，覆盖全部文档字段与已确认字段，同时保留未知字段。
- 新增传输、HTTP、认证、未找到、冲突和响应校验类型化异常。
- 只重试传输错误、`429` 和 `5xx`；不跟随重定向，也不重试普通 `4xx` 与校验失败。
- 保留 Pawchive 原始 Schema，以可审查覆盖修正规范，校验规范化 OpenAPI，并在 CI 中验证模型生成结果确定一致。
- 兼容实际观察到的字符串或列表 `tags` 形态及可选附件 `deferred` 标记，同时保持核心身份字段严格校验。

## 核心与 CLI

- 使用 Cyclopts 命令、直接 Rich 帮助、Shell 补全、常规连字符选项、机器可读输出和明确的 `0`/`1`/`2`/`130` 退出码替换 Python Fire。
- 为 7 个 v0 命令名新增隐藏兼容别名，每次调用提示一次弃用。
- 新增项目级 `ktoolbox.toml`，包含可启停作者清单、别名、保留注释的原子写入、路径发现、校验和 Urwid 编辑支持。
- 将项目配置升级到 Schema v5，新增项目级命名格式、自动同步计划和默认输出目录，并让 CLI 和 WebUI 共用同一套路径生成契约。
- 新增可扩展异步作品忽略规则，支持有序全局/作者作用域、递归 any/all 规则、取反、安全嵌套字段选择器及 contains/equals/regex/exists 操作。
- 新增多作者同步：有界并发生产者、按作者公平轮转队列、流式启动、共享客户端与下载池、部分失败汇总和稳定作者目录。
- 使用 Rich 实时进度、单文件与总下载速度、Rich 感知日志和适用于非 TTY、`NO_COLOR`、`--plain` 的确定性逐行输出替换 tqdm 与手写 ANSI 进度层。
- 在 Actions、任务生成和 CLI 工作流中注入并复用 `PawchiveClient`。
- 通过 Profile 获取作者名，使用 Pawchive 作品列表及直接作品响应结构。
- 从修订列表选择指定版本，不再请求不存在的单修订详情端点。
- 在新模型下保留断点续传、筛选、进度、元数据输出、文件大小限制和可选硬链接存储桶。
- 在同步、下载工作器、CLI 汇总、WebUI 尝试和任务事件间保留有界的结构化作者与文件失败信息。
- 在统一 CLI 边界处理终端中断和可预期的启动拒绝，使用简洁 Loguru 消息和稳定退出码，且不输出 traceback 或配置输入值。

## HeroUI WebUI

- 新增可选 React 19、TypeScript、Tailwind CSS v4、HeroUI v3 与 Lucide 管理面板，生产资源会嵌入 wheel 和独立构建。
- 新增 `ktoolbox webui [项目目录]`、主机/端口/浏览器覆盖参数及 `webui hash-password`；未配置账户时使用终端输出的 `admin`/随机密码，并优先使用已配置的 Argon2id 密码哈希。
- WebUI 项目尚无 `ktoolbox.toml` 时给出警告，并以原子写入方式创建最小有效配置。
- 新增登录速率限制、哈希化不透明会话、严格 Cookie、CSRF 与 Origin 校验、安全响应头、脱敏配置快照及持久项目锁。
- 将 `webui/openapi.yaml` 设为确定生成的 WebUI REST 正式契约，在 CI 中校验并据此生成 TypeScript 类型，同时打包进 wheel 与独立构建。
- WebUI 启动时在 `/mcp` 同进程启动经过筛选的 Streamable HTTP MCP 服务，使用需再次确认密码、仅保存哈希且可撤销的只读或管理 Bearer 令牌，并限制工具返回规模。
- 新增七语言 MCP 页面，提供服务状态、一次性令牌创建、撤销、工具目录、OpenAPI 下载，以及通用客户端、Claude、Cursor、VS Code 和 Codex 配置。
- 新增支持七种语言的响应式深浅色流程，覆盖项目概览、`.env`/`prod.env` 与 TOML 编辑、作者清单、递归忽略规则、Pawchive 作者/作品查询、修订查看、站点版本与任务创建。
- 为 WebUI 中全部基于文件系统的路径字段新增需认证的远程路径选择器，支持项目/主机作用域、面包屑、搜索、隐藏项控制、分页、安全创建目录及手动输入路径。
- 从经过完整性检查的语言目录、Pydantic 元数据及英文配置 docstring 生成简体中文、繁体中文、英语、日语、韩语、法语和俄语标签与说明，提供来源标记、秘密遮蔽、类型化与高级编辑、校验、差异预览、ETag 冲突检测和原子写入。
- 新增 WAL SQLite 队列，支持并发调度、资源阻塞与去重、不可变尝试、暂停/恢复/停止/编辑/排序/重跑/删除、重启恢复、SSE 续接、总速度/单文件速度、ETA 和结构化日志。
- 新增单一认证全局 SSE 连接，在标签页之间自动刷新任务、作者、忽略规则、配置、MCP 令牌和文件系统，支持游标续接、心跳、每 10 秒仅本地降级轮询、草稿保护和实时状态控制。
- 将文件传输结果与权威任务状态分离，通过单一 FIFO 写入器串行持久化 Reporter，并在同一事务中保存进度及对应事件，避免并发下载把快照倒退覆盖。
- 使用五秒滚动窗口与文件交接宽限期稳定总下载速度，在概览和任务页展示全局速度，并在任务进入终态或中断时清空实时状态。
- 为活动作者、活动下载和等待重试卡片设置稳定的响应式高度及独立滚动，并新增活动、传输和完整诊断三种事件视图，在限制条数前过滤无意义噪声。
- 统一前后端任务生命周期能力：已完成任务可编辑和删除但不能恢复；任务队列只有目标可进入详情；概览行整体可进入详情且不再包含冲突的行内操作。
- 新增基于输出归属的删除预览，跳过符号链接及任何既存、共享或已修改文件。
- 重建 HeroUI 表单基础组件：开关关闭灰、开启蓝，复选框严格按状态显示标记，列表紧凑开关居中，弹窗表面连续，并为任务、作者和忽略规则条目直接展示图标操作。
- 持久化仅用于展示的任务目标快照，使队列离线时仍可按作品标题和作者名识别，且不影响执行、去重或资源锁。
- 统一使用“作品”“平台”“忽略规则”等中文产品术语，并将同步全部作者选项明确为“同步所有已启用作者”。
- 统一 WebUI 错误响应的可读 `message`，清理校验详情中的输入数据，并兼容解析旧版嵌套错误，避免 Toast 直接显示 JSON。
- 新增浏览器语言识别、持久化 HeroUI 语言菜单、本地化日期/数字/排序、翻译后的校验与结构化 API 错误，以及七语言配置 Schema 元数据。
- 使用本地化失败阶段、重试性、安全字段路径和恢复建议解释任务失败，不再只显示失败数量。
- 通过 64px 顶栏、12px 页面间距、紧凑外观 Popover 及可折叠 HeroUI MCP 工具组提高移动端信息密度。
- 新增类型化配置选项元数据：固定值使用带图标的 Select，允许自定义的推荐值使用 ComboBox，作品内部文件名不再错误提供路径选择器。
- 已完成同步任务支持在原任务记录上安全重新运行，同时保留尝试与事件历史。
- 删除确认使用可读任务目标、输出摘要和可展开的相对文件预览，不再向用户展示 UUID。
- 新增七语言关于页，展示版本、许可证、运行环境、作者和官方资源，同时隐藏作者邮箱。
- 所有可见 URL、IP、监听地址和 URL 示例统一使用共享行内代码样式。
- 新增七语言“命名格式”页面，分别保存目录结构和命名模板，提供变量校验与实时目录树示例。
- 新增项目默认下载位置；CLI、WebUI、MCP、作品下载和自动同步在未显式指定输出时共同继承，相对路径以项目解析，也允许主机绝对路径。
- 将旧下载位置放入独立转换标签页，避免被误解为未来任务输出设置；扫描不依赖任务历史，并在转换前展示作者、作品、文件和字节统计。
- 使用持久操作日志在后台执行选中的旧目录转换，支持暂停/继续校验、取消回滚、重启恢复、生命周期事件和空源目录清理。
- 启动阶段只检测旧 dotenv 命名字段而不修改文件；登录后通过逐字段对比、明确确认的带备份原子迁移和独立的手动目录扫描引导用户完成升级。
- 新增项目级自动同步计划，支持五段 Cron 或固定间隔、IANA 时区、未来执行预览、暂停与立即执行、按作者推进检查点、重叠窗口作品去重，以及不加载标题和媒体的最近更新统计。
- 新增浏览器本地可选的 NSFW 模式：默认界面继续保持纯文本，经同源认证与图片校验代理加载 Pawchive 媒体，并提供稳定的作者头像、横幅、作品封面、分页画廊及键盘查看器，不影响实际下载行为。

## 测试与质量

- 使用 RESPX、HTTPX Transport、依赖注入和临时文件系统重建完全离线测试，并阻止意外 Socket。
- 覆盖全部公开操作、参数与响应契约、状态映射、重试路径、非法响应、Schema 漂移报告和客户端生命周期。
- 手写 API 层及 WebUI 认证/配置/调度核心强制 100% 行与分支覆盖率，全项目覆盖率不低于 85%。
- 加入 Vitest/Testing Library 和离线 Playwright 测试，覆盖路由、任务生命周期、桌面/移动布局、深浅主题与 Axe 无障碍检查。
- 新增浏览器几何检查与实拍截图，覆盖单层表格、连续弹窗操作栏、列表开关居中、响应式标签页、可读任务目标及仅在选中时显示的复选框标记。
- 新增八页面移动端视觉矩阵、路由就绪后截图条件，以及通过校验的横纵六切片审查证据。
- 加入 Ruff、Mypy、警告即错误、Python 与 TypeScript OpenAPI 生成一致性检查、Node 24 锁文件构建、wheel/PyInstaller 资源检查、`compileall`、包构建和七语言文档严格构建。
- 使用 GitHub 原生 ARM64 runner 构建 Linux ARM64 独立程序，在 CI 中实际启动每个平台独立包内嵌的 WebUI，并随专用发布说明提供直接 wheel/sdist 下载、六个架构压缩包和 SHA-256 校验文件。

## 修复

- 接受 Pawchive 实际返回的时间戳格式，同时保留经过校验的日期时间模型。
- 本地存储桶能力检测改用真实临时路径，并正确清理硬链接探针。
- 存储桶路径移除查询字符串，文件大小筛选去重，并在续传大小校验中计入已有临时字节。
- 浏览器直接 `GET /mcp` 刷新时继续返回 React MCP 页面，协议方法则正确转交 Streamable HTTP 端点。
- 防止 `download.finished` 事件把所属任务提前标记为完成或过早把实时速度归零。
- 修复旧版并发写入遗留的终态进度，并在重启恢复将任务标记为中断时清理残留活动状态。

**Full Changelog**: https://github.com/Ljzd-PRO/KToolBox/compare/v0.24.0...v1.0.0
