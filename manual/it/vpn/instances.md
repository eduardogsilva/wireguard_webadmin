---
title: Istanze
description: Crea e gestisci le interfacce WireGuard sul server.
weight: 10
source_hash: fe242092ef06
---

# Istanze

Un'istanza è un'interfaccia WireGuard sul server: `wg0`, `wg1` e così via. Nella maggior parte dei casi ne basta una. Creane altre per tenere separati i gruppi, per esempio personale e collaboratori esterni.

Serve il livello **Gestore WireGuard** per vedere le istanze e **Amministratore** per modificarle.

## Creare un'istanza {#create-an-instance}

Vai in **WireGuard** e fai clic su **Crea istanza**. Il modulo è già compilato con nuove chiavi e i prossimi ID, porta e rete liberi.

| Campo | Descrizione |
|---|---|
| **Nome visualizzato** | Un nome per tuo riferimento. |
| **ID istanza** | Il numero dell'interfaccia. `0` crea `wg0`. |
| **Chiave privata**, **Chiave pubblica** | Le chiavi del server. |
| **Indirizzo pubblico** | Il dominio o l'indirizzo IP a cui si connettono i client. Viene scritto nella loro configurazione. |
| **Porta di ascolto** | La porta UDP. Deve essere unica, pubblicata nel file Compose e aperta nel tuo firewall. |
| **Indirizzo IP interno**, **Netmask** | L'indirizzo del server all'interno della VPN e la dimensione della rete. Le reti non possono sovrapporsi. |
| **Intervallo di aggiornamento web** | Ogni quanti secondi si aggiorna l'elenco dei peer. Con la [cache di stato](../getting-started/environment-variables.md#status-cache) attiva, segue l'intervallo della cache. |
| **DNS primario**, **DNS secondario** | Server DNS per i client. L'indirizzo interno dell'istanza usa il [servizio DNS integrato](../network/dns.md). |
| **Domini di ricerca DNS** | Domini che il client prova quando si usa un nome breve. Con `example.com`, aprire `intranet` cerca `intranet.example.com`. |
| **Applica la policy delle route** | Blocca il traffico verso le reti che non sono nelle route di un peer. Vedi [Template di routing](routing-templates.md#enforce-the-routes). |
| **Profilo di Velocità Predefinito** | Il [profilo di velocità](speed-profiles.md) assegnato ai nuovi peer. |

In un [cluster](../system/cluster.md) distribuito, il modulo ha anche il campo **Server**, che seleziona il server che esegue l'istanza.

Dopo aver salvato, usa l'avviso **Aggiornamento richiesto** per applicare la modifica. Scegli **Aggiorna e riavvia il servizio** per una nuova istanza o un nuovo indirizzo.

## Modificare un'istanza in uso {#change-an-instance-in-use}

Alcuni valori fanno parte della configurazione installata su ogni client. Se cambi la chiave pubblica, l'indirizzo pubblico, la porta, l'indirizzo interno o il DNS, i client hanno bisogno di una nuova configurazione.

## Eliminare un'istanza {#delete-an-instance}

Apri l'istanza, fai clic su **Elimina** e digita la conferma mostrata, come `delete wg0`. Un'istanza che ha ancora peer o profili del [VPN Portal](../access/vpn-portal.md) non può essere eliminata.
