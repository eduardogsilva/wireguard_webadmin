---
title: Users and permissions
description: Give people access to the panel, limited to what they need.
weight: 10
---

# Users and permissions

These accounts manage WireGuard WebAdmin itself. For people who only use the VPN or your applications, create accounts in [Gatekeeper](../access/gatekeeper.md) instead.

Administrators manage users in **User Manager**.

## User levels

Each level includes the permissions of the previous ones.

| Level | What it adds |
|---|---|
| **Debugging Analyst** | Status and peer list |
| **View Only** | Peer details and configurations, and read access to the App Gateway, Gatekeeper and VPN Portal |
| **Peer Manager** | Create and change peers, schedules and speed profiles, and manage VPN Portal devices |
| **WireGuard Manager** | View instances, and manage DNS and the firewall |
| **Administrator** | Everything else, including instances, users, applications, the cluster and API keys |

> [!WARNING]
> **View Only** users can download peer configurations, which contain private keys. Use **Debugging Analyst** for people who should only see the status.

## Additional permissions

| Permission | Description |
|---|---|
| **Console** | Opens the [console](console.md), which shows the state of the whole server. |
| **Reload WireGuard**, **Restart WireGuard** | Allows the matching buttons on the Status page and in the update notice. |
| **Enhanced Filter** | For users limited to peer groups: hides the other peers from status data as well. |

## Peer groups

By default, a user sees every peer. To limit what they see:

1. Click **List Peer Groups**, then **Add Peer Group**.
2. Select individual peers, or whole instances to include all their peers.
3. Select the group in the user's **Peer Groups**.

A user with no group selected has access to all peers.

## Passwords

Passwords need at least 8 characters. When you change a user's password, they are signed out everywhere.

If you lose the password of the only administrator, [reset it from the command line](../troubleshooting/recovery.md#lost-administrator-password).
