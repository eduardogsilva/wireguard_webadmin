---
title: Datenverkehrsverlauf
description: Sehen, wie viel Datenverkehr Peers und Instanzen im Lauf der Zeit verursacht haben.
weight: 70
source_hash: 5880b86ab9c9
---

# Datenverkehrsverlauf

Der Datenverkehr jedes Peers und jeder Instanz wird alle 5 Minuten aufgezeichnet. Öffnen Sie einen Peer oder eine Instanz, um das Diagramm zu sehen. Das eines Peers zeigt anhand der Handshakes auch, wann er online war.

## Wie lange er aufbewahrt wird {#how-long-it-is-kept}

Ältere Daten werden über längere Abschnitte gemittelt, damit der Verlauf nicht immer weiter wächst:

| Detailgrad | Aufbewahrt für etwa |
|---|---|
| 5 Minuten | 5 Tage |
| 30 Minuten | 14 Tage |
| 2 Stunden | 64 Tage |
| 1 Tag | 2 Jahre |

Ein neuer Peer braucht einige Minuten, bis die ersten Daten erscheinen.

## Was mit dem Verlauf geschieht, wenn... {#what-happens-to-the-history-when}

- **Sie die Schlüssel eines Peers ändern**: Er bleibt erhalten.
- **Sie einen Peer sperren**: Er bleibt erhalten.
- **Sie einen Peer löschen**: Er wird ebenfalls gelöscht.

## Summen für Abrechnung oder Berichte {#totals-for-billing-or-reports}

Der Endpoint [`peer_traffic`](../api/reference.md#peer_traffic) gibt die Download- und Upload-Summen eines Peers zwischen zwei Daten zurück. Rufen Sie sie ab, solange die detaillierten Daten vorliegen: Ältere Zeiträume sind an ihren Rändern weniger genau.
