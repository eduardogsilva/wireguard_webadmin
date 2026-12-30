---
title: Storico del traffico
description: Vedi quanto traffico hanno usato i peer e le istanze nel tempo.
weight: 70
source_hash: 5880b86ab9c9
---

# Storico del traffico

Il traffico di ogni peer e istanza viene registrato ogni 5 minuti. Apri un peer o un'istanza per vedere il suo grafico. Il grafico di un peer mostra anche quando era online, in base ai suoi handshake.

## Per quanto tempo viene conservato {#how-long-it-is-kept}

I dati più vecchi vengono mediati su intervalli più lunghi, così lo storico non continua a crescere:

| Dettaglio | Conservato per circa |
|---|---|
| 5 minuti | 5 giorni |
| 30 minuti | 14 giorni |
| 2 ore | 64 giorni |
| 1 giorno | 2 anni |

Un nuovo peer ha bisogno di qualche minuto per mostrare i primi dati.

## Cosa succede allo storico quando... {#what-happens-to-the-history-when}

- **cambi le chiavi di un peer**: viene conservato.
- **sospendi un peer**: viene conservato.
- **elimini un peer**: viene eliminato anch'esso.

## Totali per fatturazione o report {#totals-for-billing-or-reports}

L'endpoint [`peer_traffic`](../api/reference.md#peer_traffic) restituisce i totali di download e upload di un peer tra due date. Richiedili finché esistono i dati dettagliati: i periodi più vecchi sono meno precisi agli estremi.
