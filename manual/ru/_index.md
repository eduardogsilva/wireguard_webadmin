---
title: Документация
description: Установка, настройка и использование WireGuard WebAdmin.
weight: 1
source_hash: 5474fea380d8
---

# Документация WireGuard WebAdmin

WireGuard WebAdmin — это веб-интерфейс для WireGuard, который вы размещаете у себя. Он управляет вашими VPN-серверами и их пирами и добавляет то, что обычно нужно вместе с VPN: межсетевой экран, DNS, историю трафика, самостоятельный доступ для пользователей и шлюз, который публикует внутренние приложения за страницей входа.

## С чего начать {#start-here}

1. [Обзор](getting-started/overview.md): что делает каждая часть и как они связаны.
2. [Установка](getting-started/installation.md): запуск контейнеров.
3. [Первые шаги](getting-started/first-steps.md): от пустой панели до подключённого устройства.

## Найдите то, что вам нужно {#find-what-you-need}

| Я хочу... | Читайте |
|---|---|
| Добавить телефон или ноутбук в VPN | [Пиры](vpn/peers.md) |
| Отправить кому-то его конфигурацию VPN | [VPN-приглашение](access/vpn-invite.md) |
| Позволить людям входить и самостоятельно получать доступ к VPN | [VPN Portal](access/vpn-portal.md) |
| Разрешать доступ к VPN только в определённые часы | [Планировщик](vpn/scheduler.md) |
| Опубликовать внутреннее веб-приложение за страницей входа | [App Gateway](access/app-gateway.md) |
| Управлять пользователями VPN Portal и App Gateway | [Gatekeeper](access/gatekeeper.md) |
| Входить через Google, Microsoft или другого провайдера | [Gatekeeper: OpenID Connect](access/gatekeeper.md#openid-connect) |
| Управлять тем, куда пиры имеют доступ | [Межсетевой экран](network/firewall.md) и [Шаблоны маршрутизации](vpn/routing-templates.md) |
| Запустить WireGuard на нескольких серверах | [Cluster](system/cluster.md) |
| Автоматизировать | [Обзор API](api/overview.md) и [Справочник API](api/reference.md) |
| Решить проблему | [Устранение неполадок](troubleshooting/common-problems.md) |

## Все страницы {#all-pages}

### Начало работы {#getting-started}

- [Обзор](getting-started/overview.md)
- [Установка](getting-started/installation.md)
- [Первые шаги](getting-started/first-steps.md)
- [Переменные окружения](getting-started/environment-variables.md)
- [Обновление и резервное копирование](getting-started/upgrade-and-backup.md)

### WireGuard

- [Экземпляры](vpn/instances.md)
- [Пиры](vpn/peers.md)
- [Удалённые серверы как пиры](vpn/remote-servers.md)
- [Шаблоны маршрутизации](vpn/routing-templates.md)
- [Планировщик](vpn/scheduler.md)
- [Профили скорости](vpn/speed-profiles.md)
- [История трафика](vpn/traffic-history.md)

### Доступ {#access}

- [Gatekeeper](access/gatekeeper.md)
- [App Gateway](access/app-gateway.md)
- [Безопасность App Gateway](access/app-gateway-security.md)
- [VPN Portal](access/vpn-portal.md)
- [Как пользоваться VPN Portal](access/vpn-portal-user-guide.md)
- [VPN-приглашение](access/vpn-invite.md)

### Сеть {#network}

- [DNS](network/dns.md)
- [Межсетевой экран](network/firewall.md)

### Система {#system}

- [Пользователи и права](system/users.md)
- [Электронная почта](system/email.md)
- [Cluster](system/cluster.md)
- [Консоль](system/console.md)

### API

- [Обзор API](api/overview.md)
- [Справочник API](api/reference.md)

### Устранение неполадок {#troubleshooting}

- [Типичные проблемы](troubleshooting/common-problems.md)
- [Восстановление доступа](troubleshooting/recovery.md)
