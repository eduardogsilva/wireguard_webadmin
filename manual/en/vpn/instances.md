---
title: Instances
description: Create and manage WireGuard interfaces on the server.
weight: 10
---

# Instances

An instance is a WireGuard interface on the server: `wg0`, `wg1` and so on. One is enough for most setups. Create more to keep groups apart, for example staff and contractors.

You need the **WireGuard Manager** level to view instances and **Administrator** to change them.

## Create an instance

Go to **WireGuard** and click **Create Instance**. The form is already filled in with new keys and the next free ID, port and network.

| Field | Description |
|---|---|
| **Display Name** | A name for your own reference. |
| **Instance ID** | The number of the interface. `0` creates `wg0`. |
| **Private Key**, **Public Key** | The keys of the server. |
| **Public Address** | The domain or IP address that clients connect to. It is written to their configuration. |
| **Listen Port** | The UDP port. It must be unique, published in the Compose file and open in your firewall. |
| **Internal IP Address**, **Netmask** | The address of the server inside the VPN, and the size of the network. Networks cannot overlap. |
| **Web Refresh Interval** | How often the peer list updates, in seconds. With the [status cache](../getting-started/environment-variables.md#status-cache) on, it follows the cache interval. |
| **Primary DNS**, **Secondary DNS** | DNS servers for the clients. The internal address of the instance uses the [built-in DNS service](../network/dns.md). |
| **DNS Search Domains** | Domains the client tries when a short name is used. With `example.com`, opening `intranet` looks up `intranet.example.com`. |
| **Enforce Route Policy** | Blocks traffic to networks that are not in a peer's routes. See [Routing templates](routing-templates.md#enforce-the-routes). |
| **Default Speed Profile** | The [speed profile](speed-profiles.md) given to new peers. |

In a distributed [cluster](../system/cluster.md), the form also has a **Server** field, which selects the server that runs the instance.

After you save, use the **Update Required** notice to apply the change. Choose **Update and restart service** for a new instance or a new address.

## Change an instance in use

Some values are part of the configuration installed on every client. If you change the public key, public address, port, internal address or DNS, the clients need a new configuration.

## Delete an instance

Open the instance, click **Delete** and type the confirmation shown, such as `delete wg0`. An instance that still has peers or [VPN Portal](../access/vpn-portal.md) profiles cannot be deleted.
