---
title: Gatekeeper
description: Legen Sie fest, wer sich bei Ihren Anwendungen und im VPN Portal anmelden darf, und wie.
weight: 10
source_hash: d17877532fa8
---

# Gatekeeper

Gatekeeper enthält die Konten und Anmeldemethoden, die das [App Gateway](app-gateway.md) und das [VPN Portal](vpn-portal.md) verwenden. Richten Sie sie hier einmal ein und wählen Sie sie dort aus, wo Sie sie brauchen.

Gatekeeper-Konten geben keinen Zugang zum Panel. Diese werden in der [Benutzerverwaltung](../system/users.md) verwaltet.

## Authentifizierungsmethoden {#authentication-methods}

| Methode | So melden sich Benutzer an |
|---|---|
| **Lokales Passwort** | Mit einem in Gatekeeper angelegten Benutzernamen und Passwort |
| **Einmalpasswort (TOTP)** | Mit einem Code aus einer Authenticator-App, meist als zweiter Schritt |
| **OpenID Connect (OIDC)** | Mit einem vorhandenen Konto, etwa von Google oder Microsoft |
| **E‑Mail-Code** | Mit einem 6-stelligen Code, der an ihre E-Mail-Adresse geschickt wird |
| **IP-Adressliste** | Keine Eingabe nötig: Der Zugang hängt von der Adresse ab, von der die Verbindung kommt |

### Welche Methoden sich kombinieren lassen {#which-methods-can-be-combined}

Alles, was Sie auswählen, ist erforderlich. Lokales Passwort und TOTP zusammen verlangen das Passwort *und* den Code.

Wählen Sie eine Art, die Person zu identifizieren (lokales Passwort, OIDC oder E-Mail-Code), und ergänzen Sie TOTP oder eine IP-Adressliste, wenn Sie eine zusätzliche Prüfung möchten. IP-Adresslisten funktionieren nur im App Gateway.

## Lokale Passwörter {#local-passwords}

1. Fügen Sie unter **Authentifizierungsmethoden** eine Methode vom Typ **Lokales Passwort** hinzu. Eine genügt.
2. Erstellen Sie unter **Gruppen** eine Gruppe, zum Beispiel *Support*.
3. Erstellen Sie unter **Benutzer** die Benutzer und fügen Sie sie der Gruppe hinzu.
4. Wählen Sie die Methode und die Gruppe in einer Zugriffsrichtlinie oder einem Profil des VPN Portal aus.

Benutzer ohne Gruppe können sich nirgends anmelden. Passwörter brauchen mindestens 8 Zeichen mit einem Großbuchstaben, einem Kleinbuchstaben und einer Zahl.

Die E-Mail-Adresse eines Benutzers dient nur Ihrer Information. Sie berechtigt nicht zur Anmeldung mit OIDC oder E-Mail-Code.

## Authenticator-Codes (TOTP)

TOTP lässt sich auf zwei Arten nutzen:

- **Ein Secret pro Benutzer**, das beim Benutzer hinterlegt wird. Das ist die bessere Wahl, weil Sie das Secret einer Person ersetzen können, ohne andere zu beeinträchtigen.
- **Ein gemeinsames Secret**, das in der Authentifizierungsmethode hinterlegt wird. Es gilt für alle ohne eigenes Secret, auch für Personen, die sich mit OIDC oder E-Mail-Code anmelden.

Wenn Sie ein Secret festlegen, geben Sie einen Code aus der Authenticator-App ein, um zu bestätigen, dass es funktioniert.

## OpenID Connect

Sie müssen bei Ihrem Anbieter eine Anwendung registrieren und erhalten dafür eine Client ID und ein Client Secret.

1. Erstellen Sie beim Anbieter eine *Webanwendung* und tragen Sie die benötigten Weiterleitungsadressen ein:

   | Verwendet von | Weiterleitungsadresse |
   |---|---|
   | App Gateway | `https://app.example.com/auth-gateway/login/oidc/callback`, eine für jeden veröffentlichten Hostnamen |
   | VPN Portal | `https://vpn.example.com/portal/oidc/callback/`, unter der Adresse des Panels |

2. Fügen Sie in Gatekeeper eine Methode vom Typ **OpenID Connect (OIDC)** mit der Adresse des Issuers, der Client ID und dem Client Secret hinzu.
3. Tragen Sie unter **Zulässige E-Mails und Domänen** ein, wer sich anmelden darf.

Der Anbieter schickt den Browser an diese Adressen zurück. Deshalb muss nur der Browser des Benutzers sie erreichen können. Sie müssen nicht aus dem Internet erreichbar sein.

### Google

- Issuer: `https://accounts.google.com`
- Richten Sie in der Google Cloud Console den Zustimmungsbildschirm ein und erstellen Sie einen OAuth-Client vom Typ *Webanwendung*.
- Solange sich die Google-App im Testmodus befindet, können sich nur die dort eingetragenen Testnutzer anmelden.

### Microsoft

- Issuer: `https://login.microsoftonline.com/<tenant-id>/v2.0`
- Verwenden Sie Ihre eigene Tenant-ID. Die gemeinsamen Adressen `common`, `organizations` und `consumers` werden nicht akzeptiert, weil sie Konten beliebiger Organisationen zulassen.

### Jedes Konto des Anbieters zulassen {#allow-any-account-of-the-provider}

Diese Option überspringt die Liste der erlaubten E-Mail-Adressen. Verwenden Sie sie nur bei einem Anbieter, dessen Konten alle zu Ihnen gehören, etwa einem Keycloak-Server Ihres Unternehmens. Für Google ist sie nicht verfügbar, weil dort jeder ein Konto anlegen kann.

## E-Mail-Codes {#email-codes}

Die Person gibt ihre E-Mail-Adresse ein und erhält einen Code, der 10 Minuten gültig ist. Es gibt kein Passwort, das man sich merken muss, deshalb eignet sich die Methode gut für Gäste.

Dafür sind funktionierende [E-Mail-Einstellungen](../system/email.md) und mindestens ein Eintrag unter **Zulässige E-Mails und Domänen** nötig. Die Anmeldeseite verrät nicht, ob eine Adresse erlaubt ist. Wer nie einen Code erhält, steht also vielleicht einfach nicht auf der Liste.

## Erlaubte E-Mail-Adressen und Domains {#allowed-emails-and-domains}

OIDC und E-Mail-Code akzeptieren nur die hier eingetragenen Adressen. Eine leere Liste weist alle ab.

- Eine **E-Mail-Adresse** lässt eine Person zu.
- Eine **Domain** lässt alle ihre Adressen zu. Subdomains sind nicht enthalten: `example.com` deckt `sales.example.com` nicht ab.
- Eine E-Mail-Adresse hat Vorrang vor ihrer Domain. Um eine Person einer erlaubten Domain zu sperren, tragen Sie ihre E-Mail-Adresse ein und deaktivieren Sie den Eintrag.

## IP-Adresslisten {#ip-address-lists}

Jeder Eintrag erlaubt oder verweigert eine Adresse oder ein Netzwerk, zum Beispiel `203.0.113.0/24`. Passen mehrere Einträge, gilt der spezifischste. So können Sie ein Netzwerk erlauben und eine seiner Adressen verweigern. Adressen ohne passenden Eintrag werden abgewiesen.

Steht der Server hinter einem CDN oder einem anderen Proxy, sieht er möglicherweise dessen Adresse statt der des Besuchers. Prüfen Sie das, bevor Sie sich auf eine IP-Liste verlassen.

## Befristeter Zugang {#temporary-access}

Benutzer, E-Mail-Adressen, Domains und IP-Adressen haben dieselben drei Einstellungen:

| Einstellung | Beschreibung |
|---|---|
| **Aktiviert** | Schalten Sie dies aus, um den Zugang auszusetzen, ohne den Eintrag zu löschen. |
| **Gültig ab** | Der Zugang beginnt zu diesem Zeitpunkt. Leer lassen, damit er sofort beginnt. |
| **Gültig bis** | Der Zugang endet zu diesem Zeitpunkt. Leer lassen, damit er nie abläuft. |

Die Liste zeigt, ob ein Eintrag aktiv, geplant, abgelaufen oder deaktiviert ist. Wer den Zugang verliert, verliert auch offene Sitzungen: Das App Gateway verlangt bei der nächsten Anfrage eine neue Anmeldung, und Sitzungen des VPN Portal enden innerhalb von etwa einer Minute.

> [!WARNING]
> Eine IP-Adresse mit der Aktion **Verweigern** sperrt nicht mehr, sobald sie deaktiviert oder abgelaufen ist.
