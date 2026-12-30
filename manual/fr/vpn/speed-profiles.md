---
title: Profils de vitesse
description: Limitez la vitesse de téléchargement et d'envoi des peers.
weight: 60
source_hash: 06481304e93f
---

# Profils de vitesse

Un profil de vitesse limite la rapidité à laquelle un peer peut télécharger et envoyer. Chaque peer dispose de la limite entière ; elle n'est pas partagée entre les peers qui utilisent le profil.

## Créer un profil {#create-a-profile}

Allez dans **Profils de Vitesse** et cliquez sur **Ajouter un Profil**.

| Champ | Description |
|---|---|
| **Téléchargement (Mbit/s)** | Trafic qui arrive au peer. `0` signifie sans limite. |
| **Envoi (Mbit/s)** | Trafic que le peer envoie. `0` signifie sans limite. |
| **Rafale de téléchargement (Mo)**, **Rafale d'envoi (Mo)** | Données qui peuvent passer à pleine vitesse avant que la limite ne s'applique. |

Définissez au moins l'une des deux limites.

Les vitesses sont en méga*bits* par seconde, alors que les outils de téléchargement affichent généralement des méga*octets*. Une limite de 10 Mbit/s apparaît comme environ 1,25 Mo/s.

Une rafale de 5 à 10 Mo permet aux pages web de se charger vite, tandis que les longs téléchargements se stabilisent à la limite.

## Appliquer un profil {#apply-a-profile}

- **À un peer** : ouvrez le peer et modifiez sa limite de vitesse.
- **Aux nouveaux peers d'une instance** : sélectionnez-le comme **Profil de Vitesse par Défaut** de l'[instance](instances.md). Les peers existants ne changent pas.
- **Aux utilisateurs du VPN Portal** : sélectionnez-le dans le [profil](../access/vpn-portal.md).

Les peers sans profil n'ont pas de limite.
