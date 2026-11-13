[English](README.md) | [简体中文](README.zh-CN.md) | [繁體中文](README.zh-TW.md) | [日本語](README.ja.md) | [Русский](README.ru.md)

<div align="center">

<img src="https://raw.githubusercontent.com/ErisPulse/ErisPulse/main/.github/assets/ErisPulseLogo.png" width="180" alt="ErisPulse-OopzAdapter" />

# ErisPulse-OopzAdapter

**Адаптер пользовательских аккаунтов Oopz для ErisPulse**

<p>
  <a href="https://github.com/ErisPulse/ErisPulse/blob/main/LICENSE"><img src="https://img.shields.io/badge/License-MIT-blue?style=for-the-badge" alt="License"></a>
  <img src="https://raw.githubusercontent.com/ErisPulse/.github/main/assets/badges/adapter.svg" alt="ErisPulse">
</p>

*Подключение к Oopz через пользовательский аккаунт (неофициальный интерфейс; рекомендуется запасной аккаунт)*

</div>

## Дисклеймер и предупреждение о рисках (прочитайте перед использованием)

> [!IMPORTANT]
> Этот проект **никак не связан с Oopz**: он не авторизован, не партнёрский и не одобрен Oopz каким-либо образом, и Oopz не предоставляет для него никакой поддержки. Название «Oopz» и связанные обозначения в документации используются только для идентификации платформы; все права принадлежат их исходным правообладателям.

> [!WARNING]
> - У Oopz **нет официальной бот-платформы или открытого API**. Этот проект построен на сообщественном реверс-инжиниринге протокола клиента Oopz — неофициальный способ доступа, который **может перестать работать в любой момент из-за обновлений клиента**
> - Автоматизация пользовательского аккаунта **несёт риск ограничений или бана аккаунта**; всегда используйте выделенный запасной аккаунт, никогда основной
> - Этот проект предназначен только для обучения и технических исследований; при использовании соблюдайте пользовательское соглашение Oopz и местные законы и нормы; **все последствия использования этого проекта несёт пользователь**
> - Этот проект предоставляется «как есть», без каких-либо явных или подразумеваемых обязательств по доступности, стабильности или непрерывности

> [!NOTE]
> Номер телефона, пароль, закрытый ключ и JWT в конфигурации — конфиденциальные учётные данные. Храните их надёжно: не коммитьте в публичные репозитории, не делитесь скриншотами, не передавайте другим.

## Введение

[Oopz](https://oopz.cn) — игровая голосовая платформа сообщества. Этот адаптер — неофициальный способ доступа, реализованный сообществом (не связан с Oopz), позволяющий фреймворку [ErisPulse](https://github.com/ErisPulse/ErisPulse) отправлять/получать сообщения и управлять областями и каналами через пользовательский аккаунт Oopz; события и ответы преобразуются в стандартный формат базового протокола ErisPulse (OneBot12).

## Сопоставление нативных событий → OneBot12

| Событие Oopz WS | Нативный смысл | Событие OneBot12 |
|---|---|---|
| `9` | Сообщение канала | `message/group` (`group_id`=канал, `oopz_area_id`/`guild_id`=область) |
| `7` | Личное сообщение | `message/private` (`user_id`=отправитель) |
| `8` / `6` | Отзыв сообщения канала/личного | `notice` + `sub_type=recall` |
| `57` / `56` | Редактирование сообщения канала/личного | `notice` + `sub_type=message_edit` (`oopz_edited_text`) |
| `32` | Добавление/удаление реакции | `notice` + `sub_type=reaction` (`oopz_emoji`/`oopz_reaction_type`) |
| `2` | Заявка в друзья | `request/friend` (`request_id`=`<target>:<friendRequestId>` составной ключ) |
| `4` | Удаление из друзей | `notice/friend_decrease` |
| `12` / `11` | Мут текста/голоса в канале | `notice` + `sub_type=text_ban`/`voice_ban` |
| `20` / `19` | Вход/выход из голосового канала | `notice` + `sub_type=voice_enter`/`voice_leave` (`oopz_persons`) |
| `25` / `18` / `13` | Создание/обновление/удаление канала | `notice` + `oopz_channel_*` |
| `28` | Изменение информации области | `notice/guild` + `sub_type=area_update` |
| `52` | Изменение роли | `notice/guild` + `sub_type=role_change` |
| `26` / `27` | Изменение информации пользователя / состояние входа | `notice/user` + `oopz_*` |
| Прочие | Несмоделированные события | `unknown` + `warning` (исходные данные в `oopz_raw`) |

Все события несут `oopz_raw` (полные исходные данные) и `oopz_raw_type`; сегменты сообщений поддерживают `text` / `mention` / `mention_all` / `reply` / `image` / `audio` / `file`.

## Примеры отправки

```python
adapter = adapter.get("oopz")

# Сообщение канала (цель group = ID канала; область разрешается адаптером автоматически)
await adapter.Send.To("group", "01KPxxxx-ID-канала").Text("Hello Oopz!")

# Личное сообщение (цель user = UID собеседника)
await adapter.Send.To("user", "6adxxxx-UID-собеседника").Text("Содержимое ЛС")

# @пользователь / @все / ответ
await adapter.Send.To("group", "01KPxxxx").At("6adxxxx").Text(" зову тебя")
await adapter.Send.To("group", "01KPxxxx").AtAll().Text("Внимание всем")
await adapter.Send.To("group", "01KPxxxx").Reply("исходный-messageId").Text("Содержимое ответа")

# Изображение (поддерживаются URL / локальный путь / bytes / base64://)
await adapter.Send.To("group", "01KPxxxx").Image("https://example.com/cat.png")

# Сообщение в стиле объявления
await adapter.Send.To("group", "01KPxxxx").Important().Text("Важное объявление")

# Прямая отправка сегментов OneBot12
await adapter.Send.To("group", "01KPxxxx").Raw_ob12([
    {"type": "text", "data": {"text": "Смотри картинку "}},
    {"type": "image", "data": {"file": "https://example.com/img.png"}},
])

# Отзыв (требуется видимый контекст цели)
await adapter.Send.To("group", "01KPxxxx").Recall("messageId")

# Мультиаккаунт
await adapter.Send.Using("запасной-а").To("group", "01KPxxxx").Text("От А")
```

> Отправка голоса/видео/файлов: платформа Oopz поддерживает только загрузку изображений; прочие медиа-сегменты отклоняются со стандартной деградацией `retcode=10002`.

## Обработка заявок в друзья

```python
@adapter.on_request
async def handle(event):
    # event.request_id — составной ключ "<target>:<friendRequestId>"
    await event.approve()   # Принять
    # await event.reject()  # Отклонить
```

## Стандартные и расширенные API

```python
await adapter.Api.Using("запасной-а").get_self_info()
await adapter.Api.Using("запасной-а").get_user_info(user_id="6adxxxx")
await adapter.Api.Using("запасной-а").get_group_info(group_id="01KPxxxx")
await adapter.Api.call("oopz.mute_member", area_id="ID-области", user_id="UID-собеседника", duration=10)
await adapter.Api.call("oopz.get_history_messages", area_id="ID-области", channel_id="ID-канала", size=50)
```

Полный список действий: [platform-features.ru.md](platform-features.ru.md).

## Руководство по получению учётных данных

**В режиме пароля вручную нужно извлечь только одно: закрытый ключ подписи клиента (`private_key`)** — uid / JWT / ID устройства обновляются автоматически при входе адаптера; вмешательства не требуется.

1. Войдите в [web.oopz.cn](https://web.oopz.cn) в браузере (рекомендуется запасной аккаунт), `F12` → Console, вставьте:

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

2. **Отправьте сообщение или переключите канал** — когда клиент инициирует запрос подписи, закрытый ключ перехватывается; вся строка `private_key = "..."` доставляется тремя путями: вывод в консоль, буфер обмена и загрузка `oopz_private_key.txt`
3. Вставьте в `[Oopz_Adapter.accounts.<имя>]`, добавьте `phone` / `password`, готово

> **Принцип**: закрытый ключ — это ключ WebCrypto, которым клиент подписывает запросы; скрипт перехватывает `crypto.subtle.sign` и экспортирует его. **Перезагрузка страницы очищает перехват** — вставьте снова. Ключ общий для всего клиента, не привязан к аккаунту.

> [!NOTE]
> Режим token-четвёрки (uid / JWT / ID устройства из `localStorage["session__OopzSession"]`) — **только запасной**: используйте его, только если вход по паролю заблокирован риск-контролем — учётные данные берутся из реальной браузерной сессии и не проходят через интерфейс входа, но после истечения JWT требуется повторное извлечение; для повседневного использования не рекомендуется.

## Конфигурация

```toml
[Oopz_Adapter]
gateway_url = "https://gateway.oopz.cn"   # Адрес шлюза (обычно менять не нужно)
heartbeat_interval = 10                    # Интервал сердцебиения WS (секунды)
auto_subscribe_areas = true                # Автоподписка на присоединённые области после подключения
subscribe_areas = []                       # Дополнительные ID областей для подписки
ignore_self = true                         # Игнорировать сообщения, отправленные самим аккаунтом

[Oopz_Adapter.accounts.default]
enabled = true
login_type = "password"        # password=автоматический вход по паролю (рекомендуется); token=четвёрка (запасной, только когда вход по паролю заблокирован риск-контролем)
phone = "13800000000"
password = "your-password"
private_key = "-----BEGIN PRIVATE KEY-----\n...\n-----END PRIVATE KEY-----"
# Запасному режиму token дополнительно нужно (при истечении JWT извлечь заново):
# person_uid = "ваш-UID"
# jwt_signature = "ваш-JWT"
# device_id = "извлечённый-ID-устройства"
```

Мультиаккаунт: продублируйте секции `[Oopz_Adapter.accounts.<имя>]`; события помечают аккаунт-источник через `self.account_id`.

## Требования к окружению

- Python 3.10+
- ErisPulse ≥ 2.7.1 (мягкая зависимость, проверяется во время выполнения)
- Зависимости: `cryptography`

## Лицензия

[MIT](LICENSE)

---

> [!IMPORTANT]
> Повторно заявляем: этот проект — независимый открытый проект сообщества, **не имеющий никакой принадлежности, партнёрства, авторизации или одобрения** со стороны Oopz или его оператора, и не представляет официальную позицию Oopz; Oopz не участвовал в нём, не осведомлён о нём и не поддерживает его. Этот проект предназначен только для обучения и технических исследований; пользователи несут все последствия использования.
