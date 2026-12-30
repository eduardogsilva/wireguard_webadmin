---
title: Sicherheit des App Gateway
description: Sitzungsgrenzen, Schutz vor Brute-Force-Angriffen, Scannersperre und aktive Sitzungen.
weight: 30
source_hash: cef7a161b081
---

# Sicherheit des App Gateway

Diese Einstellungen gelten für alle Anwendungen. Eine Anwendung kann auch eigene haben, die die globalen ersetzen.

Die Standardwerte passen für die meisten Installationen.

## Sitzungen {#sessions}

| Einstellung | Standard | Beschreibung |
|---|---|---|
| **Sitzungsdauer** | 12 Stunden | Gerechnet ab der Anmeldung. Danach ist eine neue Anmeldung nötig, auch wenn die Anwendung gerade benutzt wird. |
| **Zeitlimit bei Inaktivität** | Aus | Beendet die Sitzung nach einer Zeit ohne Nutzung: mindestens 10 Minuten, oder `0` zum Ausschalten. |
| **Persistentes Sitzungscookie** |  | Die Anmeldung bleibt bestehen, wenn der Browser geschlossen wird. |

## Schutz vor dem Erraten von Passwörtern {#protection-against-password-guessing}

| Einstellung | Standard | Beschreibung |
|---|---|---|
| **Anmeldelimit (Versuche pro Minute)** | 5 | Zählt alle Versuche, ob richtig oder falsch. |
| **Fehlgeschlagene Versuche pro Stunde und IP** | 20 | Zählt nur falsche Passwörter und Codes. `0` bedeutet kein Limit. |
| **Schwierigkeit des Proof of Work** | Normal | Lässt den Browser vor der Anmeldung eine kleine Rechenaufgabe lösen. |
| **Schwierigkeit nach jedem fehlgeschlagenen Versuch verdoppeln** |  | Bremst eine Adresse, die immer wieder scheitert. Nach 15 Minuten ohne Fehlversuch gilt wieder das normale Tempo. |

Der Proof of Work läuft im Hintergrund, meist während der Eingabe. Es gibt keine Bilderrätsel und nichts geht an Dritte, aber Tausende Passwörter durchzuprobieren wird teuer. Telefone und ältere Computer brauchen länger, vermeiden Sie daher die höchsten Stufen bei öffentlichen Anwendungen.

## Scanner sperren {#block-scanners}

Automatische Scanner suchen nach Dateien, die nie öffentlich sein sollten, etwa `/.env` oder `/wp-admin/`. Ist **IPs sperren, die einen Honeypot-Pfad aufrufen** eingeschaltet, sperrt der Aufruf eines solchen Pfads die Adresse für eine Weile, standardmäßig 60 Minuten.

- Verwenden Sie nur Pfade, die es in Ihrer Anwendung nicht gibt. Wenn Sie eine WordPress-Website veröffentlichen, nehmen Sie `/wp-admin/*` aus der Liste.
- Tragen Sie Ihre eigenen Netzwerke unter **Von der Scanner-Sperre ausgenommene Netzwerke** ein, damit ein Sicherheitstest Sie nicht aussperrt.

Diese Option ist standardmäßig ausgeschaltet.

> [!WARNING]
> Hinter einem CDN oder einem anderen Proxy können sich viele Besucher eine Adresse teilen, und ein einziger Scanner könnte alle aussperren. Lassen Sie in diesem Fall die Scannersperre aus und setzen Sie **Fehlgeschlagene Versuche pro Stunde und IP** auf `0`.

## Aktive Sitzungen {#active-sessions}

Der Tab **Sitzungen** zeigt, wer angemeldet ist. Eine Sitzung gilt als online, wenn sie in den letzten 10 Minuten genutzt wurde. **Sitzung beenden** meldet die Person auf allen Servern des Clusters ab.

Bei OIDC ist die Person möglicherweise noch beim Anbieter angemeldet und kann ihr Konto auswählen und zurückkehren. Um den Zugang wirklich zu entziehen, deaktivieren oder löschen Sie den Eintrag in [Gatekeeper](gatekeeper.md#temporary-access).

## Eingeschränkte IPs {#restricted-ips}

Der Tab **Eingeschränkte IPs** zeigt Adressen, die gesperrt oder gebremst werden, und den Grund dafür. Klicken Sie auf **IP freigeben**, um eine Einschränkung aufzuheben, zum Beispiel wenn jemand aus Ihrem Team das Passwort zu oft falsch eingegeben hat. Die Liste wird alle 30 Sekunden aktualisiert, die Freigabe kann also einen Moment dauern.

IPv6-Adressen werden nach `/64`-Netzwerk zusammengefasst, weil eine Person meist ein ganzes Netzwerk dieser Größe hat.
