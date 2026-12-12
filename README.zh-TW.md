[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-OopzAdapter" />

# ErisPulse-OopzAdapter

**ErisPulse 的 Oopz 用戶帳號適配模組**

<p>
  <a href="https://github.com/ErisPulse/ErisPulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/adapter.svg" alt="ErisPulse">
</p>

*基於用戶帳號接入 Oopz（非官方介面，建議小號）*

</div>

## 聲明與風險提示（使用前必讀）

> [!IMPORTANT]
> 本項目與 Oopz **沒有任何關係**：本項目未獲得 Oopz 官方的任何授權、合作或認可，Oopz 官方亦不為本項目提供任何形式的支援。文件中出現的「Oopz」名稱與相關標識僅作平台識別用途，其一切權利歸屬原權利人。

> [!WARNING]
> - Oopz **沒有官方機器人平台或開放 API**。本項目基於對 Oopz 客戶端協定的社區逆向研究實現，屬於非官方接入方案，**隨時可能因客戶端更新而失效**
> - 以用戶帳號自動化接入**存在帳號被限制或封禁的風險**，請務必使用專用小號，不要使用主帳號
> - 本項目僅供學習與技術研究，使用時請自行遵守 Oopz 用戶協定及所在地區法律法規；**因使用本項目產生的一切後果由使用者自行承擔**
> - 本項目按「現狀」提供，不對其可用性、穩定性、持續性作任何明示或默示的承諾

> [!NOTE]
> 配置中的手機號、密碼、私鑰、JWT 均為敏感憑據，請妥善保管：不要提交到公開倉庫、不要截圖分享、不要提供給他人。

## 簡介

[Oopz](https://oopz.cn) 是遊戲開黑語音社區平台。本適配器是社區實現的非官方接入方案（與 Oopz 無任何關聯），讓 [ErisPulse](https://github.com/ErisPulse/ErisPulse) 框架能夠通過 Oopz 用戶帳號收發訊息、管理域與頻道，事件與響應均轉換為 ErisPulse 基線協定（OneBot12）標準格式。

## 原生事件 → OneBot12 映射關係

| Oopz WS 事件 | 原生含義 | OneBot12 事件 |
|---|---|---|
| `9` | 頻道訊息 | `message/group`（`group_id`=頻道，`oopz_area_id`/`guild_id`=域） |
| `7` | 私聊訊息 | `message/private`（`user_id`=發送者） |
| `8` / `6` | 頻道/私聊訊息撤回 | `notice` + `sub_type=recall` |
| `57` / `56` | 頻道/私聊訊息編輯 | `notice` + `sub_type=message_edit`（`oopz_edited_text`） |
| `32` | 表情回應增撤 | `notice` + `sub_type=reaction`（`oopz_emoji`/`oopz_reaction_type`） |
| `2` | 好友申請 | `request/friend`（`request_id`=`<target>:<friendRequestId>` 複合鍵） |
| `4` | 好友被刪 | `notice/friend_decrease` |
| `12` / `11` | 頻道禁言/禁麥 | `notice` + `sub_type=text_ban`/`voice_ban` |
| `20` / `19` | 語音訊道進出 | `notice` + `sub_type=voice_enter`/`voice_leave`（`oopz_persons`） |
| `25` / `18` / `13` | 頻道建立/更新/刪除 | `notice` + `oopz_channel_*` |
| `28` | 域資訊變更 | `notice/guild` + `sub_type=area_update` |
| `52` | 身分組變更 | `notice/guild` + `sub_type=role_change` |
| `26` / `27` | 用戶資訊變更 / 登入態 | `notice/user` + `oopz_*` |
| 其它 | 未建模事件 | `unknown` + `warning`（原始資料在 `oopz_raw`） |

所有事件均攜帶 `oopz_raw`（完整原始資料）與 `oopz_raw_type`；訊息段支援 `text` / `mention` / `mention_all` / `reply` / `image` / `audio` / `file`。

## 訊息發送示例

```python
adapter = adapter.get("oopz")

# 頻道訊息（group 目標 = 頻道 ID，域由適配器自動解析）
await adapter.Send.To("group", "01KPxxxx頻道ID").Text("Hello Oopz!")

# 私聊訊息（user 目標 = 對方 UID）
await adapter.Send.To("user", "6adxxxx對方UID").Text("私訊內容")

# @人 / @全體 / 回復
await adapter.Send.To("group", "01KPxxxx").At("6adxxxx").Text(" 叫你呢")
await adapter.Send.To("group", "01KPxxxx").AtAll().Text("全體注意")
await adapter.Send.To("group", "01KPxxxx").Reply("原始messageId").Text("回復內容")

# 圖片（支援 URL / 本地路徑 / bytes / base64://）
await adapter.Send.To("group", "01KPxxxx").Image("https://example.com/cat.png")

# 公告樣式訊息
await adapter.Send.To("group", "01KPxxxx").Important().Text("重要公告")

# OneBot12 段直接發送
await adapter.Send.To("group", "01KPxxxx").Raw_ob12([
    {"type": "text", "data": {"text": "看圖 "}},
    {"type": "image", "data": {"file": "https://example.com/img.png"}},
])

# 撤回（需要可見目標上下文）
await adapter.Send.To("group", "01KPxxxx").Recall("messageId")

# 多帳號
await adapter.Send.Using("小號甲").To("group", "01KPxxxx").Text("來自甲")
```

> 語音/視訊/檔案發送：Oopz 平台僅支援圖片上傳，其餘媒體段按標準以 `retcode=10002` 降級拒絕。

## 好友申請處理

```python
@adapter.on_request
async def handle(event):
    # event.request_id 為複合鍵 "<target>:<friendRequestId>"
    await event.approve()   # 同意
    # await event.reject()  # 拒絕
```

## 標準與擴展 API

```python
await adapter.Api.Using("小號甲").get_self_info()
await adapter.Api.Using("小號甲").get_user_info(user_id="6adxxxx")
await adapter.Api.Using("小號甲").get_group_info(group_id="01KPxxxx")
await adapter.Api.call("oopz.mute_member", area_id="域ID", user_id="對方UID", duration=10)
await adapter.Api.call("oopz.get_history_messages", area_id="域ID", channel_id="頻道ID", size=50)
```

完整動作列表見 [platform-features.md](platform-features.md)。

## 憑據獲取指引

**帳密模式只需手動提取一樣東西：客戶端籤名私鑰（`private_key`）**——uid / JWT / 設備 ID 適配器會自動登入換新，不用管。

1. 瀏覽器登入 [web.oopz.cn](https://web.oopz.cn)（建議小號），`F12` → Console 粘貼：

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
    console.log("%c已同步：控制臺列印 + 剪貼板 + 下載 oopz_private_key.txt，粘進帳戶配置段，補上 phone / password 即可", "color:#2ecc71;font-weight:bold;font-size:14px");
  }
  return raw(a, k, d);
};
console.log("%c發一條訊息或切一個頻道，private_key 會打出 + 複製 + 下載檔案（勿刷新頁面）", "color:#e67e22;font-weight:bold;font-size:14px");
```

2. **發一條訊息或切換一個頻道**——客戶端發起籤名請求時私鑰被捕獲，`private_key = "..."` 整行同步三路交付：控制臺列印、剪貼板、下載 `oopz_private_key.txt`
3. 粘進 `[Oopz_Adapter.accounts.<名字>]`，補上 `phone` / `password`，完成

> **原理**：私鑰是客戶端做請求籤名用的 WebCrypto 密鑰，腳本 hook 住 `crypto.subtle.sign` 將其導出；**中途刷新頁面會清掉 hook**，需重新粘貼。該私鑰全客戶端通用、非帳號專屬。

> [!NOTE]
> token 四件套模式（uid / JWT / 設備 ID 在 `localStorage["session__OopzSession"]`）**僅作備用**：僅當帳密登入被風控攔截時改用它——憑據來自真實瀏覽器會話、不走登入介面，但 JWT 過期後需重新提取，日常不推薦。

## 配置說明

```toml
[Oopz_Adapter]
gateway_url = "https://gateway.oopz.cn"   # 網關位址（一般無需修改）
heartbeat_interval = 10                    # WS 心跳間隔（秒）
auto_subscribe_areas = true                # 連線後自動訂閱已加入的域
subscribe_areas = []                       # 額外訂閱的域 ID
ignore_self = true                         # 忽略帳號自己發的訊息

[Oopz_Adapter.accounts.default]
enabled = true
login_type = "password"        # password=帳密自動登入（推薦）；token=四件套（僅密碼登入被風控時的備用）
phone = "13800000000"
password = "your-password"
private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----"
# token 備用模式另需（JWT 過期需重新提取）：
# person_uid = "你的UID"
# jwt_signature = "你的JWT"
# device_id = "提取到的設備ID"
```

多帳號：複製多個 `[Oopz_Adapter.accounts.<名字>]` 段即可，事件會通過 `self.account_id` 標記來源帳戶。

## 運行環境

- Python 3.10+
- ErisPulse ≥ 2.7.1（軟依賴，執行階段檢測）
- 依賴：`cryptography`

## 許可證

[MIT](LICENSE)

---

> [!IMPORTANT]
> 再次聲明：本項目是獨立的開源社區項目，與 Oopz 及其運營方**不存在任何隸屬、合作、授權或認可關係**，亦不代表 Oopz 官方立場；Oopz 官方未參與、不知曉亦不支援本項目。本項目僅供學習與技術研究，使用者應自行承擔一切使用後果。
