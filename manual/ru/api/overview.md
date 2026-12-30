---
title: Обзор API
description: Создайте ключ, отправьте первый запрос и обработайте ответы.
weight: 10
source_hash: 2b1319ad0f00
---

# Обзор API

API позволяет другим системам управлять пирами, приглашениями, DNS-записями, учётными записями Gatekeeper и кластером. Например, ваша кадровая система может создать доступ к VPN для нового сотрудника и отключить его после увольнения.

Эта страница посвящена ключам, запросам и примерам. Все эндпоинты с методами, полями и ответами описывает [Справочник API](reference.md).

## Создание ключа {#create-a-key}

Администраторы создают ключи в разделе **API-ключи**.

| Настройка | Описание |
|---|---|
| **Разрешённые экземпляры** | Экземпляры, которыми может управлять ключ. Если не выбрать ни одного, он сможет управлять всеми. |
| **Управление кластером** | Разрешает эндпоинты кластера. |
| **Управление Gatekeeper** | Разрешает эндпоинты Gatekeeper. |
| **Включено** | Выключите, чтобы приостановить ключ. |

Создавайте отдельный ключ для каждой системы и только с нужными правами. Тогда один можно отозвать, не затрагивая остальные.

> [!WARNING]
> Ключ может читать закрытые ключи пиров, которыми управляет. Храните его как пароль. Если он утёк, создайте токен заново: старый сразу перестанет работать.

## Отправка запроса {#make-a-request}

Передавайте ключ в заголовке `token`. Базовый адрес — `/api/v2/`, а пути заканчиваются косой чертой.

```bash
curl -X POST https://vpn.example.com/api/v2/peer_list/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0"}'
```

Каждый ответ приходит в формате JSON и содержит поле `status` со значением `success` или `error`. В ошибках есть ещё и `error_message`:

```json
{"status": "error", "error_message": "Invalid or missing WireGuard instance."}
```

| Код | Значение |
|---|---|
| `200` | Выполнено |
| `201` | Создано |
| `400` | В запросе чего-то не хватает или что-то указано неверно |
| `403` | Ключ недействителен, отключён или не имеет на это прав |
| `404` | Объект не существует |
| `405` | Эндпоинт не принимает этот метод |
| `500` | Не удалось завершить изменение на сервере |

## Пример: создать пира и отправить приглашение {#example-create-a-peer-and-send-an-invite}

Создайте пира:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

В ответе есть `peer_uuid`. С его помощью создайте и отправьте [приглашение](../access/vpn-invite.md):

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "PEER_UUID", "email": "maria@example.com"}'
```

Ответ на второй запрос содержит пароль приглашения. Передайте его человеку по другому каналу.

## Пример: временный доступ к VPN Portal {#example-temporary-access-to-the-vpn-portal}

Разрешите адресу электронной почты входить до определённой даты. Сначала получите UUID метода аутентификации:

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Затем добавьте адрес:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["METHOD_UUID"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Остальные возможности описывает [Справочник API](reference.md#all-endpoints).

## Много изменений сразу {#many-changes-at-once}

По умолчанию каждое изменение пира или DNS-записи применяется сразу. Если изменений много, отправляйте `"skip_reload": true` во всех, кроме последнего, чтобы интерфейс перезагрузился только один раз.

## Если панель защищена App Gateway {#if-the-panel-is-protected-by-the-app-gateway}

Добавьте публичный маршрут для `/api`, чтобы ваши запросы не попадали на страницу входа. См. [Защита самой панели](../access/app-gateway.md#protect-the-panel-itself).
