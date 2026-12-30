---
title: Zugang wiederherstellen
description: Befehle, mit denen Sie zurückkommen, wenn das Panel nicht erreichbar ist.
weight: 20
source_hash: a1942d22f3fe
---

# Zugang wiederherstellen

Führen Sie diese Befehle auf dem Server aus. Befehle, die Einstellungen ändern, zeigen vorher, was sie tun, und fragen nach einer Bestätigung.

## Administratorpasswort verloren {#lost-administrator-password}

```bash
docker exec -it wireguard-webadmin python manage.py changepassword admin
```

Ersetzen Sie `admin` durch Ihren Benutzernamen. Wenn Sie ihn nicht mehr wissen, listen Sie die Benutzer auf:

```bash
docker exec -it wireguard-webadmin python manage.py shell -c "from django.contrib.auth.models import User; print(list(User.objects.values_list('username', flat=True)))"
```

## Das App Gateway sperrt das Panel {#the-app-gateway-blocks-the-panel}

Wenn eine Richtlinie Sie am Öffnen des Panels hindert, machen Sie es wieder öffentlich:

```bash
docker exec -it wireguard-webadmin python manage.py disable_webadmin_gateway_auth
```

Die eigene Anmeldung des Panels schützt es weiterhin.

## Ihre Adresse ist gesperrt {#your-address-is-blocked}

Ist das Panel geschützt und wurde Ihre Adresse nach fehlgeschlagenen Anmeldungen oder durch den Schutz vor Scannern gesperrt, stellen Sie die Standard-Sicherheitseinstellungen wieder her und heben Sie die Sperren auf:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_security_policy
```

```bash
docker restart wireguard-webadmin-auth-gateway
```

Verwendet das Panel die globalen Einstellungen, wirkt sich das Zurücksetzen auch auf die anderen Anwendungen aus, die sie nutzen. Der Befehl listet sie vorher auf.

## Das Zertifikat des Panels funktioniert nicht {#the-certificate-of-the-panel-does-not-work}

Wählen Sie eine andere Zertifikatsart für das Panel, zum Beispiel selbstsigniert:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_certificate
```

## Die Browserprüfung funktioniert nicht {#browser-verification-does-not-work}

Dies schaltet die Prüfung auf den Anmeldeseiten des Panels, des VPN Portal und der VPN-Einladung aus:

```bash
docker exec -it wireguard-webadmin python manage.py disable_browser_verification
```

Laden Sie die Anmeldeseite neu, bevor Sie sich anmelden. Passwörter sind weiterhin nötig. Die Prüfung ist wieder aktiv, wenn der Container neu startet oder Sie denselben Befehl mit `--enable` ausführen.

Normalerweise sollten Sie das nicht brauchen. Die Prüfung läuft vollständig im Browser und auf Ihrem Server und schickt nichts an andere Dienste. Schlägt sie bei Ihnen fehl, [melden Sie es bitte](https://github.com/eduardogsilva/wireguard_webadmin/issues).
