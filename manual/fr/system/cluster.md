---
title: Cluster
description: Exécutez WireGuard sur plusieurs serveurs, gérés depuis un seul panneau.
weight: 30
source_hash: 740e3b41dc55
---

# Cluster

Un cluster comprend un **serveur primaire**, qui héberge le panneau, et un ou plusieurs **workers**. Vous gérez tout sur le serveur primaire, et les workers en reçoivent leur configuration.

## Choisir un mode {#choose-a-mode}

|  | Miroir | Distribué |
|---|---|---|
| **Instances** | Chaque serveur les exécute toutes | Chaque instance s'exécute sur un serveur |
| **Les peers se connectent à** | N'importe quel serveur | Le serveur de leur instance |
| **Convient pour** | La disponibilité et les serveurs dans plusieurs régions | Des sites séparés ou la répartition de la charge |

En mode miroir, chaque serveur ne route que vers les peers qui lui sont connectés. Deux peers sur des serveurs différents ne communiquent pas par le VPN : le mode distribué convient donc mieux s'il vous faut des chemins fixes entre sites.

En mode distribué, les règles de pare-feu ne peuvent pas être liées à une interface précise comme `wg0`. Utilisez plutôt des adresses ou `wg+`.

## Configurer le cluster {#set-up-the-cluster}

### 1. L'activer sur le serveur primaire {#1-enable-it-on-the-primary-server}

Ouvrez **Cluster**, allez dans les paramètres, choisissez le mode et activez **Cluster activé**. Le [cache d'état](../getting-started/environment-variables.md#status-cache) doit être activé, ce qui est le cas par défaut.

### 2. Ajouter un worker {#2-add-a-worker}

Ajoutez un worker et remplissez le formulaire :

| Champ | Description |
|---|---|
| **Nom** | Identifie le worker. |
| **Nom d’hôte** | L'adresse que les clients utilisent pour se connecter à ce worker. Elle est écrite dans leur configuration. |
| **Pays**, **Ville** | Affichés aux personnes lorsqu'elles choisissent un serveur. |
| **Jeton** | Le secret avec lequel le worker s'identifie. Traitez-le comme un mot de passe. |
| **Verrouillage IP**, **Adresse IP** | N'accepte le worker que depuis cette adresse. |

### 3. Démarrer le worker {#3-start-the-worker}

Sur l'autre serveur, avec Docker installé :

1. Créez un répertoire et téléchargez l'un des fichiers Compose :

   | Fichier | Ce que le worker exécute |
   |---|---|
   | `cluster_node.yml` | WireGuard, pare-feu et DNS |
   | `cluster_node-gateway.yml` | La même chose, plus l'App Gateway. Nécessite les ports 80 et 443. |

   ```bash
   mkdir wireguard_worker && cd wireguard_worker
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/cluster_node.yml
   ```

2. Créez le fichier `.env` :

   ```env
   MASTER_SERVER_ADDRESS=https://vpn.example.com
   TOKEN=the-token-shown-in-the-panel
   TIMEZONE=America/New_York
   ```

3. Démarrez-le :

   ```bash
   docker compose up -d
   ```

Ouvrez aussi les ports UDP de vos instances sur ce serveur. En une ou deux minutes, le worker apparaît en ligne et synchronisé dans le panneau.

> [!NOTE]
> Si le panneau est protégé par l'App Gateway, ajoutez une route publique pour `/api`. Les workers ne peuvent pas passer par une page de connexion.

### 4. Donner le bon serveur aux clients {#4-give-clients-the-right-server}

Lorsque vous téléchargez une configuration ou envoyez une invitation en mode miroir, choisissez le serveur auquel le client doit se connecter. En mode distribué, choisissez le **Serveur** de chaque instance dans son formulaire ; les configurations l'utilisent automatiquement.

## Publier des applications sur les workers {#publish-applications-on-workers}

Les workers qui utilisent `cluster_node-gateway.yml` peuvent publier des applications de l'[App Gateway](../access/app-gateway.md). Sélectionnez-les dans l'application.

- Faites pointer le domaine de l'application vers le worker.
- Utilisez la validation DNS ou un certificat auto-signé. La validation HTTP n'est pas disponible sur les workers. Le serveur primaire obtient les certificats et les leur envoie.

## N'utiliser le serveur primaire que comme panneau {#use-the-primary-only-as-a-panel}

En mode miroir, désactivez **Habilitation primaire de WireGuard** pour laisser le VPN aux workers. Le serveur primaire arrête alors ses interfaces et n'est plus proposé aux clients.

## Vérifier les workers {#check-the-workers}

La liste indique si chaque worker est en ligne et synchronisé. Un worker est considéré hors ligne après 10 minutes sans contact. Ouvrez-en un pour voir l'état de chaque partie de sa configuration et de ses services.

| Message | Que faire |
|---|---|
| **Le worker n'est pas activé** | Activez-le dans le panneau. |
| **Le cluster n'est pas activé** | Activez **Cluster activé**. |
| Le verrouillage IP est activé, mais l'adresse est différente | Corrigez l'**Adresse IP**, ou désactivez **Verrouillage IP**. |
| **La mise à jour du worker est requise** | [Mettez le worker à jour](#update-the-workers). |

Si le serveur primaire est hors ligne, les workers continuent avec la dernière configuration reçue. Un worker que vous désactivez arrête ses interfaces.

## Mettre à jour les workers {#update-the-workers}

Mettez d'abord à jour le [serveur primaire](../getting-started/upgrade-and-backup.md). Puis, sur chaque worker :

```bash
docker compose pull
docker compose up -d
```

> [!WARNING]
> Un worker trop ancien pour le serveur primaire arrête ses interfaces et ses applications publiées jusqu'à sa mise à jour. Prévoyez de mettre à jour les workers juste après le serveur primaire.

## Passer d'un fichier Compose à l'autre {#switch-between-the-two-compose-files}

Téléchargez l'autre fichier à la place de `docker-compose.yml` et exécutez :

```bash
docker compose up -d --remove-orphans
```

## Retirer un worker {#remove-a-worker}

En mode distribué, déplacez d'abord ses instances vers un autre serveur. Arrêtez ensuite les conteneurs sur le worker et supprimez-le du panneau.
