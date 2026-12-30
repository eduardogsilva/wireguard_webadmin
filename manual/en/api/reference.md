---
title: API reference
description: Every endpoint and method, with fields, examples and answers.
weight: 20
---

# API reference

All paths start with `/api/v2/` and end with a slash. See the [overview](overview.md) for keys and error codes. The panel also has a reference that always matches your version, at `/manage_api/v2/docs/`.

## All endpoints

| Endpoint | Methods | What it does |
|---|---|---|
| [`peer_list`](#peer_list) | `GET` `POST` | Lists the peers of an instance |
| [`peer_detail`](#peer_detail) | `GET` `POST` | Shows one peer, with its keys and routes |
| [`manage_peer`](#manage_peer) | `POST` `PUT` `DELETE` | Creates, changes and deletes peers |
| [`peer_invite`](#peer_invite) | `POST` | Creates a VPN Invite, and can send it by email |
| [`peer_traffic`](#peer_traffic) | `GET` `POST` | Shows how much a peer downloaded and uploaded |
| [`wireguard_status`](#wireguard_status) | `GET` `POST` | Shows the live state of the interfaces and peers |
| [`manage_dns_record`](#manage_dns_record) | `POST` `PUT` `DELETE` | Creates, changes and deletes DNS records |
| [`manage_gatekeeper/options`](#manage_gatekeeperoptions) | `GET` | Lists authentication methods and groups |
| [`manage_gatekeeper/user`](#manage_gatekeeperuser) | `GET` `POST` `PUT` `DELETE` | Manages users with a password |
| [`manage_gatekeeper/email`](#manage_gatekeeperemail) | `GET` `POST` `PUT` `DELETE` | Manages allowed email addresses |
| [`manage_gatekeeper/domain`](#manage_gatekeeperdomain) | `GET` `POST` `PUT` `DELETE` | Manages allowed domains |
| [`manage_gatekeeper/ip`](#manage_gatekeeperip) | `GET` `POST` `PUT` `DELETE` | Manages IP address lists |
| [`manage_cluster/status`](#manage_clusterstatus) | `GET` `POST` | Shows the state of the cluster |
| [`manage_cluster/manage_status`](#manage_clustermanage_status) | `PUT` `POST` | Enables and disables workers |

## Conventions

- With `GET`, send the fields as query parameters. With the other methods, send them as JSON.
- Where an endpoint accepts both `GET` and `POST` to read data, they do the same thing.
- Instances are written as `wg0`, `wg1` and so on.
- Dates use the ISO 8601 format, such as `2026-01-31T18:00:00-03:00`. Without an offset, they follow the server's time zone.
- Where a peer is selected by `peer_uuid` or `peer_public_key`, send only one of them.

## Peers

### peer_list

`GET` or `POST`. Lists the peers of an instance.

| Field | Type | Required | Description |
|---|---|---|---|
| `instance` | string | Yes | Instance, such as `wg0`. |

```bash
curl "https://vpn.example.com/api/v2/peer_list/?instance=wg0" \
  -H "token: YOUR_API_KEY"
```

Answer (`200`):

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

A peer can connect only when `suspended`, `disabled_by_schedule` and `disabled_by_session` are all `false`.

### peer_detail

`GET` or `POST`. Returns everything about one peer.

| Field | Type | Required | Description |
|---|---|---|---|
| `instance` | string | Yes | Instance, such as `wg0`. |
| `peer_uuid` or `peer_public_key` | string | Yes | Selects the peer. |

```bash
curl "https://vpn.example.com/api/v2/peer_detail/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" \
  -H "token: YOUR_API_KEY"
```

Answer (`200`):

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
> The answer includes the private key of the peer. Do not write it to logs.

### manage_peer

Creates (`POST`), changes (`PUT`) and deletes (`DELETE`) peers.

**POST: create a peer**

Only `instance` is required. The keys, the address and the defaults of the instance are filled in for you.

| Field | Type | Required | Description |
|---|---|---|---|
| `instance` | string | Yes | Instance, such as `wg0`. |
| `name` | string | No | Up to 100 characters. |
| `allowed_ip` | string | No | Main address. Left out, the peer gets the next free one. |
| `announced_networks` | list | No | Networks behind the peer, such as `["192.168.50.0/24"]`. Replaces the current list. |
| `client_routes` | list | No | Routes of the client. Replaces the current list. Refused if the routing template has **Allow Peer Custom Routes** turned on. |
| `routing_template_uuid` | string | No | [Routing template](../vpn/routing-templates.md) of the same instance. |
| `speed_profile_uuid` | string | No | [Speed profile](../vpn/speed-profiles.md). `null` means no limit. |
| `public_key`, `private_key`, `pre_shared_key` | string | No | Keys of the peer. |
| `persistent_keepalive` | integer | No | In seconds. |
| `endpoint` | string | No | Address of a [remote server](../vpn/remote-servers.md), as `host:port`. |
| `active_worker_uuid` | string | No | Worker that connects to the endpoint, in mirror mode. `null` means the primary server. |
| `skip_reload` | boolean | No | Saves without applying. See [Many changes at once](overview.md#many-changes-at-once). |

If you send your own `public_key`, send the matching `private_key` too. Otherwise, the configuration of the peer is created with a private key that does not match.

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

Answer (`201`):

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

**PUT: change a peer**

Only the fields you send are changed. The main address cannot be changed here.

| Field | Type | Required | Description |
|---|---|---|---|
| `instance` | string | Yes | Instance, such as `wg0`. |
| `peer_uuid` or `peer_public_key` | string | Yes | Selects the peer. |
| `name` | string | No | An empty string clears it. |
| `suspended` | boolean | No | `true` suspends the peer, and `false` reactivates it. |
| `suspend_reason` | string | No | Shown on the page of the peer. |
| `announced_networks` | list | No | Networks behind the peer, such as `["192.168.50.0/24"]`. Replaces the current list. |
| `client_routes` | list | No | Routes of the client. Replaces the current list. Refused if the routing template has **Allow Peer Custom Routes** turned on. |
| `routing_template_uuid` | string | No | [Routing template](../vpn/routing-templates.md) of the same instance. |
| `speed_profile_uuid` | string | No | [Speed profile](../vpn/speed-profiles.md). `null` means no limit. |
| `public_key`, `private_key`, `pre_shared_key` | string | No | Keys of the peer. |
| `persistent_keepalive` | integer | No | In seconds. |
| `endpoint` | string | No | Address of a [remote server](../vpn/remote-servers.md), as `host:port`. |
| `active_worker_uuid` | string | No | Worker that connects to the endpoint, in mirror mode. `null` means the primary server. |
| `skip_reload` | boolean | No | Saves without applying. See [Many changes at once](overview.md#many-changes-at-once). |

An empty `endpoint` turns the peer back into a regular one.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "suspended": true, "suspend_reason": "On leave"}'
```

Answer (`200`):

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

**DELETE: delete a peer**

Also deletes its traffic history. Suspend the peer if you want to keep it.

| Field | Type | Required | Description |
|---|---|---|---|
| `instance` | string | Yes | Instance, such as `wg0`. |
| `peer_uuid` or `peer_public_key` | string | Yes | Selects the peer. |
| `skip_reload` | boolean | No | Saves without applying. See [Many changes at once](overview.md#many-changes-at-once). |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Answer (`200`):

```json
{
  "status": "success",
  "message": "Peer deleted successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "reload": {"success": true, "message": "..."}
}
```

> [!NOTE]
> The change is saved even if the interface could not be updated. Check `reload.success` in the answer: when it is `false`, `reload.message` says why.

### peer_invite

`POST`. Creates a [VPN Invite](../access/vpn-invite.md) for a peer. If the peer already has one, it is renewed.

| Field | Type | Required | Description |
|---|---|---|---|
| `instance` | string | Yes | Instance, such as `wg0`. |
| `peer_uuid` or `peer_public_key` | string | Yes | Selects the peer. |
| `email` | string | No | Sends the invite to this address. **Email Enabled** must be on in the VPN Invite settings. |

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "email": "maria@example.com"}'
```

Answer (`200`):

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

The message sent by email does not contain the password. Send it through another channel. Peers with an endpoint have no invites.

### peer_traffic

`GET` or `POST`. Returns the traffic of a peer in a period, in bytes.

| Field | Type | Required | Description |
|---|---|---|---|
| `instance` | string | Yes | Instance, such as `wg0`. |
| `peer_uuid` or `peer_public_key` | string | Yes | Selects the peer. |
| `start` | string | Yes | A date, or a date and time. |
| `end` | string | No | Left out, the period ends now. |

```bash
curl "https://vpn.example.com/api/v2/peer_traffic/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx&start=2026-11-01&end=2026-11-15" \
  -H "token: YOUR_API_KEY"
```

Answer (`200`):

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

`start` and `end` in the answer are the limits actually used. They can differ a little from your request, because [older history](../vpn/traffic-history.md#how-long-it-is-kept) has less detail. The answer includes a `warning` when the resolution is larger than 5 minutes or part of the period has no data.

In a query string, write the `+` of a time zone offset as `%2B`.

### wireguard_status

`GET` or `POST`, with no fields. Returns the live state of every interface, with the peers identified by their public key.

```bash
curl https://vpn.example.com/api/v2/wireguard_status/ \
  -H "token: YOUR_API_KEY"
```

Answer (`200`):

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

- `latest-handshakes` is a Unix timestamp, and `0` means that the peer never connected.
- `transfer` is in bytes, seen from the server: `tx` is what the peer downloaded, and `rx` what it uploaded. The counters return to zero when the interface restarts, so use [`peer_traffic`](#peer_traffic) for totals.
- In a cluster, `source_name`, `source_label` and `source_uuid` identify the server where the peer connected last.
- With the status cache on, the data can be as old as the [refresh interval](../getting-started/environment-variables.md#status-cache).

## DNS

### manage_dns_record

Creates (`POST`), changes (`PUT`) and deletes (`DELETE`) [static hosts](../network/dns.md#static-hosts), identified by their hostname.

**POST: create a record**

Refused if the hostname already exists.

| Field | Type | Required | Description |
|---|---|---|---|
| `hostname` | string | Yes | Accepts wildcards, such as `*.example.com`. |
| `ip_address` | string | Yes | IPv4 address. |
| `skip_reload` | boolean | No | Saves without applying. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.20"}'
```

Answer (`201`):

```json
{
  "status": "success",
  "message": "DNS record created successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.20",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**PUT: change a record**

Returns `404` if the hostname does not exist, unless you send `create_if_missing`.

| Field | Type | Required | Description |
|---|---|---|---|
| `hostname` | string | Yes | Accepts wildcards, such as `*.example.com`. |
| `ip_address` | string | Yes | IPv4 address. |
| `create_if_missing` | boolean | No | Creates the record if it does not exist. |
| `skip_reload` | boolean | No | Saves without applying. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.21", "create_if_missing": true}'
```

Answer (`200`):

```json
{
  "status": "success",
  "message": "DNS record updated successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.21",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**DELETE: delete a record**

| Field | Type | Required | Description |
|---|---|---|---|
| `hostname` | string | Yes | Accepts wildcards, such as `*.example.com`. |
| `skip_reload` | boolean | No | Saves without applying. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com"}'
```

Answer (`200`):

```json
{
  "status": "success",
  "message": "DNS record deleted successfully.",
  "hostname": "intranet.example.com",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

## Gatekeeper

These endpoints require a key with **Manage Gatekeeper**. They manage the people and addresses that can [sign in](../access/gatekeeper.md) to the VPN Portal and the App Gateway. Authentication methods and groups are created in the panel.

They work the same way:

- `GET` lists everything, or only what matches the filters you send.
- `PUT` changes only the fields you send.
- `DELETE` returns the entries that were deleted.

Users, emails, domains and IP addresses share these optional fields, in `POST` and `PUT`:

| Field | Type | Description |
|---|---|---|
| `enabled` | boolean | New entries are enabled by default. |
| `valid_from` | string | Date when access starts. `null` starts immediately. |
| `valid_to` | string | Date when access ends. `null` never expires. |

`POST`, `PUT` and `DELETE` also accept `apply` (boolean). It is only needed when [automatic apply](../getting-started/environment-variables.md#applying-changes) is off: `true` sends the change to the App Gateway now, along with any other pending App Gateway changes. The VPN Portal always uses the changes immediately.

In the answers, `access_status` is `active`, `scheduled`, `expired` or `disabled`, and `gateway` says whether the change was applied to the App Gateway.

### manage_gatekeeper/options

`GET`, with no fields. Lists the authentication methods and groups, with the UUIDs used by the other endpoints.

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Answer (`200`):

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

`auth_type` is `local_password`, `totp`, `oidc`, `email_code` or `ip_address`.

### manage_gatekeeper/user

Users who sign in with a [local password](../access/gatekeeper.md#local-passwords). Passwords and TOTP secrets are never returned.

**GET: list users**

| Field | Type | Required | Description |
|---|---|---|---|
| `uuid` | string | No | Only this user. |
| `username` | string | No | Only this user. |
| `group` | string | No | UUID of a group. Only its members. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/user/?username=maria" \
  -H "token: YOUR_API_KEY"
```

Answer (`200`):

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

**POST: create a user**

| Field | Type | Required | Description |
|---|---|---|---|
| `username` | string | Yes | Cannot be changed later. |
| `password` | string | Yes | At least 8 characters, with an uppercase letter, a lowercase letter and a number. |
| `groups` | list | Yes | UUIDs of the groups. With an empty list, the user cannot sign in anywhere. |
| `email` | string | No | For reference only. It does not let the user sign in with OIDC or Email Code. |
| `totp_secret` | string | No | Base32, with at least 26 characters. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "password": "<PASSWORD>", "groups": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Answer (`201`):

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

**PUT: change a user**

Changing the password or the TOTP secret ends the open sessions of the user.

| Field | Type | Required | Description |
|---|---|---|---|
| `uuid` or `username` | string | Yes | Selects the user. |
| `password` | string | No | New password. |
| `groups` | list | No | Replaces the current list. |
| `email` | string | No | For reference only. It does not let the user sign in with OIDC or Email Code. |
| `totp_secret` | string | No | An empty string removes it. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "enabled": false}'
```

Answer (`200`):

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

**DELETE: delete a user**

| Field | Type | Required | Description |
|---|---|---|---|
| `uuid` or `username` | string | Yes | Selects the user. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria"}'
```

Answer (`200`):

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

Email addresses that can sign in with OIDC or Email Code.

Each authentication method has its own entry. If you send two methods, `POST` creates two entries, and `PUT` and `DELETE` act on both. If one of the methods does not have the email, nothing is changed and the answer is `404`.

**GET: list emails**

| Field | Type | Required | Description |
|---|---|---|---|
| `uuid` | string | No | Only this entry. |
| `email` | string | No | Only the entries of this email. |
| `auth_method` | string | No | UUID of a method. Only its entries. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/email/?email=maria@example.com" \
  -H "token: YOUR_API_KEY"
```

Answer (`200`):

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

**POST: allow an email**

| Field | Type | Required | Description |
|---|---|---|---|
| `email` | string | Yes | Cannot be changed later. |
| `auth_methods` | list | Yes | UUIDs of OIDC or Email Code methods. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Answer (`201`):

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

**PUT: change an email**

Changes only `enabled`, `valid_from` and `valid_to`.

| Field | Type | Required | Description |
|---|---|---|---|
| `email` and `auth_methods` | string, list | Yes | Select the entries. |
| `uuid` | string | No | Selects a single entry. Use it instead of `email` and `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Answer (`200`):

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

**DELETE: remove an email**

| Field | Type | Required | Description |
|---|---|---|---|
| `email` and `auth_methods` | string, list | Yes | Select the entries. |
| `uuid` | string | No | Selects a single entry. Use it instead of `email` and `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Answer (`200`):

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

The answer includes a `warning` if the method allows any account of the provider, because the list is not used in that case.

### manage_gatekeeper/domain

Domains whose addresses can all sign in with OIDC or Email Code. Subdomains are not included.

Each authentication method has its own entry. If you send two methods, `POST` creates two entries, and `PUT` and `DELETE` act on both. If one of the methods does not have the domain, nothing is changed and the answer is `404`.

**GET: list domains**

| Field | Type | Required | Description |
|---|---|---|---|
| `uuid` | string | No | Only this entry. |
| `domain` | string | No | Only the entries of this domain. |
| `auth_method` | string | No | UUID of a method. Only its entries. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/domain/?domain=example.com" \
  -H "token: YOUR_API_KEY"
```

Answer (`200`):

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

**POST: allow a domain**

| Field | Type | Required | Description |
|---|---|---|---|
| `domain` | string | Yes | Cannot be changed later. |
| `auth_methods` | list | Yes | UUIDs of OIDC or Email Code methods. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Answer (`201`):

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

**PUT: change a domain**

Changes only `enabled`, `valid_from` and `valid_to`.

| Field | Type | Required | Description |
|---|---|---|---|
| `domain` and `auth_methods` | string, list | Yes | Select the entries. |
| `uuid` | string | No | Selects a single entry. Use it instead of `domain` and `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Answer (`200`):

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

**DELETE: remove a domain**

| Field | Type | Required | Description |
|---|---|---|---|
| `domain` and `auth_methods` | string, list | Yes | Select the entries. |
| `uuid` | string | No | Selects a single entry. Use it instead of `domain` and `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Answer (`200`):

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

The answer includes a `warning` if the method allows any account of the provider, because the list is not used in that case.

### manage_gatekeeper/ip

Entries of an [IP Address List](../access/gatekeeper.md#ip-address-lists).

**GET: list addresses**

| Field | Type | Required | Description |
|---|---|---|---|
| `uuid` | string | No | Only this entry. |
| `address` | string | No | Only the entries of this address. |
| `auth_method` | string | No | UUID of a list. Only its entries. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/ip/?address=203.0.113.0" \
  -H "token: YOUR_API_KEY"
```

Answer (`200`):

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

**POST: add an address**

| Field | Type | Required | Description |
|---|---|---|---|
| `address` | string | Yes | IPv4 or IPv6. Cannot be changed later. |
| `auth_method` | string | Yes | UUID of the IP Address List. |
| `action` | string | Yes | `allow` or `deny`. |
| `prefix_length` | integer | No | Size of the network, such as `24`. Leave it out for a single address. |
| `description` | string | No | For reference only. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"address": "203.0.113.0", "prefix_length": 24, "auth_method": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "action": "allow", "description": "Main office"}'
```

Answer (`201`):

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

**PUT: change an address**

| Field | Type | Required | Description |
|---|---|---|---|
| `address` and `auth_method` | string | Yes | Select the entry. |
| `prefix_length` | integer | For networks | Must match the entry. |
| `uuid` | string | No | Selects the entry. Use it instead of the fields above. |
| `action` | string | No | `allow` or `deny`. |
| `description` | string | No | For reference only. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "enabled": false}'
```

Answer (`200`):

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

**DELETE: remove an address**

| Field | Type | Required | Description |
|---|---|---|---|
| `address` and `auth_method` | string | Yes | Select the entry. |
| `prefix_length` | integer | For networks | Must match the entry. |
| `uuid` | string | No | Selects the entry. Use it instead of the fields above. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Answer (`200`):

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

These endpoints require a key with **Manage Cluster**.

### manage_cluster/status

`GET` or `POST`, with no fields. Returns the state of the cluster and of each worker.

```bash
curl https://vpn.example.com/api/v2/manage_cluster/status/ \
  -H "token: YOUR_API_KEY"
```

Answer (`200`):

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

`PUT` or `POST`. Enables or disables workers and WireGuard on the primary server, in a single request. Everything is checked before anything is changed.

| Field | Type | Required | Description |
|---|---|---|---|
| `workers` | object | No | UUID of each worker, with `true` or `false`. |
| `primary_wireguard` | boolean | No | Turns WireGuard on or off on the primary server. It can only be turned off in mirror mode. |
| `skip_reload` | boolean | No | Saves without starting or stopping the interfaces of the primary server. |

Send at least one of `workers` and `primary_wireguard`.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_cluster/manage_status/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"workers": {"xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": false}}'
```

Answer (`200`):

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

Workers synchronize about once a minute. If you turn off the primary server, make sure that a worker is online first.

## Legacy API

An older, read-only API still exists for integrations that already use it. Prefer the endpoints above for anything new.

It is off by default. To turn it on, create the file `api_key` with a random UUID in the `wireguard` volume:

```bash
docker exec wireguard-webadmin sh -c 'python -c "import uuid; print(uuid.uuid4())" > /etc/wireguard/api_key && cat /etc/wireguard/api_key'
```

The key goes in the address, and gives access to every instance. All of these use `GET`:

| Address | What it returns |
|---|---|
| `/api/instance_info/?key=KEY` | Settings of the instances, such as port, address and DNS |
| `/api/peer_list/?key=KEY` | Peers of each instance, with their addresses and latest handshake |
| `/api/wireguard_status/?key=KEY` | Live state, as in [`wireguard_status`](#wireguard_status) |

The first two accept `instance=wg0` to return a single instance.

> [!WARNING]
> Keys in addresses end up in the logs of servers and proxies. Delete the file to turn this API off.
