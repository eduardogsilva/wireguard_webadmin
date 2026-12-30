---
title: Instances
description: Créez et gérez les interfaces WireGuard du serveur.
weight: 10
source_hash: fe242092ef06
---

# Instances

Une instance est une interface WireGuard sur le serveur : `wg0`, `wg1` et ainsi de suite. Une seule suffit dans la plupart des cas. Créez-en d'autres pour séparer des groupes, par exemple le personnel et les prestataires.

Il faut le niveau **Gestionnaire WireGuard** pour voir les instances et **Administrateur** pour les modifier.

## Créer une instance {#create-an-instance}

Allez dans **WireGuard** et cliquez sur **Créer une instance**. Le formulaire est déjà rempli avec de nouvelles clés et les prochains ID, port et réseau libres.

| Champ | Description |
|---|---|
| **Nom à afficher** | Un nom pour votre propre repère. |
| **ID de l’instance** | Le numéro de l'interface. `0` crée `wg0`. |
| **Clé privée**, **Clé publique** | Les clés du serveur. |
| **Adresse publique** | Le domaine ou l'adresse IP auquel les clients se connectent. Écrit dans leur configuration. |
| **Port d’écoute** | Le port UDP. Il doit être unique, publié dans le fichier Compose et ouvert dans votre pare-feu. |
| **Adresse IP interne**, **Masque** | L'adresse du serveur dans le VPN et la taille du réseau. Les réseaux ne peuvent pas se chevaucher. |
| **Intervalle d’actualisation Web** | Fréquence d'actualisation de la liste des peers, en secondes. Lorsque le [cache d'état](../getting-started/environment-variables.md#status-cache) est activé, elle suit l'intervalle du cache. |
| **DNS primaire**, **DNS secondaire** | Serveurs DNS des clients. L'adresse interne de l'instance utilise le [service DNS intégré](../network/dns.md). |
| **Domaines de recherche DNS** | Domaines que le client essaie lorsqu'un nom court est utilisé. Avec `example.com`, ouvrir `intranet` recherche `intranet.example.com`. |
| **Appliquer la politique de routage** | Bloque le trafic vers les réseaux absents des routes du peer. Voir [Modèles de routage](routing-templates.md#enforce-the-routes). |
| **Profil de Vitesse par Défaut** | Le [profil de vitesse](speed-profiles.md) attribué aux nouveaux peers. |

Dans un [cluster](../system/cluster.md) distribué, le formulaire comporte aussi un champ **Serveur**, qui sélectionne le serveur exécutant l'instance.

Après l'enregistrement, utilisez l'avis **Mise à jour requise** pour appliquer la modification. Choisissez **Mettre à jour et redémarrer le service** pour une nouvelle instance ou une nouvelle adresse.

## Modifier une instance en service {#change-an-instance-in-use}

Certaines valeurs font partie de la configuration installée sur chaque client. Si vous modifiez la clé publique, l'adresse publique, le port, l'adresse interne ou le DNS, les clients ont besoin d'une nouvelle configuration.

## Supprimer une instance {#delete-an-instance}

Ouvrez l'instance, cliquez sur **Supprimer** et saisissez la confirmation affichée, comme `delete wg0`. Une instance qui a encore des peers ou des profils du [VPN Portal](../access/vpn-portal.md) ne peut pas être supprimée.
