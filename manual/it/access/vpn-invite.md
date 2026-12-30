---
title: Invito VPN
description: Invia a qualcuno un link temporaneo alla sua configurazione VPN.
weight: 60
source_hash: 7465ffd7f4bc
---

# Invito VPN

Un invito VPN è un link temporaneo alla configurazione di un peer. La persona lo apre, inserisce una password e ottiene il codice QR, il file di configurazione e i link per scaricare WireGuard.

Usalo per consegnare una singola configurazione. Se le persone devono tornare regolarmente, valuta il [VPN Portal](vpn-portal.md).

## Configurazione iniziale {#set-it-up}

Un amministratore lo fa una sola volta, in **Invito VPN**.

| Impostazione | Descrizione |
|---|---|
| **URL dell'invito** | L'indirizzo pubblico degli inviti. Deve usare HTTPS e terminare con `/invite/`, come `https://vpn.example.com/invite/`. |
| **Livello utente richiesto** | Il livello utente più basso che può creare inviti. |
| **Scadenza (minuti)** | Quanto dura un invito, da 1 minuto a 24 ore. Il valore predefinito è 30 minuti. |
| **Password casuale** | Crea una password diversa per ogni invito. Consigliato. Se lo disattivi, tutti gli inviti usano la **Password predefinita**. |

Puoi anche modificare il testo della pagina web, i pulsanti di download e i messaggi email, WhatsApp e SMS. Nei messaggi, `{invite_url}` diventa il link ed è obbligatorio, mentre `{expire_minutes}` diventa la durata.

Per inviare inviti via email, attiva **Email abilitata** qui e compila le [impostazioni email](../system/email.md).

## Inviare un invito {#send-an-invite}

1. In **Peer**, apri l'anteprima del peer e fai clic su **Invito VPN**.
2. Inserisci un indirizzo email o un numero di telefono e scegli come inviarlo, oppure copia il testo.
3. Invia la password attraverso un altro canale, per esempio al telefono.

La password non fa parte del messaggio. Se qualcuno intercetta il link, non può comunque aprire la configurazione.

L'invito può essere aperto tutte le volte che serve fino alla scadenza. Prima di allora puoi rinnovarlo o eliminarlo. Eliminare un invito non ha effetto sul peer: se la configurazione è già stata scaricata, continua a funzionare.
