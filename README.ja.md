[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-OopzAdapter" />

# ErisPulse-OopzAdapter

**ErisPulse の Oopz ユーザーアカウントアダプター**

<p>
  <a href="https://github.com/ErisPulse/ErisPulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/adapter.svg" alt="ErisPulse">
</p>

*ユーザーアカウントで Oopz に接続（非公式インターフェース、サブアカウント推奨）*

</div>

## 声明とリスク注意（使用前に必読）

> [!IMPORTANT]
> 本プロジェクトは Oopz と**一切関係がない**：Oopz 公式からの授権・協力・承認は一切なく、Oopz 公式も本プロジェクトにいかなる形のサポートも提供しない。ドキュメントに登場する「Oopz」の名称と関連標識はプラットフォーム識別の用途のみで、一切の権利は元の権利者に帰属する。

> [!WARNING]
> - Oopz に**公式のボットプラットフォームやオープン API はない**。本プロジェクトは Oopz クライアントプロトコルのコミュニティによるリバースエンジニアリング研究に基づく非公式接続方式であり、**クライアントの更新でいつでも動作しなくなる可能性がある**
> - ユーザーアカウントの自動化接続には**アカウント制限や BAN のリスクがある**。必ず専用のサブアカウントを使い、メインアカウントは使わないこと
> - 本プロジェクトは学習と技術研究のみを目的とする。使用時は Oopz 利用規約と所在地域の法令を自ら遵守すること；**本プロジェクトの使用から生じる一切の結果は使用者が自ら負う**
> - 本プロジェクトは「現状のまま」提供され、可用性・安定性・継続性について明示・黙示を問わずいかなる約束もしない

> [!NOTE]
> 設定内の電話番号・パスワード・秘密鍵・JWT はいずれも機密認証情報である。適切に保管すること：公開リポジトリにコミットしない、スクリーンショットを共有しない、他人に提供しない。

## 概要

[Oopz](https://oopz.cn) はゲーム通話コミュニティプラットフォーム。本アダプターはコミュニティ実装の非公式接続方式（Oopz とは無関係）で、[ErisPulse](https://github.com/ErisPulse/ErisPulse) フレームワークが Oopz ユーザーアカウント経由でメッセージを送受信し、エリアとチャンネルを管理できるようにする。イベントとレスポンスは ErisPulse ベースラインプロトコル（OneBot12）標準形式に変換される。

## ネイティブイベント → OneBot12 マッピング

| Oopz WS イベント | ネイティブの意味 | OneBot12 イベント |
|---|---|---|
| `9` | チャンネルメッセージ | `message/group`（`group_id`=チャンネル、`oopz_area_id`/`guild_id`=エリア） |
| `7` | プライベートメッセージ | `message/private`（`user_id`=送信者） |
| `8` / `6` | チャンネル/プライベートメッセージ撤回 | `notice` + `sub_type=recall` |
| `57` / `56` | チャンネル/プライベートメッセージ編集 | `notice` + `sub_type=message_edit`（`oopz_edited_text`） |
| `32` | リアクション追加/削除 | `notice` + `sub_type=reaction`（`oopz_emoji`/`oopz_reaction_type`） |
| `2` | 友達申請 | `request/friend`（`request_id`=`<target>:<friendRequestId>` 複合キー） |
| `4` | 友達削除 | `notice/friend_decrease` |
| `12` / `11` | チャンネル発言禁止/音声禁止 | `notice` + `sub_type=text_ban`/`voice_ban` |
| `20` / `19` | 音声チャンネル入退室 | `notice` + `sub_type=voice_enter`/`voice_leave`（`oopz_persons`） |
| `25` / `18` / `13` | チャンネル作成/更新/削除 | `notice` + `oopz_channel_*` |
| `28` | エリア情報変更 | `notice/guild` + `sub_type=area_update` |
| `52` | ロール変更 | `notice/guild` + `sub_type=role_change` |
| `26` / `27` | ユーザー情報変更 / ログイン状態 | `notice/user` + `oopz_*` |
| その他 | 未モデル化イベント | `unknown` + `warning`（元データは `oopz_raw`） |

すべてのイベントは `oopz_raw`（完全な元データ）と `oopz_raw_type` を伴う；メッセージセグメントは `text` / `mention` / `mention_all` / `reply` / `image` / `audio` / `file` に対応。

## 送信例

```python
adapter = adapter.get("oopz")

# チャンネルメッセージ（group ターゲット = チャンネル ID、エリアはアダプターが自動解決）
await adapter.Send.To("group", "01KPxxxxチャンネルID").Text("Hello Oopz!")

# プライベートメッセージ（user ターゲット = 相手の UID）
await adapter.Send.To("user", "6adxxxx相手UID").Text("DM 内容")

# @ユーザー / @全員 / 返信
await adapter.Send.To("group", "01KPxxxx").At("6adxxxx").Text(" 呼んでるよ")
await adapter.Send.To("group", "01KPxxxx").AtAll().Text("全員注目")
await adapter.Send.To("group", "01KPxxxx").Reply("元messageId").Text("返信内容")

# 画像（URL / ローカルパス / bytes / base64:// 対応）
await adapter.Send.To("group", "01KPxxxx").Image("https://example.com/cat.png")

# 公告スタイルメッセージ
await adapter.Send.To("group", "01KPxxxx").Important().Text("重要なお知らせ")

# OneBot12 セグメント直接送信
await adapter.Send.To("group", "01KPxxxx").Raw_ob12([
    {"type": "text", "data": {"text": "画像見て "}},
    {"type": "image", "data": {"file": "https://example.com/img.png"}},
])

# 撤回（可視ターゲットコンテキストが必要）
await adapter.Send.To("group", "01KPxxxx").Recall("messageId")

# マルチアカウント
await adapter.Send.Using("サブ甲").To("group", "01KPxxxx").Text("甲から")
```

> 音声/動画/ファイル送信：Oopz プラットフォームは画像アップロードのみ対応。その他のメディアセグメントは標準の `retcode=10002` で降格拒否される。

## 友達申請の処理

```python
@adapter.on_request
async def handle(event):
    # event.request_id は複合キー "<target>:<friendRequestId>"
    await event.approve()   # 承認
    # await event.reject()  # 拒否
```

## 標準と拡張 API

```python
await adapter.Api.Using("サブ甲").get_self_info()
await adapter.Api.Using("サブ甲").get_user_info(user_id="6adxxxx")
await adapter.Api.Using("サブ甲").get_group_info(group_id="01KPxxxx")
await adapter.Api.call("oopz.mute_member", area_id="エリアID", user_id="相手UID", duration=10)
await adapter.Api.call("oopz.get_history_messages", area_id="エリアID", channel_id="チャンネルID", size=50)
```

完全なアクションリストは [platform-features.ja.md](platform-features.ja.md) を参照。

## 認証情報取得ガイド

**パスワードモードで手動抽出が必要なのは 1 つだけ：クライアント署名秘密鍵（`private_key`）** —— uid / JWT / デバイス ID はアダプターが自動ログインで更新するため、操作不要。

1. ブラウザで [web.oopz.cn](https://web.oopz.cn) にログイン（サブアカウント推奨）、`F12` → Console に貼り付け：

```js
const raw = crypto.subtle.sign.bind(crypto.subtle);
crypto.subtle.sign = async (a, k, d) => {
  if (k.extractable && !window.pk) {
    const b64 = btoa(String.fromCharCode(...new Uint8Array(await crypto.subtle.exportKey("pkcs8", k))));
    window.pk = 'private_key = "-----BEGIN PRIVATE KEY-----\\n' + b64.replace(/(.{64})(?=.)/g, "$1\\n") + '\\n-----END PRIVATE KEY-----"';
    console.log("%c" + window.pk, "color:#2ecc71;font-weight:bold;font-size:15px;line-height:1.9;background:#1e1e1e;padding:12px;border-radius:6px");
    navigator.clipboard?.writeText(window.pk).catch(() => {});
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([window.pk], { type: "text/plain" }));
    link.download = "oopz_private_key.txt";
    link.click();
    setTimeout(() => URL.revokeObjectURL(link.href), 1000);
    console.log("%c已同步：控制台打印 + 剪贴板 + 下载 oopz_private_key.txt，粘进账户配置段，补上 phone / password 即可", "color:#2ecc71;font-weight:bold;font-size:14px");
  }
  return raw(a, k, d);
};
console.log("%c发一条消息或切一个频道，private_key 会打出 + 复制 + 下载文件（勿刷新页面）", "color:#e67e22;font-weight:bold;font-size:14px");
```

2. **メッセージを 1 件送るかチャンネルを切り替える** —— クライアントが署名リクエストを発行した際に秘密鍵が捕捉され、`private_key = "..."` の行全体が 3 経路で同期される：コンソール出力、クリップボード、`oopz_private_key.txt` のダウンロード
3. `[Oopz_Adapter.accounts.<名前>]` に貼り付け、`phone` / `password` を補って完了

> **原理**：秘密鍵はクライアントがリクエスト署名に使う WebCrypto 鍵で、スクリプトが `crypto.subtle.sign` を hook してエクスポートする。**途中でページをリロードすると hook が消える**ため、再貼り付けが必要。この秘密鍵はクライアント全体で共通で、アカウント固有ではない。

> [!NOTE]
> token 四点セットモード（uid / JWT / デバイス ID は `localStorage["session__OopzSession"]`）は**予備のみ**：パスワードログインがリスク管理でブロックされた場合のみ使う —— 認証情報は実際のブラウザセッション由来でログインインターフェースを通らないが、JWT 期限切れ後は再抽出が必要。日常使用は非推奨。

## 設定

```toml
[Oopz_Adapter]
gateway_url = "https://gateway.oopz.cn"   # ゲートウェイアドレス（通常変更不要）
heartbeat_interval = 10                    # WS ハートビート間隔（秒）
auto_subscribe_areas = true                # 接続後、参加済みエリアを自動購読
subscribe_areas = []                       # 追加購読するエリア ID
ignore_self = true                         # アカウント自身が送ったメッセージを無視

[Oopz_Adapter.accounts.default]
enabled = true
login_type = "password"        # password=パスワード自動ログイン（推奨）；token=四点セット（パスワードログインがリスク管理された時のみ予備）
phone = "13800000000"
password = "your-password"
private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----"
# token 予備モードは追加で必要（JWT 期限切れ時は再抽出）：
# person_uid = "あなたのUID"
# jwt_signature = "あなたのJWT"
# device_id = "抽出したデバイスID"
```

マルチアカウント：`[Oopz_Adapter.accounts.<名前>]` セクションを複数コピーすればよい。イベントは `self.account_id` で送信元アカウントを示す。

## 実行環境

- Python 3.10+
- ErisPulse ≥ 2.7.1（ソフト依存、実行時検出）
- 依存：`cryptography`

## ライセンス

[MIT](LICENSE)

---

> [!IMPORTANT]
> 再声明：本プロジェクトは独立したオープンソースコミュニティプロジェクトで、Oopz およびその運営者とは**一切の隷属・協力・授権・承認関係がなく**、Oopz 公式の立場も代表しない。Oopz 公式は本プロジェクトに関与しておらず、認識もしておらず、サポートもしていない。本プロジェクトは学習と技術研究のみを目的とし、使用者は使用に伴う一切の結果を自ら負うべきである。
