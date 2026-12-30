---
title: DNS
description: Answer DNS queries from VPN clients, name internal hosts and block unwanted domains.
weight: 10
---

# DNS

The built-in DNS service answers queries from VPN clients. It can name your internal hosts and block unwanted domains, and it forwards everything else to the DNS servers you choose.

## Make clients use it

In the [instance](../vpn/instances.md), set **Primary DNS** to the internal address of the instance, such as `10.188.0.1`. New instances already come this way. Clients set up with a different DNS server need the configuration again.

> [!NOTE]
> If you also set a public **Secondary DNS**, clients may query it at any time and skip your internal names and filters. Leave it empty if you rely on them.

## Upstream servers

**Primary DNS** and **Secondary DNS** in the DNS settings are the servers that answer everything not defined here. The defaults are `1.1.1.1` and `1.0.0.1`. Only administrators can change them.

## Static hosts

Add a hostname and the IP address it should resolve to:

| Hostname | Matches |
|---|---|
| `intranet.example.com` | Only that name |
| `*.example.com` | `example.com` and every subdomain |

Names need at least two parts, so `intranet` alone is not accepted. To let people type just the first part, set **DNS Search Domains** in the instance.

## Filter lists

Filter lists block domains, such as those used for ads and malware. A few well-known lists are included, all of them disabled.

1. Update the list to download it.
2. Enable it.

You can add your own list with its URL. Lists in the *hosts* and *dnsmasq* formats are supported. Lists do not update on their own: update them from time to time.

If a site stops working after you enable a list, disable the list to confirm the cause.

## Apply changes

Changes to static hosts and lists are applied when you save them. If you see a notice about pending changes, click **Apply**. Devices and browsers keep DNS answers for a while, so a change may take a few minutes to show up on a client.
