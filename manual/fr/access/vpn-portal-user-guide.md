---
title: Utiliser le VPN Portal
description: Comment connecter votre téléphone ou votre ordinateur. Partagez cette page avec vos utilisateurs.
weight: 50
source_hash: d3b80a10f89a
---

# Utiliser le VPN Portal

Ce guide s'adresse aux personnes qui utilisent le VPN. Il vous faut l'adresse de votre portail, que votre administrateur vous communique. Elle ressemble à `https://vpn.example.com/portal/staff/`.

## La première fois {#the-first-time}

1. Installez l'[application WireGuard](https://www.wireguard.com/install/) sur l'appareil que vous voulez connecter.
2. Ouvrez l'adresse du portail et connectez-vous.
3. Cliquez sur **Ajouter l'appareil** et donnez-lui un nom, comme *PC portable du bureau*. Si vous voyez **En attente d'approbation**, revenez une fois qu'un administrateur l'a approuvé.
4. Ouvrez **QR code et fichier de configuration** :
   - Sur un **téléphone**, ouvrez le portail sur un autre écran et scannez le code QR depuis l'application WireGuard.
   - Sur un **ordinateur**, téléchargez le fichier et importez-le dans l'application WireGuard.
5. Activez le tunnel dans l'application WireGuard.

> [!IMPORTANT]
> La configuration est personnelle. Ne l'envoyez à personne et ne l'utilisez pas sur un second appareil. Ajoutez chaque appareil séparément.

## Les fois suivantes {#the-next-times}

Votre accès expire au bout d'un certain temps. Le portail indique quand. Pour le retrouver :

1. Ouvrez le portail et connectez-vous.
2. Cliquez sur **Activer l'accès** sur votre appareil.
3. Activez le tunnel dans l'application WireGuard. S'il était déjà actif, désactivez-le puis réactivez-le.

Vous gardez la même configuration, sauf si le portail vous indique qu'une nouvelle est générée à chaque fois.

## À quoi servent les boutons {#what-the-buttons-do}

| Bouton | Effet |
|---|---|
| **Activer l'accès** | Autorise votre appareil à se connecter. Vous devez toujours activer le tunnel dans l'application WireGuard. |
| **Renouveler** | Prolonge votre accès sans interrompre la connexion. |
| **Mettre fin à l'accès** | Empêche votre appareil de se connecter jusqu'à ce que vous réactiviez l'accès. |
| **Générer une nouvelle configuration** | Remplace la configuration. L'ancienne cesse de fonctionner, installez donc la nouvelle. À utiliser si vous avez perdu le fichier ou si quelqu'un d'autre l'a vu. |
| **Retirer** | Supprime l'appareil de votre compte. |

Vous ne les verrez peut-être pas tous, selon la configuration choisie par votre administrateur.

## Quelque chose ne fonctionne pas {#something-is-not-working}

**Le tunnel est actif, mais rien ne se charge.**
Votre accès a probablement expiré. Connectez-vous au portail, activez-le, puis désactivez et réactivez le tunnel.

**Je ne reçois pas le code par e-mail.**
Vérifiez votre dossier de courrier indésirable et l'orthographe de l'adresse. S'il n'arrive toujours pas, demandez à votre administrateur si votre adresse est autorisée.

**Je ne peux pas ajouter un autre appareil.**
Vous avez atteint la limite. Retirez un appareil que vous n'utilisez plus, ou adressez-vous à votre administrateur.

**Le portail indique que l'accès n'est pas disponible.**
L'accès n'est peut-être autorisé qu'à certaines heures. Si un horaire est défini, la page indique quand il rouvre.
