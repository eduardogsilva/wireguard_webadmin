---
title: VPN-Einladung
description: Schicken Sie jemandem einen befristeten Link zu seiner VPN-Konfiguration.
weight: 60
source_hash: 7465ffd7f4bc
---

# VPN-Einladung

Eine VPN-Einladung ist ein befristeter Link zur Konfiguration eines Peers. Die Person öffnet ihn, gibt ein Passwort ein und erhält den QR-Code, die Konfigurationsdatei und Links zum Herunterladen von WireGuard.

Verwenden Sie sie, um eine einzelne Konfiguration zu übergeben. Wenn Personen regelmäßig zurückkommen müssen, ist das [VPN Portal](vpn-portal.md) die bessere Wahl.

## Ersteinrichtung {#set-it-up}

Das erledigt ein Administrator einmalig unter **VPN‑Einladung**.

| Einstellung | Beschreibung |
|---|---|
| **Einladungs‑URL** | Die öffentliche Adresse der Einladungen. Sie muss HTTPS verwenden und auf `/invite/` enden, zum Beispiel `https://vpn.example.com/invite/`. |
| **Erforderliche Benutzerstufe** | Die niedrigste Benutzerstufe, die Einladungen erstellen darf. |
| **Ablauf (Minuten)** | Wie lange eine Einladung gilt, von 1 Minute bis 24 Stunden. Der Standard sind 30 Minuten. |
| **Zufallspasswort** | Erstellt für jede Einladung ein eigenes Passwort. Empfohlen. Wenn Sie dies ausschalten, verwenden alle Einladungen das **Standardpasswort**. |

Sie können auch den Text der Webseite, die Download-Schaltflächen und die Nachrichten für E-Mail, WhatsApp und SMS ändern. In den Nachrichten wird `{invite_url}` zum Link und ist erforderlich, `{expire_minutes}` wird zur Gültigkeitsdauer.

Um Einladungen per E-Mail zu verschicken, schalten Sie hier **E‑Mail aktiviert** ein und füllen Sie die [E-Mail-Einstellungen](../system/email.md) aus.

## Eine Einladung verschicken {#send-an-invite}

1. Öffnen Sie unter **Peers** die Vorschau des Peers und klicken Sie auf **VPN‑Einladung**.
2. Geben Sie eine E-Mail-Adresse oder Telefonnummer ein und wählen Sie den Versandweg, oder kopieren Sie den Text.
3. Übermitteln Sie das Passwort auf einem anderen Weg, zum Beispiel am Telefon.

Das Passwort steht nicht in der Nachricht. Wer den Link abfängt, kann die Konfiguration trotzdem nicht öffnen.

Die Einladung lässt sich bis zum Ablauf beliebig oft öffnen. Vorher können Sie sie erneuern oder löschen. Das Löschen einer Einladung wirkt sich nicht auf den Peer aus: Wurde die Konfiguration bereits heruntergeladen, funktioniert sie weiter.
