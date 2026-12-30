---
title: Používatelia a oprávnenia
description: Dávajte prístup do panela len v potrebnom rozsahu.
weight: 10
source_hash: 054cd61c4da6
---

# Používatelia a oprávnenia

Tieto účty spravujú samotný WireGuard WebAdmin. Pre ľudí, ktorí používajú len VPN alebo vaše aplikácie, vytvorte účty v [Gatekeeper](../access/gatekeeper.md).

Administrátori spravujú používateľov v časti **Správa používateľov**.

## Úrovne používateľov {#user-levels}

Každá úroveň zahŕňa oprávnenia predchádzajúcich.

| Úroveň | Čo pridáva |
|---|---|
| **Analytik ladenia** | Stav a zoznam peerov |
| **Len na prezeranie** | Podrobnosti a konfigurácie peerov a čítanie App Gateway, Gatekeeper a VPN Portal |
| **Správca peer** | Vytváranie a zmena peerov, rozvrhov a rýchlostných profilov a správa zariadení VPN Portal |
| **Správca WireGuard** | Prezeranie inštancií a správa DNS a firewallu |
| **Administrátor** | Všetko ostatné vrátane inštancií, používateľov, aplikácií, clustera a API kľúčov |

> [!WARNING]
> Používatelia **Len na prezeranie** môžu sťahovať konfigurácie peerov, ktoré obsahujú súkromné kľúče. Ľuďom, ktorí majú vidieť len stav, dajte úroveň **Analytik ladenia**.

## Ďalšie oprávnenia {#additional-permissions}

| Oprávnenie | Popis |
|---|---|
| **Konzola** | Otvorí [konzolu](console.md), ktorá ukazuje stav celého servera. |
| **Znovu načítať WireGuard**, **Reštartovať WireGuard** | Povolí príslušné tlačidlá na stránke stavu a v upozornení na aktualizáciu. |
| **Rozšírený filter** | Pre používateľov obmedzených na peer skupiny: skryje ostatných peerov aj v údajoch o stave. |

## Peer skupiny {#peer-groups}

Predvolene používateľ vidí všetkých peerov. Ak to chcete obmedziť:

1. Kliknite na **Zoznam peer skupín** a potom na **Pridať peer skupinu**.
2. Vyberte jednotlivých peerov alebo celé inštancie, ak chcete zahrnúť všetkých ich peerov.
3. Skupinu vyberte v poli **Peer skupiny** pri používateľovi.

Používateľ bez vybraných skupín má prístup ku všetkým peerom.

## Heslá {#passwords}

Heslá musia mať aspoň 8 znakov. Keď používateľovi zmeníte heslo, všade sa odhlási.

Ak stratíte heslo jediného administrátora, [obnovte ho z príkazového riadka](../troubleshooting/recovery.md#lost-administrator-password).
