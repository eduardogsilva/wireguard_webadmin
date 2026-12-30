---
title: Serveurs distants comme peers
description: Connectez ce serveur à un autre serveur WireGuard.
weight: 30
source_hash: 98d46fbee96e
---

# Serveurs distants comme peers

Normalement, les peers se connectent à votre serveur. Lorsqu'un peer a un **Point de terminaison**, c'est votre serveur qui établit la connexion. Servez-vous-en pour relier le routeur d'un bureau, un réseau cloud ou un autre serveur WireGuard.

## Configuration initiale {#set-it-up}

1. Créez un peer dans l'instance qui établira la connexion.
2. Ouvrez **Clés** et saisissez la clé publique du serveur distant. La clé pré-partagée est facultative et doit être la même des deux côtés.
3. Ouvrez **Point de terminaison** et saisissez l'adresse du serveur distant, comme `office.example.com:51820`. Placez les adresses IPv6 entre crochets : `[2001:db8::1]:51820`.
4. Donnez comme adresse principale au peer l'adresse du serveur distant dans le tunnel. Elle peut être en dehors du réseau de votre instance.
5. Ajoutez les réseaux que vous voulez atteindre par son intermédiaire comme IP autorisées côté serveur, par exemple `192.168.50.0/24`.

Sur le serveur distant, ajoutez votre instance comme peer : utilisez la clé publique de l'instance et autorisez les réseaux de votre VPN.

## Ce qui distingue ces peers {#what-is-different-about-these-peers}

- Ils n'ont ni fichier de configuration, ni code QR, ni invitation VPN, car le serveur distant a sa propre configuration.
- Dans un [cluster miroir](../system/cluster.md), un seul serveur établit la connexion. Choisissez-le dans **Serveur connecté**, ou laissez vide pour le serveur primaire. Les réseaux distants ne sont accessibles qu'aux peers connectés à ce même serveur.

## Si la connexion ne s'établit pas {#if-it-does-not-connect}

- Comparez les clés publiques. Chaque côté doit avoir la clé publique de l'autre.
- Vérifiez que le port UDP du serveur distant est ouvert sur Internet.
- Vérifiez les routes du côté distant. Sans route de retour vers votre réseau VPN, les réponses n'arrivent jamais.
- Vérifiez le [pare-feu](../network/firewall.md). Le trafic entre deux instances nécessite **Autoriser Instance ↔ Instance** ou une règle qui l'accepte.
