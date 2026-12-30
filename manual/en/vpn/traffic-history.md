---
title: Traffic history
description: See how much traffic peers and instances used over time.
weight: 70
---

# Traffic history

The traffic of every peer and instance is recorded every 5 minutes. Open a peer or an instance to see its graph. The graph of a peer also shows when it was online, based on its handshakes.

## How long it is kept

Older data is averaged into longer intervals, so the history does not keep growing:

| Detail | Kept for about |
|---|---|
| 5 minutes | 5 days |
| 30 minutes | 14 days |
| 2 hours | 64 days |
| 1 day | 2 years |

A new peer needs a few minutes to show its first data.

## What happens to the history when...

- **you change the keys of a peer**: it is kept.
- **you suspend a peer**: it is kept.
- **you delete a peer**: it is deleted too.

## Totals for billing or reports

The [`peer_traffic`](../api/reference.md#peer_traffic) endpoint returns the download and upload totals of a peer between two dates. Request them while the detailed data still exists: older periods are less exact at their edges.
