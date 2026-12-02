# 關於 Pawchive

[Pawchive](https://pawchive.pw/) 是 KToolBox v1 唯一支援的後端。KToolBox 使用其公開 API 尋找創作者和作品，然後從 Pawchive 專用檔案主機下載檔案。

## 預設端點

| 用途 | 預設值 |
| --- | --- |
| 公開 API | `https://pawchive.pw/api/v1` |
| 創作者圖示與橫幅 | `https://pawchive.pw` |
| 作品檔案 | `https://file.pawchive.pw/data/...` |

API 請求不會攜帶帳號工作階段。設定 `downloader.session_key` 後，只在下載一般檔案時將其作為 `session` Cookie 傳送。

KToolBox 使用 Pawchive 提供的連結自動下載仍可用的暫時檔案，不必修改檔案主機或路徑前綴。這些下載不使用已設定的下載反向代理或工作階段 Cookie，也不支援續傳。KToolBox 可以重新取得失效的連結；若仍無可用連結，工作會回報該檔案下載失敗，並繼續處理其他檔案。

## 支援的 API 範圍

KToolBox 實作了已發佈 OpenAPI 文件中不需要 `cookieAuth` 的全部 14 個操作：創作者與作品探索、個人資料、公告、贊助卡、連結、作品詳細資料、檔案雜湊搜尋、作品標記狀態與提交、修訂、留言和應用程式版本。

需要登入 Pawchive 帳號的 5 個收藏操作被明確排除。

## 負責任地使用

請遵守適用法律、平台條款、創作者權利與儲存空間限制。第一次測試創作者時，請使用有數量限制的同步（`--length`）與檔案大小限制。

## 相關指南

- 返回[快速開始](index.md)，完成一次有界限的首次下載。
- 繼續閱讀[命令指南](commands/guide.md)，下載作品或同步創作者。
- 直接整合 `PawchiveClient` 時，請參閱 [Python API 參考](api.md)。
