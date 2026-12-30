---
title: Mise à jour et sauvegarde
description: Gardez WireGuard WebAdmin à jour et vos données en sécurité.
weight: 50
source_hash: ef12055300de
---

# Mise à jour et sauvegarde

## Sauvegarder {#back-up}

Exécutez ces commandes dans le répertoire d'installation. Arrêtez d'abord les conteneurs, afin que la base de données ne soit pas copiée au milieu d'une écriture :

```bash
docker compose down
mkdir -p backup
tar czf backup/wireguard-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data .
tar czf backup/rrd-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data .
cp .env docker-compose.yml backup/
docker compose up -d
```

La première archive contient la base de données et la configuration WireGuard. La seconde contient l'historique du trafic.

Les noms des volumes commencent par le nom de votre répertoire d'installation. Si ce n'est pas `wireguard_webadmin`, trouvez les bons noms avec `docker volume ls`.

> [!IMPORTANT]
> La sauvegarde contient des clés privées et des mots de passe. Conservez-la en lieu sûr et gardez-en une copie hors du serveur.

> [!CAUTION]
> N'exécutez jamais `docker compose down -v`. L'option `-v` supprime les volumes, et toutes vos données avec eux.

## Mettre à jour {#upgrade}

Le panneau vérifie s'il existe de nouvelles versions et affiche un avis en pied de page, avec les notes de version.

1. [Sauvegardez](#back-up) vos données.
2. Téléchargez de nouveau le fichier Compose, car les nouvelles versions peuvent le modifier :

   ```bash
   mv docker-compose.yml docker-compose.yml.old
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

   Utilisez `docker-compose-no-caddy.yml` si c'est celui que vous avez installé. Si vous aviez modifié l'ancien fichier, par exemple ses ports, faites les mêmes modifications dans le nouveau.

3. Téléchargez les nouvelles images et démarrez-les :

   ```bash
   docker compose pull
   docker compose up -d
   ```

4. Suivez le journal jusqu'au démarrage du panneau :

   ```bash
   docker compose logs -f wireguard-webadmin
   ```

Si vous avez un [cluster](../system/cluster.md#update-the-workers), mettez d'abord à jour le serveur primaire, puis les workers aussitôt après. Les workers obsolètes cessent de servir les clients jusqu'à leur mise à jour.

> [!WARNING]
> Revenir à une version antérieure n'est pas pris en charge. Pour annuler une mise à jour, restaurez la sauvegarde faite avant celle-ci.

## Restaurer {#restore}

1. Arrêtez les conteneurs avec `docker compose down`.
2. Videz les répertoires des volumes et extrayez chaque archive dans le sien :

   ```bash
   tar xzf backup/wireguard-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data
   tar xzf backup/rrd-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data
   ```

3. Démarrez les conteneurs avec `docker compose up -d`.

Sur un nouveau serveur, installez la même version et démarrez-la une fois pour que les volumes existent, puis suivez les étapes ci-dessus.
