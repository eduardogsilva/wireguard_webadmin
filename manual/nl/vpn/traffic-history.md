---
title: Verkeersgeschiedenis
description: Zie hoeveel verkeer peers en instanties in de loop van de tijd hebben gebruikt.
weight: 70
source_hash: 5880b86ab9c9
---

# Verkeersgeschiedenis

Het verkeer van elke peer en instantie wordt elke 5 minuten vastgelegd. Open een peer of instantie om de grafiek te zien. Die van een peer laat aan de hand van de handshakes ook zien wanneer hij online was.

## Hoe lang het wordt bewaard {#how-long-it-is-kept}

Oudere gegevens worden gemiddeld over langere intervallen, zodat de geschiedenis niet blijft groeien:

| Detail | Bewaard gedurende ongeveer |
|---|---|
| 5 minuten | 5 dagen |
| 30 minuten | 14 dagen |
| 2 uur | 64 dagen |
| 1 dag | 2 jaar |

Een nieuwe peer heeft een paar minuten nodig om de eerste gegevens te tonen.

## Wat er met de geschiedenis gebeurt als... {#what-happens-to-the-history-when}

- **je de sleutels van een peer wijzigt**: ze blijft bewaard.
- **je een peer opschort**: ze blijft bewaard.
- **je een peer verwijdert**: ze wordt ook verwijderd.

## Totalen voor facturatie of rapporten {#totals-for-billing-or-reports}

Het endpoint [`peer_traffic`](../api/reference.md#peer_traffic) geeft de download- en uploadtotalen van een peer tussen twee datums terug. Vraag ze op zolang de gedetailleerde gegevens er zijn: oudere periodes zijn aan hun randen minder nauwkeurig.
