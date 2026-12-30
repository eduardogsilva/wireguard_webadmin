---
title: API overview
description: Create a key, make your first request and handle the answers.
weight: 10
---

# API overview

The API lets other systems manage peers, invites, DNS records, Gatekeeper accounts and the cluster. For example, your HR system can create VPN access for a new employee and disable it when they leave.

This page covers keys, requests and examples. For every endpoint with its methods, fields and answers, see the [API reference](reference.md).

## Create a key

Administrators create keys in **API Keys**.

| Setting | Description |
|---|---|
| **Allowed Instances** | The instances the key can manage. If you select none, it can manage all of them. |
| **Manage Cluster** | Allows the cluster endpoints. |
| **Manage Gatekeeper** | Allows the Gatekeeper endpoints. |
| **Enabled** | Turn it off to suspend the key. |

Create one key for each system, with only the permissions it needs. That way you can revoke one without affecting the others.

> [!WARNING]
> A key can read the private keys of the peers it manages. Store it as you would a password. If it leaks, regenerate the token, and the old one stops working immediately.

## Make a request

Send the key in the `token` header. The base address is `/api/v2/`, and paths end with a slash.

```bash
curl -X POST https://vpn.example.com/api/v2/peer_list/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0"}'
```

Every answer is JSON and has a `status` field, which is `success` or `error`. Errors also have an `error_message`:

```json
{"status": "error", "error_message": "Invalid or missing WireGuard instance."}
```

| Code | Meaning |
|---|---|
| `200` | Done |
| `201` | Created |
| `400` | Something in the request is missing or invalid |
| `403` | The key is invalid, disabled or not allowed to do this |
| `404` | The item does not exist |
| `405` | The endpoint does not accept this method |
| `500` | The change could not be completed on the server |

## Example: create a peer and send an invite

Create the peer:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

The answer has the `peer_uuid`. Use it to create and send the [invite](../access/vpn-invite.md):

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "PEER_UUID", "email": "maria@example.com"}'
```

The answer to the second request includes the invite password. Send it to the person through another channel.

## Example: temporary access to the VPN Portal

Allow an email address to sign in until a certain date. First, get the UUID of the authentication method:

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Then add the address:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["METHOD_UUID"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

For everything else you can do, see the [API reference](reference.md#all-endpoints).

## Many changes at once

By default, each change to a peer or DNS record is applied right away. When you make many, send `"skip_reload": true` in all of them except the last, so the interface is reloaded only once.

## If the panel is protected by the App Gateway

Add a public route for `/api`, so that your requests are not sent to the login page. See [Protect the panel itself](../access/app-gateway.md#protect-the-panel-itself).
