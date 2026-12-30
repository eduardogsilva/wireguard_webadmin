---
title: Smerovacie šablóny
description: Použite rovnaké klientske trasy pre viacerých peerov a vynúťte ich.
weight: 40
source_hash: 772971facc7f
---

# Smerovacie šablóny

Smerovacia šablóna určuje, akú prevádzku klienti posielajú cez VPN. Vytvorte ju raz a použite pre ľubovoľný počet peerov inštancie.

Na správu šablón potrebujete úroveň **Administrátor**. **Správcovia peerov** ich môžu priraďovať peerom.

## Typy trás {#route-types}

| Typ | Klienti posielajú cez VPN | Bežné použitie |
|---|---|---|
| **Predvolená trasa** | Všetku prevádzku (`0.0.0.0/0`) | Ochrana zariadení na verejných sieťach Wi-Fi |
| **Trasy od Peerov na rovnakom Rozhraní** | Prevádzku do sietí, ktoré oznamujú peeri tej istej inštancie | Prístup do iných kancelárií |
| **Trasy od Všetkých Peerov** | Prevádzku do sietí, ktoré oznamujú peeri všetkých inštancií | Viacero spolupracujúcich inštancií |
| **Vlastné Trasy** | Prevádzku do sietí, ktoré uvediete | Prístup ku konkrétnym systémom |

Vlastné trasy zadávajte po jednej na riadok ako sieťové adresy v zápise CIDR: `192.168.50.0/24`, nie `192.168.50.10/24`. Pre všetku prevádzku použite **Predvolená trasa** namiesto `0.0.0.0/0`.

## Možnosti {#options}

- **Predvolená Šablóna**: priradí sa novým peerom inštancie. Každá inštancia môže mať jednu.
- **Povoliť Vlastné Trasy Peera**: umožní jednotlivým peerom mať okrem trás šablóny aj vlastné.
- **Vynútiť Smerovaciu Politiku**: blokuje prevádzku do každej siete mimo trás. Pozrite si nižšie.

## Vynútenie trás {#enforce-the-routes}

Trasy v konfigurácii klienta sú len pokyny pre klienta. Ktokoľvek môže súbor upraviť a pridať ďalšiu sieť. Ak na obmedzení záleží, zapnite **Vynútiť Smerovaciu Politiku**: firewall servera potom odmietne všetko mimo trás peera.

Môžete ho zapnúť v šablóne alebo pre celú inštanciu. DNS dopyty na VPN fungujú ďalej a peeri s predvolenou trasou sa neobmedzujú.

## Po zmene šablóny {#after-changing-a-template}

Vynútené pravidlá sa na serveri zmenia hneď, ale zariadeniam zostanú trasy z konfigurácie, ktorú už majú. Na klientoch, ktorí potrebujú nové trasy, nainštalujte konfiguráciu znova.
