---
title: Häufige Probleme
description: Ursachen und Lösungen der häufigsten Probleme.
weight: 10
source_hash: ad62e41fecb1
---

# Häufige Probleme

## Wo Sie zuerst nachsehen {#where-to-look-first}

```bash
docker compose ps
docker compose logs --tail 100 wireguard-webadmin
```

Weitere Dienste, die Sie eventuell prüfen müssen, sind `wireguard-webadmin-caddy` für HTTPS und veröffentlichte Anwendungen, `wireguard-webadmin-auth-gateway` für Anmeldungen, `wireguard-webadmin-dns` und `wireguard-webadmin-cron`.

## Das Panel {#the-panel}

### CSRF-Fehler bei der Anmeldung {#csrf-error-when-signing-in}

`SERVER_ADDRESS` stimmt nicht mit der Adresse im Browser überein. Korrigieren Sie den Wert in der Datei `.env` oder tragen Sie die Adresse in `EXTRA_ALLOWED_HOSTS` ein, mit Port, wenn es nicht 443 ist. Führen Sie dann `docker compose up -d` aus.

Wenn Sie einen eigenen Reverse Proxy verwenden, prüfen Sie, ob er den ursprünglichen `Host`-Header weitergibt.

### Der Browser warnt vor dem Zertifikat {#the-browser-warns-about-the-certificate}

Das vertrauenswürdige Zertifikat wurde nicht ausgestellt. Prüfen Sie, ob:

- die Domain auf diesen Server zeigt;
- Port 80 oder 443 aus dem Internet erreichbar ist;
- kein anderes Programm auf dem Server diese Ports belegt.

Der Grund steht im Protokoll:

```bash
docker compose logs --tail 100 wireguard-webadmin-caddy
```

### "Please upgrade your docker compose file"

Die Container sind neuer als Ihre Compose-Datei. Laden Sie sie erneut herunter, wie unter [Aktualisieren](../getting-started/upgrade-and-backup.md#upgrade) beschrieben.

### "Ihr Browser konnte nicht geprüft werden" {#we-could-not-verify-your-browser}

Vor einer Anmeldung löst Ihr Browser eine kleine Rechenaufgabe, die das Erraten von Passwörtern verlangsamt. Laden Sie die Seite neu und versuchen Sie es noch einmal, mit eingeschaltetem JavaScript und ohne Erweiterungen, die auf dieser Adresse Skripte blockieren.

Schlägt es weiterhin fehl, öffnen Sie die Details der Prüfung unter der Anmeldeschaltfläche und klicken Sie auf **Details kopieren**. Fügen Sie sie bei, wenn Sie [das Problem melden](https://github.com/eduardogsilva/wireguard_webadmin/issues). In der Zwischenzeit können Sie [die Prüfung ausschalten](recovery.md#browser-verification-does-not-work).

## WireGuard-Verbindungen {#wireguard-connections}

### Der Client verbindet sich nicht {#the-client-does-not-connect}

Wenn der Peer nie einen Handshake zeigt:

1. Prüfen Sie, ob der UDP-Port der Instanz in der Firewall des Servers und in der Ihres Cloud-Anbieters offen ist.
2. Prüfen Sie, ob der Port in dem Bereich liegt, den die Compose-Datei veröffentlicht.
3. Prüfen Sie den **Endpoint** in der Konfiguration des Clients. Es muss eine öffentliche Adresse Ihres Servers sein.
4. Prüfen Sie, ob der Peer gesperrt ist, außerhalb seines Zeitplans liegt oder auf eine Sitzung des VPN Portal wartet.
5. Achten Sie auf den Hinweis **Aktualisierung erforderlich**. Vielleicht wurde der Peer oder die Instanz noch nicht angewendet.
6. Installieren Sie die Konfiguration neu, falls sich die Schlüssel geändert haben.

Manche Netzwerke sperren UDP. Ein Versuch über ein anderes Netzwerk, etwa mobile Daten, klärt das schnell.

### Der Client ist verbunden, hat aber kein Internet {#the-client-connects-but-has-no-internet-access}

1. Öffnen Sie eine Adresse über ihre Nummer, zum Beispiel `https://1.1.1.1`. Öffnet sie sich, liegt es am DNS: Prüfen Sie die DNS-Server der Instanz und den [DNS-Dienst](../network/dns.md).
2. Öffnet sie sich nicht, prüfen Sie die [Firewall](../network/firewall.md). Die Masquerade-Regel und die Regel, die dem VPN den Zugang zum WAN erlaubt, müssen vorhanden sein, und **WAN‑Interface** muss stimmen. **Firewall auf Standard zurücksetzen** stellt sie wieder her, löscht aber auch Ihre eigenen Regeln.
3. Prüfen Sie, ob die Routen des Clients das Internet einschließen. Mit eigenen Routen laufen nur diese Netzwerke über das VPN.

### Manche Seiten öffnen sich, andere laden endlos {#some-sites-open-and-others-do-not-load}

Das ist meist ein MTU-Problem. Setzen Sie `WIREGUARD_MTU` auf einen kleineren Wert, zum Beispiel `1380` oder `1280`, und [installieren Sie die Konfiguration](../getting-started/environment-variables.md#general) auf dem Client neu.

### Zwei Geräte trennen sich ständig gegenseitig {#two-devices-keep-disconnecting-each-other}

Sie verwenden dieselbe Konfiguration. Erstellen Sie für jedes Gerät einen eigenen Peer.

### Ein Peer erreicht ein Netzwerk hinter einem anderen Peer nicht {#a-peer-cannot-reach-a-network-behind-another-peer}

Prüfen Sie der Reihe nach:

1. Der Peer, der zum Netzwerk führt, hat es in seinen erlaubten IPs auf dem Server.
2. Der andere Peer hat eine Route dorthin und die aktuelle Konfiguration installiert.
3. Das Gerät am Ziel leitet Datenverkehr weiter und weiß, wie es dem VPN-Netzwerk antwortet.
4. Keine Firewall-Regel und keine durchgesetzte Routenrichtlinie blockiert es.

## Veröffentlichte Anwendungen {#published-applications}

### Zugriff verweigert direkt nach dem Veröffentlichen {#access-denied-right-after-publishing}

Die Anwendung hat keine Standardrichtlinie. [Erstellen Sie eine und wählen Sie sie aus](../access/app-gateway.md#access-policies).

### Fehler 502 {#502-error}

Der Server erreicht die Anwendung nicht. Prüfen Sie die Adresse des Upstreams und pingen Sie sie über die [Konsole](../system/console.md) an. Nutzt die Anwendung HTTPS mit einem eigenen Zertifikat, schalten Sie **Ungültiges/selbstsigniertes Zertifikat zulassen** ein.

### Die Anmeldung weist alle ab {#the-login-refuses-everyone}

Prüfen Sie bei OIDC oder E-Mail-Code, ob **Zulässige E-Mails und Domänen** die richtigen Einträge für *diese* Methode enthält und ob sie aktiv sind. Prüfen Sie beim lokalen Passwort, ob der Benutzer zu einer Gruppe gehört, die die Richtlinie zulässt.

### Der Anbieter meldet eine ungültige Weiterleitungsadresse {#the-provider-reports-an-invalid-redirect-address}

Registrieren Sie beim Anbieter die genaue Adresse, einschließlich `https://` und Pfad. Jeder veröffentlichte Hostname braucht eine eigene. Siehe [OpenID Connect](../access/gatekeeper.md#openid-connect).

### Zu viele Fehlversuche {#too-many-failed-attempts}

Die Adresse wurde für eine Weile gesperrt. Ein Administrator kann sie unter **App Gateway > Eingeschränkte IPs** freigeben.

## E-Mail {#email}

### Codes oder Einladungen kommen nicht an {#codes-or-invites-do-not-arrive}

Siehe [Nachrichten werden nicht verschickt](../system/email.md#messages-are-not-sent).

## Ein Problem melden {#report-a-problem}

Öffnen Sie ein Issue auf [GitHub](https://github.com/eduardogsilva/wireguard_webadmin/issues) mit Ihrer Version, die in der Fußzeile des Panels steht, und beschreiben Sie, was Sie erwartet haben und was passiert ist. Entfernen Sie Schlüssel, Tokens und Adressen aus beigefügten Protokollen.
