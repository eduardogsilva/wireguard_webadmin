---
title: Variables d'environnement
description: Tous les paramètres disponibles dans le fichier .env.
weight: 40
source_hash: fc9fddfa94e2
---

# Variables d'environnement

Ces paramètres se trouvent dans le fichier `.env`, à côté de `docker-compose.yml`. Après l'avoir modifié, exécutez `docker compose up -d` pour recréer les conteneurs avec les nouvelles valeurs.

## Adresse et accès {#address-and-access}

| Variable | Par défaut | Description |
|---|---|---|
| `SERVER_ADDRESS` | Obligatoire | Adresse du panneau telle que saisie dans le navigateur, sans `https://`. Si elle ne correspond pas, la connexion échoue avec une erreur CSRF. |
| `EXTRA_ALLOWED_HOSTS` | Vide | Autres adresses du panneau, séparées par des virgules. Ajoutez le port s'il n'est pas standard : `panel.example.com,10.188.0.1:8000`. |
| `VPN_CLIENTS_CAN_ACCESS_DJANGO` | `False` | Permet aux clients VPN d'ouvrir le panneau directement sur le port 8000. |

Laissez `VPN_CLIENTS_CAN_ACCESS_DJANGO` désactivé, sauf si vous avez besoin d'une entrée qui ne dépende pas de Caddy. Si vous l'activez, ajoutez aussi l'adresse à `EXTRA_ALLOWED_HOSTS`, par exemple `10.188.0.1:8000`. Cette connexion n'utilise pas HTTPS et contourne toute politique de l'App Gateway qui protège le panneau.

## Général {#general}

| Variable | Par défaut | Description |
|---|---|---|
| `TIMEZONE` | À définir vous-même | Fuseau horaire du serveur, comme `Europe/Berlin`. Les plannings et les dates d'expiration le suivent. |
| `DEBUG_MODE` | `False` | Affiche des pages d'erreur détaillées. Laissez désactivé en production : elles révèlent des informations internes. |
| `WIREGUARD_MTU` | `1420` | MTU des interfaces et des configurations des clients, de 1280 à 9000. |

Après avoir modifié `WIREGUARD_MTU`, réinstallez la configuration sur les clients. D'ici là, ils conservent l'ancienne valeur.

## Application des modifications {#applying-changes}

| Variable | Par défaut | Description |
|---|---|---|
| `DISABLE_AUTO_APPLY` | `False` | Réglez sur `true` pour appliquer vous-même les modifications, à l'aide des avis du panneau. |

Les plannings des peers et les sessions du VPN Portal commencent et se terminent toujours à l'heure, quel que soit ce réglage.

## Cache d'état {#status-cache}

Le panneau relève l'état des peers à intervalles réguliers et conserve les relevés récents, afin que les pages se chargent vite et affichent aussitôt le débit.

| Variable | Par défaut | Description |
|---|---|---|
| `WIREGUARD_STATUS_CACHE_ENABLED` | `True` | Active le cache. Les [clusters](../system/cluster.md) en ont besoin. |
| `WIREGUARD_STATUS_CACHE_REFRESH_INTERVAL` | `60` | Secondes entre les relevés : `30`, `60`, `150` ou `300`. |
| `WIREGUARD_STATUS_CACHE_WEB_LOAD_PREVIOUS_COUNT` | `9` | Nombre de relevés antérieurs chargés par la liste des peers, de 0 à 9. |
