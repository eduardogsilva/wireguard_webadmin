---
title: Premiers pas
description: Créez une instance, ajoutez un peer et connectez un appareil.
weight: 30
source_hash: 2c185d1f8b91
---

# Premiers pas

Ce guide vous mène d'un panneau vide à un téléphone ou un ordinateur portable connecté.

## 1. Créer une instance {#1-create-an-instance}

1. Allez dans **WireGuard** et cliquez sur **Créer une instance**.
2. Vérifiez **Adresse publique**. C'est l'adresse à laquelle les clients se connectent : ce doit être un domaine ou une adresse IP joignable depuis Internet, comme `vpn.example.com`.
3. Gardez les valeurs proposées pour le reste. Vous obtenez le port `51820` et le réseau `10.188.0.0/24`, avec le serveur en `10.188.0.1`.
4. Enregistrez, puis cliquez sur **Mettre à jour et redémarrer le service** dans l'avis en haut de la page.

L'instance apparaît maintenant sur la page **Statut**.

## 2. Ajouter un peer {#2-add-a-peer}

1. Allez dans **Peers** et cliquez sur **Créer un peer**.
2. Le peer est créé aussitôt, avec des clés et la prochaine adresse libre. Donnez-lui un nom reconnaissable, comme *Téléphone de Maria*.

## 3. Connecter l'appareil {#3-connect-the-device}

Installez l'[application WireGuard](https://www.wireguard.com/install/) sur l'appareil, puis ouvrez le peer dans le panneau :

- **Sur un téléphone**, affichez le code QR et scannez-le depuis l'application WireGuard.
- **Sur un ordinateur**, téléchargez le fichier de configuration et importez-le dans l'application.

Activez le tunnel. Au bout de quelques secondes, la liste des peers affiche un **Dernier handshake** récent.

> [!NOTE]
> Le fichier de configuration contient la clé privée de l'appareil. Quiconque le possède peut se connecter à la place de cet appareil : partagez-le par un canal sûr ou utilisez une [invitation VPN](../access/vpn-invite.md).

## 4. Vérifier la connexion {#4-check-the-connection}

Tunnel activé, ouvrez n'importe quel site web. Par défaut, tout le trafic de l'appareil passe par le VPN et sort sur Internet depuis votre serveur, et le service DNS intégré répond aux requêtes DNS.

S'il se connecte mais que les pages ne s'ouvrent pas, voir [Dépannage](../troubleshooting/common-problems.md#the-client-connects-but-has-no-internet-access).

## Et ensuite ? {#what-next}

- N'envoyez qu'une partie du trafic par le VPN avec les [modèles de routage](../vpn/routing-templates.md).
- Bloquez les publicités et les logiciels malveillants avec les [listes de filtrage DNS](../network/dns.md#filter-lists).
- Laissez chacun gérer son propre accès avec le [VPN Portal](../access/vpn-portal.md).
- Mettez en place des [sauvegardes](upgrade-and-backup.md#back-up).
