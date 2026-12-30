---
title: First steps
description: Create an instance, add a peer and connect a device.
weight: 30
---

# First steps

This guide takes you from an empty panel to a connected phone or laptop.

## 1. Create an instance

1. Go to **WireGuard** and click **Create Instance**.
2. Check **Public Address**. This is the address clients connect to, so it must be a domain or IP address they can reach from the internet, such as `vpn.example.com`.
3. Keep the suggested values for the rest. You get port `51820` and the network `10.188.0.0/24`, with the server at `10.188.0.1`.
4. Save, then click **Update and restart service** in the notice at the top.

The instance now appears on the **Status** page.

## 2. Add a peer

1. Go to **Peers** and click **Create Peer**.
2. The peer is created right away, with keys and the next free address. Give it a name you will recognize, such as *Maria's phone*.

## 3. Connect the device

Install the [WireGuard app](https://www.wireguard.com/install/) on the device, then open the peer in the panel:

- **On a phone**, show the QR code and scan it from the WireGuard app.
- **On a computer**, download the configuration file and import it into the app.

Turn on the tunnel. After a few seconds, the peer list shows a recent **Latest Handshake**.

> [!NOTE]
> The configuration file contains the device's private key. Anyone who has it can connect as that device, so share it through a safe channel or use a [VPN Invite](../access/vpn-invite.md).

## 4. Check the connection

With the tunnel on, open any website. By default, all the device's traffic goes through the VPN and out to the internet from your server, and DNS queries are answered by the built-in DNS service.

If it connects but pages do not open, see [Troubleshooting](../troubleshooting/common-problems.md#the-client-connects-but-has-no-internet-access).

## What next?

- Send only some traffic through the VPN with [Routing templates](../vpn/routing-templates.md).
- Block ads and malware with [DNS filter lists](../network/dns.md#filter-lists).
- Let people manage their own access with the [VPN Portal](../access/vpn-portal.md).
- Set up [backups](upgrade-and-backup.md#back-up).
