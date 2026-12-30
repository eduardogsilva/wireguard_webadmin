---
title: Peer
description: Aggiungi dispositivi, condividi la loro configurazione e controlla il loro accesso.
weight: 20
source_hash: 0a390d87d9f1
---

# Peer

Un peer è un dispositivo che si connette a un'istanza. Crea un peer per dispositivo: se due dispositivi condividono una configurazione, continuano a disconnettersi a vicenda.

Serve il livello **Gestore dei peer** per creare o modificare peer. Gli utenti **Sola lettura** possono vedere i peer e scaricare la loro configurazione, che include chiavi private.

## L'elenco dei peer {#the-peer-list}

**Peer** mostra i peer di un'istanza alla volta. Ognuno riporta l'ultimo handshake, il throughput, i totali trasferiti e gli indirizzi. Puoi cercare, filtrare per stato, passare dalla griglia all'elenco e trascinare i peer nell'ordine che preferisci.

Un peer risulta attivo finché il suo ultimo handshake è recente. WireGuard comunica solo quando c'è traffico, quindi un dispositivo connesso ma inutilizzato può sembrare inattivo.

## Creare un peer {#create-a-peer}

Fai clic su **Crea peer**. Il peer riceve le sue chiavi, una chiave precondivisa e il prossimo indirizzo libero, insieme al template di routing e al profilo di velocità predefiniti dell'istanza. Puoi poi modificarlo nella sua pagina.

## Inviare la configurazione al dispositivo {#send-the-configuration-to-the-device}

- Mostra il **Codice QR** e scansionalo con l'app WireGuard.
- Scarica il **file di configurazione** e importalo.
- Crea un [invito VPN](../access/vpn-invite.md) per inviare un link temporaneo.

> [!NOTE]
> Le modifiche a route, DNS, chiavi o indirizzo del server non raggiungono i dispositivi già configurati. Installa di nuovo la configurazione su di essi.

## Sospendere un peer {#suspend-a-peer}

La sospensione impedisce a un peer di connettersi e conserva tutto il resto: chiavi, indirizzo e storico del traffico. In **Stato del peer** puoi:

- sospenderlo o riattivarlo subito;
- programmare una delle due azioni per dopo, con almeno 10 minuti di anticipo;
- annotare un motivo.

Per un accesso che si ripete ogni settimana, usa invece la pianificazione.

## Pianificare l'accesso {#schedule-access}

Per permettere a un peer di connettersi solo in certi giorni e orari, crea un orario nella [Pianificazione](scheduler.md) e selezionalo in **Pianificazione del peer**. La pagina del peer mostra poi quando verrà abilitato e disabilitato.

L'orario inizia ad agire al prossimo cambio di stato, quindi non blocca subito il peer. Vedi [Usarla su un peer](scheduler.md#use-it-on-a-peer).

## Indirizzi e route {#addresses-and-routes}

Un peer ha due elenchi di reti, che fanno cose diverse.

### Allowed IPs sul server {#allowed-ips-on-the-server}

Dicono al server quali indirizzi appartengono al peer.

- **Priorità 0** è l'indirizzo del peer stesso, nella rete dell'istanza.
- **Priorità 1 o superiore** indica le reti *dietro* il peer. Aggiungi qui `192.168.50.0/24` se il peer è il router di un ufficio che altri peer devono raggiungere.

Una rete può essere instradata verso un solo peer di un'istanza, e verso una sola istanza.

### Route sul client {#routes-on-the-client}

Dicono al dispositivo quale traffico inviare attraverso la VPN, e sono scritte nel suo file di configurazione. Senza route, il client invia tutto (`0.0.0.0/0`).

Se molti peer hanno bisogno delle stesse route, usa un [template di routing](routing-templates.md). Un template può anche impedire ai peer di avere route proprie.

> [!TIP]
> Perché i peer raggiungano la rete di un ufficio, il peer dell'ufficio la annuncia sul lato server, e gli altri peer hanno bisogno di una route verso di essa sul lato client.

## Altre impostazioni {#other-settings}

| Impostazione | Descrizione |
|---|---|
| **Persistent Keepalive** | Secondi tra i pacchetti che mantengono aperta la connessione attraverso il NAT. Il valore predefinito di 25 va bene per la maggior parte delle reti. |
| **Profilo di velocità** | [Limiti](speed-profiles.md) di download e upload. |
| **Chiavi** | Sostituisce le chiavi. Il dispositivo ha bisogno della nuova configurazione, e lo storico del traffico viene conservato. |
| **Endpoint** | Fa connettere questo server a un [server WireGuard remoto](remote-servers.md). |

Se rimuovi la chiave privata da un peer, il pannello non può più produrre una configurazione completa. Il client deve aggiungere la chiave a mano.

## Eliminare un peer {#delete-a-peer}

Eliminare un peer elimina anche il suo storico del traffico. Se potrebbe servirti, sospendi invece il peer.
