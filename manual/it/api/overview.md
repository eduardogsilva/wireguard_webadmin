---
title: Panoramica dell'API
description: Crea una chiave, invia la prima richiesta e gestisci le risposte.
weight: 10
source_hash: 2b1319ad0f00
---

# Panoramica dell'API

L'API permette ad altri sistemi di gestire peer, inviti, record DNS, account di Gatekeeper e il cluster. Per esempio, il tuo sistema HR può creare l'accesso VPN per un nuovo dipendente e disabilitarlo quando se ne va.

Questa pagina tratta chiavi, richieste ed esempi. Per tutti gli endpoint con metodi, campi e risposte, vedi il [Riferimento dell'API](reference.md).

## Creare una chiave {#create-a-key}

Gli amministratori creano le chiavi in **Chiavi API**.

| Impostazione | Descrizione |
|---|---|
| **Istanze consentite** | Le istanze che la chiave può gestire. Se non ne selezioni nessuna, può gestirle tutte. |
| **Gestisci cluster** | Consente gli endpoint del cluster. |
| **Gestisci Gatekeeper** | Consente gli endpoint di Gatekeeper. |
| **Abilitato** | Disattivalo per sospendere la chiave. |

Crea una chiave per ogni sistema, solo con i permessi necessari. Così puoi revocarne una senza toccare le altre.

> [!WARNING]
> Una chiave può leggere le chiavi private dei peer che gestisce. Conservala come faresti con una password. Se viene divulgata, rigenera il token: quello vecchio smette subito di funzionare.

## Inviare una richiesta {#make-a-request}

Invia la chiave nell'header `token`. L'indirizzo di base è `/api/v2/`, e i percorsi terminano con una barra.

```bash
curl -X POST https://vpn.example.com/api/v2/peer_list/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0"}'
```

Ogni risposta è in JSON e ha un campo `status`, che vale `success` o `error`. Gli errori hanno anche un `error_message`:

```json
{"status": "error", "error_message": "Invalid or missing WireGuard instance."}
```

| Codice | Significato |
|---|---|
| `200` | Eseguito |
| `201` | Creato |
| `400` | Nella richiesta manca qualcosa o qualcosa non è valido |
| `403` | La chiave non è valida, è disabilitata o non è autorizzata a farlo |
| `404` | L'elemento non esiste |
| `405` | L'endpoint non accetta questo metodo |
| `500` | Non è stato possibile completare la modifica sul server |

## Esempio: creare un peer e inviare un invito {#example-create-a-peer-and-send-an-invite}

Crea il peer:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

La risposta contiene il `peer_uuid`. Usalo per creare e inviare l'[invito](../access/vpn-invite.md):

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "PEER_UUID", "email": "maria@example.com"}'
```

La risposta alla seconda richiesta contiene la password dell'invito. Inviala alla persona attraverso un altro canale.

## Esempio: accesso temporaneo al VPN Portal {#example-temporary-access-to-the-vpn-portal}

Consenti a un indirizzo email di accedere fino a una certa data. Per prima cosa, ottieni l'UUID del metodo di autenticazione:

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Poi aggiungi l'indirizzo:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["METHOD_UUID"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Per tutto il resto che puoi fare, vedi il [Riferimento dell'API](reference.md#all-endpoints).

## Molte modifiche in una volta {#many-changes-at-once}

Per impostazione predefinita, ogni modifica a un peer o a un record DNS viene applicata subito. Quando ne fai molte, invia `"skip_reload": true` in tutte tranne l'ultima, così l'interfaccia viene ricaricata una sola volta.

## Se il pannello è protetto dall'App Gateway {#if-the-panel-is-protected-by-the-app-gateway}

Aggiungi una route pubblica per `/api`, così le tue richieste non vengono rimandate alla pagina di login. Vedi [Proteggere il pannello stesso](../access/app-gateway.md#protect-the-panel-itself).
