---
title: Server remoti come peer
description: Connetti questo server a un altro server WireGuard.
weight: 30
source_hash: 98d46fbee96e
---

# Server remoti come peer

Di norma, i peer si connettono al tuo server. Quando un peer ha un **Endpoint**, è il tuo server a stabilire la connessione. Usalo per collegarti al router di un ufficio, a una rete cloud o a un altro server WireGuard.

## Configurazione iniziale {#set-it-up}

1. Crea un peer nell'istanza che stabilirà la connessione.
2. Apri **Chiavi** e inserisci la chiave pubblica del server remoto. La chiave precondivisa è facoltativa e deve essere la stessa da entrambi i lati.
3. Apri **Endpoint** e inserisci l'indirizzo del server remoto, come `office.example.com:51820`. Metti gli indirizzi IPv6 tra parentesi quadre: `[2001:db8::1]:51820`.
4. Imposta come indirizzo principale del peer l'indirizzo del server remoto all'interno del tunnel. Può essere fuori dalla rete della tua istanza.
5. Aggiungi le reti che vuoi raggiungere tramite questo peer come Allowed IPs sul lato server, per esempio `192.168.50.0/24`.

Sul server remoto, aggiungi la tua istanza come peer: usa la chiave pubblica dell'istanza e consenti le reti della tua VPN.

## Cosa cambia per questi peer {#what-is-different-about-these-peers}

- Non hanno file di configurazione, codice QR né invito VPN, perché il server remoto ha la propria configurazione.
- In un [cluster mirror](../system/cluster.md), un solo server stabilisce la connessione. Sceglilo in **Server connesso**, o lascia vuoto per il server primario. Le reti remote sono raggiungibili solo dai peer connessi a quello stesso server.

## Se non si connette {#if-it-does-not-connect}

- Confronta le chiavi pubbliche. Ogni lato deve avere la chiave pubblica dell'altro.
- Controlla che la porta UDP del server remoto sia aperta a Internet.
- Controlla le route sul lato remoto. Senza una route di ritorno verso la tua rete VPN, le risposte non arrivano mai.
- Controlla il [firewall](../network/firewall.md). Il traffico tra due istanze richiede **Consenti istanza-a-istanza** o una regola che lo accetti.
