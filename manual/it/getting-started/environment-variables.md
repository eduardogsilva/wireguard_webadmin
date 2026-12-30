---
title: Variabili d'ambiente
description: Tutte le impostazioni disponibili nel file .env.
weight: 40
source_hash: fc9fddfa94e2
---

# Variabili d'ambiente

Queste impostazioni si trovano nel file `.env`, accanto a `docker-compose.yml`. Dopo averlo modificato, esegui `docker compose up -d` per ricreare i container con i nuovi valori.

## Indirizzo e accesso {#address-and-access}

| Variabile | Predefinito | Descrizione |
|---|---|---|
| `SERVER_ADDRESS` | Obbligatorio | Indirizzo del pannello come digitato nel browser, senza `https://`. Se non corrisponde, il login fallisce con un errore CSRF. |
| `EXTRA_ALLOWED_HOSTS` | Vuoto | Altri indirizzi del pannello, separati da virgole. Aggiungi la porta se non è quella standard: `panel.example.com,10.188.0.1:8000`. |
| `VPN_CLIENTS_CAN_ACCESS_DJANGO` | `False` | Permette ai client VPN di aprire il pannello direttamente sulla porta 8000. |

Lascia `VPN_CLIENTS_CAN_ACCESS_DJANGO` disattivato, a meno che non ti serva un ingresso che non dipenda da Caddy. Quando lo attivi, aggiungi anche l'indirizzo a `EXTRA_ALLOWED_HOSTS`, per esempio `10.188.0.1:8000`. Quella connessione non usa HTTPS e aggira qualsiasi policy dell'App Gateway che protegge il pannello.

## Generale {#general}

| Variabile | Predefinito | Descrizione |
|---|---|---|
| `TIMEZONE` | Da impostare | Fuso orario del server, come `Europe/Berlin`. Pianificazioni e date di scadenza lo seguono. |
| `DEBUG_MODE` | `False` | Mostra pagine di errore dettagliate. Tienilo disattivato in produzione: rivelano informazioni interne. |
| `WIREGUARD_MTU` | `1420` | MTU delle interfacce e delle configurazioni dei client, da 1280 a 9000. |

Dopo aver cambiato `WIREGUARD_MTU`, installa di nuovo la configurazione sui client. Fino ad allora mantengono il vecchio valore.

## Applicazione delle modifiche {#applying-changes}

| Variabile | Predefinito | Descrizione |
|---|---|---|
| `DISABLE_AUTO_APPLY` | `False` | Impostalo su `true` per applicare tu stesso le modifiche, tramite gli avvisi nel pannello. |

Le pianificazioni dei peer e le sessioni del VPN Portal iniziano e terminano sempre in orario, qualunque sia questa impostazione.

## Cache di stato {#status-cache}

Il pannello legge lo stato dei peer a intervalli regolari e conserva le letture recenti, così le pagine si caricano in fretta e mostrano subito il throughput.

| Variabile | Predefinito | Descrizione |
|---|---|---|
| `WIREGUARD_STATUS_CACHE_ENABLED` | `True` | Attiva la cache. I [cluster](../system/cluster.md) la richiedono. |
| `WIREGUARD_STATUS_CACHE_REFRESH_INTERVAL` | `60` | Secondi tra le letture: `30`, `60`, `150` o `300`. |
| `WIREGUARD_STATUS_CACHE_WEB_LOAD_PREVIOUS_COUNT` | `9` | Quante letture precedenti carica l'elenco dei peer, da 0 a 9. |
