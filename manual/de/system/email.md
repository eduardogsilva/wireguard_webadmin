---
title: E-Mail
description: Einen SMTP-Server anbinden, um Einladungen und Anmeldecodes zu verschicken.
weight: 20
source_hash: 112a5c2588b3
---

# E-Mail

WireGuard WebAdmin verschickt E-Mails über Ihren eigenen SMTP-Server. Er wird gebraucht für:

- [VPN-Einladungen](../access/vpn-invite.md) per E-Mail;
- Anmeldungen mit **E‑Mail-Code** im App Gateway und im VPN Portal.

## Ersteinrichtung {#set-it-up}

Administratoren finden diese Einstellungen unter **E‑Mail**.

| Feld | Beschreibung |
|---|---|
| **Host**, **Port** | Die Adresse des SMTP-Servers. Port 587 ist mit TLS üblich, 465 mit SSL. |
| **Verschlüsselung** | TLS, SSL oder keine. |
| **Benutzername**, **Passwort** | Das Konto, das die Nachrichten verschickt. |
| **Absenderadresse** | Der Absender, den die Empfänger sehen. Viele Anbieter verlangen, dass er zum Konto passt. |
| **Aktiviert** | Schaltet den E-Mail-Versand ein. |

Um die Einstellungen zu testen, schicken Sie sich selbst eine [VPN-Einladung](../access/vpn-invite.md).

> [!IMPORTANT]
> Verwenden Sie ein eigenes Konto nur für diesen Zweck, mit einem App-Passwort, falls Ihr Anbieter das unterstützt. Für den E-Mail-Code bewahrt das App Gateway eine Kopie des Passworts auf, auch auf Cluster-Workern, die Anwendungen veröffentlichen.

## Nachrichten werden nicht verschickt {#messages-are-not-sent}

- Viele Cloud-Anbieter sperren ausgehende SMTP-Ports, oft 25 und manchmal 465 und 587. Bitten Sie sie, den Port zu öffnen, oder verwenden Sie eine Alternative Ihres E-Mail-Dienstes, zum Beispiel 2525.
- Klappt die Verbindung, aber die Nachrichten kommen nicht an, sehen Sie im Spam-Ordner nach und prüfen Sie die SPF- und DKIM-Einträge Ihrer Domain.
