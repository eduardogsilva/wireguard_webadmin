---
title: Premenné prostredia
description: Všetky nastavenia dostupné v súbore .env.
weight: 40
source_hash: fc9fddfa94e2
---

# Premenné prostredia

Tieto nastavenia sú v súbore `.env` vedľa `docker-compose.yml`. Po zmene spustite `docker compose up -d`, aby sa kontajnery znova vytvorili s novými hodnotami.

## Adresa a prístup {#address-and-access}

| Premenná | Predvolené | Popis |
|---|---|---|
| `SERVER_ADDRESS` | Povinné | Adresa panela tak, ako sa píše v prehliadači, bez `https://`. Ak sa nezhoduje, prihlásenie zlyhá s chybou CSRF. |
| `EXTRA_ALLOWED_HOSTS` | Prázdne | Ďalšie adresy panela oddelené čiarkami. Ak port nie je štandardný, pridajte ho: `panel.example.com,10.188.0.1:8000`. |
| `VPN_CLIENTS_CAN_ACCESS_DJANGO` | `False` | Umožní VPN klientom otvoriť panel priamo na porte 8000. |

Nechajte `VPN_CLIENTS_CAN_ACCESS_DJANGO` vypnuté, pokiaľ nepotrebujete vstup nezávislý od Caddy. Ak ho zapnete, pridajte adresu aj do `EXTRA_ALLOWED_HOSTS`, napríklad `10.188.0.1:8000`. Toto spojenie nepoužíva HTTPS a obchádza každú politiku App Gateway, ktorá panel chráni.

## Všeobecné {#general}

| Premenná | Predvolené | Popis |
|---|---|---|
| `TIMEZONE` | Nastavte si | Časové pásmo servera, napríklad `Europe/Berlin`. Riadia sa ním rozvrhy a dátumy vypršania. |
| `DEBUG_MODE` | `False` | Zobrazuje podrobné chybové stránky. V produkcii nechajte vypnuté: prezrádzajú interné informácie. |
| `WIREGUARD_MTU` | `1420` | MTU rozhraní a klientskych konfigurácií, od 1280 do 9000. |

Po zmene `WIREGUARD_MTU` nainštalujte konfiguráciu na klientoch znova. Dovtedy si nechajú starú hodnotu.

## Uplatňovanie zmien {#applying-changes}

| Premenná | Predvolené | Popis |
|---|---|---|
| `DISABLE_AUTO_APPLY` | `False` | Nastavte na `true`, ak chcete zmeny uplatňovať sami pomocou upozornení v paneli. |

Rozvrhy peerov a relácie VPN Portal sa vždy začínajú a končia načas, bez ohľadu na toto nastavenie.

## Vyrovnávacia pamäť stavu {#status-cache}

Panel číta stav peerov v pravidelných intervaloch a uchováva posledné údaje, aby sa stránky načítali rýchlo a hneď ukázali priepustnosť.

| Premenná | Predvolené | Popis |
|---|---|---|
| `WIREGUARD_STATUS_CACHE_ENABLED` | `True` | Zapne vyrovnávaciu pamäť. [Clustery](../system/cluster.md) ju vyžadujú. |
| `WIREGUARD_STATUS_CACHE_REFRESH_INTERVAL` | `60` | Sekundy medzi čítaniami: `30`, `60`, `150` alebo `300`. |
| `WIREGUARD_STATUS_CACHE_WEB_LOAD_PREVIOUS_COUNT` | `9` | Koľko predchádzajúcich čítaní načíta zoznam peerov, od 0 do 9. |
