---
title: Umgebungsvariablen
description: Alle Einstellungen, die in der .env-Datei möglich sind.
weight: 40
source_hash: fc9fddfa94e2
---

# Umgebungsvariablen

Diese Einstellungen stehen in der Datei `.env` neben `docker-compose.yml`. Führen Sie nach einer Änderung `docker compose up -d` aus, um die Container mit den neuen Werten neu zu erstellen.

## Adresse und Zugriff {#address-and-access}

| Variable | Standard | Beschreibung |
|---|---|---|
| `SERVER_ADDRESS` | Erforderlich | Adresse des Panels, wie sie im Browser eingegeben wird, ohne `https://`. Stimmt sie nicht überein, scheitert die Anmeldung mit einem CSRF-Fehler. |
| `EXTRA_ALLOWED_HOSTS` | Leer | Weitere Adressen des Panels, durch Kommas getrennt. Geben Sie den Port an, wenn er vom Standard abweicht: `panel.example.com,10.188.0.1:8000`. |
| `VPN_CLIENTS_CAN_ACCESS_DJANGO` | `False` | VPN-Clients können das Panel direkt über Port 8000 öffnen. |

Lassen Sie `VPN_CLIENTS_CAN_ACCESS_DJANGO` ausgeschaltet, außer Sie brauchen einen Zugang, der nicht von Caddy abhängt. Wenn Sie es einschalten, tragen Sie die Adresse auch in `EXTRA_ALLOWED_HOSTS` ein, zum Beispiel `10.188.0.1:8000`. Diese Verbindung nutzt kein HTTPS und umgeht jede Richtlinie des App Gateway, die das Panel schützt.

## Allgemein {#general}

| Variable | Standard | Beschreibung |
|---|---|---|
| `TIMEZONE` | Selbst festlegen | Zeitzone des Servers, zum Beispiel `Europe/Berlin`. Zeitpläne und Ablaufdaten richten sich danach. |
| `DEBUG_MODE` | `False` | Zeigt ausführliche Fehlerseiten. Lassen Sie dies im Produktivbetrieb aus: Sie geben interne Informationen preis. |
| `WIREGUARD_MTU` | `1420` | MTU der Schnittstellen und Client-Konfigurationen, von 1280 bis 9000. |

Nach einer Änderung von `WIREGUARD_MTU` installieren Sie die Konfiguration auf den Clients neu. Bis dahin behalten sie den alten Wert.

## Anwenden von Änderungen {#applying-changes}

| Variable | Standard | Beschreibung |
|---|---|---|
| `DISABLE_AUTO_APPLY` | `False` | Auf `true` setzen, um Änderungen selbst über die Hinweise im Panel anzuwenden. |

Peer-Zeitpläne und Sitzungen des VPN Portal beginnen und enden immer pünktlich, unabhängig von dieser Einstellung.

## Status-Cache

Das Panel liest den Status der Peers in regelmäßigen Abständen und behält die letzten Werte. So laden Seiten schnell und zeigen den Durchsatz sofort an.

| Variable | Standard | Beschreibung |
|---|---|---|
| `WIREGUARD_STATUS_CACHE_ENABLED` | `True` | Schaltet den Cache ein. [Cluster](../system/cluster.md) setzen ihn voraus. |
| `WIREGUARD_STATUS_CACHE_REFRESH_INTERVAL` | `60` | Sekunden zwischen den Abfragen: `30`, `60`, `150` oder `300`. |
| `WIREGUARD_STATUS_CACHE_WEB_LOAD_PREVIOUS_COUNT` | `9` | Wie viele frühere Werte die Peer-Liste lädt, von 0 bis 9. |
