---
title: Aktualizácia a zálohovanie
description: Udržiavajte WireGuard WebAdmin aktuálny a svoje údaje v bezpečí.
weight: 50
source_hash: ef12055300de
---

# Aktualizácia a zálohovanie

## Zálohovanie {#back-up}

Spustite tieto príkazy v inštalačnom adresári. Najprv zastavte kontajnery, aby sa databáza neskopírovala uprostred zápisu:

```bash
docker compose down
mkdir -p backup
tar czf backup/wireguard-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data .
tar czf backup/rrd-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data .
cp .env docker-compose.yml backup/
docker compose up -d
```

Prvý archív obsahuje databázu a konfiguráciu WireGuard. Druhý obsahuje históriu prevádzky.

Názvy zväzkov sa začínajú názvom inštalačného adresára. Ak sa váš nevolá `wireguard_webadmin`, správne názvy zistíte príkazom `docker volume ls`.

> [!IMPORTANT]
> Záloha obsahuje súkromné kľúče a heslá. Uložte ju na bezpečnom mieste a jednu kópiu majte mimo servera.

> [!CAUTION]
> Nikdy nespúšťajte `docker compose down -v`. Voľba `-v` odstráni zväzky a s nimi všetky vaše údaje.

## Aktualizácia {#upgrade}

Panel kontroluje nové verzie a v pätičke zobrazí upozornenie s poznámkami k vydaniu.

1. [Zálohujte](#back-up) svoje údaje.
2. Znova stiahnite Compose súbor, pretože nové verzie ho môžu meniť:

   ```bash
   mv docker-compose.yml docker-compose.yml.old
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

   Použite `docker-compose-no-caddy.yml`, ak ste nainštalovali tento súbor. Ak ste starý súbor upravili, napríklad porty, urobte rovnaké zmeny v novom.

3. Stiahnite nové obrazy a spustite ich:

   ```bash
   docker compose pull
   docker compose up -d
   ```

4. Sledujte log, kým sa panel nespustí:

   ```bash
   docker compose logs -f wireguard-webadmin
   ```

Ak máte [cluster](../system/cluster.md#update-the-workers), najprv aktualizujte primárny server a hneď potom workery. Zastarané workery prestanú obsluhovať klientov, kým sa neaktualizujú.

> [!WARNING]
> Návrat na staršiu verziu nie je podporovaný. Ak chcete aktualizáciu vrátiť, obnovte zálohu vytvorenú pred ňou.

## Obnovenie {#restore}

1. Zastavte kontajnery príkazom `docker compose down`.
2. Vyprázdnite adresáre zväzkov a každý archív rozbaľte do príslušného:

   ```bash
   tar xzf backup/wireguard-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data
   tar xzf backup/rrd-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data
   ```

3. Spustite kontajnery príkazom `docker compose up -d`.

Na novom serveri nainštalujte rovnakú verziu a raz ju spustite, aby vznikli zväzky, a potom postupujte podľa krokov vyššie.
