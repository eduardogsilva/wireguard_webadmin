---
title: Cluster
description: WireGuard auf mehreren Servern betreiben und über ein Panel verwalten.
weight: 30
source_hash: 740e3b41dc55
---

# Cluster

Ein Cluster besteht aus einem **primären Server**, auf dem das Panel läuft, und einem oder mehreren **Workern**. Sie verwalten alles auf dem primären Server, und die Worker erhalten von dort ihre Konfiguration.

## Einen Modus wählen {#choose-a-mode}

|  | Spiegel | Verteilt |
|---|---|---|
| **Instanzen** | Jeder Server führt alle aus | Jede Instanz läuft auf einem Server |
| **Peers verbinden sich mit** | Einem beliebigen Server | Dem Server ihrer Instanz |
| **Gut geeignet für** | Verfügbarkeit und Server in mehreren Regionen | Getrennte Standorte oder Lastverteilung |

Im Spiegelmodus leitet jeder Server nur zu den Peers weiter, die mit ihm verbunden sind. Zwei Peers an verschiedenen Servern erreichen einander nicht über das VPN. Brauchen Sie feste Wege zwischen Standorten, passt der verteilte Modus besser.

Im verteilten Modus lassen sich Firewall-Regeln nicht an eine bestimmte Schnittstelle wie `wg0` binden. Verwenden Sie stattdessen Adressen oder `wg+`.

## Den Cluster einrichten {#set-up-the-cluster}

### 1. Auf dem primären Server aktivieren {#1-enable-it-on-the-primary-server}

Öffnen Sie **Cluster**, gehen Sie zu den Einstellungen, wählen Sie den Modus und schalten Sie **Cluster aktiviert** ein. Der [Status-Cache](../getting-started/environment-variables.md#status-cache) muss eingeschaltet sein, was standardmäßig der Fall ist.

### 2. Einen Worker hinzufügen {#2-add-a-worker}

Fügen Sie einen Worker hinzu und füllen Sie das Formular aus:

| Feld | Beschreibung |
|---|---|
| **Name** | Kennzeichnet den Worker. |
| **Hostname** | Die Adresse, über die sich Clients mit diesem Worker verbinden. Sie steht in ihrer Konfiguration. |
| **Land**, **Stadt** | Wird angezeigt, wenn Benutzer einen Server auswählen. |
| **Token** | Das Geheimnis, mit dem sich der Worker ausweist. Behandeln Sie es wie ein Passwort. |
| **IP-Sperre**, **IP‑Adresse** | Akzeptiert den Worker nur von dieser Adresse. |

### 3. Den Worker starten {#3-start-the-worker}

Auf dem anderen Server, auf dem Docker installiert ist:

1. Legen Sie ein Verzeichnis an und laden Sie eine der Compose-Dateien herunter:

   | Datei | Was der Worker ausführt |
   |---|---|
   | `cluster_node.yml` | WireGuard, Firewall und DNS |
   | `cluster_node-gateway.yml` | Dasselbe und zusätzlich das App Gateway. Benötigt die Ports 80 und 443. |

   ```bash
   mkdir wireguard_worker && cd wireguard_worker
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/cluster_node.yml
   ```

2. Legen Sie die Datei `.env` an:

   ```env
   MASTER_SERVER_ADDRESS=https://vpn.example.com
   TOKEN=the-token-shown-in-the-panel
   TIMEZONE=America/New_York
   ```

3. Starten Sie ihn:

   ```bash
   docker compose up -d
   ```

Öffnen Sie auch auf diesem Server die UDP-Ports Ihrer Instanzen. Nach ein bis zwei Minuten erscheint der Worker im Panel als online und synchronisiert.

> [!NOTE]
> Wird das Panel vom App Gateway geschützt, fügen Sie eine öffentliche Route für `/api` hinzu. Worker können keine Anmeldeseite durchlaufen.

### 4. Den Clients den richtigen Server geben {#4-give-clients-the-right-server}

Wenn Sie im Spiegelmodus eine Konfiguration herunterladen oder eine Einladung verschicken, wählen Sie den Server, mit dem sich der Client verbinden soll. Im verteilten Modus wählen Sie den **Server** jeder Instanz in deren Formular, und die Konfigurationen verwenden ihn automatisch.

## Anwendungen auf Workern veröffentlichen {#publish-applications-on-workers}

Worker, die `cluster_node-gateway.yml` nutzen, können Anwendungen des [App Gateway](../access/app-gateway.md) veröffentlichen. Wählen Sie sie in der Anwendung aus.

- Richten Sie die Domain der Anwendung auf den Worker aus.
- Verwenden Sie die DNS-Validierung oder ein selbstsigniertes Zertifikat. Die HTTP-Validierung steht auf Workern nicht zur Verfügung. Der primäre Server besorgt die Zertifikate und schickt sie an die Worker.

## Den primären Server nur als Panel nutzen {#use-the-primary-only-as-a-panel}

Schalten Sie im Spiegelmodus **WireGuard primär aktivieren** aus, um das VPN den Workern zu überlassen. Der primäre Server stoppt dann seine Schnittstellen und wird Clients nicht mehr angeboten.

## Die Worker prüfen {#check-the-workers}

Die Liste zeigt, ob jeder Worker online und synchronisiert ist. Ein Worker gilt nach 10 Minuten ohne Kontakt als offline. Öffnen Sie einen, um den Status aller Teile seiner Konfiguration und seiner Dienste zu sehen.

| Meldung | Was zu tun ist |
|---|---|
| **Worker ist nicht aktiviert** | Aktivieren Sie ihn im Panel. |
| **Cluster ist nicht aktiviert** | Schalten Sie **Cluster aktiviert** ein. |
| Die IP-Sperre ist aktiviert, aber die Adresse ist eine andere | Korrigieren Sie die **IP‑Adresse** oder schalten Sie **IP-Sperre** aus. |
| **Ein Worker-Update ist erforderlich** | [Aktualisieren Sie den Worker](#update-the-workers). |

Fällt der primäre Server aus, laufen die Worker mit der zuletzt erhaltenen Konfiguration weiter. Ein Worker, den Sie deaktivieren, fährt seine Schnittstellen herunter.

## Worker aktualisieren {#update-the-workers}

Aktualisieren Sie zuerst den [primären Server](../getting-started/upgrade-and-backup.md). Danach auf jedem Worker:

```bash
docker compose pull
docker compose up -d
```

> [!WARNING]
> Ein Worker, der für den primären Server zu alt ist, stoppt seine Schnittstellen und veröffentlichten Anwendungen, bis Sie ihn aktualisieren. Planen Sie die Aktualisierung der Worker direkt nach der des primären Servers ein.

## Zwischen den Compose-Dateien wechseln {#switch-between-the-two-compose-files}

Laden Sie die andere Datei anstelle von `docker-compose.yml` herunter und führen Sie aus:

```bash
docker compose up -d --remove-orphans
```

## Einen Worker entfernen {#remove-a-worker}

Verschieben Sie im verteilten Modus zuerst seine Instanzen auf einen anderen Server. Stoppen Sie dann die Container auf dem Worker und löschen Sie ihn im Panel.
