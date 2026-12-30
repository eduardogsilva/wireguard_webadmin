---
title: Peers
description: Add devices, share their configuration and control their access.
weight: 20
---

# Peers

A peer is a device that connects to an instance. Create one peer per device: if two devices share a configuration, they keep disconnecting each other.

You need the **Peer Manager** level to create or change peers. **View Only** users can see peers and download their configuration, which includes private keys.

## The peer list

**Peers** shows the peers of one instance at a time. Each one displays its latest handshake, throughput, transfer totals and addresses. You can search, filter by status, switch between grid and list, and drag peers into the order you prefer.

A peer appears as active while its latest handshake is recent. WireGuard only talks when there is traffic, so a device that is connected but idle can look inactive.

## Create a peer

Click **Create Peer**. The peer gets its keys, a pre-shared key and the next free address, along with the default routing template and speed profile of the instance. You can then adjust it on its page.

## Send the configuration to the device

- Show the **QR code** and scan it with the WireGuard app.
- Download the **configuration file** and import it.
- Create a [VPN Invite](../access/vpn-invite.md) to send a temporary link.

> [!NOTE]
> Changes to routes, DNS, keys or the server address do not reach devices that are already set up. Install the configuration again on them.

## Suspend a peer

Suspending stops a peer from connecting and keeps everything else: its keys, address and traffic history. In **Peer State** you can:

- suspend or reactivate it now;
- schedule either one for later, at least 10 minutes ahead;
- record a reason.

For access that repeats every week, use the scheduler instead.

## Schedule access

To let a peer connect only on certain days and at certain times, create a schedule in the [Scheduler](scheduler.md) and select it in **Peer Schedule**. The page of the peer then shows when it will next be enabled and disabled.

The schedule starts to act at its next change of state, so it does not block the peer immediately. See [Use it on a peer](scheduler.md#use-it-on-a-peer).

## Addresses and routes

A peer has two lists of networks, and they do different things.

### Allowed IPs on the server

These tell the server which addresses belong to the peer.

- **Priority 0** is the address of the peer itself, inside the network of the instance.
- **Priority 1 or higher** are networks *behind* the peer. Add `192.168.50.0/24` here if the peer is an office router and other peers need to reach that office.

A network can only be routed to one peer of an instance, and to only one instance.

### Routes on the client

These tell the device which traffic to send through the VPN, and are written to its configuration file. With no routes, the client sends everything (`0.0.0.0/0`).

If many peers need the same routes, use a [routing template](routing-templates.md). A template can also prevent peers from having routes of their own.

> [!TIP]
> For peers to reach an office network, the office peer announces it on the server side, and the other peers need a route to it on the client side.

## Other settings

| Setting | Description |
|---|---|
| **Persistent Keepalive** | Seconds between the packets that keep the connection open through NAT. The default of 25 suits most networks. |
| **Speed profile** | Download and upload [limits](speed-profiles.md). |
| **Keys** | Replaces the keys. The device needs the new configuration, and its traffic history is kept. |
| **Endpoint** | Makes this server connect to a [remote WireGuard server](remote-servers.md). |

If you remove the private key from a peer, the panel can no longer produce a complete configuration for it. The client has to add the key by hand.

## Delete a peer

Deleting a peer also deletes its traffic history. If you may need the history, suspend the peer instead.
