---
title: Historia ruchu
description: Zobacz, ile ruchu wygenerowały peery i instancje w czasie.
weight: 70
source_hash: 5880b86ab9c9
---

# Historia ruchu

Ruch każdego peera i każdej instancji jest zapisywany co 5 minut. Otwórz peera lub instancję, aby zobaczyć wykres. Wykres peera pokazuje też, kiedy był online, na podstawie jego handshake.

## Jak długo jest przechowywana {#how-long-it-is-kept}

Starsze dane są uśredniane w dłuższych przedziałach, dzięki czemu historia nie rośnie bez końca:

| Szczegółowość | Przechowywana przez około |
|---|---|
| 5 minut | 5 dni |
| 30 minut | 14 dni |
| 2 godziny | 64 dni |
| 1 dzień | 2 lata |

Nowy peer potrzebuje kilku minut, aby pokazać pierwsze dane.

## Co dzieje się z historią, gdy... {#what-happens-to-the-history-when}

- **zmienisz klucze peera**: zostaje zachowana.
- **zawiesisz peera**: zostaje zachowana.
- **usuniesz peera**: również zostaje usunięta.

## Sumy do rozliczeń lub raportów {#totals-for-billing-or-reports}

Endpoint [`peer_traffic`](../api/reference.md#peer_traffic) zwraca sumy pobierania i wysyłania peera między dwiema datami. Pobieraj je, dopóki istnieją szczegółowe dane: starsze okresy są mniej dokładne na krańcach.
