# 遷移至 v1

KToolBox v1 是會破壞相容性的後端與程式庫 API 版本。

## 從 v1.0.0 或 v1.1.0-beta.1 升級

沿用原本的安裝方式升級，然後重新開啟同一個專案目錄。保留 `ktoolbox.toml`、`.env`、`prod.env` 和 `.ktoolbox/`。僅升級版本不必重做下文的 v0 遷移，也不需要轉換下載目錄。

從 v1.0.0 升級：發佈時間現在會考量平台時區。若要沿用既有的 Kemono 目錄結構，請保留原始命名範本，並設定 `KTOOLBOX_PUBLISHED_TIME__TARGET_TIMEZONE=UTC`。若既有 Pawchive 目錄採用的日期會因而改變，請先依[命名指南](naming.md)預覽轉換，再移動檔案。

從 v1.1.0-beta.1 升級：保留目前的時區與命名設定即可。仍可用的暫時檔案會自動處理；略過已知缺少的檔案需要主動啟用，且僅適用於 [CLI 同步](commands/guide.md)。

## 建議遷移流程

1. 備份舊設定與下載目錄。
2. 在現有專案目錄中安裝並啟動 [WebUI](webui.md)。
3. 在遷移對話框中逐項檢查偵測到的舊設定，再確認任何修改。
4. 預覽目錄轉換，然後先執行一次小範圍同步，再啟用定時計畫或完整封存。

WebUI 會建立備份、檢查衝突，並將設定遷移與選用的目錄轉換分開處理。下方詳細表格主要供指令碼與 Python 整合參考。

## 升級前

1. 備份 `.env` 或 `prod.env` 檔案。
2. 完成或取消任何正在執行的 v0 下載。
3. 完整同步前，先使用 `--length=1` 測試一次有數量限制的創作者同步。

## 必要變更

| v0 行為 | v1 行為 |
| --- | --- |
| Kemono/Coomer 端點 | 僅 Pawchive |
| Python 3.8+ | Python 3.10-3.14 |
| `KTOOLBOX_API__SESSION_KEY` | `KTOOLBOX_DOWNLOADER__SESSION_KEY` |
| API 與檔案主機混合在 API 設定中 | API/靜態主機位於 `api`；檔案主機位於 `downloader` |
| 修訂詳細資料請求 | 取得修訂清單，再按 `revision_id` 選擇 |
| `.data.post` 等包裝回應 | 直接傳回型別化 `Post`、`Revision` 和其他 Pydantic 模型 |
| Python Fire 命令介面 | 使用連字號選項與明確結束代碼的 Cyclopts 命令樹 |
| 每次同步一位創作者 | 任意數量的目標或已啟用的專案清單 |
| 僅全域 `keywords_exclude` | 有順序的全域與創作者層級 `field-match` 忽略規則 |

新的預設值如下：

```dotenv
KTOOLBOX_API__NETLOC=pawchive.pw
KTOOLBOX_API__STATICS_NETLOC=pawchive.pw
KTOOLBOX_API__PATH=/api/v1
KTOOLBOX_DOWNLOADER__FILES_NETLOC=file.pawchive.pw
KTOOLBOX_DOWNLOADER__FILE_PATH_PREFIX=/data
```

## CLI 命令

隱藏別名會讓現有自動化暫時維持運作，但每次呼叫都會顯示棄用警告：

| v0 命令 | v1 命令 |
| --- | --- |
| `download-post` | `download` |
| `sync-creator` | `sync` |
| `search-creator` | `creator search` |
| `search-creator-post` | `post search` |
| `get-post` | `post show` |
| `config-editor` | `config edit` |
| `example-env` | `config example` |

選項顯示為 `--creator-id`，而不是 Python 風格的底線。舊底線拼法仍可由相容別名接受。說明會直接顯示，不再需要退出分頁器。

CLI 失敗現在使用處理程序狀態：`0` 成功、`1` 遠端/創作者/下載失敗、`2` 引數/設定失敗、`130` 中斷。JSON 與表格使用 stdout；進度與記錄使用 stderr。

## 專案設定、創作者清單與忽略規則

`ktoolbox.toml` 現在統一保存專案預設下載目錄、命名格式、自動同步計畫、可重複使用的創作者清單及結構化忽略規則。缺少檔案時，CLI 仍可使用內建預設值啟動；WebUI 會在警告後建立最小專案檔案。

```toml
schema_version = 5
default_output = "downloads"

[naming]
sequential_filename = true

[[creators]]
service = "fanbox"
creator_id = "123"
alias = "studio-a"
enabled = true
```

相對輸出路徑以專案目錄為基準解析。移動現有下載前請先閱讀[命名格式](naming.md)，並在確認創作者清單與輸出位置後再設定[自動同步](automatic-sync.md)。

將非空的 `KTOOLBOX_JOB__KEYWORDS_EXCLUDE` 值移至全域 `field-match` 標題條件。舊設定仍會作為隱含忽略規則生效並顯示警告，但 KToolBox 不會改寫本機檔案。請參閱[設定指南](configuration/guide.md#post-blockers)。

`KTOOLBOX_JOB__CREATOR_CONCURRENCY` 預設為 `4`，用於限制創作者生產者。現有的 `KTOOLBOX_JOB__COUNT` 繼續限制檔案工作者。

## 使用 WebUI 遷移

v1 新增 HeroUI 面板；它不會遷移或重複使用歷史實驗性 `webui` 分支。安裝 `ktoolbox[webui]` 並選擇專案目錄。缺少 `ktoolbox.toml` 時會在警告後自動建立。未設定帳號時，每次啟動都會在終端機輸出 `admin` 使用者名稱和新隨機密碼；需要固定憑證時再設定單一帳號即可。

```bash
ktoolbox webui hash-password
ktoolbox webui /path/to/project --host 127.0.0.1
```

`.env` 和 `prod.env` 現在是忽略的本機檔案，而不是受版本控制的範例。請將憑證與下載器工作階段保存在其中，以 `example.env` 作為公開範本，並在升級前稽核任何較舊的受追蹤 dotenv 檔案。WebUI 會建立 `.ktoolbox/webui.sqlite3` 和專案鎖；兩者都不會變更 CLI 下載輸出格式。

命名範本與預設輸出位置現在屬於專案 Schema v5；舊下載位置只供轉換工具使用。偵測到舊命名鍵時，WebUI 啟動階段只警告；登入後由使用者逐欄位檢查差異並明確確認具有備份的原子遷移，之後才修改檔案。目錄掃描仍是獨立的明確步驟。詳見[命名格式指南](naming.md)。

HTTP 部署風險和持久化工作語意請參閱 [WebUI 指南](webui.md)。

## 程式庫 API

舊的 `BaseAPI`、類別呼叫器、模組層級 `get_*` 函式、`APIRet` 與 Kemono 回應包裝已移除，且沒有相容別名。請使用實例化的非同步用戶端：

```python
import asyncio

from ktoolbox.api import PawchiveClient


async def main() -> None:
    async with PawchiveClient() as client:
        profile = await client.get_creator_profile("fanbox", "6570768")
        posts = await client.list_creator_posts(profile.service, profile.id, offset=0)
        print(profile.name, len(posts))


asyncio.run(main())
```

成功呼叫會傳回 Pydantic v2 模型；失敗會引發型別化的 `PawchiveError` 子類別。請參閱 [API 文件](api.md)。
