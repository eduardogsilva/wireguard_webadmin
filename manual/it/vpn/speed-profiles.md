---
title: Profili di velocità
description: Limita la velocità di download e upload dei peer.
weight: 60
source_hash: 06481304e93f
---

# Profili di velocità

Un profilo di velocità limita la rapidità con cui un peer può scaricare e caricare. Ogni peer dispone dell'intero limite; non viene diviso tra i peer che usano il profilo.

## Creare un profilo {#create-a-profile}

Vai in **Profili di Velocità** e fai clic su **Aggiungi profilo**.

| Campo | Descrizione |
|---|---|
| **Download (Mbit/s)** | Traffico che arriva al peer. `0` significa nessun limite. |
| **Upload (Mbit/s)** | Traffico inviato dal peer. `0` significa nessun limite. |
| **Burst di download (MB)**, **Burst di upload (MB)** | Dati che possono passare alla massima velocità prima che si applichi il limite. |

Imposta almeno uno dei due limiti.

Le velocità sono in mega*bit* al secondo, mentre gli strumenti di download mostrano di solito mega*byte*. Un limite di 10 Mbit/s appare come circa 1,25 MB/s.

Un burst da 5 a 10 MB permette alle pagine web di caricarsi in fretta, mentre i download lunghi si assestano comunque sul limite.

## Applicare un profilo {#apply-a-profile}

- **A un peer**: apri il peer e modifica il suo limite di velocità.
- **Ai nuovi peer di un'istanza**: selezionalo come **Profilo di Velocità Predefinito** dell'[istanza](instances.md). I peer esistenti non cambiano.
- **Agli utenti del VPN Portal**: selezionalo nel [profilo](../access/vpn-portal.md).

I peer senza profilo non hanno limiti.
