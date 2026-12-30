---
title: Modèles de routage
description: Réutilisez les mêmes routes client pour de nombreux peers, et faites-les respecter.
weight: 40
source_hash: 772971facc7f
---

# Modèles de routage

Un modèle de routage définit le trafic que les clients envoient par le VPN. Créez-le une fois et appliquez-le à autant de peers d'une instance que vous le souhaitez.

Il faut le niveau **Administrateur** pour gérer les modèles. Les **gestionnaires de peers** peuvent les appliquer aux peers.

## Types de routes {#route-types}

| Type | Les clients envoient par le VPN | Usage courant |
|---|---|---|
| **Route par défaut** | Tout le trafic (`0.0.0.0/0`) | Protéger des appareils sur un Wi-Fi public |
| **Routes des Pairs sur la même Interface** | Le trafic vers les réseaux annoncés par les peers de la même instance | Atteindre d'autres bureaux |
| **Routes de Tous les Pairs** | Le trafic vers les réseaux annoncés par les peers de toutes les instances | Plusieurs instances qui travaillent ensemble |
| **Routes Personnalisées** | Le trafic vers les réseaux que vous indiquez | Donner accès à des systèmes précis |

Saisissez les routes personnalisées à raison d'une par ligne, sous forme d'adresses réseau en notation CIDR : `192.168.50.0/24`, et non `192.168.50.10/24`. Pour tout le trafic, utilisez **Route par défaut** au lieu de `0.0.0.0/0`.

## Options

- **Modèle par Défaut** : attribué aux nouveaux peers de l'instance. Chaque instance peut en avoir un.
- **Autoriser les Routes Personnalisées des Pairs** : permet à chaque peer d'avoir ses propres routes en plus de celles du modèle.
- **Appliquer la politique de routage** : bloque le trafic vers tout réseau hors des routes. Voir ci-dessous.

## Faire respecter les routes {#enforce-the-routes}

Les routes de la configuration du client ne sont que des instructions. N'importe qui peut modifier le fichier et ajouter un autre réseau. Si la restriction compte, activez **Appliquer la politique de routage** : le pare-feu du serveur rejette alors tout ce qui se trouve hors des routes du peer.

Vous pouvez l'activer sur un modèle ou sur toute l'instance. Les requêtes DNS vers le VPN continuent de fonctionner, et les peers ayant une route par défaut ne sont pas restreints.

## Après la modification d'un modèle {#after-changing-a-template}

Les règles appliquées changent aussitôt sur le serveur, mais les appareils gardent les routes de la configuration qu'ils ont déjà. Réinstallez la configuration sur les clients qui ont besoin des nouvelles routes.
