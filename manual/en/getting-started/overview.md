---
title: Overview
description: The parts of WireGuard WebAdmin and how they work together.
weight: 10
---

# Overview

## Main concepts

- **Instance**: A WireGuard interface on the server, such as `wg0`. Each instance has its own port, keys and private network.
- **Peer**: A device or remote server that belongs to an instance. A peer has its own keys and an address in the network of the instance.
- **Gatekeeper**: Manages the users of the VPN Portal and the App Gateway, and how they sign in: passwords, authenticator codes, OpenID Connect providers or email codes.
- **App Gateway**: A reverse proxy that publishes web applications over HTTPS and can require a Gatekeeper login first.
- **VPN Portal**: A page where people sign in with a Gatekeeper account and manage their own VPN access.
- **Panel users**: The accounts that manage WireGuard WebAdmin. They are separate from Gatekeeper users: a panel user cannot sign in to the VPN Portal, and a Gatekeeper user cannot open the panel.

## Which access feature should I use?

| Feature | Best for | Who creates the peer |
|---|---|---|
| Download or QR code | Your own devices | You |
| [VPN Invite](../access/vpn-invite.md) | Sending one configuration to one person | You |
| [VPN Portal](../access/vpn-portal.md) | Teams, temporary access and access that needs a regular login | The user, within the rules you set |
| [App Gateway](../access/app-gateway.md) | Web applications that people open in a browser, with no VPN | Nobody: no peer is needed |

### Where Gatekeeper fits in

The VPN Portal and the App Gateway do not have users of their own. Both rely on [Gatekeeper](../access/gatekeeper.md), where you manage accounts, groups and sign-in methods in one place:

| | Gatekeeper | VPN Portal | App Gateway |
|---|---|---|---|
| **Decides** | Who people are and how they sign in | Who gets VPN access, for how long and on how many devices | Who can open each application |
| **You create** | Users, groups, allowed emails and domains, authentication methods | Profiles | Applications and access policies |

The same account can work in both. For example, someone in the *Support* group can use the VPN and open the internal wiki with the same password. When you disable that account in Gatekeeper, they lose access to both.

Set up Gatekeeper before you create a VPN Portal profile or protect an application. Public applications do not need it.

## Containers

| Container | Role |
|---|---|
| `wireguard-webadmin` | The panel, the WireGuard interfaces and the firewall |
| `wireguard-webadmin-cron` | Runs scheduled tasks, such as peer schedules and the end of VPN Portal sessions |
| `wireguard-webadmin-rrdtool` | Records the traffic history |
| `wireguard-webadmin-dns` | Answers DNS queries from VPN clients |
| `wireguard-webadmin-caddy` | Handles HTTPS and the App Gateway |
| `wireguard-webadmin-auth-gateway` | Shows the login page of protected applications and checks access |

The last two are only part of the Compose file that includes Caddy.

## Applying changes

By default, most changes take effect as soon as you save them. When something still has to be applied, the panel shows a notice with the button to do it.

Changes to instances and to the firewall are the exception. They show the **Update Required** notice, with two options:

- **Update and reload service** updates the peers and keeps current connections up.
- **Update and restart service** stops and starts the interfaces. Use it for a new instance, a new address or changes to the firewall. Connected clients are interrupted for a moment.

To review and apply every change yourself, set [`DISABLE_AUTO_APPLY`](environment-variables.md#applying-changes) to `true`.
