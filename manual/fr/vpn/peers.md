---
title: Peers
description: Ajoutez des appareils, partagez leur configuration et contrôlez leur accès.
weight: 20
source_hash: 0a390d87d9f1
---

# Peers

Un peer est un appareil qui se connecte à une instance. Créez un peer par appareil : si deux appareils partagent une configuration, ils se déconnectent sans cesse l'un l'autre.

Il faut le niveau **Gestionnaire de peers** pour créer ou modifier des peers. Les utilisateurs **Lecture seule** peuvent voir les peers et télécharger leur configuration, qui contient des clés privées.

## La liste des peers {#the-peer-list}

**Peers** affiche les peers d'une instance à la fois. Chacun indique son dernier handshake, son débit, ses totaux de transfert et ses adresses. Vous pouvez rechercher, filtrer par état, passer de la grille à la liste et faire glisser les peers dans l'ordre de votre choix.

Un peer apparaît actif tant que son dernier handshake est récent. WireGuard ne communique que lorsqu'il y a du trafic : un appareil connecté mais au repos peut donc sembler inactif.

## Créer un peer {#create-a-peer}

Cliquez sur **Créer un peer**. Le peer reçoit ses clés, une clé pré-partagée et la prochaine adresse libre, ainsi que le modèle de routage et le profil de vitesse par défaut de l'instance. Vous pouvez ensuite l'ajuster sur sa page.

## Envoyer la configuration à l'appareil {#send-the-configuration-to-the-device}

- Affichez le **QR Code** et scannez-le avec l'application WireGuard.
- Téléchargez le **fichier de configuration** et importez-le.
- Créez une [invitation VPN](../access/vpn-invite.md) pour envoyer un lien temporaire.

> [!NOTE]
> Les modifications des routes, du DNS, des clés ou de l'adresse du serveur n'atteignent pas les appareils déjà configurés. Réinstallez-y la configuration.

## Suspendre un peer {#suspend-a-peer}

La suspension empêche un peer de se connecter et conserve tout le reste : ses clés, son adresse et son historique de trafic. Dans **État du Peer**, vous pouvez :

- le suspendre ou le réactiver maintenant ;
- planifier l'un ou l'autre pour plus tard, au moins 10 minutes à l'avance ;
- noter une raison.

Pour un accès qui se répète chaque semaine, utilisez plutôt le planificateur.

## Planifier l'accès {#schedule-access}

Pour qu'un peer ne puisse se connecter que certains jours et à certaines heures, créez un planning dans le [Planificateur](scheduler.md) et sélectionnez-le dans **Calendrier du Peer**. La page du peer indique alors quand il sera activé et désactivé.

Le planning commence à agir à son prochain changement d'état : il ne bloque donc pas le peer immédiatement. Voir [L'utiliser sur un peer](scheduler.md#use-it-on-a-peer).

## Adresses et routes {#addresses-and-routes}

Un peer a deux listes de réseaux, qui jouent des rôles différents.

### IP autorisées sur le serveur {#allowed-ips-on-the-server}

Elles indiquent au serveur quelles adresses appartiennent au peer.

- **Priorité 0** est l'adresse du peer lui-même, dans le réseau de l'instance.
- **Priorité 1 ou plus** désigne les réseaux *derrière* le peer. Ajoutez `192.168.50.0/24` ici si le peer est le routeur d'un bureau que d'autres peers doivent atteindre.

Un réseau ne peut être routé que vers un seul peer d'une instance, et vers une seule instance.

### Routes sur le client {#routes-on-the-client}

Elles indiquent à l'appareil quel trafic envoyer par le VPN et sont écrites dans son fichier de configuration. Sans routes, le client envoie tout (`0.0.0.0/0`).

Si de nombreux peers ont besoin des mêmes routes, utilisez un [modèle de routage](routing-templates.md). Un modèle peut aussi empêcher les peers d'avoir leurs propres routes.

> [!TIP]
> Pour que les peers atteignent le réseau d'un bureau, le peer du bureau l'annonce côté serveur, et les autres peers ont besoin d'une route vers celui-ci côté client.

## Autres paramètres {#other-settings}

| Paramètre | Description |
|---|---|
| **Keep‑alive persistant** | Secondes entre les paquets qui maintiennent la connexion ouverte à travers le NAT. La valeur par défaut de 25 convient à la plupart des réseaux. |
| **Profil de vitesse** | [Limites](speed-profiles.md) de téléchargement et d'envoi. |
| **Clés** | Remplace les clés. L'appareil a besoin de la nouvelle configuration, et son historique de trafic est conservé. |
| **Point de terminaison** | Fait se connecter ce serveur à un [serveur WireGuard distant](remote-servers.md). |

Si vous retirez la clé privée d'un peer, le panneau ne peut plus produire de configuration complète pour lui. Le client doit ajouter la clé à la main.

## Supprimer un peer {#delete-a-peer}

Supprimer un peer supprime aussi son historique de trafic. Si vous risquez d'en avoir besoin, suspendez plutôt le peer.
