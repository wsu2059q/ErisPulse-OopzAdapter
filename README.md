[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-OopzAdapter" />

# ErisPulse-OopzAdapter

**Oopz user-account adapter for ErisPulse**

<p>
  <a href="https://github.com/ErisPulse/ErisPulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/adapter.svg" alt="ErisPulse">
</p>

*Connects to Oopz via a user account (unofficial interface; a spare account is recommended)*

</div>

## Disclaimer and Risk Notice (read before use)

> [!IMPORTANT]
> This project has **no relationship with Oopz**: it is not authorized, partnered, or endorsed by Oopz in any way, and Oopz provides no support for it. The "Oopz" name and related marks appearing in the documentation are used solely for platform identification; all rights belong to their original holders.

> [!WARNING]
> - Oopz has **no official bot platform or open API**. This project is built on community reverse-engineering of the Oopz client protocol — an unofficial access method that **may stop working at any time due to client updates**
> - Automating a user account **carries the risk of account restrictions or bans**; always use a dedicated spare account, never your main account
> - This project is for learning and technical research only; comply with the Oopz user agreement and local laws and regulations; **all consequences of using this project are borne by the user**
> - This project is provided "as is", without any express or implied commitment to availability, stability, or continuity

> [!NOTE]
> The phone number, password, private key, and JWT in the configuration are sensitive credentials. Keep them safe: do not commit them to public repositories, share screenshots, or give them to others.

## Introduction

[Oopz](https://oopz.cn) is a gaming voice-community platform. This adapter is a community-built unofficial access method (unaffiliated with Oopz) that lets the [ErisPulse](https://github.com/ErisPulse/ErisPulse) framework send/receive messages and manage areas and channels through an Oopz user account; events and responses are converted to the ErisPulse baseline protocol (OneBot12) standard format.

## Native Events → OneBot12 Mapping

| Oopz WS event | Native meaning | OneBot12 event |
|---|---|---|
| `9` | Channel message | `message/group` (`group_id`=channel, `oopz_area_id`/`guild_id`=area) |
| `7` | Private message | `message/private` (`user_id`=sender) |
| `8` / `6` | Channel/private message recall | `notice` + `sub_type=recall` |
| `57` / `56` | Channel/private message edit | `notice` + `sub_type=message_edit` (`oopz_edited_text`) |
| `32` | Reaction add/remove | `notice` + `sub_type=reaction` (`oopz_emoji`/`oopz_reaction_type`) |
| `2` | Friend request | `request/friend` (`request_id`=`<target>:<friendRequestId>` composite key) |
| `4` | Friend removed | `notice/friend_decrease` |
| `12` / `11` | Channel text mute / voice mute | `notice` + `sub_type=text_ban`/`voice_ban` |
| `20` / `19` | Voice channel enter/leave | `notice` + `sub_type=voice_enter`/`voice_leave` (`oopz_persons`) |
| `25` / `18` / `13` | Channel create/update/delete | `notice` + `oopz_channel_*` |
| `28` | Area info change | `notice/guild` + `sub_type=area_update` |
| `52` | Role change | `notice/guild` + `sub_type=role_change` |
| `26` / `27` | User info change / login state | `notice/user` + `oopz_*` |
| Others | Unmodeled events | `unknown` + `warning` (raw data in `oopz_raw`) |

All events carry `oopz_raw` (full raw data) and `oopz_raw_type`; message segments support `text` / `mention` / `mention_all` / `reply` / `image` / `audio` / `file`.

## Sending Examples

```python
adapter = adapter.get("oopz")

# Channel message (group target = channel ID; the area is resolved automatically by the adapter)
await adapter.Send.To("group", "01KPxxxx-channel-ID").Text("Hello Oopz!")

# Private message (user target = the other party's UID)
await adapter.Send.To("user", "6adxxxx-peer-UID").Text("DM content")

# @user / @all / reply
await adapter.Send.To("group", "01KPxxxx").At("6adxxxx").Text(" calling you")
await adapter.Send.To("group", "01KPxxxx").AtAll().Text("Attention everyone")
await adapter.Send.To("group", "01KPxxxx").Reply("original-messageId").Text("Reply content")

# Image (URL / local path / bytes / base64:// supported)
await adapter.Send.To("group", "01KPxxxx").Image("https://example.com/cat.png")

# Announcement-style message
await adapter.Send.To("group", "01KPxxxx").Important().Text("Important announcement")

# Send OneBot12 segments directly
await adapter.Send.To("group", "01KPxxxx").Raw_ob12([
    {"type": "text", "data": {"text": "See the picture "}},
    {"type": "image", "data": {"file": "https://example.com/img.png"}},
])

# Recall (requires a visible target context)
await adapter.Send.To("group", "01KPxxxx").Recall("messageId")

# Multi-account
await adapter.Send.Using("spare-a").To("group", "01KPxxxx").Text("From A")
```

> Voice/video/file sending: the Oopz platform only supports image upload; other media segments are rejected with the standard `retcode=10002` degradation.

## Friend Request Handling

```python
@adapter.on_request
async def handle(event):
    # event.request_id is the composite key "<target>:<friendRequestId>"
    await event.approve()   # Accept
    # await event.reject()  # Reject
```

## Standard and Extension APIs

```python
await adapter.Api.Using("spare-a").get_self_info()
await adapter.Api.Using("spare-a").get_user_info(user_id="6adxxxx")
await adapter.Api.Using("spare-a").get_group_info(group_id="01KPxxxx")
await adapter.Api.call("oopz.mute_member", area_id="area-ID", user_id="peer-UID", duration=10)
await adapter.Api.call("oopz.get_history_messages", area_id="area-ID", channel_id="channel-ID", size=50)
```

Full action list: [platform-features.en.md](platform-features.en.md).

## Credential Extraction Guide

**In password mode you only need to extract one thing manually: the client signing private key (`private_key`)** — uid / JWT / device ID are refreshed automatically by the adapter's login; no manual handling needed.

1. Log in to [web.oopz.cn](https://web.oopz.cn) in a browser (a spare account is recommended), `F12` → Console, paste:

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

2. **Send a message or switch a channel** — when the client issues a signing request the private key is captured; the whole `private_key = "..."` line is delivered three ways: console print, clipboard, and download of `oopz_private_key.txt`
3. Paste it into `[Oopz_Adapter.accounts.<name>]`, fill in `phone` / `password`, done

> **How it works**: the private key is the WebCrypto key the client uses to sign requests; the script hooks `crypto.subtle.sign` to export it. **Refreshing the page clears the hook** — paste again. The key is client-wide, not account-specific.

> [!NOTE]
> The token four-piece mode (uid / JWT / device ID from `localStorage["session__OopzSession"]`) is **a fallback only**: use it only when password login is blocked by risk control — the credentials come from a real browser session and bypass the login interface, but the JWT must be re-extracted after expiry; not recommended for daily use.

## Configuration

```toml
[Oopz_Adapter]
gateway_url = "https://gateway.oopz.cn"   # Gateway address (usually no change needed)
heartbeat_interval = 10                    # WS heartbeat interval (seconds)
auto_subscribe_areas = true                # Auto-subscribe joined areas after connecting
subscribe_areas = []                       # Extra area IDs to subscribe
ignore_self = true                         # Ignore messages sent by the account itself

[Oopz_Adapter.accounts.default]
enabled = true
login_type = "password"        # password=automatic password login (recommended); token=four-piece (fallback only when password login is risk-controlled)
phone = "13800000000"
password = "your-password"
private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----"
# The token fallback mode additionally needs (re-extract when the JWT expires):
# person_uid = "your-UID"
# jwt_signature = "your-JWT"
# device_id = "extracted-device-ID"
```

Multi-account: duplicate `[Oopz_Adapter.accounts.<name>]` sections; events mark the source account via `self.account_id`.

## Runtime Requirements

- Python 3.10+
- ErisPulse ≥ 2.7.1 (soft dependency, detected at runtime)
- Dependencies: `cryptography`

## License

[MIT](LICENSE)

---

> [!IMPORTANT]
> Restated: this project is an independent open-source community project with **no affiliation, partnership, authorization, or endorsement** from Oopz or its operator, and does not represent Oopz's official position; Oopz has not participated in, is not aware of, and does not support this project. This project is for learning and technical research only; users bear all consequences of use.
