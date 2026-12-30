---
title: Das VPN Portal nutzen
description: So verbinden Sie Ihr Telefon oder Ihren Computer. Geben Sie diese Seite an Ihre Benutzer weiter.
weight: 50
source_hash: d3b80a10f89a
---

# Das VPN Portal nutzen

Diese Anleitung richtet sich an Personen, die das VPN nutzen. Sie brauchen die Adresse Ihres Portals, die Sie von Ihrem Administrator bekommen. Sie sieht etwa so aus: `https://vpn.example.com/portal/staff/`.

## Beim ersten Mal {#the-first-time}

1. Installieren Sie die [WireGuard-App](https://www.wireguard.com/install/) auf dem Gerät, das Sie verbinden möchten.
2. Öffnen Sie die Adresse des Portals und melden Sie sich an.
3. Klicken Sie auf **Gerät hinzufügen** und vergeben Sie einen Namen, zum Beispiel *Arbeitslaptop*. Wenn Sie **Wartet auf Genehmigung** sehen, kommen Sie wieder, sobald ein Administrator das Gerät genehmigt hat.
4. Öffnen Sie **QR-Code und Konfigurationsdatei**:
   - Bei einem **Telefon** öffnen Sie das Portal auf einem anderen Bildschirm und scannen den QR-Code mit der WireGuard-App.
   - Bei einem **Computer** laden Sie die Datei herunter und importieren sie in die WireGuard-App.
5. Schalten Sie den Tunnel in der WireGuard-App ein.

> [!IMPORTANT]
> Die Konfiguration ist persönlich. Schicken Sie sie niemandem und verwenden Sie sie nicht auf einem zweiten Gerät. Fügen Sie jedes Gerät einzeln hinzu.

## Beim nächsten Mal {#the-next-times}

Ihr Zugang läuft nach einiger Zeit ab. Das Portal zeigt, wann. So erhalten Sie ihn zurück:

1. Öffnen Sie das Portal und melden Sie sich an.
2. Klicken Sie bei Ihrem Gerät auf **Zugriff aktivieren**.
3. Schalten Sie den Tunnel in der WireGuard-App ein. War er bereits an, schalten Sie ihn aus und wieder ein.

Sie behalten dieselbe Konfiguration, außer das Portal weist darauf hin, dass jedes Mal eine neue erzeugt wird.

## Was die Schaltflächen tun {#what-the-buttons-do}

| Schaltfläche | Wirkung |
|---|---|
| **Zugriff aktivieren** | Erlaubt Ihrem Gerät, sich zu verbinden. Den Tunnel schalten Sie weiterhin in der WireGuard-App ein. |
| **Verlängern** | Verlängert Ihren Zugang, ohne die Verbindung zu unterbrechen. |
| **Zugriff beenden** | Ihr Gerät kann sich nicht mehr verbinden, bis Sie den Zugang erneut aktivieren. |
| **Neue Konfiguration erzeugen** | Ersetzt die Konfiguration. Die alte funktioniert dann nicht mehr, installieren Sie also die neue. Verwenden Sie dies, wenn Sie die Datei verloren haben oder jemand anderes sie gesehen hat. |
| **Entfernen** | Löscht das Gerät aus Ihrem Konto. |

Je nachdem, wie Ihr Administrator das Portal eingerichtet hat, sehen Sie vielleicht nicht alle.

## Etwas funktioniert nicht {#something-is-not-working}

**Der Tunnel ist an, aber nichts lädt.**
Wahrscheinlich ist Ihr Zugang abgelaufen. Melden Sie sich im Portal an, aktivieren Sie ihn und schalten Sie den Tunnel aus und wieder ein.

**Ich bekomme den E-Mail-Code nicht.**
Sehen Sie im Spam-Ordner nach und prüfen Sie, ob die Adresse richtig geschrieben ist. Kommt der Code weiterhin nicht an, fragen Sie Ihren Administrator, ob Ihre Adresse erlaubt ist.

**Ich kann kein weiteres Gerät hinzufügen.**
Sie haben das Limit erreicht. Entfernen Sie ein Gerät, das Sie nicht mehr verwenden, oder fragen Sie Ihren Administrator.

**Das Portal meldet, dass der Zugang nicht verfügbar ist.**
Der Zugang ist möglicherweise nur zu bestimmten Zeiten erlaubt. Gibt es einen Zeitplan, zeigt die Seite, wann er wieder öffnet.
