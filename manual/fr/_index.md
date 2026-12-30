---
title: Documentation
description: Installez, configurez et utilisez WireGuard WebAdmin.
weight: 1
source_hash: 5474fea380d8
---

# Documentation de WireGuard WebAdmin

WireGuard WebAdmin est une interface web auto-hébergée pour WireGuard. Elle gère vos serveurs VPN et leurs peers, et ajoute ce qui accompagne généralement un VPN : pare-feu, DNS, historique du trafic, accès en libre-service pour les utilisateurs et une passerelle qui publie des applications internes derrière une page de connexion.

## Commencer ici {#start-here}

1. [Vue d'ensemble](getting-started/overview.md) : ce que fait chaque partie et comment elles s'articulent.
2. [Installation](getting-started/installation.md) : mettre les conteneurs en route.
3. [Premiers pas](getting-started/first-steps.md) : d'un panneau vide à un appareil connecté.

## Trouver ce qu'il vous faut {#find-what-you-need}

| Je veux... | À lire |
|---|---|
| Ajouter un téléphone ou un ordinateur portable au VPN | [Peers](vpn/peers.md) |
| Envoyer à quelqu'un sa configuration VPN | [Invitation VPN](access/vpn-invite.md) |
| Laisser les utilisateurs se connecter et obtenir eux-mêmes leur accès VPN | [VPN Portal](access/vpn-portal.md) |
| N'autoriser l'accès VPN qu'à certaines heures | [Planificateur](vpn/scheduler.md) |
| Publier une application web interne derrière une page de connexion | [App Gateway](access/app-gateway.md) |
| Gérer les utilisateurs du VPN Portal et de l'App Gateway | [Gatekeeper](access/gatekeeper.md) |
| Se connecter avec Google, Microsoft ou un autre fournisseur | [Gatekeeper : OpenID Connect](access/gatekeeper.md#openid-connect) |
| Contrôler ce que les peers peuvent atteindre | [Pare-feu](network/firewall.md) et [Modèles de routage](vpn/routing-templates.md) |
| Exécuter WireGuard sur plusieurs serveurs | [Cluster](system/cluster.md) |
| Automatiser | [Vue d'ensemble de l'API](api/overview.md) et [Référence de l'API](api/reference.md) |
| Résoudre un problème | [Dépannage](troubleshooting/common-problems.md) |

## Toutes les pages {#all-pages}

### Prise en main {#getting-started}

- [Vue d'ensemble](getting-started/overview.md)
- [Installation](getting-started/installation.md)
- [Premiers pas](getting-started/first-steps.md)
- [Variables d'environnement](getting-started/environment-variables.md)
- [Mise à jour et sauvegarde](getting-started/upgrade-and-backup.md)

### WireGuard

- [Instances](vpn/instances.md)
- [Peers](vpn/peers.md)
- [Serveurs distants comme peers](vpn/remote-servers.md)
- [Modèles de routage](vpn/routing-templates.md)
- [Planificateur](vpn/scheduler.md)
- [Profils de vitesse](vpn/speed-profiles.md)
- [Historique du trafic](vpn/traffic-history.md)

### Accès {#access}

- [Gatekeeper](access/gatekeeper.md)
- [App Gateway](access/app-gateway.md)
- [Sécurité de l'App Gateway](access/app-gateway-security.md)
- [VPN Portal](access/vpn-portal.md)
- [Utiliser le VPN Portal](access/vpn-portal-user-guide.md)
- [Invitation VPN](access/vpn-invite.md)

### Réseau {#network}

- [DNS](network/dns.md)
- [Pare-feu](network/firewall.md)

### Système {#system}

- [Utilisateurs et autorisations](system/users.md)
- [E-mail](system/email.md)
- [Cluster](system/cluster.md)
- [Console](system/console.md)

### API

- [Vue d'ensemble de l'API](api/overview.md)
- [Référence de l'API](api/reference.md)

### Dépannage {#troubleshooting}

- [Problèmes courants](troubleshooting/common-problems.md)
- [Retrouver l'accès](troubleshooting/recovery.md)
