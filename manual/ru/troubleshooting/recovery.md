---
title: Восстановление доступа
description: Команды, которые помогут вернуться, если панель недоступна.
weight: 20
source_hash: a1942d22f3fe
---

# Восстановление доступа

Выполняйте эти команды на сервере. Те, что меняют настройки, сначала показывают, что сделают, и просят подтверждения.

## Утерян пароль администратора {#lost-administrator-password}

```bash
docker exec -it wireguard-webadmin python manage.py changepassword admin
```

Замените `admin` своим именем пользователя. Если вы его не помните, выведите список пользователей:

```bash
docker exec -it wireguard-webadmin python manage.py shell -c "from django.contrib.auth.models import User; print(list(User.objects.values_list('username', flat=True)))"
```

## App Gateway блокирует панель {#the-app-gateway-blocks-the-panel}

Если политика не даёт вам открыть панель, снова сделайте её публичной:

```bash
docker exec -it wireguard-webadmin python manage.py disable_webadmin_gateway_auth
```

Собственный вход панели по-прежнему её защищает.

## Ваш адрес заблокирован {#your-address-is-blocked}

Если панель защищена, а ваш адрес заблокирован после неудачных попыток входа или защитой от сканеров, верните настройки безопасности по умолчанию и снимите блокировки:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_security_policy
```

```bash
docker restart wireguard-webadmin-auth-gateway
```

Если панель использует общие настройки, их сброс затронет и другие приложения, которые ими пользуются. Команда сначала перечислит их.

## Сертификат панели не работает {#the-certificate-of-the-panel-does-not-work}

Выберите для панели другой тип сертификата, например самоподписанный:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_certificate
```

## Проверка браузера не работает {#browser-verification-does-not-work}

Эта команда отключает проверку на страницах входа панели, VPN Portal и VPN-приглашения:

```bash
docker exec -it wireguard-webadmin python manage.py disable_browser_verification
```

Перед входом обновите страницу. Пароли по-прежнему нужны. Проверка вернётся при перезапуске контейнера или после запуска той же команды с `--enable`.

Обычно это не требуется. Проверка полностью выполняется в браузере и на вашем сервере и ничего не отправляет другим службам. Если у вас она не работает, [сообщите об этом](https://github.com/eduardogsilva/wireguard_webadmin/issues).
