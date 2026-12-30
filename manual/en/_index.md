---
title: Documentation
description: Install, configure and run WireGuard WebAdmin.
weight: 1
---

# WireGuard WebAdmin documentation

WireGuard WebAdmin is a self-hosted web interface for WireGuard. It manages your VPN servers and their peers, and adds the pieces that usually surround them: firewall, DNS, traffic history, self-service access for users, and a gateway that publishes internal applications behind a login.

## Start here

1. [Overview](getting-started/overview.md): what each part does and how they fit together.
2. [Installation](getting-started/installation.md): get the containers running.
3. [First steps](getting-started/first-steps.md): from an empty panel to a connected device.

## Find what you need

| I want to... | Read |
|---|---|
| Add a phone or laptop to the VPN | [Peers](vpn/peers.md) |
| Send someone their VPN configuration | [VPN Invite](access/vpn-invite.md) |
| Let people sign in and get VPN access themselves | [VPN Portal](access/vpn-portal.md) |
| Allow VPN access only at certain times | [Scheduler](vpn/scheduler.md) |
| Publish an internal web application behind a login | [App Gateway](access/app-gateway.md) |
| Manage the users of the VPN Portal and App Gateway | [Gatekeeper](access/gatekeeper.md) |
| Sign in with Google, Microsoft or another provider | [Gatekeeper: OpenID Connect](access/gatekeeper.md#openid-connect) |
| Control what peers can reach | [Firewall](network/firewall.md) and [Routing templates](vpn/routing-templates.md) |
| Run WireGuard on more than one server | [Cluster](system/cluster.md) |
| Automate it | [API overview](api/overview.md) and [API reference](api/reference.md) |
| Fix something | [Troubleshooting](troubleshooting/common-problems.md) |

## All pages

### Getting started

- [Overview](getting-started/overview.md)
- [Installation](getting-started/installation.md)
- [First steps](getting-started/first-steps.md)
- [Environment variables](getting-started/environment-variables.md)
- [Upgrade and backup](getting-started/upgrade-and-backup.md)

### WireGuard

- [Instances](vpn/instances.md)
- [Peers](vpn/peers.md)
- [Remote servers as peers](vpn/remote-servers.md)
- [Routing templates](vpn/routing-templates.md)
- [Scheduler](vpn/scheduler.md)
- [Speed profiles](vpn/speed-profiles.md)
- [Traffic history](vpn/traffic-history.md)

### Access

- [Gatekeeper](access/gatekeeper.md)
- [App Gateway](access/app-gateway.md)
- [App Gateway security](access/app-gateway-security.md)
- [VPN Portal](access/vpn-portal.md)
- [Using the VPN Portal](access/vpn-portal-user-guide.md)
- [VPN Invite](access/vpn-invite.md)

### Network

- [DNS](network/dns.md)
- [Firewall](network/firewall.md)

### System

- [Users and permissions](system/users.md)
- [Email](system/email.md)
- [Cluster](system/cluster.md)
- [Console](system/console.md)

### API

- [API overview](api/overview.md)
- [API reference](api/reference.md)

### Troubleshooting

- [Common problems](troubleshooting/common-problems.md)
- [Recover access](troubleshooting/recovery.md)
