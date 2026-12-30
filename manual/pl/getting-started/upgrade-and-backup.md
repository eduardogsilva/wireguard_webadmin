---
title: Aktualizacja i kopia zapasowa
description: Dbaj o aktualność WireGuard WebAdmin i bezpieczeństwo danych.
weight: 50
source_hash: ef12055300de
---

# Aktualizacja i kopia zapasowa

## Tworzenie kopii zapasowej {#back-up}

Uruchom te polecenia w katalogu instalacji. Najpierw zatrzymaj kontenery, aby baza danych nie została skopiowana w trakcie zapisu:

```bash
docker compose down
mkdir -p backup
tar czf backup/wireguard-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data .
tar czf backup/rrd-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data .
cp .env docker-compose.yml backup/
docker compose up -d
```

Pierwsze archiwum zawiera bazę danych i konfigurację WireGuard. Drugie zawiera historię ruchu.

Nazwy wolumenów zaczynają się od nazwy katalogu instalacji. Jeśli Twój nie nazywa się `wireguard_webadmin`, znajdź właściwe nazwy poleceniem `docker volume ls`.

> [!IMPORTANT]
> Kopia zawiera klucze prywatne i hasła. Przechowuj ją w bezpiecznym miejscu, a jedną kopię trzymaj poza serwerem.

> [!CAUTION]
> Nigdy nie uruchamiaj `docker compose down -v`. Opcja `-v` usuwa wolumeny, a z nimi wszystkie dane.

## Aktualizacja {#upgrade}

Panel sprawdza dostępność nowych wersji i pokazuje w stopce powiadomienie z informacjami o wydaniu.

1. [Wykonaj kopię zapasową](#back-up) swoich danych.
2. Pobierz ponownie plik Compose, bo nowe wersje mogą go zmieniać:

   ```bash
   mv docker-compose.yml docker-compose.yml.old
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

   Użyj `docker-compose-no-caddy.yml`, jeśli ten plik wybrano przy instalacji. Jeśli stary plik był modyfikowany, na przykład porty, wprowadź te same zmiany w nowym.

3. Pobierz nowe obrazy i uruchom je:

   ```bash
   docker compose pull
   docker compose up -d
   ```

4. Śledź log, aż panel się uruchomi:

   ```bash
   docker compose logs -f wireguard-webadmin
   ```

Jeśli masz [klaster](../system/cluster.md#update-the-workers), najpierw zaktualizuj serwer główny, a zaraz potem workery. Nieaktualne workery przestają obsługiwać klientów, dopóki nie zostaną zaktualizowane.

> [!WARNING]
> Powrót do starszej wersji nie jest obsługiwany. Aby cofnąć aktualizację, przywróć kopię zapasową wykonaną przed nią.

## Przywracanie {#restore}

1. Zatrzymaj kontenery poleceniem `docker compose down`.
2. Opróżnij katalogi wolumenów i rozpakuj każde archiwum do właściwego:

   ```bash
   tar xzf backup/wireguard-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data
   tar xzf backup/rrd-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data
   ```

3. Uruchom kontenery poleceniem `docker compose up -d`.

Na nowym serwerze zainstaluj tę samą wersję i uruchom ją raz, aby powstały wolumeny, a potem wykonaj powyższe kroki.
