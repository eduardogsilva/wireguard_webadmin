---
title: Console
description: Voer diagnostische opdrachten uit vanuit het paneel.
weight: 40
source_hash: a318eee55a0a
---

# Console

De console voert een vaste set diagnostische opdrachten uit op de server, zonder dat je SSH nodig hebt. Hij is beschikbaar voor gebruikers met de [**Console**-toestemming](users.md#additional-permissions).

| Knop | Wat hij toont |
|---|---|
| **iptables** | De actieve firewall- en NAT-regels, met pakkettellers |
| **ifconfig** | Netwerkinterfaces en hun adressen |
| **processes** | Wat er in de container draait |
| **wg show** | De status van WireGuard, met alle peers |
| **free -m** | Geheugengebruik |
| **top** | CPU- en geheugengebruik van de processen |
| **route -n** | De routeringstabel |
| **traceroute**, **ping** | Of een adres bereikbaar is, en via welk pad |
| **dns test** | Of de DNS-dienst antwoordt |
| **flush cache** | Leegt de statuscache, zodat de volgende meting vers is |

De opdrachten draaien in de container `wireguard-webadmin`. Ze tonen het netwerk daarvan, niet dat van de host.
