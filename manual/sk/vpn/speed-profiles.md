---
title: Rýchlostné profily
description: Obmedzte rýchlosť sťahovania a odosielania peerov.
weight: 60
source_hash: 06481304e93f
---

# Rýchlostné profily

Rýchlostný profil obmedzuje, ako rýchlo môže peer sťahovať a odosielať. Každý peer má k dispozícii celý limit; nedelí sa medzi peerov, ktorí profil používajú.

## Vytvorenie profilu {#create-a-profile}

Prejdite do **Rýchlostné profily** a kliknite na **Pridať profil**.

| Pole | Popis |
|---|---|
| **Sťahovanie (Mbit/s)** | Prevádzka, ktorá prichádza k peerovi. `0` znamená bez limitu. |
| **Odosielanie (Mbit/s)** | Prevádzka, ktorú peer odosiela. `0` znamená bez limitu. |
| **Burst sťahovania (MB)**, **Burst odosielania (MB)** | Dáta, ktoré môžu prejsť plnou rýchlosťou, kým sa limit uplatní. |

Nastavte aspoň jeden z dvoch limitov.

Rýchlosti sú v mega*bitoch* za sekundu, kým nástroje na sťahovanie zvyčajne ukazujú mega*bajty*. Limit 10 Mbit/s sa zobrazí ako približne 1,25 MB/s.

Burst od 5 do 10 MB umožní webovým stránkam načítať sa rýchlo, kým dlhé sťahovania sa aj tak ustália na limite.

## Priradenie profilu {#apply-a-profile}

- **Peerovi**: otvorte peera a upravte jeho rýchlostný limit.
- **Novým peerom inštancie**: vyberte ho ako **Predvolený rýchlostný profil** [inštancie](instances.md). Existujúci peeri sa nezmenia.
- **Používateľom VPN Portal**: vyberte ho v [profile](../access/vpn-portal.md).

Peeri bez profilu nemajú žiadny limit.
