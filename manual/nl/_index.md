---
title: Documentatie
description: WireGuard WebAdmin installeren, instellen en gebruiken.
weight: 1
source_hash: 5474fea380d8
---

# Documentatie van WireGuard WebAdmin

WireGuard WebAdmin is een webinterface voor WireGuard die je zelf host. Je beheert er je VPN-servers en hun peers mee, en alles wat meestal bij een VPN hoort: firewall, DNS, verkeersgeschiedenis, selfservice voor gebruikers en een gateway die interne applicaties achter een login publiceert.

## Begin hier {#start-here}

1. [Overzicht](getting-started/overview.md): wat elk onderdeel doet en hoe alles samenhangt.
2. [Installatie](getting-started/installation.md): de containers aan de praat krijgen.
3. [Eerste stappen](getting-started/first-steps.md): van een leeg paneel naar een verbonden apparaat.

## Vind wat je nodig hebt {#find-what-you-need}

| Ik wil... | Lees |
|---|---|
| Een telefoon of laptop aan de VPN toevoegen | [Peers](vpn/peers.md) |
| Iemand zijn VPN-configuratie sturen | [VPN-uitnodiging](access/vpn-invite.md) |
| Mensen zelf laten inloggen en hun VPN-toegang regelen | [VPN Portal](access/vpn-portal.md) |
| VPN-toegang alleen op bepaalde tijden toestaan | [Planner](vpn/scheduler.md) |
| Een interne webapplicatie achter een login publiceren | [App Gateway](access/app-gateway.md) |
| De gebruikers van VPN Portal en App Gateway beheren | [Gatekeeper](access/gatekeeper.md) |
| Inloggen met Google, Microsoft of een andere provider | [Gatekeeper: OpenID Connect](access/gatekeeper.md#openid-connect) |
| Bepalen wat peers kunnen bereiken | [Firewall](network/firewall.md) en [Routeringssjablonen](vpn/routing-templates.md) |
| WireGuard op meerdere servers draaien | [Cluster](system/cluster.md) |
| Automatiseren | [API-overzicht](api/overview.md) en [API-referentie](api/reference.md) |
| Een probleem oplossen | [Probleemoplossing](troubleshooting/common-problems.md) |

## Alle pagina's {#all-pages}

### Aan de slag {#getting-started}

- [Overzicht](getting-started/overview.md)
- [Installatie](getting-started/installation.md)
- [Eerste stappen](getting-started/first-steps.md)
- [Omgevingsvariabelen](getting-started/environment-variables.md)
- [Bijwerken en back-ups](getting-started/upgrade-and-backup.md)

### WireGuard

- [Instanties](vpn/instances.md)
- [Peers](vpn/peers.md)
- [Externe servers als peers](vpn/remote-servers.md)
- [Routeringssjablonen](vpn/routing-templates.md)
- [Planner](vpn/scheduler.md)
- [Snelheidsprofielen](vpn/speed-profiles.md)
- [Verkeersgeschiedenis](vpn/traffic-history.md)

### Toegang {#access}

- [Gatekeeper](access/gatekeeper.md)
- [App Gateway](access/app-gateway.md)
- [Beveiliging van de App Gateway](access/app-gateway-security.md)
- [VPN Portal](access/vpn-portal.md)
- [Het VPN Portal gebruiken](access/vpn-portal-user-guide.md)
- [VPN-uitnodiging](access/vpn-invite.md)

### Netwerk {#network}

- [DNS](network/dns.md)
- [Firewall](network/firewall.md)

### Systeem {#system}

- [Gebruikers en rechten](system/users.md)
- [E-mail](system/email.md)
- [Cluster](system/cluster.md)
- [Console](system/console.md)

### API

- [API-overzicht](api/overview.md)
- [API-referentie](api/reference.md)

### Probleemoplossing {#troubleshooting}

- [Veelvoorkomende problemen](troubleshooting/common-problems.md)
- [Weer toegang krijgen](troubleshooting/recovery.md)
