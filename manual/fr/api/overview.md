---
title: Vue d'ensemble de l'API
description: Créez une clé, envoyez votre première requête et traitez les réponses.
weight: 10
source_hash: 2b1319ad0f00
---

# Vue d'ensemble de l'API

L'API permet à d'autres systèmes de gérer les peers, les invitations, les enregistrements DNS, les comptes Gatekeeper et le cluster. Par exemple, votre système RH peut créer l'accès VPN d'un nouvel employé et le désactiver à son départ.

Cette page présente les clés, les requêtes et des exemples. Pour tous les endpoints avec leurs méthodes, champs et réponses, voir la [Référence de l'API](reference.md).

## Créer une clé {#create-a-key}

Les administrateurs créent les clés dans **Clés d'API**.

| Paramètre | Description |
|---|---|
| **Instances autorisées** | Les instances que la clé peut gérer. Si vous n'en sélectionnez aucune, elle peut toutes les gérer. |
| **Gérer le cluster** | Autorise les endpoints du cluster. |
| **Gérer le Gatekeeper** | Autorise les endpoints de Gatekeeper. |
| **Activé** | Désactivez-le pour suspendre la clé. |

Créez une clé pour chaque système, avec les seules autorisations nécessaires. Vous pourrez ainsi en révoquer une sans affecter les autres.

> [!WARNING]
> Une clé peut lire les clés privées des peers qu'elle gère. Conservez-la comme un mot de passe. Si elle fuite, régénérez le jeton : l'ancien cesse immédiatement de fonctionner.

## Envoyer une requête {#make-a-request}

Envoyez la clé dans l'en-tête `token`. L'adresse de base est `/api/v2/`, et les chemins se terminent par une barre oblique.

```bash
curl -X POST https://vpn.example.com/api/v2/peer_list/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0"}'
```

Chaque réponse est au format JSON et contient un champ `status`, qui vaut `success` ou `error`. Les erreurs comportent aussi un `error_message` :

```json
{"status": "error", "error_message": "Invalid or missing WireGuard instance."}
```

| Code | Signification |
|---|---|
| `200` | Effectué |
| `201` | Créé |
| `400` | Un élément de la requête est manquant ou non valide |
| `403` | La clé n'est pas valide, est désactivée ou n'est pas autorisée à faire cela |
| `404` | L'élément n'existe pas |
| `405` | L'endpoint n'accepte pas cette méthode |
| `500` | La modification n'a pas pu être menée à bien sur le serveur |

## Exemple : créer un peer et envoyer une invitation {#example-create-a-peer-and-send-an-invite}

Créez le peer :

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

La réponse contient le `peer_uuid`. Utilisez-le pour créer et envoyer l'[invitation](../access/vpn-invite.md) :

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "PEER_UUID", "email": "maria@example.com"}'
```

La réponse à la seconde requête contient le mot de passe de l'invitation. Envoyez-le à la personne par un autre canal.

## Exemple : accès temporaire au VPN Portal {#example-temporary-access-to-the-vpn-portal}

Autorisez une adresse e-mail à se connecter jusqu'à une certaine date. Récupérez d'abord l'UUID de la méthode d'authentification :

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Ajoutez ensuite l'adresse :

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["METHOD_UUID"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Pour tout le reste, voir la [Référence de l'API](reference.md#all-endpoints).

## De nombreuses modifications à la fois {#many-changes-at-once}

Par défaut, chaque modification d'un peer ou d'un enregistrement DNS est appliquée aussitôt. Si vous en faites beaucoup, envoyez `"skip_reload": true` dans toutes sauf la dernière, afin que l'interface ne soit rechargée qu'une fois.

## Si le panneau est protégé par l'App Gateway {#if-the-panel-is-protected-by-the-app-gateway}

Ajoutez une route publique pour `/api`, afin que vos requêtes ne soient pas renvoyées vers la page de connexion. Voir [Protéger le panneau lui-même](../access/app-gateway.md#protect-the-panel-itself).
