---
title: Sécurité de l'App Gateway
description: Limites de session, protection contre la force brute, blocage des scanners et sessions actives.
weight: 30
source_hash: cef7a161b081
---

# Sécurité de l'App Gateway

Ces paramètres s'appliquent à toutes les applications. Une application peut aussi avoir les siens, qui remplacent les paramètres globaux.

Les valeurs par défaut conviennent à la plupart des installations.

## Sessions

| Paramètre | Par défaut | Description |
|---|---|---|
| **Durée de la session** | 12 heures | Comptée à partir de la connexion. Il faut ensuite se reconnecter, même si la personne est en train d'utiliser l'application. |
| **Délai d'inactivité** | Désactivé | Met fin à la session après une période sans utilisation : au moins 10 minutes, ou `0` pour désactiver. |
| **Cookie de session persistant** |  | Garde la session ouverte après la fermeture du navigateur. |

## Protection contre la recherche de mots de passe {#protection-against-password-guessing}

| Paramètre | Par défaut | Description |
|---|---|---|
| **Limite de connexions (tentatives par minute)** | 5 | Compte toutes les tentatives, réussies ou non. |
| **Tentatives échouées par heure, par IP** | 20 | Ne compte que les mots de passe et codes erronés. `0` signifie sans limite. |
| **Difficulté du proof of work** | Normale | Fait résoudre un petit calcul au navigateur avant la connexion. |
| **Doubler la difficulté après chaque tentative échouée** |  | Ralentit une adresse qui échoue de façon répétée. Revient à la normale après 15 minutes sans échec. |

Le proof of work s'exécute en arrière-plan, généralement pendant la saisie. Il n'y a aucune image à identifier et rien n'est envoyé à des tiers, mais essayer des milliers de mots de passe devient coûteux. Les téléphones et les anciens ordinateurs mettent plus de temps : évitez donc les niveaux les plus élevés pour les applications publiques.

## Bloquer les scanners {#block-scanners}

Les scanners automatiques cherchent des fichiers qui ne devraient jamais être publics, comme `/.env` ou `/wp-admin/`. Lorsque **Bloquer les IP qui demandent un chemin honeypot** est activé, demander l'un de ces chemins bloque l'adresse pendant un moment : 60 minutes par défaut.

- N'utilisez que des chemins qui n'existent pas dans votre application. Si vous publiez un site WordPress, retirez `/wp-admin/*` de la liste.
- Ajoutez vos propres réseaux à **Réseaux exemptés du blocage des scanners**, afin qu'un test de sécurité ne vous bloque pas.

Cette option est désactivée par défaut.

> [!WARNING]
> Derrière un CDN ou un autre proxy, de nombreux visiteurs peuvent partager une même adresse, et un seul scanner pourrait tous les bloquer. Dans ce cas, laissez le blocage des scanners désactivé et réglez **Tentatives échouées par heure, par IP** sur `0`.

## Sessions actives {#active-sessions}

L'onglet **Sessions** affiche qui est connecté. Une session apparaît en ligne si elle a été utilisée au cours des 10 dernières minutes. **Fermer la session** déconnecte la personne sur tous les serveurs du cluster.

Avec OIDC, la personne peut être encore connectée chez le fournisseur : elle peut alors choisir son compte et revenir. Pour réellement retirer l'accès, désactivez ou supprimez son entrée dans [Gatekeeper](gatekeeper.md#temporary-access).

## IP restreintes {#restricted-ips}

L'onglet **IP restreintes** affiche les adresses bloquées ou ralenties, et pourquoi. Cliquez sur **Libérer l'IP** pour lever une restriction, par exemple lorsqu'un collègue s'est trompé trop souvent de mot de passe. La liste est actualisée toutes les 30 secondes, la levée peut donc prendre un instant.

Les adresses IPv6 sont regroupées par réseau `/64`, car une même personne dispose généralement d'un réseau entier de cette taille.
