---
title: DNS
description: Répondez aux requêtes DNS des clients VPN, nommez les hôtes internes et bloquez les domaines indésirables.
weight: 10
source_hash: 06213060a1cb
---

# DNS

Le service DNS intégré répond aux requêtes des clients VPN. Il peut nommer vos hôtes internes et bloquer les domaines indésirables, et transmet tout le reste aux serveurs DNS de votre choix.

## Faire en sorte que les clients l'utilisent {#make-clients-use-it}

Dans l'[instance](../vpn/instances.md), réglez **DNS primaire** sur l'adresse interne de l'instance, comme `10.188.0.1`. Les nouvelles instances sont déjà configurées ainsi. Les clients configurés avec un autre serveur DNS doivent réinstaller la configuration.

> [!NOTE]
> Si vous définissez aussi un **DNS secondaire** public, les clients peuvent l'interroger à tout moment et contourner vos noms internes et vos filtres. Laissez-le vide si vous en dépendez.

## Serveurs en amont {#upstream-servers}

**DNS primaire** et **DNS secondaire**, dans les paramètres DNS, sont les serveurs qui répondent à tout ce qui n'est pas défini ici. Les valeurs par défaut sont `1.1.1.1` et `1.0.0.1`. Seuls les administrateurs peuvent les modifier.

## Hôtes statiques {#static-hosts}

Ajoutez un nom d'hôte et l'adresse IP vers laquelle il doit pointer :

| Nom d'hôte | Correspond à |
|---|---|
| `intranet.example.com` | Ce nom uniquement |
| `*.example.com` | `example.com` et tous ses sous-domaines |

Les noms doivent comporter au moins deux parties : `intranet` seul n'est donc pas accepté. Pour ne saisir que la première partie, définissez **Domaines de recherche DNS** dans l'instance.

## Listes de filtrage {#filter-lists}

Les listes de filtrage bloquent des domaines, comme ceux des publicités et des logiciels malveillants. Quelques listes connues sont incluses, toutes désactivées.

1. Mettez la liste à jour pour la télécharger.
2. Activez-la.

Vous pouvez ajouter votre propre liste avec son URL. Les listes aux formats *hosts* et *dnsmasq* sont prises en charge. Les listes ne se mettent pas à jour seules : actualisez-les de temps en temps.

Si un site cesse de fonctionner après l'activation d'une liste, désactivez-la pour confirmer la cause.

## Appliquer les modifications {#apply-changes}

Les modifications des hôtes statiques et des listes sont appliquées à l'enregistrement. Si vous voyez un avis de modifications en attente, cliquez sur **Appliquer**. Les appareils et les navigateurs gardent les réponses DNS un certain temps : une modification peut mettre quelques minutes à être visible sur un client.
