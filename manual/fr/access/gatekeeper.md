---
title: Gatekeeper
description: Définissez qui peut se connecter à vos applications et au VPN Portal, et comment.
weight: 10
source_hash: d17877532fa8
---

# Gatekeeper

Gatekeeper contient les comptes et les méthodes de connexion utilisés par l'[App Gateway](app-gateway.md) et le [VPN Portal](vpn-portal.md). Configurez-les une fois ici, puis sélectionnez-les partout où vous en avez besoin.

Les comptes Gatekeeper ne donnent pas accès au panneau. Ceux-ci se gèrent dans [Gestion des utilisateurs](../system/users.md).

## Méthodes d'authentification {#authentication-methods}

| Méthode | Comment les utilisateurs se connectent |
|---|---|
| **Mot de passe local** | Avec un nom d'utilisateur et un mot de passe créés dans Gatekeeper |
| **Mot de passe à usage unique (TOTP)** | Avec un code d'une application d'authentification, généralement comme seconde étape |
| **OpenID Connect (OIDC)** | Avec un compte existant, comme Google ou Microsoft |
| **Code par e‑mail** | Avec un code à 6 chiffres envoyé à leur adresse e-mail |
| **Liste d'adresses IP** | Rien à saisir : l'accès dépend de l'adresse depuis laquelle ils se connectent |

### Quelles méthodes peuvent être combinées {#which-methods-can-be-combined}

Tout ce que vous sélectionnez est exigé. Le mot de passe local et TOTP ensemble demandent le mot de passe *et* le code.

Choisissez une façon d'identifier la personne (mot de passe local, OIDC ou code par e-mail), puis ajoutez TOTP ou une liste d'adresses IP si vous voulez un contrôle supplémentaire. Les listes d'adresses IP ne fonctionnent que dans l'App Gateway.

## Mots de passe locaux {#local-passwords}

1. Dans **Méthodes d'authentification**, ajoutez une méthode du type **Mot de passe local**. Une seule suffit.
2. Dans **Groupes**, créez un groupe, comme *Support*.
3. Dans **Utilisateurs**, créez les utilisateurs et ajoutez-les au groupe.
4. Sélectionnez la méthode et le groupe dans une politique d'accès ou un profil du VPN Portal.

Les utilisateurs sans groupe ne peuvent se connecter nulle part. Les mots de passe doivent comporter au moins 8 caractères, avec une majuscule, une minuscule et un chiffre.

L'adresse e-mail d'un utilisateur est donnée à titre indicatif. Elle ne lui permet pas de se connecter avec OIDC ou un code par e-mail.

## Codes d'authentification (TOTP) {#authenticator-codes-totp}

Il y a deux façons d'utiliser TOTP :

- **Un secret par utilisateur**, défini dans la fiche de l'utilisateur. C'est le meilleur choix : vous pouvez remplacer le secret d'une personne sans affecter les autres.
- **Un secret partagé**, défini dans la méthode d'authentification. Il sert à ceux qui n'ont pas le leur, y compris ceux qui se connectent avec OIDC ou un code par e-mail.

Lorsque vous définissez un secret, saisissez un code de l'application d'authentification pour confirmer qu'il fonctionne.

## OpenID Connect

Vous devez enregistrer une application chez votre fournisseur, qui vous donne un client ID et un client secret.

1. Chez votre fournisseur, créez une *application web* et ajoutez les adresses de redirection nécessaires :

   | Utilisé par | Adresse de redirection |
   |---|---|
   | App Gateway | `https://app.example.com/auth-gateway/login/oidc/callback`, une pour chaque nom d'hôte publié |
   | VPN Portal | `https://vpn.example.com/portal/oidc/callback/`, à l'adresse du panneau |

2. Dans Gatekeeper, ajoutez une méthode du type **OpenID Connect (OIDC)** avec l'adresse de l'issuer, le client ID et le client secret.
3. Dans **E-mails et domaines autorisés**, ajoutez les personnes autorisées à se connecter.

Votre fournisseur renvoie le navigateur vers ces adresses : il suffit donc que le navigateur de l'utilisateur puisse les joindre. Elles n'ont pas besoin d'être ouvertes sur Internet.

### Google

- Issuer: `https://accounts.google.com`
- Dans la console Google Cloud, configurez l'écran de consentement et créez un client OAuth du type *Application Web*.
- Tant que l'application Google est en mode test, seuls les utilisateurs de test que vous y indiquez peuvent se connecter.

### Microsoft

- Issuer : `https://login.microsoftonline.com/<tenant-id>/v2.0`
- Utilisez l'ID de votre propre tenant. Les adresses partagées `common`, `organizations` et `consumers` ne sont pas acceptées, car elles autorisent les comptes de n'importe quelle organisation.

### Autoriser tous les comptes du fournisseur {#allow-any-account-of-the-provider}

Cette option ignore la liste des adresses e-mail autorisées. Ne l'utilisez qu'avec un fournisseur dont tous les comptes sont les vôtres, comme un serveur Keycloak géré par votre entreprise. Elle n'est pas disponible pour Google, où n'importe qui peut créer un compte.

## Codes par e-mail {#email-codes}

La personne saisit son adresse e-mail et reçoit un code valable 10 minutes. Il n'y a aucun mot de passe à retenir, ce qui rend cette méthode pratique pour les invités.

Elle nécessite des [paramètres e-mail](../system/email.md) fonctionnels et au moins une entrée dans **E-mails et domaines autorisés**. La page de connexion ne révèle pas si une adresse est autorisée : une personne qui ne reçoit jamais de code n'est peut-être tout simplement pas dans la liste.

## Adresses e-mail et domaines autorisés {#allowed-emails-and-domains}

OIDC et le code par e-mail n'acceptent que les adresses indiquées ici. Une liste vide refuse tout le monde.

- Une **adresse e-mail** autorise une personne.
- Un **domaine** autorise toutes ses adresses. Les sous-domaines ne sont pas inclus : `example.com` ne couvre pas `sales.example.com`.
- Une adresse e-mail est prioritaire sur son domaine. Pour bloquer une personne d'un domaine autorisé, ajoutez son adresse e-mail et désactivez-la.

## Listes d'adresses IP {#ip-address-lists}

Chaque entrée autorise ou refuse une adresse ou un réseau, comme `203.0.113.0/24`. Lorsque plusieurs entrées correspondent, la plus précise s'applique : vous pouvez donc autoriser un réseau et refuser l'une de ses adresses. Les adresses qui ne correspondent à rien sont refusées.

Si le serveur est derrière un CDN ou un autre proxy, il peut voir l'adresse du proxy au lieu de celle du visiteur. Vérifiez-le avant de vous fier à une liste d'adresses IP.

## Accès temporaire {#temporary-access}

Les utilisateurs, les adresses e-mail, les domaines et les adresses IP ont tous les trois mêmes paramètres :

| Paramètre | Description |
|---|---|
| **Activé** | Désactivez-le pour suspendre l'accès sans supprimer l'entrée. |
| **Valable à partir du** | L'accès commence à ce moment. Laissez vide pour qu'il commence immédiatement. |
| **Valable jusqu'au** | L'accès prend fin à ce moment. Laissez vide pour qu'il n'expire jamais. |

La liste indique si chaque entrée est active, planifiée, expirée ou désactivée. Perdre l'accès met aussi fin aux sessions ouvertes : l'App Gateway demande une nouvelle connexion à la requête suivante, et les sessions du VPN Portal se terminent en une minute environ.

> [!WARNING]
> Une adresse IP avec l'action **Refuser** cesse de bloquer lorsqu'elle est désactivée ou expirée.
