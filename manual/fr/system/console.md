---
title: Console
description: Exécutez des commandes de diagnostic depuis le panneau.
weight: 40
source_hash: a318eee55a0a
---

# Console

La console exécute un ensemble fixe de commandes de diagnostic sur le serveur, sans passer par SSH. Elle est disponible pour les utilisateurs disposant de l'[autorisation **Console**](users.md#additional-permissions).

| Bouton | Ce que cela affiche |
|---|---|
| **iptables** | Les règles de pare-feu et de NAT actives, avec les compteurs de paquets |
| **ifconfig** | Les interfaces réseau et leurs adresses |
| **processes** | Ce qui s'exécute dans le conteneur |
| **wg show** | L'état de WireGuard, avec tous les peers |
| **free -m** | L'utilisation de la mémoire |
| **top** | L'utilisation du processeur et de la mémoire par les processus |
| **route -n** | La table de routage |
| **traceroute**, **ping** | Si une adresse est joignable, et par quel chemin |
| **dns test** | Si le service DNS répond |
| **flush cache** | Vide le cache d'état, pour que le prochain relevé soit neuf |

Les commandes s'exécutent dans le conteneur `wireguard-webadmin`. Elles montrent son réseau, et non celui de l'hôte.
