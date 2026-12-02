# v1 への移行

KToolBox v1 は、バックエンドとライブラリ API に互換性のない変更を含むリリースです。

## v1.0.0 または v1.1.0-beta.1 からの更新

以前と同じ方法で更新し、同じプロジェクトディレクトリを開き直します。`ktoolbox.toml`、`.env`、`prod.env`、`.ktoolbox/` は残してください。更新だけであれば、以下の v0 移行をやり直したり、ダウンロード済みのディレクトリを変換したりする必要はありません。

v1.0.0 から更新する場合：公開時刻にプラットフォームのタイムゾーンが反映されます。既存の Kemono のディレクトリ構成を使い続けるには、元の命名テンプレートを維持し、`KTOOLBOX_PUBLISHED_TIME__TARGET_TIMEZONE=UTC` を設定してください。既存の Pawchive ディレクトリの日付が変わる場合は、ファイルを移動する前に[命名ガイド](naming.md)に従って変換内容をプレビューしてください。

v1.1.0-beta.1 から更新する場合：現在のタイムゾーンと命名設定をそのまま使えます。利用可能な一時ファイルは自動で処理されます。不足が確認済みのファイルのスキップは、[CLI 同期](commands/guide.md)で明示的に指定したときだけ有効です。

## 推奨する移行手順

1. 古い設定とダウンロード先をバックアップします。
2. 既存のプロジェクト用ディレクトリで [WebUI](webui.md) をインストールして起動します。
3. 移行ダイアログで検出された古い設定を項目ごとに確認してから変更を承認します。
4. ディレクトリ変換をプレビューし、スケジュールや完全な保存を有効にする前に小規模な同期を実行します。

WebUI はバックアップと競合確認を行い、設定移行と任意のディレクトリ変換を分けて扱います。以下の詳細表は主にスクリプトと Python 連携向けです。

## アップグレード前

1. `.env` または `prod.env` をバックアップします。
2. 実行中の v0 ダウンロードを完了またはキャンセルします。
3. 完全な同期の前に、`--length=1` を指定して 1 人のクリエイターを試します。

## 必要な変更

| v0 の動作 | v1 の動作 |
| --- | --- |
| Kemono/Coomer エンドポイント | Pawchive のみ |
| Python 3.8+ | Python 3.10-3.14 |
| `KTOOLBOX_API__SESSION_KEY` | `KTOOLBOX_DOWNLOADER__SESSION_KEY` |
| API 設定に API とファイルホストが混在 | API と静的ホストは `api`、ファイルホストは `downloader` |
| 改訂詳細リクエスト | 改訂一覧を取得し、`revision_id` で選択 |
| `.data.post` などのラッパーレスポンス | 型付き `Post`、`Revision`、その他の Pydantic モデルを直接返す |
| Python Fire のコマンド画面 | ハイフン区切りオプションと明示的な終了コードを持つ Cyclopts コマンドツリー |
| 同期ごとに 1 人のクリエイター | 任意の数の対象、または有効なプロジェクト一覧 |
| グローバルな `keywords_exclude` のみ | 順序付きのグローバルおよびクリエイター単位の `field-match` 除外ルール |

新しい既定値は次のとおりです。

```dotenv
KTOOLBOX_API__NETLOC=pawchive.pw
KTOOLBOX_API__STATICS_NETLOC=pawchive.pw
KTOOLBOX_API__PATH=/api/v1
KTOOLBOX_DOWNLOADER__FILES_NETLOC=file.pawchive.pw
KTOOLBOX_DOWNLOADER__FILE_PATH_PREFIX=/data
```

## CLI コマンド

非表示のエイリアスにより既存の自動化は一時的に動作しますが、呼び出すたびに廃止警告が表示されます。

| v0 コマンド | v1 コマンド |
| --- | --- |
| `download-post` | `download` |
| `sync-creator` | `sync` |
| `search-creator` | `creator search` |
| `search-creator-post` | `post search` |
| `get-post` | `post show` |
| `config-editor` | `config edit` |
| `example-env` | `config example` |

オプションは Python 風のアンダースコアではなく `--creator-id` と表示されます。互換エイリアスでは旧アンダースコア表記も引き続き受け付けます。ヘルプは直接表示され、ページャーを終了する必要はありません。

CLI の失敗はプロセスステータスを使います。`0` は成功、`1` はリモート・クリエイター・ダウンロードの失敗、`2` は引数・設定の失敗、`130` は中断です。JSON と表は stdout、進捗とログは stderr を使います。

## プロジェクト設定、クリエイター一覧、除外ルール

`ktoolbox.toml` は、プロジェクトの既定ダウンロード先、命名形式、自動同期プラン、再利用可能なクリエイター一覧、構造化された除外ルールをまとめて保存します。ファイルがなくても CLI は組み込みの既定値で起動でき、WebUI は警告後に最小構成のプロジェクトファイルを作成します。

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

相対出力パスはプロジェクトディレクトリを基準に解決されます。既存ダウンロードを移動する前に[命名形式](naming.md)を確認し、一覧と出力先を確認してから[自動同期](automatic-sync.md)を設定してください。

空でない `KTOOLBOX_JOB__KEYWORDS_EXCLUDE` の値は、グローバルな `field-match` タイトル条件へ移してください。旧設定は暗黙の除外ルールとして引き続き動作して警告を表示しますが、KToolBox がローカルファイルを書き換えることはありません。[設定ガイド](configuration/guide.md#post-blockers)を参照してください。

`KTOOLBOX_JOB__CREATOR_CONCURRENCY` の既定値は `4` で、クリエイターのプロデューサー数を制限します。既存の `KTOOLBOX_JOB__COUNT` は引き続きファイルワーカー数を制限します。

## WebUI で移行

v1 には新しい HeroUI パネルが追加されます。過去の実験的な `webui` ブランチは移行も再利用もしません。`ktoolbox[webui]` をインストールしてプロジェクトを選びます。`ktoolbox.toml` は警告後に自動作成されます。アカウント未設定なら毎回 `admin` と新しいランダムパスワードを表示し、固定認証情報が必要な場合だけ単一アカウントを設定します。

```bash
ktoolbox webui hash-password
ktoolbox webui /path/to/project --host 127.0.0.1
```

`.env` と `prod.env` は、バージョン管理された例ではなく、無視されるローカルファイルになりました。認証情報とダウンローダーのセッションはここに保存し、公開テンプレートには `example.env` を使い、アップグレード前に以前追跡していた dotenv ファイルを監査してください。WebUI は `.ktoolbox/webui.sqlite3` とプロジェクトロックを作成しますが、どちらも CLI のダウンロード出力形式を変更しません。

命名テンプレートと既定出力はプロジェクト Schema v5 に移り、以前のダウンロード場所は変換ツールだけで扱います。旧命名キーを検出した場合、WebUI の起動時は警告だけを表示し、ログイン後に項目ごとの差分とバックアップ付き原子的移行を明示確認してからファイルを変更します。ディレクトリのスキャンは別の明示操作です。詳細は[命名形式ガイド](naming.md)を参照してください。

HTTP デプロイの危険性と永続タスクの動作については [WebUI ガイド](webui.md)を参照してください。

## ライブラリ API

旧 `BaseAPI`、クラス呼び出し機構、モジュールレベルの `get_*` 関数、`APIRet`、Kemono レスポンスラッパーは、互換エイリアスなしで削除されました。インスタンス化した非同期クライアントを使用してください。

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

成功した呼び出しは Pydantic v2 モデルを返します。失敗時は型付きの `PawchiveError` サブクラスが発生します。[API ドキュメント](api.md)も参照してください。
