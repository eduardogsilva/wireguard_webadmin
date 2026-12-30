---
title: Historique du trafic
description: Voyez le volume de trafic des peers et des instances au fil du temps.
weight: 70
source_hash: 5880b86ab9c9
---

# Historique du trafic

Le trafic de chaque peer et de chaque instance est enregistré toutes les 5 minutes. Ouvrez un peer ou une instance pour voir son graphique. Celui d'un peer montre aussi quand il était en ligne, d'après ses handshakes.

## Durée de conservation {#how-long-it-is-kept}

Les données anciennes sont moyennées sur des intervalles plus longs, afin que l'historique ne grossisse pas indéfiniment :

| Détail | Conservé environ |
|---|---|
| 5 minutes | 5 jours |
| 30 minutes | 14 jours |
| 2 heures | 64 jours |
| 1 jour | 2 ans |

Il faut quelques minutes à un nouveau peer pour afficher ses premières données.

## Ce que devient l'historique lorsque... {#what-happens-to-the-history-when}

- **vous changez les clés d'un peer** : il est conservé.
- **vous suspendez un peer** : il est conservé.
- **vous supprimez un peer** : il est supprimé aussi.

## Totaux pour la facturation ou les rapports {#totals-for-billing-or-reports}

L'endpoint [`peer_traffic`](../api/reference.md#peer_traffic) renvoie les totaux de téléchargement et d'envoi d'un peer entre deux dates. Demandez-les tant que les données détaillées existent : les périodes plus anciennes sont moins exactes à leurs extrémités.
