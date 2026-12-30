---
title: Konzola
description: Spúšťajte diagnostické príkazy z panela.
weight: 40
source_hash: a318eee55a0a
---

# Konzola

Konzola spúšťa na serveri pevnú sadu diagnostických príkazov bez potreby SSH. Je dostupná používateľom s [oprávnením **Konzola**](users.md#additional-permissions).

| Tlačidlo | Čo ukazuje |
|---|---|
| **iptables** | Aktívne pravidlá firewallu a NAT s počítadlami paketov |
| **ifconfig** | Sieťové rozhrania a ich adresy |
| **processes** | Čo beží v kontajneri |
| **wg show** | Stav WireGuard so všetkými peermi |
| **free -m** | Využitie pamäte |
| **top** | Využitie procesora a pamäte procesmi |
| **route -n** | Smerovacia tabuľka |
| **traceroute**, **ping** | Či je adresa dostupná a akou cestou |
| **dns test** | Či služba DNS odpovedá |
| **flush cache** | Vyprázdni vyrovnávaciu pamäť stavu, aby bolo ďalšie čítanie čerstvé |

Príkazy bežia v kontajneri `wireguard-webadmin`. Ukazujú jeho sieť, nie sieť hostiteľa.
