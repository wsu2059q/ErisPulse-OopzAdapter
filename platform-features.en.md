[English](platform-features.en.md) | [简体中文](platform-features.md) | [繁體中文](platform-features.zh-TW.md) | [日本語](platform-features.ja.md) | [Русский](platform-features.ru.md)

# Oopz Platform Features

## Document Info

| Item | Content |
|---|---|
| Module version | 0.1.0 |
| Platform identifier | `oopz` |
| Maintainer | ErisPulse team |
| Last updated | 2026-11-13 |

> [!IMPORTANT]
> This project has no relationship with Oopz (not officially authorized, not an official partnership, no official support). Oopz has no official bot platform; this adapter connects **as a user account** based on a community reverse-engineered protocol and may stop working at any time — use a spare account. See the README disclaimer and risk notice.

## Basics

- Adapter class: `OopzAdapter` (entry-point `oopz`)
- Access: WebSocket (`wss://ws.oopz.cn`) + REST gateway (`https://gateway.oopz.cn`), RSA-signed request headers + JWT
- Credentials: "password or token, pick one" — `password` (phone + password + client private key, automatic login renewal, **recommended**) or `token` (uid/JWT/device_id/private key four-piece, fallback only when password login is risk-controlled; the JWT must be re-extracted manually after expiry)
- Multi-account: supported (`[Oopz_Adapter.accounts.<name>]`); events mark the source via `self.account_id`
- Framework soft dependency: ErisPulse ≥ 2.7.1

## Session Model

| ErisPulse target | Oopz concept | Description |
|---|---|---|
| `Send.To("group", <channel ID>)` | Channel | The area is resolved automatically by the adapter via "channel→area cache + joined-area scan" |
| `Send.To("user", <peer UID>)` | DM session | Automatically `PATCH /client/v1/chat/v1/to` to open a session and cache the sessionId |
| `guild_id` field / guild semantics | Area | Area-level operations go through `get_guild_*` and the `oopz.*` management extensions |

## Standardization Alignment (0.1.0)

### Error Codes

| retcode | Meaning |
|---|---|
| 0 | Success |
| 10002 | Unsupported action/message segment degradation (voice/video/file sending, upload_file, keyboard, etc.) |
| 10003 | Missing/invalid parameters (e.g. the channel's owning area cannot be located) |
| 33001 | Network failure/rate limit (429 honors Retry-After and retries once) |
| 34100 | Platform returned failure (original response in `oopz_raw`) |
| 34005 | Account unresolved (not configured or session not established) |

### Response Structure

All responses contain `status / retcode / data / message_id / message / oopz_raw`; the send response's `message_id` is taken from the platform's returned `messageId`; `data.self_info.user_id` is back-filled in `get_self_info`.

### Event Field Completeness

- All events must have `id / time / type / detail_type / sub_type / platform / self`, and `oopz_raw` + `oopz_raw_type` are always present
- Message events always carry a top-level `message_id`; microsecond timestamp strings are uniformly normalized to seconds
- Event `id` is deduplicated per account scope (`<account>:<type>:<platform ID>`)
- Unknown events become `type="unknown"` + `warning`, never silently dropped
- Internal protocol frames (handshake/auth/heartbeat/subscribe) produce no platform events

### Degradation Semantics

- `voice/audio/video/file` send segments → `retcode=10002` (the platform only supports image upload), no exception thrown
- `guild` send target → `retcode=10003` (specify a channel)
- token-mode JWT expiry → `retcode=34100` prompting credential update; password mode automatically re-logs in and retries once

## Supported Send Types

| Method | Platform implementation |
|---|---|
| `Text` | Text (dual-written to text/content) |
| `Image` | COS signed-ticket upload (images only), text placeholder `![IMAGEw{w}h{h}]({fileKey})` + attachments |
| `At / AtAll / Reply` | `mentionList` / `isMentionAll` / `referenceMessageId` |
| `Important()` modifier | `styleTags=["IMPORTANT"]` announcement style |
| `Recall(messageId)` | `recallGim` (channel) / `recallIm` (DM, only recalls own messages) |
| `Raw_ob12` | OneBot12 segments → platform payload (text/mention/mention_all/reply/image; other segments degrade to 10002) |
| Voice/Video/File/Keyboard | Unsupported → 10002 |

## Standard API Actions (ApiDSL)

### Supported Standard Actions

`get_self_info`, `get_user_info`, `get_friend_list`, `get_group_info` (merged channel + owning-area info), `get_group_list` (flat channel table of joined areas), `get_guild_info`, `get_guild_list`, `get_channel_list`, `get_guild_members`, `delete_message` (requires `channel_id` or `user_id` context), `get_file` (attachment URL → base64), `leave_guild`, `get_status`, `get_version`, `get_supported_actions`

### Meta Actions (OneBot12)

`get_status`, `get_version`, `get_supported_actions` read this instance's state directly: no account resolution, no login, no network requests; queryable even when not started or with no accounts. `account_id` / `_account_id` do not affect meta-action results.

- `get_status`: `data` is `good/bots`, listing only accounts enabled in this instance's config. Each entry contains `self.platform="oopz"`, `self.user_id`, `online`; the user ID prefers `person_uid` from the auth state, then the account config value, empty string when neither exists. `online` is true only when the adapter is running and that account has an unclosed WebSocket connection; the presence of auth info or a connection task does not imply online. `good` means the adapter is running and all listed accounts are online; with no enabled accounts `bots=[]` and `good` equals the running state. No top-level single-account `online/self` fields.
- `get_version`: `data` contains `impl="ErisPulse-OopzAdapter"`, `version`, `onebot_version="12"`, keeping the `protocol="oopz-web"` and `platform="oopz"` extensions.
- `get_supported_actions`: `data` is directly the action-name list (not wrapped in an `actions` field), merged, deduplicated, and sorted from registered standard actions, `oopz.*` extensions, and the three meta actions; the unsupported actions below are not included.

### Unsupported Standard Actions (retcode=10002)

`send_message` (goes through the Send DSL), `upload_file`, `get_latest_events`, `set_group_name`, `set_group_admin`, `set_group_leave`, `set_group_card`, `leave_group`, `leave_channel`

### Platform Extension Actions (oopz.*)

| Action | Required parameters | Description |
|---|---|---|
| `oopz.create_channel` | `area_id, name` | Optional `channel_type/group_id/secret/max_member` |
| `oopz.delete_channel` | `area_id, channel_id` | |
| `oopz.mute_member` / `oopz.unmute_member` | `area_id, user_id` | Text mute; `duration` minutes snap to the nearest tier (5 min/1 hour/1 day/3 days/7 days) |
| `oopz.mute_mic` / `oopz.unmute_mic` | `area_id, user_id` | Mic mute |
| `oopz.kick_member` | `area_id, user_id` | Remove from area |
| `oopz.block_user` / `oopz.unblock_user` | `area_id, user_id` | Area blacklist |
| `oopz.get_area_members` | `area_id` | Optional `offset_start/offset_end` |
| `oopz.get_assignable_roles` | `area_id, target_id` | Assignable roles |
| `oopz.assign_role` / `oopz.revoke_role` | `area_id, target_id, role_id` | Internally reads the full role set then submits it wholesale |
| `oopz.react_message` / `oopz.unreact_message` | `message_id, channel_id, emoji` | Optional `user_id` (DM) / `area_id` |
| `oopz.get_reactions` | `message_id` | Optional `message_ids` (≤50) / `user_id` |
| `oopz.get_reaction_persons` | `message_id, channel_id, emoji` | Paginated reactors |
| `oopz.top_message` | `message_id, area_id, channel_id` | Pin/unpin (`cancel=True`) |
| `oopz.get_history_messages` | `area_id, channel_id` | Optional `size` (default 50) |
| `oopz.get_friend_requests` | — | Friend request list |
| `oopz.respond_friend_request` | `target, friend_request_id, agree` | Approval (normally use the Request DSL) |

## Friend Request Handling

- Event: `request/friend`; `request_id` is a **stateless composite key** `<target>:<friendRequestId>`
- `event.approve()` / `event.reject()` → POST `/client/v1/friendship/v1/response`
- Single-endpoint isomorphism; no request-type context retention table needed

## Send Method Return Value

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

## Platform-Specific Event Types

- Message event extension fields: `oopz_area_id`, `guild_id` (channel messages); `oopz_reference_message_id` (replies)
- Notice extensions: `oopz_edited_text`, `oopz_emoji`, `oopz_reaction_type`, `oopz_persons`, `oopz_from_channel`, `oopz_channel_name`, `oopz_channel_type`, `oopz_area_name`, `oopz_role_id`, `oopz_role_name`, `oopz_ban_until`, `oopz_login_state`
- `EventMixin` convenience methods: `get_raw_event()`, `get_area_id()`, `get_edited_text()`, `get_emoji()`, `get_reaction_type()`, `get_voice_persons()`
