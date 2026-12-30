---
title: Firewall
description: Control traffic between peers, instances, your network and the internet.
weight: 20
---

# Firewall

The firewall controls the traffic that goes through the server: between peers, between instances, and from the VPN to your network and the internet. It does not protect the server itself. Use the firewall of the host or of your cloud provider for that.

You need the **WireGuard Manager** level.

## What is allowed by default

- Peers can reach the internet through the server.
- Peers cannot reach private networks (`10.0.0.0/8`, `172.16.0.0/12` and `192.168.0.0/16`) through the server's external interface.
- Everything else follows the settings in **Default Policy**.

To let peers reach the server's own local network, add an **accept** rule for it with sort order `0`, so that it comes before the rules that reject private networks.

## Default Policy

| Setting | Description |
|---|---|
| **Default Forward Policy** | What happens to traffic that no rule matches. |
| **Allow Peer to Peer** | Lets peers of the same instance reach each other. |
| **Allow Instance to Instance** | Lets peers of different instances reach each other. |
| **WAN Interface** | The interface that leads to the internet. Inside the container this is usually `eth0`. |

**Reset firewall to default** on the same page replaces your rules with the original ones.

## Rules

There are two groups of rules:

- **FORWARD** decides whether traffic passes. Actions: accept, reject or drop.
- **POSTROUTING** handles address translation (NAT) as traffic leaves. Masquerade makes the traffic appear to come from the server.

*Reject* tells the sender that the connection was refused, while *drop* discards it silently. Reject is easier to diagnose, because clients fail at once instead of waiting.

### Create a rule

| Field | Description |
|---|---|
| **In Interface**, **Out Interface** | Where the traffic comes from and goes to. `wg+` means any WireGuard interface. |
| **Source IP**, **Destination IP** | An address or network. |
| **Source Peer**, **Destination Peer** | One or more peers. The rule follows their address if it changes. |
| **Source Peer Include Networks**, **Destination Peer Include Networks** | Includes the networks announced by those peers. |
| **Not Source**, **Not Destination** | Matches everything except what you selected. |
| **Protocol**, **Destination Port** | A port, such as `443`, or a range, such as `8000:8080`. |
| **Rule Action** | What to do with the traffic. |
| **Sort Order** | Rules run from the lowest to the highest number. The first match decides. |

You can leave the connection states empty. Replies to connections already accepted are always allowed.

### Example: give contractors access to one server

Suppose contractors use the network `10.188.1.0/24` and should only reach a web server at `192.168.50.10`, behind an office peer:

1. Accept: source `10.188.1.0/24`, destination `192.168.50.10/32`, TCP, port `443`, sort order `5`.
2. Reject: source `10.188.1.0/24`, sort order `6`.

Both must come before the original rule that lets the VPN reach the internet, which has sort order 10.

A [VPN Portal profile](../access/vpn-portal.md) with a reserved network makes this easy, because all of its devices share one range.

### Order of evaluation

1. Established connections
2. DNS queries to the VPN
3. [Enforced route policies](../vpn/routing-templates.md#enforce-the-routes)
4. Port forwarding and your rules
5. Peer-to-peer and instance-to-instance settings
6. Default forward policy

An accept rule therefore cannot open a network that an enforced route policy blocks. To see the rules the panel generates, turn on the display of automatic rules in the list.

## Apply changes

Firewall changes are not applied when you save them. When you finish editing, click **Update and restart service** in the **Update Required** notice. The *reload* option is not enough here: the rules are loaded when the interfaces start. Connected clients are interrupted for a moment.

## Port forwarding

Port forwarding makes a service behind the VPN reachable from the internet, through a port of your server.

| Field | Description |
|---|---|
| **Protocol**, **Port** | The port on your server. |
| **Peer** | The peer that runs the service. |
| **IP Address**, **WireGuard Instance** | Use these instead of a peer for a device behind one. |
| **Port Forward** | The port on the destination, if it is different. |
| **Add Forward Rule** | Accepts the traffic in the firewall. Keep it on unless you write your own rule. |
| **Masquerade Source (not recommended)** | Makes connections appear to come from the server. Use it only if the destination cannot send replies back through the VPN, because it hides the real address of visitors. |

The port must also be published in the Compose file. TCP ports 8080 to 8089 already are. TCP port 8000 and the UDP ports of your instances cannot be used.

> [!TIP]
> For web applications, use the [App Gateway](../access/app-gateway.md) instead. It adds HTTPS and can require a login.
