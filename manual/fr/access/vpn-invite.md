---
title: Invitation VPN
description: Envoyez à quelqu'un un lien temporaire vers sa configuration VPN.
weight: 60
source_hash: 7465ffd7f4bc
---

# Invitation VPN

Une invitation VPN est un lien temporaire vers la configuration d'un peer. La personne l'ouvre, saisit un mot de passe et obtient le code QR, le fichier de configuration et les liens pour télécharger WireGuard.

Utilisez-la pour remettre une seule configuration. Si les personnes doivent revenir régulièrement, pensez plutôt au [VPN Portal](vpn-portal.md).

## Configuration initiale {#set-it-up}

Un administrateur le fait une seule fois, dans **Invitation VPN**.

| Paramètre | Description |
|---|---|
| **URL d’invitation** | L'adresse publique des invitations. Elle doit utiliser HTTPS et se terminer par `/invite/`, comme `https://vpn.example.com/invite/`. |
| **Niveau utilisateur requis** | Le niveau d'utilisateur minimal pour créer des invitations. |
| **Expiration (minutes)** | Durée d'une invitation, de 1 minute à 24 heures. La valeur par défaut est de 30 minutes. |
| **Mot de passe aléatoire** | Crée un mot de passe différent pour chaque invitation. Recommandé. Si vous le désactivez, toutes les invitations utilisent le **Mot de passe par défaut**. |

Vous pouvez aussi modifier le texte de la page web, les boutons de téléchargement et les messages e-mail, WhatsApp et SMS. Dans les messages, `{invite_url}` devient le lien et est obligatoire, et `{expire_minutes}` devient la durée.

Pour envoyer des invitations par e-mail, activez **E‑mail activé** ici et remplissez les [paramètres e-mail](../system/email.md).

## Envoyer une invitation {#send-an-invite}

1. Dans **Peers**, ouvrez l'aperçu du peer et cliquez sur **Invitation VPN**.
2. Saisissez une adresse e-mail ou un numéro de téléphone et choisissez le mode d'envoi, ou copiez le texte.
3. Envoyez le mot de passe par un autre canal, par exemple au téléphone.

Le mot de passe ne figure pas dans le message. Si quelqu'un intercepte le lien, il ne peut toujours pas ouvrir la configuration.

L'invitation peut être ouverte autant de fois que nécessaire jusqu'à son expiration. D'ici là, vous pouvez la renouveler ou la supprimer. Supprimer une invitation n'affecte pas le peer : si la configuration a déjà été téléchargée, elle continue de fonctionner.
