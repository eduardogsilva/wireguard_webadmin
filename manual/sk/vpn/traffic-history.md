---
title: História prevádzky
description: Pozrite si, koľko prevádzky peeri a inštancie v priebehu času využili.
weight: 70
source_hash: 5880b86ab9c9
---

# História prevádzky

Prevádzka každého peera a inštancie sa zaznamenáva každých 5 minút. Graf uvidíte po otvorení peera alebo inštancie. Graf peera podľa jeho handshake ukazuje aj to, kedy bol online.

## Ako dlho sa uchováva {#how-long-it-is-kept}

Staršie údaje sa priemerujú za dlhšie úseky, aby história nerástla donekonečna:

| Podrobnosť | Uchováva sa približne |
|---|---|
| 5 minút | 5 dní |
| 30 minút | 14 dní |
| 2 hodiny | 64 dní |
| 1 deň | 2 roky |

Novému peerovi trvá niekoľko minút, kým ukáže prvé údaje.

## Čo sa stane s históriou, keď... {#what-happens-to-the-history-when}

- **zmeníte kľúče peera**: zostane zachovaná.
- **pozastavíte peera**: zostane zachovaná.
- **odstránite peera**: odstráni sa tiež.

## Súčty na fakturáciu alebo prehľady {#totals-for-billing-or-reports}

Endpoint [`peer_traffic`](../api/reference.md#peer_traffic) vráti súčty sťahovania a odosielania peera medzi dvoma dátumami. Vyžiadajte si ich, kým existujú podrobné údaje: staršie obdobia sú na okrajoch menej presné.
