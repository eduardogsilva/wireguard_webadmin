---
title: Weer toegang krijgen
description: Opdrachten om terug te komen als het paneel onbereikbaar is.
weight: 20
source_hash: a1942d22f3fe
---

# Weer toegang krijgen

Voer deze opdrachten uit op de server. Opdrachten die instellingen wijzigen, laten eerst zien wat ze gaan doen en vragen om bevestiging.

## Beheerderswachtwoord kwijt {#lost-administrator-password}

```bash
docker exec -it wireguard-webadmin python manage.py changepassword admin
```

Vervang `admin` door je gebruikersnaam. Weet je die niet meer, toon dan de gebruikers:

```bash
docker exec -it wireguard-webadmin python manage.py shell -c "from django.contrib.auth.models import User; print(list(User.objects.values_list('username', flat=True)))"
```

## De App Gateway blokkeert het paneel {#the-app-gateway-blocks-the-panel}

Kun je het paneel door een beleid niet openen, maak het dan weer openbaar:

```bash
docker exec -it wireguard-webadmin python manage.py disable_webadmin_gateway_auth
```

De eigen login van het paneel blijft het beschermen.

## Je adres is geblokkeerd {#your-address-is-blocked}

Is het paneel beschermd en is je adres geblokkeerd na mislukte logins of door de bescherming tegen scanners, herstel dan de standaardinstellingen voor beveiliging en hef de blokkades op:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_security_policy
```

```bash
docker restart wireguard-webadmin-auth-gateway
```

Gebruikt het paneel de algemene instellingen, dan heeft het herstellen ook gevolgen voor de andere applicaties die ze gebruiken. De opdracht toont die eerst.

## Het certificaat van het paneel werkt niet {#the-certificate-of-the-panel-does-not-work}

Kies een ander certificaattype voor het paneel, zoals zelfondertekend:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_certificate
```

## De browserverificatie werkt niet {#browser-verification-does-not-work}

Hiermee zet je de verificatie uit op de loginpagina's van het paneel, het VPN Portal en de VPN-uitnodiging:

```bash
docker exec -it wireguard-webadmin python manage.py disable_browser_verification
```

Herlaad de loginpagina voordat je inlogt. Wachtwoorden blijven nodig. De verificatie komt terug als de container herstart, of als je dezelfde opdracht met `--enable` uitvoert.

Normaal heb je dit niet nodig. De verificatie draait volledig in de browser en op je server en stuurt niets naar andere diensten. Werkt ze bij jou niet, [meld het dan](https://github.com/eduardogsilva/wireguard_webadmin/issues).
