---
title: Omgevingsvariabelen
description: Alle instellingen die in het .env-bestand mogelijk zijn.
weight: 40
source_hash: fc9fddfa94e2
---

# Omgevingsvariabelen

Deze instellingen staan in het bestand `.env`, naast `docker-compose.yml`. Voer na een wijziging `docker compose up -d` uit om de containers met de nieuwe waarden opnieuw aan te maken.

## Adres en toegang {#address-and-access}

| Variabele | Standaard | Beschrijving |
|---|---|---|
| `SERVER_ADDRESS` | Verplicht | Adres van het paneel zoals je het in de browser typt, zonder `https://`. Klopt het niet, dan mislukt het inloggen met een CSRF-fout. |
| `EXTRA_ALLOWED_HOSTS` | Leeg | Andere adressen van het paneel, gescheiden door komma's. Voeg de poort toe als die niet standaard is: `panel.example.com,10.188.0.1:8000`. |
| `VPN_CLIENTS_CAN_ACCESS_DJANGO` | `False` | Laat VPN-clients het paneel rechtstreeks openen op poort 8000. |

Laat `VPN_CLIENTS_CAN_ACCESS_DJANGO` uit, tenzij je een ingang nodig hebt die niet van Caddy afhangt. Zet je het aan, voeg het adres dan ook toe aan `EXTRA_ALLOWED_HOSTS`, bijvoorbeeld `10.188.0.1:8000`. Die verbinding gebruikt geen HTTPS en omzeilt elk App Gateway-beleid dat het paneel beschermt.

## Algemeen {#general}

| Variabele | Standaard | Beschrijving |
|---|---|---|
| `TIMEZONE` | Zelf instellen | Tijdzone van de server, zoals `Europe/Berlin`. Planningen en vervaldatums volgen haar. |
| `DEBUG_MODE` | `False` | Toont gedetailleerde foutpagina's. Laat dit in productie uit: ze geven interne informatie prijs. |
| `WIREGUARD_MTU` | `1420` | MTU van de interfaces en clientconfiguraties, van 1280 tot 9000. |

Installeer na een wijziging van `WIREGUARD_MTU` de configuratie opnieuw op de clients. Tot die tijd houden ze de oude waarde.

## Wijzigingen toepassen {#applying-changes}

| Variabele | Standaard | Beschrijving |
|---|---|---|
| `DISABLE_AUTO_APPLY` | `False` | Zet op `true` om wijzigingen zelf toe te passen, via de meldingen in het paneel. |

Planningen van peers en sessies van het VPN Portal beginnen en eindigen altijd op tijd, ongeacht deze instelling.

## Statuscache {#status-cache}

Het paneel leest de status van de peers met vaste tussenpozen en bewaart de laatste metingen, zodat pagina's snel laden en meteen de doorvoer tonen.

| Variabele | Standaard | Beschrijving |
|---|---|---|
| `WIREGUARD_STATUS_CACHE_ENABLED` | `True` | Zet de cache aan. [Clusters](../system/cluster.md) hebben hem nodig. |
| `WIREGUARD_STATUS_CACHE_REFRESH_INTERVAL` | `60` | Seconden tussen metingen: `30`, `60`, `150` of `300`. |
| `WIREGUARD_STATUS_CACHE_WEB_LOAD_PREVIOUS_COUNT` | `9` | Hoeveel eerdere metingen de peerlijst laadt, van 0 tot 9. |
