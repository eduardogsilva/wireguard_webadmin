---
title: Référence de l'API
description: Tous les endpoints et méthodes, avec champs, exemples et réponses.
weight: 20
source_hash: b72e02b97441
---

# Référence de l'API

Tous les chemins commencent par `/api/v2/` et se terminent par une barre oblique. Voir la [vue d'ensemble](overview.md) pour les clés et les codes d'erreur. Le panneau propose aussi une référence toujours adaptée à votre version, à l'adresse `/manage_api/v2/docs/`.

## Tous les endpoints {#all-endpoints}

| Endpoint | Méthodes | Effet |
|---|---|---|
| [`peer_list`](#peer_list) | `GET` `POST` | Liste les peers d'une instance |
| [`peer_detail`](#peer_detail) | `GET` `POST` | Affiche un peer, avec ses clés et ses routes |
| [`manage_peer`](#manage_peer) | `POST` `PUT` `DELETE` | Crée, modifie et supprime des peers |
| [`peer_invite`](#peer_invite) | `POST` | Crée une invitation VPN et peut l'envoyer par e-mail |
| [`peer_traffic`](#peer_traffic) | `GET` `POST` | Indique le volume téléchargé et envoyé par un peer |
| [`wireguard_status`](#wireguard_status) | `GET` `POST` | Affiche l'état en temps réel des interfaces et des peers |
| [`manage_dns_record`](#manage_dns_record) | `POST` `PUT` `DELETE` | Crée, modifie et supprime des enregistrements DNS |
| [`manage_gatekeeper/options`](#manage_gatekeeperoptions) | `GET` | Liste les méthodes d'authentification et les groupes |
| [`manage_gatekeeper/user`](#manage_gatekeeperuser) | `GET` `POST` `PUT` `DELETE` | Gère les utilisateurs avec mot de passe |
| [`manage_gatekeeper/email`](#manage_gatekeeperemail) | `GET` `POST` `PUT` `DELETE` | Gère les adresses e-mail autorisées |
| [`manage_gatekeeper/domain`](#manage_gatekeeperdomain) | `GET` `POST` `PUT` `DELETE` | Gère les domaines autorisés |
| [`manage_gatekeeper/ip`](#manage_gatekeeperip) | `GET` `POST` `PUT` `DELETE` | Gère les listes d'adresses IP |
| [`manage_cluster/status`](#manage_clusterstatus) | `GET` `POST` | Affiche l'état du cluster |
| [`manage_cluster/manage_status`](#manage_clustermanage_status) | `PUT` `POST` | Active et désactive des workers |

## Conventions

- Avec `GET`, envoyez les champs en paramètres de requête. Avec les autres méthodes, envoyez-les en JSON.
- Lorsqu'un endpoint accepte à la fois `GET` et `POST` pour lire des données, les deux font la même chose.
- Les instances s'écrivent `wg0`, `wg1` et ainsi de suite.
- Les dates utilisent le format ISO 8601, comme `2026-01-31T18:00:00-03:00`. Sans décalage horaire, elles suivent le fuseau horaire du serveur.
- Lorsqu'un peer est sélectionné par `peer_uuid` ou `peer_public_key`, n'envoyez que l'un des deux.

## Peers

### peer_list

`GET` ou `POST`. Liste les peers d'une instance.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `instance` | string | Oui | Instance, comme `wg0`. |

```bash
curl "https://vpn.example.com/api/v2/peer_list/?instance=wg0" \
  -H "token: YOUR_API_KEY"
```

Réponse (`200`) :

```json
{
  "status": "success",
  "instance": "wg0",
  "peers": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "name": "Maria laptop",
      "public_key": "...",
      "suspended": false,
      "suspend_reason": "",
      "disabled_by_schedule": false,
      "disabled_by_session": false,
      "main_addresses": ["10.188.0.15"],
      "endpoint": "",
      "speed_profile_uuid": ""
    }
  ]
}
```

Un peer ne peut se connecter que si `suspended`, `disabled_by_schedule` et `disabled_by_session` valent tous `false`.

### peer_detail

`GET` ou `POST`. Renvoie toutes les informations d'un peer.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `instance` | string | Oui | Instance, comme `wg0`. |
| `peer_uuid` ou `peer_public_key` | string | Oui | Sélectionne le peer. |

```bash
curl "https://vpn.example.com/api/v2/peer_detail/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" \
  -H "token: YOUR_API_KEY"
```

Réponse (`200`) :

```json
{
  "status": "success",
  "peer": {
    "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
    "name": "Maria laptop",
    "public_key": "...",
    "pre_shared_key": "...",
    "private_key": "...",
    "persistent_keepalive": 25,
    "routing_template_uuid": "...",
    "suspended": false,
    "suspend_reason": "",
    "disabled_by_schedule": false,
    "disabled_by_session": false,
    "enabled": true,
    "main_addresses": ["10.188.0.15"],
    "announced_networks": [],
    "client_routes": ["192.168.50.0/24"],
    "endpoint": "",
    "active_worker_uuid": "",
    "speed_profile_uuid": "",
    "instance": "wg0",
    "instance_uuid": "..."
  }
}
```

> [!WARNING]
> La réponse contient la clé privée du peer. Ne l'écrivez pas dans les journaux.

### manage_peer

Crée (`POST`), modifie (`PUT`) et supprime (`DELETE`) des peers.

**POST : créer un peer**

Seul `instance` est obligatoire. Les clés, l'adresse et les valeurs par défaut de l'instance sont remplies pour vous.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `instance` | string | Oui | Instance, comme `wg0`. |
| `name` | string | Non | 100 caractères maximum. |
| `allowed_ip` | string | Non | Adresse principale. Si elle est omise, le peer reçoit la prochaine adresse libre. |
| `announced_networks` | list | Non | Réseaux situés derrière le peer, comme `["192.168.50.0/24"]`. Remplace la liste actuelle. |
| `client_routes` | list | Non | Routes du client. Remplace la liste actuelle. Refusé si **Autoriser les Routes Personnalisées des Pairs** est activé dans le modèle de routage. |
| `routing_template_uuid` | string | Non | [Modèle de routage](../vpn/routing-templates.md) de la même instance. |
| `speed_profile_uuid` | string | Non | [Profil de vitesse](../vpn/speed-profiles.md). `null` signifie sans limite. |
| `public_key`, `private_key`, `pre_shared_key` | string | Non | Clés du peer. |
| `persistent_keepalive` | integer | Non | En secondes. |
| `endpoint` | string | Non | Adresse d'un [serveur distant](../vpn/remote-servers.md), au format `host:port`. |
| `active_worker_uuid` | string | Non | Worker qui se connecte à l'endpoint, en mode miroir. `null` désigne le serveur primaire. |
| `skip_reload` | boolean | Non | Enregistre sans appliquer. Voir [De nombreuses modifications à la fois](overview.md#many-changes-at-once). |

Si vous envoyez votre propre `public_key`, envoyez aussi la `private_key` correspondante. Sinon, la configuration du peer est créée avec une clé privée qui ne correspond pas.

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

Réponse (`201`) :

```json
{
  "status": "success",
  "message": "Peer created successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "public_key": "...",
  "main_addresses": ["10.188.0.15"],
  "reload": {"success": true, "message": "..."}
}
```

**PUT : modifier un peer**

Seuls les champs envoyés sont modifiés. L'adresse principale ne peut pas être modifiée ici.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `instance` | string | Oui | Instance, comme `wg0`. |
| `peer_uuid` ou `peer_public_key` | string | Oui | Sélectionne le peer. |
| `name` | string | Non | Une chaîne vide l'efface. |
| `suspended` | boolean | Non | `true` suspend le peer, et `false` le réactive. |
| `suspend_reason` | string | Non | Affiché sur la page du peer. |
| `announced_networks` | list | Non | Réseaux situés derrière le peer, comme `["192.168.50.0/24"]`. Remplace la liste actuelle. |
| `client_routes` | list | Non | Routes du client. Remplace la liste actuelle. Refusé si **Autoriser les Routes Personnalisées des Pairs** est activé dans le modèle de routage. |
| `routing_template_uuid` | string | Non | [Modèle de routage](../vpn/routing-templates.md) de la même instance. |
| `speed_profile_uuid` | string | Non | [Profil de vitesse](../vpn/speed-profiles.md). `null` signifie sans limite. |
| `public_key`, `private_key`, `pre_shared_key` | string | Non | Clés du peer. |
| `persistent_keepalive` | integer | Non | En secondes. |
| `endpoint` | string | Non | Adresse d'un [serveur distant](../vpn/remote-servers.md), au format `host:port`. |
| `active_worker_uuid` | string | Non | Worker qui se connecte à l'endpoint, en mode miroir. `null` désigne le serveur primaire. |
| `skip_reload` | boolean | Non | Enregistre sans appliquer. Voir [De nombreuses modifications à la fois](overview.md#many-changes-at-once). |

Un `endpoint` vide refait du peer un peer ordinaire.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "suspended": true, "suspend_reason": "On leave"}'
```

Réponse (`200`) :

```json
{
  "status": "success",
  "message": "Peer updated successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "public_key": "...",
  "main_addresses": ["10.188.0.15"],
  "reload": {"success": true, "message": "..."}
}
```

**DELETE : supprimer un peer**

Supprime aussi son historique de trafic. Suspendez le peer si vous voulez le conserver.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `instance` | string | Oui | Instance, comme `wg0`. |
| `peer_uuid` ou `peer_public_key` | string | Oui | Sélectionne le peer. |
| `skip_reload` | boolean | Non | Enregistre sans appliquer. Voir [De nombreuses modifications à la fois](overview.md#many-changes-at-once). |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Réponse (`200`) :

```json
{
  "status": "success",
  "message": "Peer deleted successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "reload": {"success": true, "message": "..."}
}
```

> [!NOTE]
> La modification est enregistrée même si l'interface n'a pas pu être mise à jour. Vérifiez `reload.success` dans la réponse : s'il vaut `false`, `reload.message` en donne la raison.

### peer_invite

`POST`. Crée une [invitation VPN](../access/vpn-invite.md) pour un peer. Si le peer en a déjà une, elle est renouvelée.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `instance` | string | Oui | Instance, comme `wg0`. |
| `peer_uuid` ou `peer_public_key` | string | Oui | Sélectionne le peer. |
| `email` | string | Non | Envoie l'invitation à cette adresse. **E‑mail activé** doit être activé dans les paramètres de l'invitation VPN. |

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "email": "maria@example.com"}'
```

Réponse (`200`) :

```json
{
  "status": "success",
  "message": "Invite created. Email sent to maria@example.com.",
  "invite_data": {
    "url": "https://vpn.example.com/invite/?token=...",
    "password": "...",
    "expiration": "...",
    "email_subject": "...",
    "email_body": "...",
    "whatsapp_body": "...",
    "text_body": "...",
    "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
  }
}
```

Le message envoyé par e-mail ne contient pas le mot de passe. Envoyez-le par un autre canal. Les peers avec un endpoint n'ont pas d'invitation.

### peer_traffic

`GET` ou `POST`. Renvoie le trafic d'un peer sur une période, en octets.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `instance` | string | Oui | Instance, comme `wg0`. |
| `peer_uuid` ou `peer_public_key` | string | Oui | Sélectionne le peer. |
| `start` | string | Oui | Une date, ou une date et une heure. |
| `end` | string | Non | Si elle est omise, la période se termine maintenant. |

```bash
curl "https://vpn.example.com/api/v2/peer_traffic/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx&start=2026-11-01&end=2026-11-15" \
  -H "token: YOUR_API_KEY"
```

Réponse (`200`) :

```json
{
  "status": "success",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "instance": "wg0",
  "start": "2026-11-01T00:00:00-03:00",
  "end": "2026-11-15T00:00:00-03:00",
  "download_bytes": 123456789,
  "upload_bytes": 9876543,
  "resolution_seconds": 300
}
```

`start` et `end` dans la réponse sont les limites réellement utilisées. Elles peuvent différer légèrement de votre demande, car l'[historique ancien](../vpn/traffic-history.md#how-long-it-is-kept) est moins détaillé. La réponse contient un `warning` lorsque la résolution dépasse 5 minutes ou qu'une partie de la période n'a pas de données.

Dans une URL, écrivez le `+` d'un décalage horaire sous la forme `%2B`.

### wireguard_status

`GET` ou `POST`, sans champs. Renvoie l'état en temps réel de toutes les interfaces, les peers étant identifiés par leur clé publique.

```bash
curl https://vpn.example.com/api/v2/wireguard_status/ \
  -H "token: YOUR_API_KEY"
```

Réponse (`200`) :

```json
{
  "status": "success",
  "message": "WireGuard status retrieved from cache",
  "wg0": {
    "PEER_PUBLIC_KEY": {
      "allowed-ips": ["10.188.0.15/32"],
      "latest-handshakes": "1767112200",
      "transfer": {"tx": 123456789, "rx": 9876543},
      "endpoints": "203.0.113.10:51820"
    }
  },
  "cache_information": {
    "cache_enabled": true,
    "cache_hit": true,
    "created": "2026-12-30T12:00:00+00:00"
  }
}
```

- `latest-handshakes` est un horodatage Unix, et `0` signifie que le peer ne s'est jamais connecté.
- `transfer` est en octets, du point de vue du serveur : `tx` est ce que le peer a téléchargé, et `rx` ce qu'il a envoyé. Les compteurs reviennent à zéro au redémarrage de l'interface ; utilisez donc [`peer_traffic`](#peer_traffic) pour les totaux.
- Dans un cluster, `source_name`, `source_label` et `source_uuid` identifient le serveur auquel le peer s'est connecté en dernier.
- Lorsque le cache d'état est activé, les données peuvent avoir l'âge de l'[intervalle d'actualisation](../getting-started/environment-variables.md#status-cache).

## DNS

### manage_dns_record

Crée (`POST`), modifie (`PUT`) et supprime (`DELETE`) des [hôtes statiques](../network/dns.md#static-hosts), identifiés par leur nom d'hôte.

**POST : créer un enregistrement**

Refusé si le nom d'hôte existe déjà.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `hostname` | string | Oui | Accepte les caractères génériques, comme `*.example.com`. |
| `ip_address` | string | Oui | Adresse IPv4. |
| `skip_reload` | boolean | Non | Enregistre sans appliquer. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.20"}'
```

Réponse (`201`) :

```json
{
  "status": "success",
  "message": "DNS record created successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.20",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**PUT : modifier un enregistrement**

Renvoie `404` si le nom d'hôte n'existe pas, sauf si vous envoyez `create_if_missing`.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `hostname` | string | Oui | Accepte les caractères génériques, comme `*.example.com`. |
| `ip_address` | string | Oui | Adresse IPv4. |
| `create_if_missing` | boolean | Non | Crée l'enregistrement s'il n'existe pas. |
| `skip_reload` | boolean | Non | Enregistre sans appliquer. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.21", "create_if_missing": true}'
```

Réponse (`200`) :

```json
{
  "status": "success",
  "message": "DNS record updated successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.21",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**DELETE : supprimer un enregistrement**

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `hostname` | string | Oui | Accepte les caractères génériques, comme `*.example.com`. |
| `skip_reload` | boolean | Non | Enregistre sans appliquer. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com"}'
```

Réponse (`200`) :

```json
{
  "status": "success",
  "message": "DNS record deleted successfully.",
  "hostname": "intranet.example.com",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

## Gatekeeper

Ces endpoints nécessitent une clé avec **Gérer le Gatekeeper**. Ils gèrent les personnes et les adresses qui peuvent [se connecter](../access/gatekeeper.md) au VPN Portal et à l'App Gateway. Les méthodes d'authentification et les groupes se créent dans le panneau.

Ils fonctionnent tous de la même façon :

- `GET` liste tout, ou seulement ce qui correspond aux filtres envoyés.
- `PUT` ne modifie que les champs envoyés.
- `DELETE` renvoie les entrées supprimées.

Les utilisateurs, adresses e-mail, domaines et adresses IP partagent ces champs facultatifs, dans `POST` et `PUT` :

| Champ | Type | Description |
|---|---|---|
| `enabled` | boolean | Les nouvelles entrées sont activées par défaut. |
| `valid_from` | string | Date de début de l'accès. `null` commence immédiatement. |
| `valid_to` | string | Date de fin de l'accès. `null` n'expire jamais. |

`POST`, `PUT` et `DELETE` acceptent aussi `apply` (boolean). Il n'est nécessaire que si l'[application automatique](../getting-started/environment-variables.md#applying-changes) est désactivée : `true` envoie la modification à l'App Gateway maintenant, avec toutes ses autres modifications en attente. Le VPN Portal utilise toujours les modifications immédiatement.

Dans les réponses, `access_status` vaut `active`, `scheduled`, `expired` ou `disabled`, et `gateway` indique si la modification a été appliquée à l'App Gateway.

### manage_gatekeeper/options

`GET`, sans champs. Liste les méthodes d'authentification et les groupes, avec les UUID utilisés par les autres endpoints.

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Réponse (`200`) :

```json
{
  "status": "success",
  "auth_methods": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "name": "google",
      "display_name": "Google",
      "auth_type": "oidc"
    }
  ],
  "groups": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "name": "support",
      "display_name": "Support"
    }
  ]
}
```

`auth_type` vaut `local_password`, `totp`, `oidc`, `email_code` ou `ip_address`.

### manage_gatekeeper/user

Utilisateurs qui se connectent avec un [mot de passe local](../access/gatekeeper.md#local-passwords). Les mots de passe et les secrets TOTP ne sont jamais renvoyés.

**GET : lister les utilisateurs**

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `uuid` | string | Non | Uniquement cet utilisateur. |
| `username` | string | Non | Uniquement cet utilisateur. |
| `group` | string | Non | UUID d'un groupe. Uniquement ses membres. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/user/?username=maria" \
  -H "token: YOUR_API_KEY"
```

Réponse (`200`) :

```json
{
  "status": "success",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST : créer un utilisateur**

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `username` | string | Oui | Ne peut pas être modifié par la suite. |
| `password` | string | Oui | Au moins 8 caractères, avec une majuscule, une minuscule et un chiffre. |
| `groups` | list | Oui | UUID des groupes. Avec une liste vide, l'utilisateur ne peut se connecter nulle part. |
| `email` | string | Non | À titre indicatif uniquement. Ne permet pas à l'utilisateur de se connecter avec OIDC ou un code par e-mail. |
| `totp_secret` | string | Non | Base32, avec au moins 26 caractères. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "password": "<PASSWORD>", "groups": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Réponse (`201`) :

```json
{
  "status": "success",
  "message": "User created successfully.",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT : modifier un utilisateur**

Changer le mot de passe ou le secret TOTP met fin aux sessions ouvertes de l'utilisateur.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `uuid` ou `username` | string | Oui | Sélectionne l'utilisateur. |
| `password` | string | Non | Nouveau mot de passe. |
| `groups` | list | Non | Remplace la liste actuelle. |
| `email` | string | Non | À titre indicatif uniquement. Ne permet pas à l'utilisateur de se connecter avec OIDC ou un code par e-mail. |
| `totp_secret` | string | Non | Une chaîne vide le supprime. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "enabled": false}'
```

Réponse (`200`) :

```json
{
  "status": "success",
  "message": "User updated successfully.",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": false,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE : supprimer un utilisateur**

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `uuid` ou `username` | string | Oui | Sélectionne l'utilisateur. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria"}'
```

Réponse (`200`) :

```json
{
  "status": "success",
  "message": "User deleted successfully.",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

### manage_gatekeeper/email

Adresses e-mail qui peuvent se connecter avec OIDC ou un code par e-mail.

Chaque méthode d'authentification a sa propre entrée. Si vous envoyez deux méthodes, `POST` crée deux entrées, et `PUT` et `DELETE` agissent sur les deux. Si l'une des méthodes ne contient pas l'adresse e-mail, rien n'est modifié et la réponse est `404`.

**GET : lister les adresses e-mail**

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `uuid` | string | Non | Uniquement cette entrée. |
| `email` | string | Non | Uniquement les entrées de cette adresse e-mail. |
| `auth_method` | string | Non | UUID d'une méthode. Uniquement ses entrées. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/email/?email=maria@example.com" \
  -H "token: YOUR_API_KEY"
```

Réponse (`200`) :

```json
{
  "status": "success",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST : autoriser une adresse e-mail**

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `email` | string | Oui | Ne peut pas être modifié par la suite. |
| `auth_methods` | list | Oui | UUID de méthodes OIDC ou code par e-mail. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Réponse (`201`) :

```json
{
  "status": "success",
  "message": "Email created successfully.",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT : modifier une adresse e-mail**

Ne modifie que `enabled`, `valid_from` et `valid_to`.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `email` et `auth_methods` | string, list | Oui | Sélectionnent les entrées. |
| `uuid` | string | Non | Sélectionne une seule entrée. À utiliser à la place de `email` et `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Réponse (`200`) :

```json
{
  "status": "success",
  "message": "Email updated successfully.",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": false,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE : retirer une adresse e-mail**

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `email` et `auth_methods` | string, list | Oui | Sélectionnent les entrées. |
| `uuid` | string | Non | Sélectionne une seule entrée. À utiliser à la place de `email` et `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Réponse (`200`) :

```json
{
  "status": "success",
  "message": "Email deleted successfully.",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

La réponse contient un `warning` si la méthode autorise tous les comptes du fournisseur, car la liste n'est alors pas utilisée.

### manage_gatekeeper/domain

Domaines dont toutes les adresses peuvent se connecter avec OIDC ou un code par e-mail. Les sous-domaines ne sont pas inclus.

Chaque méthode d'authentification a sa propre entrée. Si vous envoyez deux méthodes, `POST` crée deux entrées, et `PUT` et `DELETE` agissent sur les deux. Si l'une des méthodes ne contient pas le domaine, rien n'est modifié et la réponse est `404`.

**GET : lister les domaines**

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `uuid` | string | Non | Uniquement cette entrée. |
| `domain` | string | Non | Uniquement les entrées de ce domaine. |
| `auth_method` | string | Non | UUID d'une méthode. Uniquement ses entrées. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/domain/?domain=example.com" \
  -H "token: YOUR_API_KEY"
```

Réponse (`200`) :

```json
{
  "status": "success",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST : autoriser un domaine**

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `domain` | string | Oui | Ne peut pas être modifié par la suite. |
| `auth_methods` | list | Oui | UUID de méthodes OIDC ou code par e-mail. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Réponse (`201`) :

```json
{
  "status": "success",
  "message": "Domain created successfully.",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT : modifier un domaine**

Ne modifie que `enabled`, `valid_from` et `valid_to`.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `domain` et `auth_methods` | string, list | Oui | Sélectionnent les entrées. |
| `uuid` | string | Non | Sélectionne une seule entrée. À utiliser à la place de `domain` et `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Réponse (`200`) :

```json
{
  "status": "success",
  "message": "Domain updated successfully.",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": false,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE : retirer un domaine**

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `domain` et `auth_methods` | string, list | Oui | Sélectionnent les entrées. |
| `uuid` | string | Non | Sélectionne une seule entrée. À utiliser à la place de `domain` et `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Réponse (`200`) :

```json
{
  "status": "success",
  "message": "Domain deleted successfully.",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

La réponse contient un `warning` si la méthode autorise tous les comptes du fournisseur, car la liste n'est alors pas utilisée.

### manage_gatekeeper/ip

Entrées d'une [liste d'adresses IP](../access/gatekeeper.md#ip-address-lists).

**GET : lister les adresses**

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `uuid` | string | Non | Uniquement cette entrée. |
| `address` | string | Non | Uniquement les entrées de cette adresse. |
| `auth_method` | string | Non | UUID d'une liste. Uniquement ses entrées. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/ip/?address=203.0.113.0" \
  -H "token: YOUR_API_KEY"
```

Réponse (`200`) :

```json
{
  "status": "success",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": null,
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST : ajouter une adresse**

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `address` | string | Oui | IPv4 ou IPv6. Ne peut pas être modifiée par la suite. |
| `auth_method` | string | Oui | UUID de la liste d'adresses IP. |
| `action` | string | Oui | `allow` ou `deny`. |
| `prefix_length` | integer | Non | Taille du réseau, comme `24`. À omettre pour une adresse unique. |
| `description` | string | Non | À titre indicatif uniquement. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"address": "203.0.113.0", "prefix_length": 24, "auth_method": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "action": "allow", "description": "Main office"}'
```

Réponse (`201`) :

```json
{
  "status": "success",
  "message": "IP address created successfully.",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": null,
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT : modifier une adresse**

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `address` et `auth_method` | string | Oui | Sélectionnent l'entrée. |
| `prefix_length` | integer | Pour les réseaux | Doit correspondre à l'entrée. |
| `uuid` | string | Non | Sélectionne l'entrée. À utiliser à la place des champs ci-dessus. |
| `action` | string | Non | `allow` ou `deny`. |
| `description` | string | Non | À titre indicatif uniquement. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "enabled": false}'
```

Réponse (`200`) :

```json
{
  "status": "success",
  "message": "IP address updated successfully.",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": false,
      "valid_from": null,
      "valid_to": null,
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE : retirer une adresse**

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `address` et `auth_method` | string | Oui | Sélectionnent l'entrée. |
| `prefix_length` | integer | Pour les réseaux | Doit correspondre à l'entrée. |
| `uuid` | string | Non | Sélectionne l'entrée. À utiliser à la place des champs ci-dessus. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Réponse (`200`) :

```json
{
  "status": "success",
  "message": "IP address deleted successfully.",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": null,
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

## Cluster

Ces endpoints nécessitent une clé avec **Gérer le cluster**.

### manage_cluster/status

`GET` ou `POST`, sans champs. Renvoie l'état du cluster et de chaque worker.

```bash
curl https://vpn.example.com/api/v2/manage_cluster/status/ \
  -H "token: YOUR_API_KEY"
```

Réponse (`200`) :

```json
{
  "status": "success",
  "cluster": {
    "enabled": true,
    "mode": "mirror",
    "primary_wireguard": true,
    "primary_running_interfaces": ["wg0"]
  },
  "workers": {
    "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": {
      "name": "node-a",
      "enabled": true,
      "online": true,
      "last_seen": "2026-12-30T12:00:00+00:00",
      "worker_version": 20,
      "error_status": "",
      "sync_state": "synced"
    }
  }
}
```

### manage_cluster/manage_status

`PUT` ou `POST`. Active ou désactive des workers et WireGuard sur le serveur primaire, en une seule requête. Tout est vérifié avant toute modification.

| Champ | Type | Obligatoire | Description |
|---|---|---|---|
| `workers` | object | Non | UUID de chaque worker, avec `true` ou `false`. |
| `primary_wireguard` | boolean | Non | Active ou désactive WireGuard sur le serveur primaire. La désactivation n'est possible qu'en mode miroir. |
| `skip_reload` | boolean | Non | Enregistre sans démarrer ni arrêter les interfaces du serveur primaire. |

Envoyez au moins `workers` ou `primary_wireguard`.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_cluster/manage_status/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"workers": {"xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": false}}'
```

Réponse (`200`) :

```json
{
  "status": "success",
  "message": "Cluster updated successfully.",
  "apply": {
    "success": true,
    "message": "Workers apply the changes on their next synchronization."
  },
  "workers": {
    "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": {"name": "node-a", "enabled": false, "changed": true}
  }
}
```

Les workers se synchronisent environ une fois par minute. Si vous désactivez le serveur primaire, assurez-vous d'abord qu'un worker est en ligne.

## Ancienne API {#legacy-api}

Une API plus ancienne, en lecture seule, existe encore pour les intégrations qui l'utilisent déjà. Pour tout nouveau projet, préférez les endpoints ci-dessus.

Elle est désactivée par défaut. Pour l'activer, créez le fichier `api_key` contenant un UUID aléatoire dans le volume `wireguard` :

```bash
docker exec wireguard-webadmin sh -c 'python -c "import uuid; print(uuid.uuid4())" > /etc/wireguard/api_key && cat /etc/wireguard/api_key'
```

La clé figure dans l'adresse et donne accès à toutes les instances. Toutes ces adresses utilisent `GET` :

| Adresse | Contenu renvoyé |
|---|---|
| `/api/instance_info/?key=KEY` | Paramètres des instances, comme le port, l'adresse et le DNS |
| `/api/peer_list/?key=KEY` | Peers de chaque instance, avec leurs adresses et leur dernier handshake |
| `/api/wireguard_status/?key=KEY` | État en temps réel, comme dans [`wireguard_status`](#wireguard_status) |

Les deux premières acceptent `instance=wg0` pour ne renvoyer qu'une instance.

> [!WARNING]
> Les clés placées dans les adresses finissent dans les journaux des serveurs et des proxys. Supprimez le fichier pour désactiver cette API.
