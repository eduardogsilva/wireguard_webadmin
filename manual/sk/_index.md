---
title: Dokumentácia
description: Nainštalujte, nastavte a používajte WireGuard WebAdmin.
weight: 1
source_hash: 5474fea380d8
---

# Dokumentácia WireGuard WebAdmin

WireGuard WebAdmin je webové rozhranie pre WireGuard, ktoré si prevádzkujete sami. Spravuje vaše VPN servery a ich peerov a pridáva to, čo k VPN zvyčajne patrí: firewall, DNS, históriu prevádzky, samoobslužný prístup pre používateľov a bránu, ktorá publikuje interné aplikácie za prihlásením.

## Začnite tu {#start-here}

1. [Prehľad](getting-started/overview.md): čo robia jednotlivé časti a ako do seba zapadajú.
2. [Inštalácia](getting-started/installation.md): spustenie kontajnerov.
3. [Prvé kroky](getting-started/first-steps.md): od prázdneho panela k pripojenému zariadeniu.

## Nájdite, čo potrebujete {#find-what-you-need}

| Chcem... | Prečítajte si |
|---|---|
| Pridať telefón alebo notebook do VPN | [Peeri](vpn/peers.md) |
| Poslať niekomu jeho VPN konfiguráciu | [VPN pozvánka](access/vpn-invite.md) |
| Umožniť ľuďom prihlásiť sa a získať VPN prístup samostatne | [VPN Portal](access/vpn-portal.md) |
| Povoliť VPN prístup len v určitých hodinách | [Plánovač](vpn/scheduler.md) |
| Publikovať internú webovú aplikáciu za prihlásením | [App Gateway](access/app-gateway.md) |
| Spravovať používateľov VPN Portal a App Gateway | [Gatekeeper](access/gatekeeper.md) |
| Prihlasovať sa cez Google, Microsoft alebo iného poskytovateľa | [Gatekeeper: OpenID Connect](access/gatekeeper.md#openid-connect) |
| Riadiť, kam majú peeri prístup | [Firewall](network/firewall.md) a [Smerovacie šablóny](vpn/routing-templates.md) |
| Prevádzkovať WireGuard na viacerých serveroch | [Cluster](system/cluster.md) |
| Automatizovať | [Prehľad API](api/overview.md) a [Referencia API](api/reference.md) |
| Vyriešiť problém | [Riešenie problémov](troubleshooting/common-problems.md) |

## Všetky stránky {#all-pages}

### Začíname {#getting-started}

- [Prehľad](getting-started/overview.md)
- [Inštalácia](getting-started/installation.md)
- [Prvé kroky](getting-started/first-steps.md)
- [Premenné prostredia](getting-started/environment-variables.md)
- [Aktualizácia a zálohovanie](getting-started/upgrade-and-backup.md)

### WireGuard

- [Inštancie](vpn/instances.md)
- [Peeri](vpn/peers.md)
- [Vzdialené servery ako peeri](vpn/remote-servers.md)
- [Smerovacie šablóny](vpn/routing-templates.md)
- [Plánovač](vpn/scheduler.md)
- [Rýchlostné profily](vpn/speed-profiles.md)
- [História prevádzky](vpn/traffic-history.md)

### Prístup {#access}

- [Gatekeeper](access/gatekeeper.md)
- [App Gateway](access/app-gateway.md)
- [Bezpečnosť App Gateway](access/app-gateway-security.md)
- [VPN Portal](access/vpn-portal.md)
- [Používanie VPN Portal](access/vpn-portal-user-guide.md)
- [VPN pozvánka](access/vpn-invite.md)

### Sieť {#network}

- [DNS](network/dns.md)
- [Firewall](network/firewall.md)

### Systém {#system}

- [Používatelia a oprávnenia](system/users.md)
- [E-mail](system/email.md)
- [Cluster](system/cluster.md)
- [Konzola](system/console.md)

### API

- [Prehľad API](api/overview.md)
- [Referencia API](api/reference.md)

### Riešenie problémov {#troubleshooting}

- [Bežné problémy](troubleshooting/common-problems.md)
- [Obnovenie prístupu](troubleshooting/recovery.md)
