# KToolBox v1.1.0

这次更新侧重于 Pawchive 同步的可靠性，以及继续使用已有下载目录时的兼容性。从 v1.0.0 或 v1.1.0-beta.1 升级，仍可打开原项目；不用重建项目或重新下载已有文件。

## 本次重点

- **同步遇到限流会等待。** HTTP 429 会遵守 `Retry-After`；没有时逐步延长等待。文件下载暂停发起新请求，不打断正在进行的传输。WebUI 查询和 MCP 请求不启动超过十秒的单次重试等待（[#398](https://github.com/Ljzd-PRO/KToolBox/issues/398)、[#400](https://github.com/Ljzd-PRO/KToolBox/pull/400)）。
- **可用的临时附件会自动下载。** CLI、WebUI 和定时同步都适用。链接不可用时可尝试刷新或使用已转为永久的文件；同一附件转为永久后不会因顺序编号变化而被当成另一个文件。无法确认归属的已有文件不会被覆盖（[#393](https://github.com/Ljzd-PRO/KToolBox/issues/393)）。
- **CLI 更容易判断失败原因。** 同步区分文件服务器 404、可重试错误和其他失败，并标出作品及文件。可选的 `sync --skip-missing` 跳过本项目过去七天内记录的直接文件服务器 404；默认仍会重新检查，新出现的 404 仍算失败（[#401](https://github.com/Ljzd-PRO/KToolBox/issues/401)）。
- **WebUI 导航与命名编辑。** 修复切换页面或创建任务后有时不显示目标页面，以及命名编辑页空闲时不断渲染的问题（[#397](https://github.com/Ljzd-PRO/KToolBox/issues/397)、[#395](https://github.com/Ljzd-PRO/KToolBox/issues/395)、[#406](https://github.com/Ljzd-PRO/KToolBox/pull/406)）。
- **配置与依赖。** 保存项目配置时保留 TOML 顶部注释（[#402](https://github.com/Ljzd-PRO/KToolBox/pull/402)）。更新 WebUI 认证依赖，并为 pip 和 wheel 安装指定相同的最低版本（[#399](https://github.com/Ljzd-PRO/KToolBox/pull/399)）。

本版也包含 beta 中的两项迁移修复：恢复将附件直接存入作品目录的 `.` / `./` 设置（[#389](https://github.com/Ljzd-PRO/KToolBox/issues/389)）；Fanbox 无时区的发布时间先按东京时间解释，再换算到项目目标时区，原始 `post.json` 不变（[#390](https://github.com/Ljzd-PRO/KToolBox/issues/390)）。

## 如何升级

1. 备份 `ktoolbox.toml`、`.env`、`prod.env`、`.ktoolbox/` 和下载目录。沿用原来的安装方式升级，然后用 WebUI 打开同一项目。使用 pipx 的用户可运行 `pipx install --force 'ktoolbox[webui]==1.1.0'`。
2. **从 v1.1.0-beta.1 升级：** 保留已有命名和时区设置即可，无需仅为升级转换目录。
3. **从 v1.0.0 升级：** 在“全局配置”检查发布时间的目标时区。已有项目未设置时继续使用 `UTC`。要沿用旧 Kemono UTC 路径，请保留原模板和 UTC；已有 Pawchive 目录若受跨日换算影响，先在“命名格式”中预览再移动。
4. **从 v0 升级：** 先阅读[迁移指南](https://ktoolbox.readthedocs.io/latest/zh/migration-v1/)。旧版根目录附件可用向导或目录转换器处理。无论从哪个版本升级，都建议先同步一位作者或一个小范围，确认命名和输出目录。

如果目录转换预览报告临时附件的编号无法安全推断，相关目录会保留原位。不要手动覆盖同名文件；先保留备份，再核对实际内容。

## 下载与校验

Python 安装支持 3.10 至 3.14。独立压缩包覆盖 Windows x64/x86、macOS arm64/x64 和 Linux x64/arm64，其中 Windows x86 内置 Python 3.13。选择对应架构的 ZIP，或使用 wheel、源码包；可通过 `SHA256SUMS` 校验下载。

参阅 [WebUI 快速开始](https://ktoolbox.readthedocs.io/latest/zh/webui/)及[完整变更](https://github.com/Ljzd-PRO/KToolBox/compare/v1.0.0...v1.1.0)。

## English Summary

KToolBox v1.1.0 focuses on reliable Pawchive synchronization and compatibility with existing download layouts. It respects HTTP 429 retry instructions, handles available temporary files without confusing them with other numbered attachments, and reports actionable CLI failures. CLI sync still checks all files by default; `--skip-missing` is an opt-in shortcut for recently confirmed direct file-server 404s. This version also fixes stale WebUI navigation and an idle naming-editor render loop, preserves TOML comments, and updates the WebUI authentication dependencies.

- **Upgrading from beta.1:** reopen the same project and keep its naming and timezone settings. No directory conversion is required solely for this upgrade.
- **Upgrading from v1.0.0:** review the target publication timezone in WebUI Global Configuration. Existing projects without an explicit setting use UTC. Reuse the original template and UTC for old Kemono paths; preview directory conversion if your existing Pawchive paths are affected by a date change.
- **Upgrading from v0:** review the [migration guide](https://ktoolbox.readthedocs.io/latest/migration-v1/). The `.` / `./` layout for attachments in the work directory is supported again.

Back up the project files, `.ktoolbox/`, and downloads before upgrading. Start with one creator or a bounded task. Conversion previews leave a directory in place if they cannot safely infer its temporary attachment numbering. See the [WebUI guide](https://ktoolbox.readthedocs.io/latest/webui/), [full changelog](https://github.com/Ljzd-PRO/KToolBox/compare/v1.0.0...v1.1.0), and [changes since beta](https://github.com/Ljzd-PRO/KToolBox/compare/v1.1.0-beta.1...v1.1.0).
