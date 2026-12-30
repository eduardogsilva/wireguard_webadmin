---
title: Обновление и резервное копирование
description: Поддерживайте WireGuard WebAdmin в актуальном состоянии, а данные — в безопасности.
weight: 50
source_hash: ef12055300de
---

# Обновление и резервное копирование

## Создание резервной копии {#back-up}

Выполните эти команды в каталоге установки. Сначала остановите контейнеры, чтобы база данных не копировалась во время записи:

```bash
docker compose down
mkdir -p backup
tar czf backup/wireguard-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data .
tar czf backup/rrd-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data .
cp .env docker-compose.yml backup/
docker compose up -d
```

Первый архив содержит базу данных и конфигурацию WireGuard. Второй — историю трафика.

Имена томов начинаются с имени каталога установки. Если ваш называется не `wireguard_webadmin`, найдите нужные имена командой `docker volume ls`.

> [!IMPORTANT]
> Резервная копия содержит закрытые ключи и пароли. Храните её в надёжном месте и держите одну копию вне сервера.

> [!CAUTION]
> Никогда не выполняйте `docker compose down -v`. Параметр `-v` удаляет тома, а вместе с ними все ваши данные.

## Обновление {#upgrade}

Панель проверяет наличие новых версий и показывает внизу страницы уведомление с описанием выпуска.

1. [Сделайте резервную копию](#back-up) данных.
2. Скачайте файл Compose заново, потому что новые версии могут его менять:

   ```bash
   mv docker-compose.yml docker-compose.yml.old
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

   Используйте `docker-compose-no-caddy.yml`, если вы устанавливали именно его. Если вы меняли старый файл, например порты, внесите те же изменения в новый.

3. Скачайте новые образы и запустите их:

   ```bash
   docker compose pull
   docker compose up -d
   ```

4. Следите за журналом, пока панель не запустится:

   ```bash
   docker compose logs -f wireguard-webadmin
   ```

Если у вас есть [кластер](../system/cluster.md#update-the-workers), сначала обновите основной сервер, а сразу после него воркеры. Устаревшие воркеры перестают обслуживать клиентов, пока их не обновят.

> [!WARNING]
> Возврат к более старой версии не поддерживается. Чтобы отменить обновление, восстановите резервную копию, сделанную до него.

## Восстановление {#restore}

1. Остановите контейнеры командой `docker compose down`.
2. Очистите каталоги томов и распакуйте каждый архив в свой:

   ```bash
   tar xzf backup/wireguard-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data
   tar xzf backup/rrd-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data
   ```

3. Запустите контейнеры командой `docker compose up -d`.

На новом сервере установите ту же версию и запустите её один раз, чтобы появились тома, а затем выполните шаги выше.
