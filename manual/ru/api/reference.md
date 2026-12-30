---
title: Справочник API
description: Все эндпоинты и методы с полями, примерами и ответами.
weight: 20
source_hash: b72e02b97441
---

# Справочник API

Все пути начинаются с `/api/v2/` и заканчиваются косой чертой. О ключах и кодах ошибок рассказывает [обзор](overview.md). В панели также есть справочник, который всегда соответствует вашей версии, по адресу `/manage_api/v2/docs/`.

## Все эндпоинты {#all-endpoints}

| Эндпоинт | Методы | Что делает |
|---|---|---|
| [`peer_list`](#peer_list) | `GET` `POST` | Выводит список пиров экземпляра |
| [`peer_detail`](#peer_detail) | `GET` `POST` | Показывает одного пира с его ключами и маршрутами |
| [`manage_peer`](#manage_peer) | `POST` `PUT` `DELETE` | Создаёт, изменяет и удаляет пиров |
| [`peer_invite`](#peer_invite) | `POST` | Создаёт VPN-приглашение и может отправить его по электронной почте |
| [`peer_traffic`](#peer_traffic) | `GET` `POST` | Показывает, сколько пир скачал и отправил |
| [`wireguard_status`](#wireguard_status) | `GET` `POST` | Показывает текущее состояние интерфейсов и пиров |
| [`manage_dns_record`](#manage_dns_record) | `POST` `PUT` `DELETE` | Создаёт, изменяет и удаляет DNS-записи |
| [`manage_gatekeeper/options`](#manage_gatekeeperoptions) | `GET` | Выводит методы аутентификации и группы |
| [`manage_gatekeeper/user`](#manage_gatekeeperuser) | `GET` `POST` `PUT` `DELETE` | Управляет пользователями с паролем |
| [`manage_gatekeeper/email`](#manage_gatekeeperemail) | `GET` `POST` `PUT` `DELETE` | Управляет разрешёнными адресами электронной почты |
| [`manage_gatekeeper/domain`](#manage_gatekeeperdomain) | `GET` `POST` `PUT` `DELETE` | Управляет разрешёнными доменами |
| [`manage_gatekeeper/ip`](#manage_gatekeeperip) | `GET` `POST` `PUT` `DELETE` | Управляет списками IP-адресов |
| [`manage_cluster/status`](#manage_clusterstatus) | `GET` `POST` | Показывает состояние кластера |
| [`manage_cluster/manage_status`](#manage_clustermanage_status) | `PUT` `POST` | Включает и отключает воркеры |

## Соглашения {#conventions}

- В `GET` передавайте поля как параметры запроса. В остальных методах передавайте их в формате JSON.
- Если для чтения данных эндпоинт принимает и `GET`, и `POST`, они делают одно и то же.
- Экземпляры записываются как `wg0`, `wg1` и так далее.
- Даты указываются в формате ISO 8601, например `2026-01-31T18:00:00-03:00`. Без смещения действует часовой пояс сервера.
- Если пир выбирается по `peer_uuid` или `peer_public_key`, отправляйте только одно из них.

## Пиры {#peers}

### peer_list

`GET` или `POST`. Выводит список пиров экземпляра.

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `instance` | string | Да | Экземпляр, например `wg0`. |

```bash
curl "https://vpn.example.com/api/v2/peer_list/?instance=wg0" \
  -H "token: YOUR_API_KEY"
```

Ответ (`200`):

```json
{
  "status": "success",
  "instance": "wg0",
  "peers": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "name": "Maria laptop",
      "public_key": "...",
      "suspended": false,
      "suspend_reason": "",
      "disabled_by_schedule": false,
      "disabled_by_session": false,
      "main_addresses": ["10.188.0.15"],
      "endpoint": "",
      "speed_profile_uuid": ""
    }
  ]
}
```

Пир может подключиться, только если `suspended`, `disabled_by_schedule` и `disabled_by_session` равны `false`.

### peer_detail

`GET` или `POST`. Возвращает все данные об одном пире.

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `instance` | string | Да | Экземпляр, например `wg0`. |
| `peer_uuid` или `peer_public_key` | string | Да | Выбирает пира. |

```bash
curl "https://vpn.example.com/api/v2/peer_detail/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" \
  -H "token: YOUR_API_KEY"
```

Ответ (`200`):

```json
{
  "status": "success",
  "peer": {
    "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
    "name": "Maria laptop",
    "public_key": "...",
    "pre_shared_key": "...",
    "private_key": "...",
    "persistent_keepalive": 25,
    "routing_template_uuid": "...",
    "suspended": false,
    "suspend_reason": "",
    "disabled_by_schedule": false,
    "disabled_by_session": false,
    "enabled": true,
    "main_addresses": ["10.188.0.15"],
    "announced_networks": [],
    "client_routes": ["192.168.50.0/24"],
    "endpoint": "",
    "active_worker_uuid": "",
    "speed_profile_uuid": "",
    "instance": "wg0",
    "instance_uuid": "..."
  }
}
```

> [!WARNING]
> Ответ содержит закрытый ключ пира. Не записывайте его в журналы.

### manage_peer

Создаёт (`POST`), изменяет (`PUT`) и удаляет (`DELETE`) пиров.

**POST: создание пира**

Обязательно только поле `instance`. Ключи, адрес и значения экземпляра по умолчанию заполняются автоматически.

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `instance` | string | Да | Экземпляр, например `wg0`. |
| `name` | string | Нет | До 100 символов. |
| `allowed_ip` | string | Нет | Основной адрес. Если не указан, пир получит следующий свободный. |
| `announced_networks` | list | Нет | Сети за пиром, например `["192.168.50.0/24"]`. Заменяет текущий список. |
| `client_routes` | list | Нет | Маршруты клиента. Заменяет текущий список. Отклоняется, если в шаблоне маршрутизации включён параметр **Разрешить пользовательские маршруты пира**. |
| `routing_template_uuid` | string | Нет | [Шаблон маршрутизации](../vpn/routing-templates.md) того же экземпляра. |
| `speed_profile_uuid` | string | Нет | [Профиль скорости](../vpn/speed-profiles.md). `null` означает отсутствие ограничения. |
| `public_key`, `private_key`, `pre_shared_key` | string | Нет | Ключи пира. |
| `persistent_keepalive` | integer | Нет | В секундах. |
| `endpoint` | string | Нет | Адрес [удалённого сервера](../vpn/remote-servers.md) в виде `host:port`. |
| `active_worker_uuid` | string | Нет | Воркер, который подключается к endpoint, в зеркальном режиме. `null` — основной сервер. |
| `skip_reload` | boolean | Нет | Сохраняет без применения. См. [Много изменений сразу](overview.md#many-changes-at-once). |

Если вы отправляете свой `public_key`, отправьте и соответствующий `private_key`. Иначе конфигурация пира будет создана с закрытым ключом, который ему не подходит.

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

Ответ (`201`):

```json
{
  "status": "success",
  "message": "Peer created successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "public_key": "...",
  "main_addresses": ["10.188.0.15"],
  "reload": {"success": true, "message": "..."}
}
```

**PUT: изменение пира**

Меняются только отправленные поля. Основной адрес здесь изменить нельзя.

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `instance` | string | Да | Экземпляр, например `wg0`. |
| `peer_uuid` или `peer_public_key` | string | Да | Выбирает пира. |
| `name` | string | Нет | Пустая строка очищает его. |
| `suspended` | boolean | Нет | `true` приостанавливает пира, а `false` снова активирует. |
| `suspend_reason` | string | Нет | Показывается на странице пира. |
| `announced_networks` | list | Нет | Сети за пиром, например `["192.168.50.0/24"]`. Заменяет текущий список. |
| `client_routes` | list | Нет | Маршруты клиента. Заменяет текущий список. Отклоняется, если в шаблоне маршрутизации включён параметр **Разрешить пользовательские маршруты пира**. |
| `routing_template_uuid` | string | Нет | [Шаблон маршрутизации](../vpn/routing-templates.md) того же экземпляра. |
| `speed_profile_uuid` | string | Нет | [Профиль скорости](../vpn/speed-profiles.md). `null` означает отсутствие ограничения. |
| `public_key`, `private_key`, `pre_shared_key` | string | Нет | Ключи пира. |
| `persistent_keepalive` | integer | Нет | В секундах. |
| `endpoint` | string | Нет | Адрес [удалённого сервера](../vpn/remote-servers.md) в виде `host:port`. |
| `active_worker_uuid` | string | Нет | Воркер, который подключается к endpoint, в зеркальном режиме. `null` — основной сервер. |
| `skip_reload` | boolean | Нет | Сохраняет без применения. См. [Много изменений сразу](overview.md#many-changes-at-once). |

Пустой `endpoint` снова делает пира обычным.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "suspended": true, "suspend_reason": "On leave"}'
```

Ответ (`200`):

```json
{
  "status": "success",
  "message": "Peer updated successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "public_key": "...",
  "main_addresses": ["10.188.0.15"],
  "reload": {"success": true, "message": "..."}
}
```

**DELETE: удаление пира**

Удаляет и его историю трафика. Если хотите её сохранить, приостановите пира.

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `instance` | string | Да | Экземпляр, например `wg0`. |
| `peer_uuid` или `peer_public_key` | string | Да | Выбирает пира. |
| `skip_reload` | boolean | Нет | Сохраняет без применения. См. [Много изменений сразу](overview.md#many-changes-at-once). |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Ответ (`200`):

```json
{
  "status": "success",
  "message": "Peer deleted successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "reload": {"success": true, "message": "..."}
}
```

> [!NOTE]
> Изменение сохраняется, даже если интерфейс не удалось обновить. Проверьте `reload.success` в ответе: если там `false`, причина указана в `reload.message`.

### peer_invite

`POST`. Создаёт [VPN-приглашение](../access/vpn-invite.md) для пира. Если оно уже есть, оно продлевается.

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `instance` | string | Да | Экземпляр, например `wg0`. |
| `peer_uuid` или `peer_public_key` | string | Да | Выбирает пира. |
| `email` | string | Нет | Отправляет приглашение на этот адрес. В настройках VPN-приглашения должен быть включён параметр **Эл. почта включена**. |

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "email": "maria@example.com"}'
```

Ответ (`200`):

```json
{
  "status": "success",
  "message": "Invite created. Email sent to maria@example.com.",
  "invite_data": {
    "url": "https://vpn.example.com/invite/?token=...",
    "password": "...",
    "expiration": "...",
    "email_subject": "...",
    "email_body": "...",
    "whatsapp_body": "...",
    "text_body": "...",
    "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
  }
}
```

В отправленном письме нет пароля. Передайте его по другому каналу. У пиров с endpoint приглашений нет.

### peer_traffic

`GET` или `POST`. Возвращает трафик пира за период в байтах.

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `instance` | string | Да | Экземпляр, например `wg0`. |
| `peer_uuid` или `peer_public_key` | string | Да | Выбирает пира. |
| `start` | string | Да | Дата или дата и время. |
| `end` | string | Нет | Если не указано, период заканчивается сейчас. |

```bash
curl "https://vpn.example.com/api/v2/peer_traffic/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx&start=2026-11-01&end=2026-11-15" \
  -H "token: YOUR_API_KEY"
```

Ответ (`200`):

```json
{
  "status": "success",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "instance": "wg0",
  "start": "2026-11-01T00:00:00-03:00",
  "end": "2026-11-15T00:00:00-03:00",
  "download_bytes": 123456789,
  "upload_bytes": 9876543,
  "resolution_seconds": 300
}
```

`start` и `end` в ответе — фактически использованные границы. Они могут немного отличаться от запрошенных, потому что [старая история](../vpn/traffic-history.md#how-long-it-is-kept) менее подробна. Ответ содержит `warning`, если разрешение хуже 5 минут или за часть периода нет данных.

В строке запроса записывайте знак `+` из смещения часового пояса как `%2B`.

### wireguard_status

`GET` или `POST`, без полей. Возвращает текущее состояние всех интерфейсов; пиры обозначены открытым ключом.

```bash
curl https://vpn.example.com/api/v2/wireguard_status/ \
  -H "token: YOUR_API_KEY"
```

Ответ (`200`):

```json
{
  "status": "success",
  "message": "WireGuard status retrieved from cache",
  "wg0": {
    "PEER_PUBLIC_KEY": {
      "allowed-ips": ["10.188.0.15/32"],
      "latest-handshakes": "1767112200",
      "transfer": {"tx": 123456789, "rx": 9876543},
      "endpoints": "203.0.113.10:51820"
    }
  },
  "cache_information": {
    "cache_enabled": true,
    "cache_hit": true,
    "created": "2026-12-30T12:00:00+00:00"
  }
}
```

- `latest-handshakes` — это метка времени Unix, а `0` означает, что пир никогда не подключался.
- `transfer` указан в байтах с точки зрения сервера: `tx` — сколько пир скачал, `rx` — сколько отправил. Счётчики обнуляются при перезапуске интерфейса, поэтому для итогов используйте [`peer_traffic`](#peer_traffic).
- В кластере `source_name`, `source_label` и `source_uuid` указывают сервер, к которому пир подключался последним.
- Если включён кэш состояния, возраст данных может достигать [интервала обновления](../getting-started/environment-variables.md#status-cache).

## DNS

### manage_dns_record

Создаёт (`POST`), изменяет (`PUT`) и удаляет (`DELETE`) [статические хосты](../network/dns.md#static-hosts), которые определяются по имени хоста.

**POST: создание записи**

Отклоняется, если такое имя хоста уже существует.

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `hostname` | string | Да | Принимает шаблоны, например `*.example.com`. |
| `ip_address` | string | Да | Адрес IPv4. |
| `skip_reload` | boolean | Нет | Сохраняет без применения. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.20"}'
```

Ответ (`201`):

```json
{
  "status": "success",
  "message": "DNS record created successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.20",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**PUT: изменение записи**

Возвращает `404`, если имени хоста нет, если только вы не отправили `create_if_missing`.

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `hostname` | string | Да | Принимает шаблоны, например `*.example.com`. |
| `ip_address` | string | Да | Адрес IPv4. |
| `create_if_missing` | boolean | Нет | Создаёт запись, если её нет. |
| `skip_reload` | boolean | Нет | Сохраняет без применения. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.21", "create_if_missing": true}'
```

Ответ (`200`):

```json
{
  "status": "success",
  "message": "DNS record updated successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.21",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**DELETE: удаление записи**

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `hostname` | string | Да | Принимает шаблоны, например `*.example.com`. |
| `skip_reload` | boolean | Нет | Сохраняет без применения. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com"}'
```

Ответ (`200`):

```json
{
  "status": "success",
  "message": "DNS record deleted successfully.",
  "hostname": "intranet.example.com",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

## Gatekeeper

Этим эндпоинтам нужен ключ с правом **Управление Gatekeeper**. Они управляют людьми и адресами, которым разрешено [входить](../access/gatekeeper.md) в VPN Portal и App Gateway. Методы аутентификации и группы создаются в панели.

Все они работают одинаково:

- `GET` выводит всё или только то, что соответствует отправленным фильтрам.
- `PUT` меняет только отправленные поля.
- `DELETE` возвращает удалённые записи.

У пользователей, адресов электронной почты, доменов и IP-адресов есть общие необязательные поля, в `POST` и `PUT`:

| Поле | Тип | Описание |
|---|---|---|
| `enabled` | boolean | Новые записи по умолчанию включены. |
| `valid_from` | string | Дата начала доступа. `null` — начинается сразу. |
| `valid_to` | string | Дата окончания доступа. `null` — не истекает. |

`POST`, `PUT` и `DELETE` также принимают `apply` (boolean). Это нужно, только если [автоматическое применение](../getting-started/environment-variables.md#applying-changes) выключено: `true` сразу отправляет изменение в App Gateway вместе со всеми остальными ожидающими изменениями. VPN Portal всегда использует изменения сразу.

В ответах `access_status` принимает значение `active`, `scheduled`, `expired` или `disabled`, а `gateway` показывает, применено ли изменение в App Gateway.

### manage_gatekeeper/options

`GET`, без полей. Выводит методы аутентификации и группы с UUID, которые используют остальные эндпоинты.

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Ответ (`200`):

```json
{
  "status": "success",
  "auth_methods": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "name": "google",
      "display_name": "Google",
      "auth_type": "oidc"
    }
  ],
  "groups": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "name": "support",
      "display_name": "Support"
    }
  ]
}
```

`auth_type` принимает значение `local_password`, `totp`, `oidc`, `email_code` или `ip_address`.

### manage_gatekeeper/user

Пользователи, которые входят по [локальному паролю](../access/gatekeeper.md#local-passwords). Пароли и секреты TOTP никогда не возвращаются.

**GET: список пользователей**

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `uuid` | string | Нет | Только этот пользователь. |
| `username` | string | Нет | Только этот пользователь. |
| `group` | string | Нет | UUID группы. Только её участники. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/user/?username=maria" \
  -H "token: YOUR_API_KEY"
```

Ответ (`200`):

```json
{
  "status": "success",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST: создание пользователя**

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `username` | string | Да | Позже изменить нельзя. |
| `password` | string | Да | Не менее 8 символов, включая заглавную букву, строчную букву и цифру. |
| `groups` | list | Да | UUID групп. С пустым списком пользователь никуда не сможет войти. |
| `email` | string | Нет | Только для справки. Не позволяет входить через OIDC или по коду из письма. |
| `totp_secret` | string | Нет | Base32, не менее 26 символов. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "password": "<PASSWORD>", "groups": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Ответ (`201`):

```json
{
  "status": "success",
  "message": "User created successfully.",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT: изменение пользователя**

Смена пароля или секрета TOTP завершает открытые сессии пользователя.

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `uuid` или `username` | string | Да | Выбирает пользователя. |
| `password` | string | Нет | Новый пароль. |
| `groups` | list | Нет | Заменяет текущий список. |
| `email` | string | Нет | Только для справки. Не позволяет входить через OIDC или по коду из письма. |
| `totp_secret` | string | Нет | Пустая строка удаляет его. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "enabled": false}'
```

Ответ (`200`):

```json
{
  "status": "success",
  "message": "User updated successfully.",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": false,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE: удаление пользователя**

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `uuid` или `username` | string | Да | Выбирает пользователя. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria"}'
```

Ответ (`200`):

```json
{
  "status": "success",
  "message": "User deleted successfully.",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

### manage_gatekeeper/email

Адреса электронной почты, с которых можно входить через OIDC или по коду из письма.

У каждого метода аутентификации своя запись. Если отправить два метода, `POST` создаст две записи, а `PUT` и `DELETE` подействуют на обе. Если в одном из методов нет этого адреса, ничего не изменится, а ответом будет `404`.

**GET: список адресов**

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `uuid` | string | Нет | Только эта запись. |
| `email` | string | Нет | Только записи этого адреса. |
| `auth_method` | string | Нет | UUID метода. Только его записи. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/email/?email=maria@example.com" \
  -H "token: YOUR_API_KEY"
```

Ответ (`200`):

```json
{
  "status": "success",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST: разрешение адреса**

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `email` | string | Да | Позже изменить нельзя. |
| `auth_methods` | list | Да | UUID методов OIDC или кода по электронной почте. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Ответ (`201`):

```json
{
  "status": "success",
  "message": "Email created successfully.",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT: изменение адреса**

Меняет только `enabled`, `valid_from` и `valid_to`.

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `email` и `auth_methods` | string, list | Да | Выбирают записи. |
| `uuid` | string | Нет | Выбирает одну запись. Используйте вместо `email` и `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Ответ (`200`):

```json
{
  "status": "success",
  "message": "Email updated successfully.",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": false,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE: удаление адреса**

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `email` и `auth_methods` | string, list | Да | Выбирают записи. |
| `uuid` | string | Нет | Выбирает одну запись. Используйте вместо `email` и `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Ответ (`200`):

```json
{
  "status": "success",
  "message": "Email deleted successfully.",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

Ответ содержит `warning`, если метод разрешает любую учётную запись провайдера, потому что тогда список не используется.

### manage_gatekeeper/domain

Домены, со всех адресов которых можно входить через OIDC или по коду из письма. Поддомены не входят.

У каждого метода аутентификации своя запись. Если отправить два метода, `POST` создаст две записи, а `PUT` и `DELETE` подействуют на обе. Если в одном из методов нет этого домена, ничего не изменится, а ответом будет `404`.

**GET: список доменов**

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `uuid` | string | Нет | Только эта запись. |
| `domain` | string | Нет | Только записи этого домена. |
| `auth_method` | string | Нет | UUID метода. Только его записи. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/domain/?domain=example.com" \
  -H "token: YOUR_API_KEY"
```

Ответ (`200`):

```json
{
  "status": "success",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST: разрешение домена**

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `domain` | string | Да | Позже изменить нельзя. |
| `auth_methods` | list | Да | UUID методов OIDC или кода по электронной почте. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Ответ (`201`):

```json
{
  "status": "success",
  "message": "Domain created successfully.",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT: изменение домена**

Меняет только `enabled`, `valid_from` и `valid_to`.

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `domain` и `auth_methods` | string, list | Да | Выбирают записи. |
| `uuid` | string | Нет | Выбирает одну запись. Используйте вместо `domain` и `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Ответ (`200`):

```json
{
  "status": "success",
  "message": "Domain updated successfully.",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": false,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE: удаление домена**

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `domain` и `auth_methods` | string, list | Да | Выбирают записи. |
| `uuid` | string | Нет | Выбирает одну запись. Используйте вместо `domain` и `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Ответ (`200`):

```json
{
  "status": "success",
  "message": "Domain deleted successfully.",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

Ответ содержит `warning`, если метод разрешает любую учётную запись провайдера, потому что тогда список не используется.

### manage_gatekeeper/ip

Записи [списка IP-адресов](../access/gatekeeper.md#ip-address-lists).

**GET: список IP-адресов**

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `uuid` | string | Нет | Только эта запись. |
| `address` | string | Нет | Только записи этого адреса. |
| `auth_method` | string | Нет | UUID списка. Только его записи. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/ip/?address=203.0.113.0" \
  -H "token: YOUR_API_KEY"
```

Ответ (`200`):

```json
{
  "status": "success",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": null,
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST: добавление IP-адреса**

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `address` | string | Да | IPv4 или IPv6. Позже изменить нельзя. |
| `auth_method` | string | Да | UUID списка IP-адресов. |
| `action` | string | Да | `allow` или `deny`. |
| `prefix_length` | integer | Нет | Размер сети, например `24`. Не указывайте для одиночного адреса. |
| `description` | string | Нет | Только для справки. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"address": "203.0.113.0", "prefix_length": 24, "auth_method": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "action": "allow", "description": "Main office"}'
```

Ответ (`201`):

```json
{
  "status": "success",
  "message": "IP address created successfully.",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": null,
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT: изменение IP-адреса**

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `address` и `auth_method` | string | Да | Выбирают запись. |
| `prefix_length` | integer | Для сетей | Должно совпадать с записью. |
| `uuid` | string | Нет | Выбирает запись. Используйте вместо полей выше. |
| `action` | string | Нет | `allow` или `deny`. |
| `description` | string | Нет | Только для справки. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "enabled": false}'
```

Ответ (`200`):

```json
{
  "status": "success",
  "message": "IP address updated successfully.",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": false,
      "valid_from": null,
      "valid_to": null,
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE: удаление IP-адреса**

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `address` и `auth_method` | string | Да | Выбирают запись. |
| `prefix_length` | integer | Для сетей | Должно совпадать с записью. |
| `uuid` | string | Нет | Выбирает запись. Используйте вместо полей выше. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Ответ (`200`):

```json
{
  "status": "success",
  "message": "IP address deleted successfully.",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": null,
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

## Cluster

Этим эндпоинтам нужен ключ с правом **Управление кластером**.

### manage_cluster/status

`GET` или `POST`, без полей. Возвращает состояние кластера и каждого воркера.

```bash
curl https://vpn.example.com/api/v2/manage_cluster/status/ \
  -H "token: YOUR_API_KEY"
```

Ответ (`200`):

```json
{
  "status": "success",
  "cluster": {
    "enabled": true,
    "mode": "mirror",
    "primary_wireguard": true,
    "primary_running_interfaces": ["wg0"]
  },
  "workers": {
    "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": {
      "name": "node-a",
      "enabled": true,
      "online": true,
      "last_seen": "2026-12-30T12:00:00+00:00",
      "worker_version": 20,
      "error_status": "",
      "sync_state": "synced"
    }
  }
}
```

### manage_cluster/manage_status

`PUT` или `POST`. Включает и отключает воркеры и WireGuard на основном сервере одним запросом. Всё проверяется до внесения изменений.

| Поле | Тип | Обязательно | Описание |
|---|---|---|---|
| `workers` | object | Нет | UUID каждого воркера со значением `true` или `false`. |
| `primary_wireguard` | boolean | Нет | Включает или выключает WireGuard на основном сервере. Выключить его можно только в зеркальном режиме. |
| `skip_reload` | boolean | Нет | Сохраняет, не запуская и не останавливая интерфейсы основного сервера. |

Отправьте хотя бы `workers` или `primary_wireguard`.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_cluster/manage_status/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"workers": {"xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": false}}'
```

Ответ (`200`):

```json
{
  "status": "success",
  "message": "Cluster updated successfully.",
  "apply": {
    "success": true,
    "message": "Workers apply the changes on their next synchronization."
  },
  "workers": {
    "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": {"name": "node-a", "enabled": false, "changed": true}
  }
}
```

Воркеры синхронизируются примерно раз в минуту. Прежде чем выключать основной сервер, убедитесь, что какой-нибудь воркер в сети.

## Старый API {#legacy-api}

Для интеграций, которые уже его используют, сохранился старый API только для чтения. Для всего нового выбирайте эндпоинты, описанные выше.

По умолчанию он выключен. Чтобы включить его, создайте в томе `wireguard` файл `api_key` со случайным UUID:

```bash
docker exec wireguard-webadmin sh -c 'python -c "import uuid; print(uuid.uuid4())" > /etc/wireguard/api_key && cat /etc/wireguard/api_key'
```

Ключ указывается в адресе и даёт доступ ко всем экземплярам. Все они используют `GET`:

| Адрес | Что возвращает |
|---|---|
| `/api/instance_info/?key=KEY` | Настройки экземпляров, такие как порт, адрес и DNS |
| `/api/peer_list/?key=KEY` | Пиры каждого экземпляра с адресами и последним handshake |
| `/api/wireguard_status/?key=KEY` | Текущее состояние, как в [`wireguard_status`](#wireguard_status) |

Первые два принимают `instance=wg0`, чтобы вернуть только один экземпляр.

> [!WARNING]
> Ключи в адресах попадают в журналы серверов и прокси. Чтобы выключить этот API, удалите файл.
