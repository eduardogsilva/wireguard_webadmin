---
title: E-mail
description: Connectez un serveur SMTP pour envoyer des invitations et des codes de connexion.
weight: 20
source_hash: 112a5c2588b3
---

# E-mail

WireGuard WebAdmin envoie les e-mails par votre propre serveur SMTP. Il sert pour :

- les [invitations VPN](../access/vpn-invite.md) envoyées par e-mail ;
- les connexions par **Code par e‑mail**, dans l'App Gateway et le VPN Portal.

## Configuration initiale {#set-it-up}

Les administrateurs trouvent ces paramètres dans **E‑mail**.

| Champ | Description |
|---|---|
| **Hôte**, **Port** | L'adresse du serveur SMTP. Le port 587 est habituel avec TLS, et le 465 avec SSL. |
| **Chiffrement** | TLS, SSL ou aucun. |
| **Nom d’utilisateur**, **Mot de passe** | Le compte qui envoie les messages. |
| **Adresse de l’expéditeur** | L'expéditeur que voient les destinataires. De nombreux fournisseurs exigent qu'il corresponde au compte. |
| **Activé** | Active l'envoi d'e-mails. |

Pour tester les paramètres, envoyez-vous une [invitation VPN](../access/vpn-invite.md).

> [!IMPORTANT]
> Utilisez un compte réservé à cet usage, avec un mot de passe d'application si votre fournisseur en propose. Pour le code par e-mail, l'App Gateway garde une copie du mot de passe, y compris sur les workers du cluster qui publient des applications.

## Les messages ne partent pas {#messages-are-not-sent}

- De nombreux fournisseurs cloud bloquent les ports SMTP sortants, souvent le 25 et parfois les 465 et 587. Demandez-leur d'ouvrir le port, ou utilisez une alternative proposée par votre service e-mail, comme le 2525.
- Si la connexion fonctionne mais que les messages n'arrivent pas, vérifiez le dossier de courrier indésirable et les enregistrements SPF et DKIM de votre domaine.
