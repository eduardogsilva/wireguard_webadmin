---
title: Utilisateurs et autorisations
description: Donnez accès au panneau, en le limitant à ce qui est nécessaire.
weight: 10
source_hash: 054cd61c4da6
---

# Utilisateurs et autorisations

Ces comptes gèrent WireGuard WebAdmin lui-même. Pour les personnes qui n'utilisent que le VPN ou vos applications, créez plutôt des comptes dans [Gatekeeper](../access/gatekeeper.md).

Les administrateurs gèrent les utilisateurs dans **Gestion des utilisateurs**.

## Niveaux d'utilisateur {#user-levels}

Chaque niveau inclut les autorisations des précédents.

| Niveau | Ce qu'il ajoute |
|---|---|
| **Analyste de débogage** | État et liste des peers |
| **Lecture seule** | Détails et configurations des peers, et accès en lecture à l'App Gateway, à Gatekeeper et au VPN Portal |
| **Gestionnaire de peers** | Créer et modifier des peers, des plannings et des profils de vitesse, et gérer les appareils du VPN Portal |
| **Gestionnaire WireGuard** | Voir les instances, et gérer le DNS et le pare-feu |
| **Administrateur** | Tout le reste, y compris les instances, les utilisateurs, les applications, le cluster et les clés d'API |

> [!WARNING]
> Les utilisateurs **Lecture seule** peuvent télécharger les configurations des peers, qui contiennent des clés privées. Utilisez **Analyste de débogage** pour les personnes qui ne doivent voir que l'état.

## Autorisations supplémentaires {#additional-permissions}

| Autorisation | Description |
|---|---|
| **Console** | Ouvre la [console](console.md), qui montre l'état de tout le serveur. |
| **Recharger WireGuard**, **Redémarrer WireGuard** | Autorise les boutons correspondants sur la page d'état et dans l'avis de mise à jour. |
| **Filtre avancé** | Pour les utilisateurs limités à des groupes de peers : masque aussi les autres peers dans les données d'état. |

## Groupes de peers {#peer-groups}

Par défaut, un utilisateur voit tous les peers. Pour limiter ce qu'il voit :

1. Cliquez sur **Lister les groupes de peers**, puis sur **Ajouter un groupe de peers**.
2. Sélectionnez des peers individuels, ou des instances entières pour inclure tous leurs peers.
3. Sélectionnez le groupe dans **Groupes de peers**, sur la fiche de l'utilisateur.

Un utilisateur sans groupe sélectionné a accès à tous les peers.

## Mots de passe {#passwords}

Les mots de passe doivent comporter au moins 8 caractères. Lorsque vous changez le mot de passe d'un utilisateur, il est déconnecté partout.

Si vous perdez le mot de passe du seul administrateur, [réinitialisez-le en ligne de commande](../troubleshooting/recovery.md#lost-administrator-password).
