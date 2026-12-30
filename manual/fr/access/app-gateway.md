---
title: App Gateway
description: Publiez des applications web en HTTPS et protégez-les par une connexion.
weight: 20
source_hash: 3777b18db705
---

# App Gateway

L'App Gateway publie des applications web via votre serveur. Les visiteurs ouvrent `https://wiki.example.com` et le serveur transmet la requête à l'application, qui peut se trouver sur votre réseau, derrière un peer ou dans un autre conteneur. Vous pouvez aussi exiger une connexion préalable, même si l'application n'en a pas.

Il est disponible lorsque vous installez avec le [fichier Compose qui inclut Caddy](../getting-started/installation.md). Les administrateurs le gèrent, et les utilisateurs à partir du niveau **Lecture seule** peuvent le consulter.

## Publier une application {#publish-an-application}

Cet exemple publie un wiki accessible sur `http://10.188.0.20:3000`.

1. **Faites pointer le domaine vers le serveur.** Créez un enregistrement DNS pour `wiki.example.com`.
2. **Créez l'application.** Dans **App Gateway**, ouvrez **Applications** et ajoutez-en une. Dans **Upstream**, saisissez `http://10.188.0.20:3000`.
3. **Ajoutez l'hôte.** Sur la page de l'application, cliquez sur **Ajouter un hôte**, saisissez `wiki.example.com` et choisissez le type de [certificat](#certificates).
4. **Choisissez qui peut l'ouvrir.** Créez une [politique d'accès](#access-policies). Puis, sur la page de l'application, cliquez sur **Définir la politique** et sélectionnez-la par défaut.

> [!IMPORTANT]
> Une application sans politique par défaut refuse tous les visiteurs. Si vous voyez une page d'accès refusé juste après la publication, c'est généralement pour cette raison.

### Options de l'upstream {#upstream-options}

| Option | Quand l'utiliser |
|---|---|
| **Autoriser un certificat invalide/autosigné** | L'application utilise HTTPS avec son propre certificat. Courant sur les routeurs et les NAS. |
| **Envoyer l'adresse de l'upstream comme Host** | L'application choisit le site d'après son nom, comme les hébergements mutualisés et les services cloud. Sinon, laissez l'option désactivée pour que l'application connaisse son adresse publique. |

L'upstream n'est qu'une adresse et un port, sans chemin : `http://10.188.0.20:3000`, et non `http://10.188.0.20:3000/wiki`.

## Politiques d'accès {#access-policies}

| Type | Résultat |
|---|---|
| **Public** | Tout le monde peut l'ouvrir, sans se connecter |
| **Protégé** | Les visiteurs se connectent avec les méthodes [Gatekeeper](gatekeeper.md) que vous sélectionnez |
| **Refuser** | Personne ne peut l'ouvrir |

Pour une politique protégée, sélectionnez les méthodes d'authentification et, avec le mot de passe local, les groupes autorisés. Une même politique peut protéger plusieurs applications.

Pour définir la durée des sessions, limiter les tentatives de mot de passe, bloquer les scanners ou déconnecter quelqu'un, voir [Sécurité de l'App Gateway](app-gateway-security.md).

## Routes

Utilisez les routes pour appliquer une autre politique à une partie de l'application. Par exemple, un site peut être public alors que son espace d'administration exige une connexion :

| Route | Préfixe du chemin | Politique |
|---|---|---|
| Administration | `/admin` | Protégé |
| Tout le reste | *(politique par défaut)* | Public |

C'est le chemin correspondant le plus long qui s'applique : `/admin/reports` est donc prioritaire sur `/admin` pour les pages qu'il couvre. **Ordre** ne change que l'ordre d'affichage des routes. Le chemin `/auth-gateway` est réservé aux pages de connexion.

## Certificats {#certificates}

| Type | Fonctionnement |
|---|---|
| **Certificat de confiance (validation HTTP)** | Le domaine doit pointer vers ce serveur et le port 80 ou 443 doit être ouvert sur Internet. L'option la plus simple pour les applications publiques. |
| **Certificat de confiance (validation DNS)** | Prouve que le domaine vous appartient au moyen d'un enregistrement DNS. Convient aux applications internes qui ne sont pas joignables depuis Internet. |
| **Certificat auto-signé** | Fonctionne partout, mais les navigateurs affichent un avertissement. La seule option pour les adresses IP. |

Avec **Utiliser un certificat auto-signé si le certificat de confiance ne peut pas être émis**, l'application reste joignable, avec un avertissement du navigateur, jusqu'à ce que le certificat de confiance soit prêt.

Si la validation échoue, corrigez la cause avant de cliquer sur **Réessayer le certificat**. Let's Encrypt n'accepte que 5 échecs par heure pour chaque nom d'hôte.

### Configurer la validation DNS {#set-up-dns-validation}

La validation DNS prend actuellement en charge Cloudflare.

1. Dans Cloudflare, créez un jeton d'API avec les autorisations **Zone / Zone / Read** et **Zone / DNS / Edit** pour votre domaine.
2. Dans **App Gateway > Identifiants DNS**, ajoutez un identifiant avec ce jeton.
3. Sélectionnez l'identifiant dans l'hôte.

Si votre domaine utilise un autre fournisseur DNS, vous pouvez tout de même déléguer la validation à un domaine hébergé chez Cloudflare. Renseignez **Domaine de délégation** dans l'identifiant, par exemple `acme.example.net`. Créez ensuite cet enregistrement une seule fois chez votre fournisseur, pour chaque hôte :

```text
_acme-challenge.wiki.example.com  CNAME  wiki.example.com.acme.example.net
```

## Protéger le panneau lui-même {#protect-the-panel-itself}

L'application **wireguard_webadmin** est le panneau. Elle existe par défaut, et ses hôtes proviennent de `SERVER_ADDRESS` et `EXTRA_ALLOWED_HOSTS`. Appliquez une politique protégée pour exiger une connexion Gatekeeper avant même que la page de connexion du panneau ne soit visible.

Certaines adresses du panneau servent à des personnes ou à des systèmes qui ne peuvent pas passer par cette connexion. Gardez ouvertes celles que vous utilisez en ajoutant des routes avec une politique publique :

| Préfixe du chemin | Nécessaire pour |
|---|---|
| `/portal` | Le [VPN Portal](vpn-portal.md) |
| `/invite` | Les [invitations VPN](vpn-invite.md) |
| `/api` | L'[API](../api/overview.md) et les workers d'un [cluster](../system/cluster.md) |

Tous disposent de leur propre authentification. Ici, *public* signifie seulement que l'App Gateway ne demande pas une connexion supplémentaire.

> [!TIP]
> Si une erreur vous bloque l'accès, vous pouvez [retirer la politique en ligne de commande](../troubleshooting/recovery.md#the-app-gateway-blocks-the-panel).

## Appliquer les modifications {#apply-changes}

Les modifications sont appliquées automatiquement. Si l'application automatique est désactivée, la page affiche un avis avec un bouton **Exporter maintenant**. Tant que vous n'avez pas cliqué dessus, la passerelle conserve la configuration précédente.
