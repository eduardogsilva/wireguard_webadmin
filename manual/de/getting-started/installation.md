---
title: Installation
description: WireGuard WebAdmin mit Docker Compose installieren.
weight: 20
source_hash: d157f6bf3d1d
---

# Installation

WireGuard WebAdmin läuft auf Docker. Sie haben die Wahl zwischen zwei Compose-Dateien:

| Compose-Datei | Verwenden, wenn |
|---|---|
| `docker-compose-caddy.yml` (empfohlen) | Sie fertig eingerichtetes HTTPS und Funktionen wie das App Gateway möchten |
| `docker-compose-no-caddy.yml` | Sie bereits einen Reverse Proxy betreiben, der HTTPS übernimmt |

## Voraussetzungen {#requirements}

- Ein Linux-Server mit Docker und Docker Compose. Der Kernel muss WireGuard unterstützen, was bei aktuellen Distributionen der Fall ist.
- Ein Domainname, der auf den Server zeigt, zum Beispiel `vpn.example.com`.
- Diese Ports, geöffnet in der Firewall des Servers und in der Ihres Cloud-Anbieters:

| Port | Verwendet für |
|---|---|
| 80 und 443 TCP | Das Panel und veröffentlichte Anwendungen (mit Caddy) |
| 51820-51839 UDP | WireGuard-Instanzen |
| 8080-8089 TCP | [Portweiterleitung](../network/firewall.md#port-forwarding), nur wenn Sie sie nutzen |

Die Bereiche für WireGuard und Portweiterleitung stammen aus der Compose-Datei. Ändern Sie dort den Abschnitt `ports`, wenn Sie andere brauchen.

## Mit Caddy installieren {#install-with-caddy}

1. Legen Sie ein Verzeichnis an und laden Sie die Compose-Datei herunter:

   ```bash
   mkdir wireguard_webadmin && cd wireguard_webadmin
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

2. Legen Sie im selben Verzeichnis eine Datei namens `.env` an:

   ```env
   SERVER_ADDRESS=vpn.example.com
   DEBUG_MODE=False
   TIMEZONE=America/New_York
   ```

   `SERVER_ADDRESS` muss genau der Adresse entsprechen, die Sie im Browser eingeben, ohne `https://`. Die übrigen Einstellungen stehen unter [Umgebungsvariablen](environment-variables.md).

3. Starten Sie die Container:

   ```bash
   docker compose up -d
   ```

4. Öffnen Sie `https://vpn.example.com` und legen Sie den ersten Administrator an.

> [!WARNING]
> Solange es kein erstes Konto gibt, kann es jeder anlegen, der das Panel öffnet. Erledigen Sie diesen Schritt direkt nach dem Start der Container.

Caddy fordert das Zertifikat selbstständig an. Dafür muss die Domain auf den Server zeigen und Port 80 oder 443 aus dem Internet erreichbar sein. Ist das Zertifikat noch nicht bereit, warten Sie eine Minute und laden Sie die Seite neu.

## Ohne Caddy installieren {#install-without-caddy}

Führen Sie dieselben Schritte mit der anderen Datei aus:

```bash
wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-no-caddy.yml
```

Das Panel lauscht dann auf `127.0.0.1:8000`, sodass nur der Server selbst es erreicht. Richten Sie Ihren Reverse Proxy auf diese Adresse und konfigurieren Sie ihn so, dass er:

- das Panel über HTTPS ausliefert;
- den ursprünglichen `Host`-Header weitergibt;
- die Adresse des Besuchers in `X-Forwarded-For` mitschickt.

Das App Gateway steht bei dieser Installation nicht zur Verfügung. VPN Portal und VPN-Einladung funktionieren weiterhin über Ihren eigenen Proxy.

## Nächster Schritt {#next-step}

Weiter geht es mit den [Ersten Schritten](first-steps.md), um das erste Gerät zu verbinden.
