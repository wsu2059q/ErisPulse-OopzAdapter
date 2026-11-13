[English](platform-features.en.md) | [简体中文](platform-features.md) | [繁體中文](platform-features.zh-TW.md) | [日本語](platform-features.ja.md) | [Русский](platform-features.ru.md)

# Документация по возможностям платформы Oopz

## Информация о документе

| Пункт | Содержимое |
|---|---|
| Версия модуля | 0.1.0 |
| Идентификатор платформы | `oopz` |
| Сопровождающий | Команда ErisPulse |
| Последнее обновление | 2026-11-13 |

> [!IMPORTANT]
> Этот проект никак не связан с Oopz (нет официальной авторизации, нет официального партнёрства, официальная поддержка отсутствует). У Oopz нет официальной бот-платформы; этот адаптер подключается **от имени пользовательского аккаунта** на основе реверс-инжинирингового протокола сообщества и может перестать работать в любой момент — используйте запасной аккаунт. Подробности — в дисклеймере и предупреждении о рисках в README.

## Основные сведения

- Класс адаптера: `OopzAdapter` (entry-point `oopz`)
- Способ доступа: WebSocket (`wss://ws.oopz.cn`) + REST-шлюз (`https://gateway.oopz.cn`), заголовки запросов с RSA-подписью + JWT
- Учётные данные: «пароль или token, одно из двух» — `password` (телефон + пароль + закрытый ключ клиента, автоматическое продление входа, **рекомендуется**) или `token` (четвёрка uid/JWT/device_id/закрытый ключ, запасной вариант только при блокировке входа по паролю риск-контролем; после истечения JWT требуется ручное повторное извлечение)
- Мультиаккаунт: поддерживается (`[Oopz_Adapter.accounts.<name>]`); события помечают источник через `self.account_id`
- Мягкая зависимость от фреймворка: ErisPulse ≥ 2.7.1

## Модель сеансов

| Цель ErisPulse | Понятие Oopz | Описание |
|---|---|---|
| `Send.To("group", <ID канала>)` | Канал (channel) | Область разрешается адаптером автоматически через «кэш channel→area + сканирование присоединённых областей» |
| `Send.To("user", <UID собеседника>)` | Сеанс ЛС | Автоматически `PATCH /client/v1/chat/v1/to` для открытия сеанса и кэширования sessionId |
| Поле `guild_id` / семантика guild | Область (area) | Операции уровня области идут через `get_guild_*` и управленческие расширения `oopz.*` |

## Выравнивание по стандарту (0.1.0)

### Коды ошибок

| retcode | Значение |
|---|---|
| 0 | Успех |
| 10002 | Деградация неподдерживаемого действия/сегмента сообщения (отправка голоса/видео/файлов, upload_file, keyboard и т.д.) |
| 10003 | Отсутствующие/недопустимые параметры (например, не удаётся определить область канала) |
| 33001 | Сетевой сбой/ограничение частоты (429 соблюдает Retry-After и повторяет один раз) |
| 34100 | Платформа вернула ошибку (исходный ответ в `oopz_raw`) |
| 34005 | Аккаунт не разрешён (не настроен или сеанс не установлен) |

### Структура ответа

Все ответы содержат `status / retcode / data / message_id / message / oopz_raw`; `message_id` ответа отправки берётся из возвращённого платформой `messageId`; `data.self_info.user_id` заполняется в `get_self_info`.

### Полнота полей событий

- Все события обязаны иметь `id / time / type / detail_type / sub_type / platform / self`, а `oopz_raw` + `oopz_raw_type` присутствуют всегда
- События сообщений всегда несут top-level `message_id`; строки микросекундных меток времени единообразно нормализуются в секунды
- `id` события дедуплицируется в масштабе аккаунта (`<account>:<тип>:<ID платформы>`)
- Неизвестные события превращаются в `type="unknown"` + `warning`, никогда не отбрасываются молча
- Внутренние кадры протокола (рукопожатие/аутентификация/сердцебиение/подписка) не генерируют событий платформы

### Семантика деградации

- Сегменты отправки `voice/audio/video/file` → `retcode=10002` (платформа поддерживает только загрузку изображений), исключение не выбрасывается
- Цель отправки `guild` → `retcode=10003` (укажите канал)
- Истечение JWT в режиме token → `retcode=34100` с предложением обновить учётные данные; режим password автоматически перезаходит и повторяет один раз

## Поддерживаемые типы отправки

| Метод | Реализация на платформе |
|---|---|
| `Text` | Текст (двойная запись в text/content) |
| `Image` | Загрузка по подписанному билету COS (только изображения), текстовый заполнитель `![IMAGEw{w}h{h}]({fileKey})` + attachments |
| `At / AtAll / Reply` | `mentionList` / `isMentionAll` / `referenceMessageId` |
| Модификатор `Important()` | `styleTags=["IMPORTANT"]` стиль объявления |
| `Recall(messageId)` | `recallGim` (канал) / `recallIm` (ЛС, отзывает только свои сообщения) |
| `Raw_ob12` | Сегменты OneBot12 → payload платформы (text/mention/mention_all/reply/image; прочие сегменты деградируют до 10002) |
| Voice/Video/File/Keyboard | Не поддерживается → 10002 |

## Стандартные действия API (ApiDSL)

### Поддерживаемые стандартные действия

`get_self_info`, `get_user_info`, `get_friend_list`, `get_group_info` (объединённая информация канала и его области), `get_group_list` (плоская таблица каналов присоединённых областей), `get_guild_info`, `get_guild_list`, `get_channel_list`, `get_guild_members`, `delete_message` (требуется контекст `channel_id` или `user_id`), `get_file` (URL вложения → base64), `leave_guild`, `get_status`, `get_version`, `get_supported_actions`

### Мета-действия (OneBot12)

`get_status`, `get_version`, `get_supported_actions` читают состояние этого экземпляра напрямую: без разрешения аккаунта, без входа, без сетевых запросов; доступны даже когда адаптер не запущен или аккаунтов нет. `account_id` / `_account_id` не влияют на результат мета-действий.

- `get_status`: `data` — это `good/bots`, перечисляются только аккаунты, включённые в конфигурации этого экземпляра. Каждая запись содержит `self.platform="oopz"`, `self.user_id`, `online`; ID пользователя берётся предпочтительно из `person_uid` состояния аутентификации, затем из значения конфигурации аккаунта, при отсутствии обоих — пустая строка. `online` истинно только когда адаптер работает и у этого аккаунта есть незакрытое WebSocket-соединение; наличие информации аутентификации или задачи соединения не означает онлайн. `good` означает, что адаптер работает и все перечисленные аккаунты онлайн; при отсутствии включённых аккаунтов `bots=[]`, а `good` равно состоянию работы. Полей верхнего уровня `online/self` для одного аккаунта нет.
- `get_version`: `data` содержит `impl="ErisPulse-OopzAdapter"`, `version`, `onebot_version="12"`, сохраняя расширения `protocol="oopz-web"` и `platform="oopz"`.
- `get_supported_actions`: `data` — непосредственно список имён действий (без обёртки в поле `actions`), объединённый, дедуплицированный и отсортированный из зарегистрированных стандартных действий, расширений `oopz.*` и трёх мета-действий; неподдерживаемые действия ниже не включаются.

### Неподдерживаемые стандартные действия (retcode=10002)

`send_message` (идёт через Send DSL), `upload_file`, `get_latest_events`, `set_group_name`, `set_group_admin`, `set_group_leave`, `set_group_card`, `leave_group`, `leave_channel`

### Расширенные действия платформы (oopz.*)

| Действие | Обязательные параметры | Описание |
|---|---|---|
| `oopz.create_channel` | `area_id, name` | Необязательно `channel_type/group_id/secret/max_member` |
| `oopz.delete_channel` | `area_id, channel_id` | |
| `oopz.mute_member` / `oopz.unmute_member` | `area_id, user_id` | Мут текста; минуты `duration` автоматически привязываются к ступени (5 мин/1 час/1 день/3 дня/7 дней) |
| `oopz.mute_mic` / `oopz.unmute_mic` | `area_id, user_id` | Мут микрофона |
| `oopz.kick_member` | `area_id, user_id` | Исключение из области |
| `oopz.block_user` / `oopz.unblock_user` | `area_id, user_id` | Чёрный список области |
| `oopz.get_area_members` | `area_id` | Необязательно `offset_start/offset_end` |
| `oopz.get_assignable_roles` | `area_id, target_id` | Назначаемые роли |
| `oopz.assign_role` / `oopz.revoke_role` | `area_id, target_id, role_id` | Внутри читается полный набор ролей, затем отправляется целиком |
| `oopz.react_message` / `oopz.unreact_message` | `message_id, channel_id, emoji` | Необязательно `user_id` (ЛС) / `area_id` |
| `oopz.get_reactions` | `message_id` | Необязательно `message_ids` (≤50) / `user_id` |
| `oopz.get_reaction_persons` | `message_id, channel_id, emoji` | Постраничный список отреагировавших |
| `oopz.top_message` | `message_id, area_id, channel_id` | Закрепление/снятие (`cancel=True`) |
| `oopz.get_history_messages` | `area_id, channel_id` | Необязательно `size` (по умолчанию 50) |
| `oopz.get_friend_requests` | — | Список заявок в друзья |
| `oopz.respond_friend_request` | `target, friend_request_id, agree` | Одобрение (обычно используйте Request DSL) |

## Обработка заявок в друзья

- Событие: `request/friend`; `request_id` — **составной ключ без состояния** `<target>:<friendRequestId>`
- `event.approve()` / `event.reject()` → POST `/client/v1/friendship/v1/response`
- Единая изоморфная конечная точка; таблица хранения контекста типов запросов не нужна

## Возвращаемое значение методов отправки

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

## Специфичные типы событий платформы

- Поля расширения событий сообщений: `oopz_area_id`, `guild_id` (сообщения канала); `oopz_reference_message_id` (ответы)
- Расширения уведомлений: `oopz_edited_text`, `oopz_emoji`, `oopz_reaction_type`, `oopz_persons`, `oopz_from_channel`, `oopz_channel_name`, `oopz_channel_type`, `oopz_area_name`, `oopz_role_id`, `oopz_role_name`, `oopz_ban_until`, `oopz_login_state`
- Удобные методы `EventMixin`: `get_raw_event()`, `get_area_id()`, `get_edited_text()`, `get_emoji()`, `get_reaction_type()`, `get_voice_persons()`
