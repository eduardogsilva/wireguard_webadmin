---
title: Aktualisierung und Backup
description: WireGuard WebAdmin aktuell und Ihre Daten sicher halten.
weight: 50
source_hash: ef12055300de
---

# Aktualisierung und Backup

## Backup erstellen {#back-up}

Führen Sie diese Befehle im Installationsverzeichnis aus. Stoppen Sie zuerst die Container, damit die Datenbank nicht mitten in einem Schreibvorgang kopiert wird:

```bash
docker compose down
mkdir -p backup
tar czf backup/wireguard-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data .
tar czf backup/rrd-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data .
cp .env docker-compose.yml backup/
docker compose up -d
```

Das erste Archiv enthält die Datenbank und die WireGuard-Konfiguration, das zweite den Datenverkehrsverlauf.

Die Namen der Volumes beginnen mit dem Namen Ihres Installationsverzeichnisses. Heißt Ihres nicht `wireguard_webadmin`, finden Sie die richtigen Namen mit `docker volume ls`.

> [!IMPORTANT]
> Das Backup enthält private Schlüssel und Passwörter. Bewahren Sie es sicher auf, und eine Kopie außerhalb des Servers.

> [!CAUTION]
> Führen Sie niemals `docker compose down -v` aus. Die Option `-v` löscht die Volumes und damit alle Ihre Daten.

## Aktualisieren {#upgrade}

Das Panel prüft, ob es neue Versionen gibt, und zeigt in der Fußzeile einen Hinweis mit den Versionshinweisen.

1. [Sichern](#back-up) Sie Ihre Daten.
2. Laden Sie die Compose-Datei erneut herunter, weil neue Versionen sie ändern können:

   ```bash
   mv docker-compose.yml docker-compose.yml.old
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

   Verwenden Sie `docker-compose-no-caddy.yml`, wenn Sie diese Datei installiert haben. Haben Sie die alte Datei angepasst, zum Beispiel die Ports, übernehmen Sie die Änderungen in die neue.

3. Laden Sie die neuen Images herunter und starten Sie sie:

   ```bash
   docker compose pull
   docker compose up -d
   ```

4. Beobachten Sie das Protokoll, bis das Panel startet:

   ```bash
   docker compose logs -f wireguard-webadmin
   ```

Wenn Sie einen [Cluster](../system/cluster.md#update-the-workers) betreiben, aktualisieren Sie zuerst den primären Server und direkt danach die Worker. Veraltete Worker bedienen keine Clients mehr, bis sie aktualisiert sind.

> [!WARNING]
> Eine Rückkehr zu einer älteren Version wird nicht unterstützt. Um eine Aktualisierung rückgängig zu machen, stellen Sie das zuvor erstellte Backup wieder her.

## Wiederherstellen {#restore}

1. Stoppen Sie die Container mit `docker compose down`.
2. Leeren Sie die Verzeichnisse der Volumes und entpacken Sie jedes Archiv in seines:

   ```bash
   tar xzf backup/wireguard-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data
   tar xzf backup/rrd-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data
   ```

3. Starten Sie die Container mit `docker compose up -d`.

Installieren Sie auf einem neuen Server dieselbe Version und starten Sie sie einmal, damit die Volumes existieren. Folgen Sie dann den Schritten oben.
