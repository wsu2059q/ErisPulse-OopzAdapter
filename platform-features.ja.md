[English](platform-features.en.md) | [简体中文](platform-features.md) | [繁體中文](platform-features.zh-TW.md) | [日本語](platform-features.ja.md) | [Русский](platform-features.ru.md)

# Oopz プラットフォーム機能ドキュメント

## ドキュメント情報

| 項目 | 内容 |
|---|---|
| モジュールバージョン | 0.1.0 |
| プラットフォーム識別子 | `oopz` |
| メンテナー | ErisPulse チーム |
| 最終更新 | 2026-11-13 |

> [!IMPORTANT]
> 本プロジェクトは Oopz と一切関係がない（公式授権なし、公式協力なし、公式サポートなし）。Oopz に公式ボットプラットフォームはなく、本アダプターはコミュニティリバースプロトコルに基づき**ユーザーアカウント身分**で接続する。いつでも動作しなくなる可能性があるため、サブアカウントを使うこと。詳細は README の声明とリスク注意を参照。

## 基本情報

- アダプタークラス：`OopzAdapter`（entry-point `oopz`）
- 接続方式：WebSocket（`wss://ws.oopz.cn`）+ REST ゲートウェイ（`https://gateway.oopz.cn`）、RSA 署名リクエストヘッダー + JWT
- 認証情報：「パスワードか token の二者択一」—— `password`（電話番号+パスワード+クライアント秘密鍵、自動ログイン更新、**推奨**）または `token`（uid/JWT/device_id/秘密鍵の四点セット、パスワードログインがリスク管理された時のみ予備、JWT 期限切れ後は手動で再抽出が必要）
- マルチアカウント：対応（`[Oopz_Adapter.accounts.<name>]`）、イベントは `self.account_id` で送信元を示す
- フレームワークソフト依存：ErisPulse ≥ 2.7.1

## セッションモデル

| ErisPulse ターゲット | Oopz 概念 | 説明 |
|---|---|---|
| `Send.To("group", <チャンネルID>)` | チャンネル（channel） | エリアはアダプターが「channel→area キャッシュ + 参加済みエリアスキャン」で自動解決 |
| `Send.To("user", <相手UID>)` | DM セッション | 自動で `PATCH /client/v1/chat/v1/to` によりセッションを開き sessionId をキャッシュ |
| `guild_id` フィールド / guild セマンティクス | エリア（area） | エリアレベルの操作は `get_guild_*` と `oopz.*` 管理拡張経由 |

## 標準化アラインメント（0.1.0）

### エラーコード仕様

| retcode | 意味 |
|---|---|
| 0 | 成功 |
| 10002 | 非対応アクション/メッセージセグメントの降格（音声・動画・ファイル送信、upload_file、keyboard など） |
| 10003 | パラメーター欠落/不正（チャンネルの所属エリアを特定できない場合など） |
| 33001 | ネットワーク異常/レート制限（429 は Retry-After を尊重して 1 回リトライ） |
| 34100 | プラットフォームが失敗を返した（元のレスポンスは `oopz_raw`） |
| 34005 | アカウント未解決（未設定またはセッション未確立） |

### レスポンス構造

すべてのレスポンスは `status / retcode / data / message_id / message / oopz_raw` を含む；送信レスポンスの `message_id` はプラットフォームが返す `messageId` から取得；`data.self_info.user_id` は `get_self_info` で補完される。

### イベントフィールド完全性

- すべてのイベントは `id / time / type / detail_type / sub_type / platform / self` を必須とし、`oopz_raw` + `oopz_raw_type` は常に存在
- メッセージイベントはトップレベル `message_id` を必ず伴う；マイクロ秒タイムスタンプ文字列は秒に統一正規化
- イベント `id` はアカウントスコープで重複排除（`<account>:<タイプ>:<プラットフォームID>`）
- 未知イベントは `type="unknown"` + `warning` に変換され、 黙って破棄されない
- プロトコル内部フレーム（ハンドシェイク/認証/ハートビート/購読）はプラットフォームイベントを生成しない

### 降格セマンティクス

- `voice/audio/video/file` 送信セグメント → `retcode=10002`（プラットフォームは画像アップロードのみ対応）、例外は投げない
- `guild` 送信ターゲット → `retcode=10003`（チャンネルを指定すること）
- token モードの JWT 失効 → `retcode=34100` で認証情報更新を促す；password モードは自動再ログイン後に 1 回リトライ

## 対応する送信タイプ

| メソッド | プラットフォーム実装 |
|---|---|
| `Text` | テキスト（text/content 二重書き込み） |
| `Image` | COS 署名チケットアップロード（画像のみ）、テキストプレースホルダー `![IMAGEw{w}h{h}]({fileKey})` + attachments |
| `At / AtAll / Reply` | `mentionList` / `isMentionAll` / `referenceMessageId` |
| `Important()` 修飾子 | `styleTags=["IMPORTANT"]` 公告スタイル |
| `Recall(messageId)` | `recallGim`（チャンネル）/ `recallIm`（DM、自分の送信のみ撤回可） |
| `Raw_ob12` | OneBot12 セグメント → プラットフォーム payload（text/mention/mention_all/reply/image；その他セグメントは 10002 に降格） |
| Voice/Video/File/Keyboard | 非対応 → 10002 |

## 標準 API アクション（ApiDSL）

### 対応する標準アクション

`get_self_info`、`get_user_info`、`get_friend_list`、`get_group_info`（チャンネル+所属エリアの統合情報）、`get_group_list`（参加済みエリアのチャンネルフラットテーブル）、`get_guild_info`、`get_guild_list`、`get_channel_list`、`get_guild_members`、`delete_message`（`channel_id` または `user_id` コンテキストが必要）、`get_file`（添付 URL → base64）、`leave_guild`、`get_status`、`get_version`、`get_supported_actions`

### メタアクション（OneBot12）

`get_status`、`get_version`、`get_supported_actions` は本インスタンスの状態を直接読み取る。アカウント解決・ログイン・ネットワークリクエストは行わない；未起動・アカウントなしでも照会可能。`account_id` / `_account_id` はメタアクションの結果に影響しない。

- `get_status`：`data` は `good/bots` で、本インスタンス設定で有効なアカウントのみ列挙。各項目は `self.platform="oopz"`、`self.user_id`、`online` を含む；ユーザー ID は認証状態の `person_uid` を優先、次にアカウント設定値、いずれもなければ空文字列。`online` はアダプターが実行中でかつ当該アカウントに未クローズの WebSocket 接続がある場合のみ真。認証情報や接続タスクの存在はオンラインを意味しない。`good` はアダプター実行中かつ列挙された全アカウントがオンライン；有効アカウントがなければ `bots=[]` で `good` は実行状態と等しい。トップレベルの単一アカウント `online/self` フィールドはない。
- `get_version`：`data` は `impl="ErisPulse-OopzAdapter"`、`version`、`onebot_version="12"` を含み、`protocol="oopz-web"` と `platform="oopz"` 拡張を保持。
- `get_supported_actions`：`data` は直接アクション名リスト（`actions` フィールドでラップしない）。登録済み標準アクション・`oopz.*` 拡張・3 つのメタアクションをマージ・重複排除・ソート；下記の非対応アクションは含まない。

### 非対応の標準アクション（retcode=10002）

`send_message`（Send DSL 経由）、`upload_file`、`get_latest_events`、`set_group_name`、`set_group_admin`、`set_group_leave`、`set_group_card`、`leave_group`、`leave_channel`

### プラットフォーム拡張アクション（oopz.*）

| アクション | 必須パラメーター | 説明 |
|---|---|---|
| `oopz.create_channel` | `area_id, name` | 任意 `channel_type/group_id/secret/max_member` |
| `oopz.delete_channel` | `area_id, channel_id` | |
| `oopz.mute_member` / `oopz.unmute_member` | `area_id, user_id` | 発言禁止、`duration` 分数は段階に自動スナップ（5分/1時間/1日/3日/7日） |
| `oopz.mute_mic` / `oopz.unmute_mic` | `area_id, user_id` | マイク禁止 |
| `oopz.kick_member` | `area_id, user_id` | エリアから移出 |
| `oopz.block_user` / `oopz.unblock_user` | `area_id, user_id` | エリアブラックリスト |
| `oopz.get_area_members` | `area_id` | 任意 `offset_start/offset_end` |
| `oopz.get_assignable_roles` | `area_id, target_id` | 割り当て可能なロール |
| `oopz.assign_role` / `oopz.revoke_role` | `area_id, target_id, role_id` | 内部で全ロールを読み取ってから一括提出 |
| `oopz.react_message` / `oopz.unreact_message` | `message_id, channel_id, emoji` | 任意 `user_id`（DM）/`area_id` |
| `oopz.get_reactions` | `message_id` | 任意 `message_ids`（≤50）/`user_id` |
| `oopz.get_reaction_persons` | `message_id, channel_id, emoji` | リアクション者のページング |
| `oopz.top_message` | `message_id, area_id, channel_id` | ピン留め/解除（`cancel=True`） |
| `oopz.get_history_messages` | `area_id, channel_id` | 任意 `size`（デフォルト 50） |
| `oopz.get_friend_requests` | — | 友達申請リスト |
| `oopz.respond_friend_request` | `target, friend_request_id, agree` | 承認（通常は Request DSL を使用） |

## 友達申請の処理

- イベント：`request/friend`、`request_id` は**ステートレス複合キー** `<target>:<friendRequestId>`
- `event.approve()` / `event.reject()` → POST `/client/v1/friendship/v1/response`
- 単一エンドポイント同構、リクエストタイプのコンテキスト保持テーブルは不要

## 送信メソッドの戻り値

```json
{
  "status": "ok",
  "retcode": 0,
  "data": {"message_id": "14283..."},
  "message_id": "14283...",
  "message": "",
  "oopz_raw": {"messageId": "14283...", "timestamp": "..."}
}
```

## 固有イベントタイプ

- メッセージイベント拡張フィールド：`oopz_area_id`、`guild_id`（チャンネルメッセージ）；`oopz_reference_message_id`（返信）
- 通知拡張：`oopz_edited_text`、`oopz_emoji`、`oopz_reaction_type`、`oopz_persons`、`oopz_from_channel`、`oopz_channel_name`、`oopz_channel_type`、`oopz_area_name`、`oopz_role_id`、`oopz_role_name`、`oopz_ban_until`、`oopz_login_state`
- `EventMixin` 便利メソッド：`get_raw_event()`、`get_area_id()`、`get_edited_text()`、`get_emoji()`、`get_reaction_type()`、`get_voice_persons()`
