---
title: Установка
description: Установка WireGuard WebAdmin с помощью Docker Compose.
weight: 20
source_hash: d157f6bf3d1d
---

# Установка

WireGuard WebAdmin работает на Docker. На выбор есть два файла Compose:

| Файл Compose | Когда использовать |
|---|---|
| `docker-compose-caddy.yml` (рекомендуется) | Нужен готовый HTTPS и такие возможности, как App Gateway |
| `docker-compose-no-caddy.yml` | У вас уже есть обратный прокси, который отвечает за HTTPS |

## Требования {#requirements}

- Сервер Linux с Docker и Docker Compose. Ядро должно поддерживать WireGuard, как в современных дистрибутивах.
- Доменное имя, указывающее на сервер, например `vpn.example.com`.
- Эти порты, открытые в межсетевом экране сервера и у вашего облачного провайдера:

| Порт | Для чего |
|---|---|
| 80 и 443 TCP | Панель и опубликованные приложения (с Caddy) |
| 51820-51839 UDP | Экземпляры WireGuard |
| 8080-8089 TCP | [Перенаправление портов](../network/firewall.md#port-forwarding), только если вы им пользуетесь |

Диапазоны для WireGuard и перенаправления портов заданы в файле Compose. Если нужны другие, измените в нём раздел `ports`.

## Установка с Caddy {#install-with-caddy}

1. Создайте каталог и скачайте файл Compose:

   ```bash
   mkdir wireguard_webadmin && cd wireguard_webadmin
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

2. В том же каталоге создайте файл с именем `.env`:

   ```env
   SERVER_ADDRESS=vpn.example.com
   DEBUG_MODE=False
   TIMEZONE=America/New_York
   ```

   `SERVER_ADDRESS` должен точно совпадать с адресом, который вы будете вводить в браузере, без `https://`. Остальные настройки описаны на странице [Переменные окружения](environment-variables.md).

3. Запустите контейнеры:

   ```bash
   docker compose up -d
   ```

4. Откройте `https://vpn.example.com` и создайте первого администратора.

> [!WARNING]
> Пока первой учётной записи нет, создать её может любой, кто откроет панель. Сделайте это сразу после запуска контейнеров.

Caddy сам запрашивает сертификат. Для этого домен должен указывать на сервер, а порт 80 или 443 должен быть доступен из интернета. Если сертификат ещё не готов, подождите минуту и обновите страницу.

## Установка без Caddy {#install-without-caddy}

Выполните те же шаги с другим файлом:

```bash
wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-no-caddy.yml
```

Панель в этом случае слушает `127.0.0.1:8000`, поэтому доступна только с самого сервера. Направьте на этот адрес свой обратный прокси и настройте его так, чтобы он:

- отдавал панель по HTTPS;
- передавал исходный заголовок `Host`;
- отправлял адрес посетителя в `X-Forwarded-For`.

App Gateway в этом варианте недоступен. VPN Portal и VPN-приглашения по-прежнему работают через ваш собственный прокси.

## Следующий шаг {#next-step}

Перейдите к странице [Первые шаги](first-steps.md), чтобы подключить первое устройство.
