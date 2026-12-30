---
title: Utenti e permessi
description: Dai accesso al pannello, limitato a ciò che serve.
weight: 10
source_hash: 054cd61c4da6
---

# Utenti e permessi

Questi account gestiscono WireGuard WebAdmin stesso. Per chi usa solo la VPN o le tue applicazioni, crea invece account in [Gatekeeper](../access/gatekeeper.md).

Gli amministratori gestiscono gli utenti in **Gestione utenti**.

## Livelli utente {#user-levels}

Ogni livello include i permessi dei precedenti.

| Livello | Cosa aggiunge |
|---|---|
| **Analista di debug** | Stato ed elenco dei peer |
| **Sola lettura** | Dettagli e configurazioni dei peer, e accesso in lettura ad App Gateway, Gatekeeper e VPN Portal |
| **Gestore dei peer** | Creare e modificare peer, pianificazioni e profili di velocità, e gestire i dispositivi del VPN Portal |
| **Gestore WireGuard** | Vedere le istanze, e gestire DNS e firewall |
| **Amministratore** | Tutto il resto, compresi istanze, utenti, applicazioni, cluster e chiavi API |

> [!WARNING]
> Gli utenti **Sola lettura** possono scaricare le configurazioni dei peer, che contengono chiavi private. Usa **Analista di debug** per chi deve vedere solo lo stato.

## Permessi aggiuntivi {#additional-permissions}

| Permesso | Descrizione |
|---|---|
| **Console** | Apre la [console](console.md), che mostra lo stato dell'intero server. |
| **Ricarica WireGuard**, **Riavvia WireGuard** | Consente i pulsanti corrispondenti nella pagina di stato e nell'avviso di aggiornamento. |
| **Filtro avanzato** | Per gli utenti limitati a gruppi di peer: nasconde gli altri peer anche dai dati di stato. |

## Gruppi di peer {#peer-groups}

Per impostazione predefinita, un utente vede tutti i peer. Per limitare ciò che vede:

1. Fai clic su **Elenco gruppi di peer**, poi su **Aggiungi gruppo di peer**.
2. Seleziona singoli peer, o intere istanze per includere tutti i loro peer.
3. Seleziona il gruppo in **Gruppi di peer**, nella scheda dell'utente.

Un utente senza gruppi selezionati ha accesso a tutti i peer.

## Password {#passwords}

Le password devono avere almeno 8 caratteri. Quando cambi la password di un utente, viene disconnesso ovunque.

Se perdi la password dell'unico amministratore, [reimpostala dalla riga di comando](../troubleshooting/recovery.md#lost-administrator-password).
