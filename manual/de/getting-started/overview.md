---
title: Überblick
description: Die Teile von WireGuard WebAdmin und wie sie zusammenarbeiten.
weight: 10
source_hash: 1ed26aacdee4
---

# Überblick

## Zentrale Begriffe {#main-concepts}

- **Instanz**: eine WireGuard-Schnittstelle auf dem Server, zum Beispiel `wg0`. Jede Instanz hat ihren eigenen Port, eigene Schlüssel und ein eigenes privates Netzwerk.
- **Peer**: ein Gerät oder entfernter Server, der zu einer Instanz gehört. Ein Peer hat eigene Schlüssel und eine Adresse im Netzwerk der Instanz.
- **Gatekeeper**: verwaltet die Benutzer von VPN Portal und App Gateway und wie sie sich anmelden: mit Passwörtern, Authenticator-Codes, OpenID-Connect-Anbietern oder E-Mail-Codes.
- **App Gateway**: ein Reverse Proxy, der Webanwendungen über HTTPS veröffentlicht und vorher eine Gatekeeper-Anmeldung verlangen kann.
- **VPN Portal**: eine Seite, auf der sich Benutzer mit einem Gatekeeper-Konto anmelden und ihren VPN-Zugang selbst verwalten.
- **Panel-Benutzer**: die Konten, die WireGuard WebAdmin verwalten. Sie sind von den Gatekeeper-Benutzern getrennt: Ein Panel-Benutzer kann sich nicht im VPN Portal anmelden, und ein Gatekeeper-Benutzer kann das Panel nicht öffnen.

## Welche Zugangsart ist die richtige? {#which-access-feature-should-i-use}

| Funktion | Am besten für | Wer den Peer erstellt |
|---|---|---|
| Download oder QR-Code | Ihre eigenen Geräte | Sie |
| [VPN-Einladung](../access/vpn-invite.md) | Eine Konfiguration an eine Person schicken | Sie |
| [VPN Portal](../access/vpn-portal.md) | Teams, befristeter Zugang und Zugang mit regelmäßiger Anmeldung | Der Benutzer, nach den Regeln, die Sie festlegen |
| [App Gateway](../access/app-gateway.md) | Webanwendungen, die im Browser geöffnet werden, ohne VPN | Niemand, es ist kein Peer nötig |

### Welche Rolle Gatekeeper spielt {#where-gatekeeper-fits-in}

VPN Portal und App Gateway haben keine eigenen Benutzer. Beide greifen auf [Gatekeeper](../access/gatekeeper.md) zurück, wo Sie Konten, Gruppen und Anmeldemethoden an einem Ort verwalten:

|  | Gatekeeper | VPN Portal | App Gateway |
|---|---|---|---|
| **Entscheidet** | Wer die Benutzer sind und wie sie sich anmelden | Wer VPN-Zugang erhält, wie lange und mit wie vielen Geräten | Wer welche Anwendung öffnen darf |
| **Sie erstellen** | Benutzer, Gruppen, erlaubte E-Mail-Adressen und Domains, Authentifizierungsmethoden | Profile | Anwendungen und Zugriffsrichtlinien |

Dasselbe Konto kann für beide gelten. Zum Beispiel kann eine Person aus der Gruppe *Support* mit demselben Passwort das VPN nutzen und das interne Wiki öffnen. Wenn Sie das Konto in Gatekeeper deaktivieren, verliert sie den Zugang zu beidem.

Richten Sie Gatekeeper ein, bevor Sie ein Profil des VPN Portal erstellen oder eine Anwendung schützen. Öffentliche Anwendungen brauchen es nicht.

## Container {#containers}

| Container | Aufgabe |
|---|---|
| `wireguard-webadmin` | Das Panel, die WireGuard-Schnittstellen und die Firewall |
| `wireguard-webadmin-cron` | Führt geplante Aufgaben aus, etwa Peer-Zeitpläne und das Ende von Sitzungen des VPN Portal |
| `wireguard-webadmin-rrdtool` | Zeichnet den Datenverkehrsverlauf auf |
| `wireguard-webadmin-dns` | Beantwortet DNS-Anfragen der VPN-Clients |
| `wireguard-webadmin-caddy` | Übernimmt HTTPS und das App Gateway |
| `wireguard-webadmin-auth-gateway` | Zeigt die Anmeldeseite geschützter Anwendungen und prüft den Zugriff |

Die letzten beiden gehören nur zur Compose-Datei mit Caddy.

## Anwenden von Änderungen {#applying-changes}

Standardmäßig werden die meisten Änderungen beim Speichern wirksam. Muss noch etwas angewendet werden, zeigt das Panel einen Hinweis mit der passenden Schaltfläche.

Ausnahmen sind Änderungen an Instanzen und an der Firewall. Sie zeigen den Hinweis **Aktualisierung erforderlich** mit zwei Möglichkeiten:

- **Aktualisieren und Dienst neu laden** aktualisiert die Peers und lässt bestehende Verbindungen aktiv.
- **Aktualisieren und Dienst neu starten** stoppt und startet die Schnittstellen. Verwenden Sie dies bei einer neuen Instanz, einer neuen Adresse oder Änderungen an der Firewall. Verbundene Clients werden kurz unterbrochen.

Wenn Sie jede Änderung selbst prüfen und anwenden möchten, setzen Sie [`DISABLE_AUTO_APPLY`](environment-variables.md#applying-changes) auf `true`.
