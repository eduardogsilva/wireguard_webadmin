---
title: Recuperare l'accesso
description: Comandi per rientrare quando il pannello è irraggiungibile.
weight: 20
source_hash: a1942d22f3fe
---

# Recuperare l'accesso

Esegui questi comandi sul server. Quelli che cambiano le impostazioni mostrano cosa faranno e chiedono conferma.

## Password di amministratore persa {#lost-administrator-password}

```bash
docker exec -it wireguard-webadmin python manage.py changepassword admin
```

Sostituisci `admin` con il tuo nome utente. Se non lo ricordi, elenca gli utenti:

```bash
docker exec -it wireguard-webadmin python manage.py shell -c "from django.contrib.auth.models import User; print(list(User.objects.values_list('username', flat=True)))"
```

## L'App Gateway blocca il pannello {#the-app-gateway-blocks-the-panel}

Se una policy ti impedisce di aprire il pannello, rendilo di nuovo pubblico:

```bash
docker exec -it wireguard-webadmin python manage.py disable_webadmin_gateway_auth
```

Il login del pannello continua a proteggerlo.

## Il tuo indirizzo è bloccato {#your-address-is-blocked}

Se il pannello è protetto e il tuo indirizzo è stato bloccato dopo login falliti o dalla protezione contro gli scanner, ripristina le impostazioni di sicurezza predefinite e cancella i blocchi:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_security_policy
```

```bash
docker restart wireguard-webadmin-auth-gateway
```

Se il pannello usa le impostazioni globali, ripristinarle ha effetto anche sulle altre applicazioni che le usano. Il comando prima le elenca.

## Il certificato del pannello non funziona {#the-certificate-of-the-panel-does-not-work}

Scegli un altro tipo di certificato per il pannello, come quello autofirmato:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_certificate
```

## La verifica del browser non funziona {#browser-verification-does-not-work}

Questo disattiva la verifica nelle pagine di login del pannello, del VPN Portal e dell'invito VPN:

```bash
docker exec -it wireguard-webadmin python manage.py disable_browser_verification
```

Ricarica la pagina di login prima di accedere. Le password restano obbligatorie. La verifica torna attiva quando il container si riavvia, o quando esegui lo stesso comando con `--enable`.

Normalmente non dovresti averne bisogno. La verifica si svolge interamente nel browser e sul tuo server, e non invia nulla ad altri servizi. Se con te non funziona, [segnalalo](https://github.com/eduardogsilva/wireguard_webadmin/issues).
