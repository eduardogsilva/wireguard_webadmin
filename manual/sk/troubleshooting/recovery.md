---
title: Obnovenie prístupu
description: Príkazy, ktorými sa dostanete späť, keď je panel nedostupný.
weight: 20
source_hash: a1942d22f3fe
---

# Obnovenie prístupu

Tieto príkazy spúšťajte na serveri. Tie, ktoré menia nastavenia, najprv ukážu, čo urobia, a požiadajú o potvrdenie.

## Stratené heslo administrátora {#lost-administrator-password}

```bash
docker exec -it wireguard-webadmin python manage.py changepassword admin
```

Nahraďte `admin` svojím používateľským menom. Ak si ho nepamätáte, zobrazte používateľov:

```bash
docker exec -it wireguard-webadmin python manage.py shell -c "from django.contrib.auth.models import User; print(list(User.objects.values_list('username', flat=True)))"
```

## App Gateway blokuje panel {#the-app-gateway-blocks-the-panel}

Ak vám politika bráni otvoriť panel, nastavte ho znova ako verejný:

```bash
docker exec -it wireguard-webadmin python manage.py disable_webadmin_gateway_auth
```

Panel naďalej chráni jeho vlastné prihlásenie.

## Vaša adresa je zablokovaná {#your-address-is-blocked}

Ak je panel chránený a vaša adresa bola zablokovaná po neúspešných prihláseniach alebo ochranou proti skenerom, obnovte predvolené bezpečnostné nastavenia a zrušte blokovania:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_security_policy
```

```bash
docker restart wireguard-webadmin-auth-gateway
```

Ak panel používa globálne nastavenia, ich obnovenie ovplyvní aj ostatné aplikácie, ktoré ich používajú. Príkaz ich najprv zobrazí.

## Certifikát panela nefunguje {#the-certificate-of-the-panel-does-not-work}

Vyberte pre panel iný typ certifikátu, napríklad s vlastným podpisom:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_certificate
```

## Overenie prehliadača nefunguje {#browser-verification-does-not-work}

Tento príkaz vypne overenie na prihlasovacích stránkach panela, VPN Portal a VPN pozvánky:

```bash
docker exec -it wireguard-webadmin python manage.py disable_browser_verification
```

Pred prihlásením obnovte prihlasovaciu stránku. Heslá sú stále potrebné. Overenie sa vráti po reštarte kontajnera alebo po spustení toho istého príkazu s `--enable`.

Bežne by ste to nemali potrebovať. Overenie prebieha celé v prehliadači a na vašom serveri a nič neposiela iným službám. Ak vám zlyháva, [nahláste to](https://github.com/eduardogsilva/wireguard_webadmin/issues).
