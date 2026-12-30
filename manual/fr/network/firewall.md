---
title: Pare-feu
description: Contrôlez le trafic entre les peers, les instances, votre réseau et Internet.
weight: 20
source_hash: a49c49934916
---

# Pare-feu

Le pare-feu contrôle le trafic qui passe par le serveur : entre peers, entre instances, et du VPN vers votre réseau et Internet. Il ne protège pas le serveur lui-même. Pour cela, utilisez le pare-feu de l'hôte ou de votre fournisseur cloud.

Vous devez avoir le niveau **Gestionnaire WireGuard**.

## Ce qui est autorisé par défaut {#what-is-allowed-by-default}

- Les peers peuvent accéder à Internet via le serveur.
- Les peers ne peuvent pas atteindre les réseaux privés (`10.0.0.0/8`, `172.16.0.0/12` et `192.168.0.0/16`) par l'interface externe du serveur.
- Tout le reste suit les paramètres de **Politique par défaut**.

Pour que les peers atteignent le réseau local du serveur lui-même, ajoutez une règle **accept** pour celui-ci avec l'ordre de tri `0`, afin qu'elle passe avant les règles qui rejettent les réseaux privés.

## Politique par défaut {#default-policy}

| Paramètre | Description |
|---|---|
| **Politique de transfert par défaut** | Ce qu'il advient du trafic qui ne correspond à aucune règle. |
| **Autoriser Peer ↔ Peer** | Permet aux peers d'une même instance de communiquer entre eux. |
| **Autoriser Instance ↔ Instance** | Permet aux peers d'instances différentes de communiquer entre eux. |
| **Interface WAN** | L'interface qui mène à Internet. Dans le conteneur, c'est généralement `eth0`. |

**Réinitialiser le pare‑feu**, sur la même page, remplace vos règles par celles d'origine.

## Règles {#rules}

Il y a deux groupes de règles :

- **FORWARD** décide si le trafic passe. Actions : accept, reject ou drop.
- **POSTROUTING** gère la traduction d'adresses (NAT) à la sortie du trafic. Masquerade fait apparaître le trafic comme venant du serveur.

*Reject* indique à l'expéditeur que la connexion a été refusée, tandis que *drop* l'écarte en silence. Reject est plus facile à diagnostiquer, car les clients échouent aussitôt au lieu d'attendre.

### Créer une règle {#create-a-rule}

| Champ | Description |
|---|---|
| **Interface entrante**, **Interface sortante** | D'où vient le trafic et où il va. `wg+` désigne toutes les interfaces WireGuard. |
| **IP source**, **IP de destination** | Une adresse ou un réseau. |
| **Peer source**, **Peer de destination** | Un ou plusieurs peers. La règle suit leur adresse si elle change. |
| **Inclure les réseaux du Peer source**, **Inclure les réseaux du Peer destination** | Inclut les réseaux annoncés par ces peers. |
| **Non‑source**, **Non‑destination** | Correspond à tout sauf à ce que vous avez sélectionné. |
| **Protocole**, **Port de destination** | Un port, comme `443`, ou une plage, comme `8000:8080`. |
| **Action** | Que faire du trafic. |
| **Ordre** | Les règles s'exécutent du plus petit au plus grand numéro. La première correspondance l'emporte. |

Vous pouvez laisser vides les états de connexion. Les réponses aux connexions déjà acceptées sont toujours autorisées.

### Exemple : donner aux prestataires l'accès à un seul serveur {#example-give-contractors-access-to-one-server}

Supposons que les prestataires utilisent le réseau `10.188.1.0/24` et ne doivent atteindre qu'un serveur web en `192.168.50.10`, derrière le peer d'un bureau :

1. Accepter : source `10.188.1.0/24`, destination `192.168.50.10/32`, TCP, port `443`, ordre de tri `5`.
2. Rejeter : source `10.188.1.0/24`, ordre de tri `6`.

Les deux doivent précéder la règle d'origine qui laisse le VPN accéder à Internet, dont l'ordre de tri est 10.

Un [profil du VPN Portal](../access/vpn-portal.md) avec un réseau réservé facilite les choses, car tous ses appareils partagent une même plage.

### Ordre d'évaluation {#order-of-evaluation}

1. Connexions établies
2. Requêtes DNS vers le VPN
3. [Politiques de routage appliquées](../vpn/routing-templates.md#enforce-the-routes)
4. Redirection de ports et vos règles
5. Paramètres entre peers et entre instances
6. Politique de transfert par défaut

Une règle accept ne peut donc pas ouvrir un réseau bloqué par une politique de routage appliquée. Pour voir les règles générées par le panneau, activez l'affichage des règles automatiques dans la liste.

## Appliquer les modifications {#apply-changes}

Les modifications du pare-feu ne sont pas appliquées à l'enregistrement. Une fois vos modifications terminées, cliquez sur **Mettre à jour et redémarrer le service** dans l'avis **Mise à jour requise**. L'option de *rechargement* ne suffit pas ici : les règles sont chargées au démarrage des interfaces. Les clients connectés sont interrompus un instant.

## Redirection de ports {#port-forwarding}

La redirection de ports rend un service situé derrière le VPN joignable depuis Internet, par un port de votre serveur.

| Champ | Description |
|---|---|
| **Protocole**, **Port** | Le port sur votre serveur. |
| **Pair** | Le peer qui héberge le service. |
| **Adresse IP**, **Instance WireGuard** | À utiliser à la place d'un peer, pour un appareil situé derrière l'un d'eux. |
| **Redirection de port** | Le port sur la destination, s'il est différent. |
| **Ajouter une règle Forward (allow)** | Accepte le trafic dans le pare-feu. Laissez activé, sauf si vous écrivez votre propre règle. |
| **Masquer l’adresse source** | Fait apparaître les connexions comme venant du serveur. À n'utiliser que si la destination ne peut pas renvoyer ses réponses par le VPN, car l'adresse réelle des visiteurs est alors masquée. |

Le port doit aussi être publié dans le fichier Compose. Les ports TCP 8080 à 8089 le sont déjà. Le port TCP 8000 et les ports UDP de vos instances ne peuvent pas être utilisés.

> [!TIP]
> Pour les applications web, utilisez plutôt l'[App Gateway](../access/app-gateway.md). Il ajoute HTTPS et peut exiger une connexion.
