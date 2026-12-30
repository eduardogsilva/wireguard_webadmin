---
title: Routeringssjablonen
description: Gebruik dezelfde clientroutes voor veel peers, en dwing ze af.
weight: 40
source_hash: 772971facc7f
---

# Routeringssjablonen

Een routeringssjabloon bepaalt welk verkeer clients via de VPN sturen. Maak het één keer en pas het toe op zoveel peers van een instantie als je wilt.

Je hebt het niveau **Beheerder** nodig om sjablonen te beheren. **Peerbeheerders** kunnen ze op peers toepassen.

## Soorten routes {#route-types}

| Type | Clients sturen via de VPN | Typisch gebruik |
|---|---|---|
| **Standaardroute** | Al het verkeer (`0.0.0.0/0`) | Apparaten beschermen op openbare wifi |
| **Routes van peers op dezelfde interface** | Verkeer naar netwerken die peers van dezelfde instantie aankondigen | Andere kantoren bereiken |
| **Routes van alle peers** | Verkeer naar netwerken die peers van alle instanties aankondigen | Meerdere instanties die samenwerken |
| **Aangepaste routes** | Verkeer naar de netwerken die je opgeeft | Toegang geven tot specifieke systemen |

Zet eigen routes elk op een eigen regel, als netwerkadressen in CIDR-notatie: `192.168.50.0/24`, niet `192.168.50.10/24`. Gebruik voor al het verkeer **Standaardroute** in plaats van `0.0.0.0/0`.

## Opties {#options}

- **Standaardsjabloon**: wordt aan nieuwe peers van de instantie toegewezen. Elke instantie kan er één hebben.
- **Aangepaste routes van peers toestaan**: laat losse peers eigen routes hebben naast die van het sjabloon.
- **Routebeleid afdwingen**: blokkeert verkeer naar elk netwerk buiten de routes. Zie hieronder.

## Routes afdwingen {#enforce-the-routes}

Routes in de configuratie van de client zijn alleen instructies voor de client. Iedereen kan het bestand aanpassen en er een netwerk bij zetten. Is de beperking belangrijk, zet dan **Routebeleid afdwingen** aan: de firewall van de server weigert dan alles buiten de routes van de peer.

Je kunt dit inschakelen voor een sjabloon of voor de hele instantie. DNS-verzoeken naar de VPN blijven werken, en peers met een standaardroute worden niet beperkt.

## Na het wijzigen van een sjabloon {#after-changing-a-template}

Afgedwongen regels veranderen meteen op de server, maar apparaten houden de routes uit de configuratie die ze al hebben. Installeer de configuratie opnieuw op de clients die de nieuwe routes nodig hebben.
