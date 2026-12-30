---
title: Upgrade and backup
description: Keep WireGuard WebAdmin up to date and your data safe.
weight: 50
---

# Upgrade and backup

## Back up

Run these commands in the installation directory. Stop the containers first, so the database is not copied in the middle of a write:

```bash
docker compose down
mkdir -p backup
tar czf backup/wireguard-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data .
tar czf backup/rrd-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data .
cp .env docker-compose.yml backup/
docker compose up -d
```

The first archive holds the database and the WireGuard configuration. The second holds the traffic history.

The volume names start with the name of your installation directory. If yours is not `wireguard_webadmin`, find the right names with `docker volume ls`.

> [!IMPORTANT]
> The backup contains private keys and passwords. Store it somewhere safe, and keep a copy off the server.

> [!CAUTION]
> Never run `docker compose down -v`. The `-v` option deletes the volumes, and all your data with them.

## Upgrade

The panel checks for new versions and shows a notice in the footer, with the release notes.

1. [Back up](#back-up) your data.
2. Download the Compose file again, because new versions may change it:

   ```bash
   mv docker-compose.yml docker-compose.yml.old
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

   Use `docker-compose-no-caddy.yml` if that is the one you installed. If you had changed the old file, such as its ports, make the same changes in the new one.

3. Download the new images and start them:

   ```bash
   docker compose pull
   docker compose up -d
   ```

4. Check the log until the panel starts:

   ```bash
   docker compose logs -f wireguard-webadmin
   ```

If you run a [cluster](../system/cluster.md#update-the-workers), upgrade the primary server first and the workers right after it. Outdated workers stop serving clients until they are updated.

> [!WARNING]
> Going back to an earlier version is not supported. To undo an upgrade, restore the backup made before it.

## Restore

1. Stop the containers with `docker compose down`.
2. Empty the volume directories and extract each archive into its own:

   ```bash
   tar xzf backup/wireguard-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data
   tar xzf backup/rrd-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data
   ```

3. Start the containers with `docker compose up -d`.

On a new server, install the same version and start it once so that the volumes exist, then follow the steps above.
