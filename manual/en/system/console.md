---
title: Console
description: Run diagnostic commands from the panel.
weight: 40
---

# Console

The console runs a fixed set of diagnostic commands on the server, with no need for SSH. It is available to users with the [**Console** permission](users.md#additional-permissions).

| Button | What it shows |
|---|---|
| **iptables** | The active firewall and NAT rules, with packet counters |
| **ifconfig** | Network interfaces and their addresses |
| **processes** | What is running in the container |
| **wg show** | The state of WireGuard, with every peer |
| **free -m** | Memory use |
| **top** | CPU and memory use of the processes |
| **route -n** | The routing table |
| **traceroute**, **ping** | Whether an address can be reached, and through which path |
| **dns test** | Whether the DNS service answers |
| **flush cache** | Clears the status cache, so the next reading is a new one |

The commands run inside the `wireguard-webadmin` container. They show its network, not the network of the host.
