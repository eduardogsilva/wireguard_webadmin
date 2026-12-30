---
title: Bijwerken en back-ups
description: Houd WireGuard WebAdmin actueel en je gegevens veilig.
weight: 50
source_hash: ef12055300de
---

# Bijwerken en back-ups

## Een back-up maken {#back-up}

Voer deze opdrachten uit in de installatiemap. Stop eerst de containers, zodat de database niet halverwege een schrijfactie wordt gekopieerd:

```bash
docker compose down
mkdir -p backup
tar czf backup/wireguard-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data .
tar czf backup/rrd-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data .
cp .env docker-compose.yml backup/
docker compose up -d
```

Het eerste archief bevat de database en de WireGuard-configuratie. Het tweede bevat de verkeersgeschiedenis.

De namen van de volumes beginnen met de naam van je installatiemap. Heet die van jou niet `wireguard_webadmin`, zoek de juiste namen dan op met `docker volume ls`.

> [!IMPORTANT]
> De back-up bevat privésleutels en wachtwoorden. Bewaar hem op een veilige plek en houd een kopie buiten de server.

> [!CAUTION]
> Voer nooit `docker compose down -v` uit. De optie `-v` verwijdert de volumes, en daarmee al je gegevens.

## Bijwerken {#upgrade}

Het paneel controleert op nieuwe versies en toont een melding in de voettekst, met de release-opmerkingen.

1. [Maak een back-up](#back-up) van je gegevens.
2. Download het Compose-bestand opnieuw, want nieuwe versies kunnen het wijzigen:

   ```bash
   mv docker-compose.yml docker-compose.yml.old
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

   Gebruik `docker-compose-no-caddy.yml` als je dat bestand hebt geïnstalleerd. Had je het oude bestand aangepast, bijvoorbeeld de poorten, breng dan dezelfde wijzigingen aan in het nieuwe.

3. Download de nieuwe images en start ze:

   ```bash
   docker compose pull
   docker compose up -d
   ```

4. Volg het logboek totdat het paneel start:

   ```bash
   docker compose logs -f wireguard-webadmin
   ```

Heb je een [cluster](../system/cluster.md#update-the-workers), werk dan eerst de primaire server bij en meteen daarna de workers. Verouderde workers bedienen geen clients meer totdat ze zijn bijgewerkt.

> [!WARNING]
> Teruggaan naar een oudere versie wordt niet ondersteund. Wil je een update ongedaan maken, zet dan de back-up terug die je ervoor hebt gemaakt.

## Terugzetten {#restore}

1. Stop de containers met `docker compose down`.
2. Maak de mappen van de volumes leeg en pak elk archief uit in de bijbehorende map:

   ```bash
   tar xzf backup/wireguard-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data
   tar xzf backup/rrd-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data
   ```

3. Start de containers met `docker compose up -d`.

Installeer op een nieuwe server dezelfde versie en start die één keer zodat de volumes bestaan. Volg daarna de stappen hierboven.
