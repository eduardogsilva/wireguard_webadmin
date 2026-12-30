---
title: Planificateur
description: N'autorisez l'accès VPN que certains jours et à certaines heures.
weight: 50
source_hash: 0f835d3093bb
---

# Planificateur

Le planificateur contrôle *quand* les personnes peuvent utiliser le VPN. Vous créez un profil de planification avec les jours et heures où l'accès est autorisé, comme les heures de bureau, et vous l'utilisez à deux endroits :

| Utilisé dans | Ce qu'il contrôle |
|---|---|
| Un [peer](peers.md#schedule-access) | Quand cet appareil peut se connecter |
| Un [profil du VPN Portal](../access/vpn-portal.md#session) | Quand une session peut être ouverte, et quand les sessions ouvertes prennent fin |

Le même planning peut servir à un nombre quelconque de peers et de profils du portail. Il faut le niveau **Gestionnaire de peers** pour gérer les plannings.

## Créer un planning {#create-a-schedule}

1. Allez dans **Planificateur** et cliquez sur **Ajouter un Profil**.
2. Donnez-lui un nom, comme *Heures de bureau*, et enregistrez.
3. Rouvrez le profil et cliquez sur **Ajouter um Intervalle** pour chaque période où l'accès est autorisé.

Un intervalle a un jour et une heure de début, et un jour et une heure de fin. Le graphique de la page montre la semaine obtenue.

### Règles des intervalles {#rules-for-intervals}

- Chaque intervalle dure au moins 10 minutes.
- Les intervalles ne peuvent pas se chevaucher et doivent être espacés d'au moins 10 minutes.
- Les heures suivent le fuseau horaire du serveur, défini dans [`TIMEZONE`](../getting-started/environment-variables.md#general), et non celui de l'utilisateur.

> [!NOTE]
> Un planning sans intervalle ne restreint pas l'accès.

## Exemples {#examples}

**Heures de bureau, du lundi au vendredi**

| Début | Fin |
|---|---|
| Lundi 08:00 | Lundi 18:00 |
| Mardi 08:00 | Mardi 18:00 |
| Mercredi 08:00 | Mercredi 18:00 |
| Jeudi 08:00 | Jeudi 18:00 |
| Vendredi 08:00 | Vendredi 18:00 |

**Fenêtre de maintenance nocturne qui dépasse minuit**

| Début | Fin |
|---|---|
| Lundi 22:00 | Mardi 04:00 |
| Mercredi 22:00 | Jeudi 04:00 |

**Week-end entier**

| Début | Fin |
|---|---|
| Vendredi 18:00 | Lundi 08:00 |

## L'utiliser sur un peer {#use-it-on-a-peer}

Ouvrez le peer et sélectionnez le profil dans **Calendrier du Peer**. Dès lors, le peer est désactivé à la fin de chaque intervalle et activé au début du suivant, généralement en moins d'une minute. Sa page affiche les deux moments dans **Prochaine activation** et **Prochaine désactivation**.

> [!IMPORTANT]
> Un planning agit sur un peer au début ou à la fin d'un intervalle, et non lorsque vous le sélectionnez. Si vous appliquez *Heures de bureau* à un peer activé un samedi, il peut encore se connecter jusqu'au lundi à 18:00. Pour le bloquer aussitôt, [suspendez le peer](peers.md#suspend-a-peer) et planifiez sa réactivation pour le début du prochain intervalle.

Un peer suspendu reste désactivé pendant ses heures planifiées, jusqu'à ce que vous le réactiviez.

## L'utiliser dans le VPN Portal {#use-it-in-the-vpn-portal}

Sélectionnez le planning dans **Profil de Planification**, sous l'onglet **Session** du [profil du portail](../access/vpn-portal.md#session). Il prend effet en moins d'une minute :

- En dehors des heures autorisées, les personnes peuvent se connecter au portail mais pas activer l'accès. La page leur indique quand il sera de nouveau disponible.
- Les sessions ouvertes prennent fin avec l'intervalle, même si leur durée n'est pas atteinte. Par exemple, avec des sessions de 12 heures et *Heures de bureau*, une personne qui se connecte à 14:00 est déconnectée à 18:00.

Les personnes peuvent réactiver l'accès à l'intervalle suivant.

## Modifier ou retirer un planning {#change-or-remove-a-schedule}

Les modifications des intervalles affectent tout ce qui utilise le planning. Le VPN Portal les suit en moins d'une minute, et les peers à partir du prochain début ou de la prochaine fin d'intervalle.

Pour ne plus restreindre un peer, ouvrez-le et videz le profil dans **Calendrier du Peer**. Si le peer était désactivé par le planning, il est activé immédiatement.

> [!WARNING]
> Retirez le planning de ses peers *avant* de le supprimer ou d'enlever son dernier intervalle. Sinon, un peer désactivé à ce moment-là peut le rester. **Afficher les Peers**, sur la page du planning, liste les peers qui l'utilisent.

Un planning utilisé par un profil du VPN Portal ne peut pas être supprimé. Retirez-le d'abord du profil.

## Planning ou suspension ? {#schedule-or-suspension}

| Vous voulez... | Utilisez |
|---|---|
| Autoriser l'accès aux mêmes heures chaque semaine | Un planning |
| Bloquer un appareil maintenant, ou à une date précise | [Suspendre le peer](peers.md#suspend-a-peer) |
| Donner accès jusqu'à une certaine date | **Valable jusqu'au** dans [Gatekeeper](../access/gatekeeper.md#temporary-access), ou une suspension planifiée du peer |

## Un peer est désactivé alors qu'il devrait être actif {#a-peer-is-off-when-it-should-be-on}

1. Vérifiez que le peer n'est pas suspendu.
2. Comparez l'heure du serveur avec le planning. Un `TIMEZONE` erroné décale tous les intervalles.
3. Vérifiez que le conteneur `wireguard-webadmin-cron` est en cours d'exécution. C'est lui qui applique les plannings.
