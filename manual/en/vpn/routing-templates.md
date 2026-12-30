---
title: Routing templates
description: Reuse the same client routes across many peers, and enforce them.
weight: 40
---

# Routing templates

A routing template defines which traffic clients send through the VPN. Create it once and apply it to as many peers of an instance as you like.

You need the **Administrator** level to manage templates. **Peer Managers** can apply them to peers.

## Route types

| Type | Clients send through the VPN | Typical use |
|---|---|---|
| **Default Route** | All traffic (`0.0.0.0/0`) | Protecting devices on public Wi-Fi |
| **Routes from Peers on same Interface** | Traffic to the networks announced by peers of the same instance | Reaching other offices |
| **Routes from All Peers** | Traffic to the networks announced by peers of every instance | Several instances that work together |
| **Custom Routes** | Traffic to the networks you list | Giving access to specific systems |

Enter custom routes one per line, as network addresses in CIDR notation: `192.168.50.0/24`, not `192.168.50.10/24`. For all traffic, use **Default Route** instead of `0.0.0.0/0`.

## Options

- **Default Template**: Given to new peers of the instance. Each instance can have one.
- **Allow Peer Custom Routes**: Lets individual peers have routes of their own in addition to the template.
- **Enforce Route Policy**: Blocks traffic to any network outside the routes. See below.

## Enforce the routes

Routes in the client configuration are only instructions to the client. Anyone can edit the file and add another network. If the restriction matters, turn on **Enforce Route Policy**: the server's firewall then rejects everything outside the routes of the peer.

You can enable it on a template or on the whole instance. DNS queries to the VPN keep working, and peers with a default route are not restricted.

## After changing a template

The enforced rules change on the server right away, but devices keep the routes from the configuration they already have. Install the configuration again on the clients that need the new routes.
