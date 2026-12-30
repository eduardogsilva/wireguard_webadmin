---
title: Aggiornamento e backup
description: Mantieni WireGuard WebAdmin aggiornato e i tuoi dati al sicuro.
weight: 50
source_hash: ef12055300de
---

# Aggiornamento e backup

## Eseguire il backup {#back-up}

Esegui questi comandi nella directory di installazione. Arresta prima i container, così il database non viene copiato nel mezzo di una scrittura:

```bash
docker compose down
mkdir -p backup
tar czf backup/wireguard-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data .
tar czf backup/rrd-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data .
cp .env docker-compose.yml backup/
docker compose up -d
```

Il primo archivio contiene il database e la configurazione di WireGuard. Il secondo contiene lo storico del traffico.

I nomi dei volumi iniziano con il nome della directory di installazione. Se la tua non è `wireguard_webadmin`, trova i nomi giusti con `docker volume ls`.

> [!IMPORTANT]
> Il backup contiene chiavi private e password. Conservalo in un posto sicuro e tienine una copia fuori dal server.

> [!CAUTION]
> Non eseguire mai `docker compose down -v`. L'opzione `-v` elimina i volumi, e con loro tutti i tuoi dati.

## Aggiornare {#upgrade}

Il pannello controlla se ci sono nuove versioni e mostra un avviso nel piè di pagina, con le note di rilascio.

1. [Esegui il backup](#back-up) dei tuoi dati.
2. Scarica di nuovo il file Compose, perché le nuove versioni possono modificarlo:

   ```bash
   mv docker-compose.yml docker-compose.yml.old
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

   Usa `docker-compose-no-caddy.yml` se è quello che hai installato. Se avevi modificato il vecchio file, per esempio le porte, fai le stesse modifiche in quello nuovo.

3. Scarica le nuove immagini e avviale:

   ```bash
   docker compose pull
   docker compose up -d
   ```

4. Segui il log finché il pannello non si avvia:

   ```bash
   docker compose logs -f wireguard-webadmin
   ```

Se hai un [cluster](../system/cluster.md#update-the-workers), aggiorna prima il server primario e subito dopo i worker. I worker non aggiornati smettono di servire i client finché non vengono aggiornati.

> [!WARNING]
> Tornare a una versione precedente non è supportato. Per annullare un aggiornamento, ripristina il backup eseguito prima.

## Ripristinare {#restore}

1. Arresta i container con `docker compose down`.
2. Svuota le directory dei volumi ed estrai ogni archivio nella sua:

   ```bash
   tar xzf backup/wireguard-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data
   tar xzf backup/rrd-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data
   ```

3. Avvia i container con `docker compose up -d`.

Su un nuovo server, installa la stessa versione e avviala una volta perché esistano i volumi, poi segui i passaggi sopra.
