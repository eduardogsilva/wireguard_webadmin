---
title: Remote servers as peers
description: Connect this server to another WireGuard server.
weight: 30
---

# Remote servers as peers

Normally, peers connect to your server. When a peer has an **Endpoint**, your server makes the connection instead. Use this to link to an office router, a cloud network or another WireGuard server.

## Set it up

1. Create a peer in the instance that will make the connection.
2. Open **Keys** and enter the public key of the remote server. The pre-shared key is optional, and must be the same on both sides.
3. Open **Endpoint** and enter the address of the remote server, such as `office.example.com:51820`. Put IPv6 addresses in brackets: `[2001:db8::1]:51820`.
4. Set the main address of the peer to the address of the remote server inside the tunnel. It can be outside the network of your instance.
5. Add the networks you want to reach through it as allowed IPs on the server side, such as `192.168.50.0/24`.

On the remote server, add your instance as a peer: use the public key of the instance, and allow the networks of your VPN.

## What is different about these peers

- They have no configuration file, QR code or VPN Invite, because the remote server has its own configuration.
- In a [mirror cluster](../system/cluster.md), only one server makes the connection. Choose it in **Connected server**, or leave it empty for the primary server. The remote networks can only be reached from peers connected to that same server.

## If it does not connect

- Compare the public keys. Each side must have the public key of the other.
- Check that the UDP port of the remote server is open to the internet.
- Check the routes on the remote side. Without a route back to your VPN network, replies never arrive.
- Check the [firewall](../network/firewall.md). Traffic between two instances needs **Allow Instance to Instance** or a rule that accepts it.
