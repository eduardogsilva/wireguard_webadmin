---
title: Installation
description: Installez WireGuard WebAdmin avec Docker Compose.
weight: 20
source_hash: d157f6bf3d1d
---

# Installation

WireGuard WebAdmin fonctionne avec Docker. Vous avez le choix entre deux fichiers Compose :

| Fichier Compose | À utiliser quand |
|---|---|
| `docker-compose-caddy.yml` (recommandé) | Vous voulez un HTTPS prêt à l'emploi et des fonctionnalités comme l'App Gateway |
| `docker-compose-no-caddy.yml` | Vous avez déjà un proxy inverse qui gère HTTPS |

## Prérequis {#requirements}

- Un serveur Linux avec Docker et Docker Compose. Le noyau doit prendre en charge WireGuard, comme c'est le cas des distributions actuelles.
- Un nom de domaine qui pointe vers le serveur, comme `vpn.example.com`.
- Ces ports, ouverts dans le pare-feu du serveur et dans celui de votre fournisseur cloud :

| Port | Utilisé pour |
|---|---|
| 80 et 443 TCP | Le panneau et les applications publiées (avec Caddy) |
| 51820-51839 UDP | Instances WireGuard |
| 8080-8089 TCP | [Redirection de ports](../network/firewall.md#port-forwarding), seulement si vous l'utilisez |

Les plages de WireGuard et de la redirection de ports viennent du fichier Compose. Modifiez sa section `ports` s'il vous en faut d'autres.

## Installer avec Caddy {#install-with-caddy}

1. Créez un répertoire et téléchargez le fichier Compose :

   ```bash
   mkdir wireguard_webadmin && cd wireguard_webadmin
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

2. Créez un fichier nommé `.env` dans le même répertoire :

   ```env
   SERVER_ADDRESS=vpn.example.com
   DEBUG_MODE=False
   TIMEZONE=America/New_York
   ```

   `SERVER_ADDRESS` doit être exactement l'adresse que vous saisirez dans le navigateur, sans `https://`. Voir [Variables d'environnement](environment-variables.md) pour les autres paramètres.

3. Démarrez les conteneurs :

   ```bash
   docker compose up -d
   ```

4. Ouvrez `https://vpn.example.com` et créez le premier administrateur.

> [!WARNING]
> Tant que le premier compte n'existe pas, quiconque ouvre le panneau peut le créer. Faites cette étape juste après le démarrage des conteneurs.

Caddy demande le certificat de lui-même. Pour cela, le domaine doit pointer vers le serveur et le port 80 ou 443 doit être joignable depuis Internet. Si le certificat n'est pas encore prêt, attendez une minute et rechargez la page.

## Installer sans Caddy {#install-without-caddy}

Suivez les mêmes étapes avec l'autre fichier :

```bash
wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-no-caddy.yml
```

Le panneau écoute alors sur `127.0.0.1:8000` : seul le serveur lui-même peut le joindre. Faites pointer votre proxy inverse vers cette adresse et configurez-le pour :

- servir le panneau en HTTPS ;
- transmettre l'en-tête `Host` d'origine ;
- envoyer l'adresse du visiteur dans `X-Forwarded-For`.

L'App Gateway n'est pas disponible avec cette installation. Le VPN Portal et l'invitation VPN fonctionnent toujours à travers votre propre proxy.

## Étape suivante {#next-step}

Continuez avec les [Premiers pas](first-steps.md) pour connecter votre premier appareil.
