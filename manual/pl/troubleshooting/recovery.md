---
title: Odzyskiwanie dostępu
description: Polecenia, które pozwalają wrócić, gdy panel jest niedostępny.
weight: 20
source_hash: a1942d22f3fe
---

# Odzyskiwanie dostępu

Uruchom te polecenia na serwerze. Te, które zmieniają ustawienia, najpierw pokazują, co zrobią, i proszą o potwierdzenie.

## Utracone hasło administratora {#lost-administrator-password}

```bash
docker exec -it wireguard-webadmin python manage.py changepassword admin
```

Zastąp `admin` swoją nazwą użytkownika. Jeśli jej nie pamiętasz, wyświetl użytkowników:

```bash
docker exec -it wireguard-webadmin python manage.py shell -c "from django.contrib.auth.models import User; print(list(User.objects.values_list('username', flat=True)))"
```

## App Gateway blokuje panel {#the-app-gateway-blocks-the-panel}

Jeśli zasada nie pozwala otworzyć panelu, ustaw go ponownie jako publiczny:

```bash
docker exec -it wireguard-webadmin python manage.py disable_webadmin_gateway_auth
```

Panel nadal chroni jego własne logowanie.

## Twój adres jest zablokowany {#your-address-is-blocked}

Jeśli panel jest chroniony, a Twój adres został zablokowany po nieudanych logowaniach lub przez ochronę przed skanerami, przywróć domyślne ustawienia bezpieczeństwa i usuń blokady:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_security_policy
```

```bash
docker restart wireguard-webadmin-auth-gateway
```

Jeśli panel używa ustawień globalnych, ich przywrócenie dotyczy też innych aplikacji, które z nich korzystają. Polecenie najpierw je wyświetla.

## Certyfikat panelu nie działa {#the-certificate-of-the-panel-does-not-work}

Wybierz inny typ certyfikatu dla panelu, na przykład z podpisem własnym:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_certificate
```

## Weryfikacja przeglądarki nie działa {#browser-verification-does-not-work}

To polecenie wyłącza weryfikację na stronach logowania panelu, VPN Portal i zaproszenia VPN:

```bash
docker exec -it wireguard-webadmin python manage.py disable_browser_verification
```

Przed zalogowaniem odśwież stronę logowania. Hasła nadal są wymagane. Weryfikacja wraca po restarcie kontenera lub po uruchomieniu tego samego polecenia z `--enable`.

Normalnie nie powinno to być potrzebne. Weryfikacja działa w całości w przeglądarce i na Twoim serwerze i niczego nie wysyła do innych usług. Jeśli u Ciebie zawodzi, [zgłoś to](https://github.com/eduardogsilva/wireguard_webadmin/issues).
