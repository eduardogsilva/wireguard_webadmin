---
title: Vue d'ensemble
description: Les parties de WireGuard WebAdmin et leur fonctionnement commun.
weight: 10
source_hash: 1ed26aacdee4
---

# Vue d'ensemble

## Notions principales {#main-concepts}

- **Instance** : une interface WireGuard sur le serveur, comme `wg0`. Chaque instance a son propre port, ses clés et son réseau privé.
- **Pair** : un appareil ou un serveur distant qui appartient à une instance. Un peer a ses propres clés et une adresse dans le réseau de l'instance.
- **Gatekeeper** : gère les utilisateurs du VPN Portal et de l'App Gateway, et la façon dont ils se connectent : mots de passe, codes d'authentification, fournisseurs OpenID Connect ou codes par e-mail.
- **App Gateway** : un proxy inverse qui publie des applications web en HTTPS et peut exiger d'abord une connexion Gatekeeper.
- **VPN Portal** : une page où les personnes se connectent avec un compte Gatekeeper et gèrent leur propre accès VPN.
- **Utilisateurs du panneau** : les comptes qui gèrent WireGuard WebAdmin. Ils sont distincts des utilisateurs Gatekeeper : un utilisateur du panneau ne peut pas se connecter au VPN Portal, et un utilisateur Gatekeeper ne peut pas ouvrir le panneau.

## Quelle fonctionnalité d'accès choisir ? {#which-access-feature-should-i-use}

| Fonctionnalité | Idéal pour | Qui crée le peer |
|---|---|---|
| Téléchargement ou code QR | Vos propres appareils | Vous |
| [Invitation VPN](../access/vpn-invite.md) | Envoyer une configuration à une personne | Vous |
| [VPN Portal](../access/vpn-portal.md) | Les équipes, l'accès temporaire et l'accès qui exige une connexion régulière | L'utilisateur, dans les limites que vous fixez |
| [App Gateway](../access/app-gateway.md) | Les applications web ouvertes dans un navigateur, sans VPN | Personne : aucun peer n'est nécessaire |

### Le rôle de Gatekeeper {#where-gatekeeper-fits-in}

Le VPN Portal et l'App Gateway n'ont pas d'utilisateurs à eux. Tous deux s'appuient sur [Gatekeeper](../access/gatekeeper.md), où vous gérez en un seul endroit les comptes, les groupes et les méthodes de connexion :

|  | Gatekeeper | VPN Portal | App Gateway |
|---|---|---|---|
| **Décide** | Qui sont les personnes et comment elles se connectent | Qui obtient un accès VPN, pour combien de temps et sur combien d'appareils | Qui peut ouvrir chaque application |
| **Vous créez** | Utilisateurs, groupes, adresses e-mail et domaines autorisés, méthodes d'authentification | Profils | Applications et politiques d'accès |

Le même compte peut servir aux deux. Par exemple, une personne du groupe *Support* peut utiliser le VPN et ouvrir le wiki interne avec le même mot de passe. Lorsque vous désactivez ce compte dans Gatekeeper, elle perd l'accès aux deux.

Configurez Gatekeeper avant de créer un profil du VPN Portal ou de protéger une application. Les applications publiques n'en ont pas besoin.

## Conteneurs {#containers}

| Conteneur | Rôle |
|---|---|
| `wireguard-webadmin` | Le panneau, les interfaces WireGuard et le pare-feu |
| `wireguard-webadmin-cron` | Exécute les tâches planifiées, comme les plannings des peers et la fin des sessions du VPN Portal |
| `wireguard-webadmin-rrdtool` | Enregistre l'historique du trafic |
| `wireguard-webadmin-dns` | Répond aux requêtes DNS des clients VPN |
| `wireguard-webadmin-caddy` | Gère HTTPS et l'App Gateway |
| `wireguard-webadmin-auth-gateway` | Affiche la page de connexion des applications protégées et vérifie l'accès |

Les deux derniers ne font partie que du fichier Compose qui inclut Caddy.

## Application des modifications {#applying-changes}

Par défaut, la plupart des modifications prennent effet dès l'enregistrement. Lorsqu'il reste quelque chose à appliquer, le panneau affiche un avis avec le bouton pour le faire.

Les modifications des instances et du pare-feu font exception. Elles affichent l'avis **Mise à jour requise**, avec deux options :

- **Mettre à jour et recharger le service** met à jour les peers et maintient les connexions en cours.
- **Mettre à jour et redémarrer le service** arrête et démarre les interfaces. À utiliser pour une nouvelle instance, une nouvelle adresse ou des modifications du pare-feu. Les clients connectés sont interrompus un instant.

Pour vérifier et appliquer vous-même chaque modification, réglez [`DISABLE_AUTO_APPLY`](environment-variables.md#applying-changes) sur `true`.
