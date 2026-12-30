---
title: Firewall
description: Controlla il traffico tra i peer, le istanze, la tua rete e Internet.
weight: 20
source_hash: a49c49934916
---

# Firewall

Il firewall controlla il traffico che attraversa il server: tra peer, tra istanze e dalla VPN verso la tua rete e Internet. Non protegge il server stesso. Per quello, usa il firewall dell'host o del tuo provider cloud.

Serve il livello **Gestore WireGuard**.

## Cosa è consentito per impostazione predefinita {#what-is-allowed-by-default}

- I peer possono raggiungere Internet attraverso il server.
- I peer non possono raggiungere reti private (`10.0.0.0/8`, `172.16.0.0/12` e `192.168.0.0/16`) attraverso l'interfaccia esterna del server.
- Tutto il resto segue le impostazioni in **Policy predefinita**.

Per permettere ai peer di raggiungere la rete locale del server stesso, aggiungi una regola **accept** con ordine `0`, così viene prima delle regole che rifiutano le reti private.

## Policy predefinita {#default-policy}

| Impostazione | Descrizione |
|---|---|
| **Policy di forward predefinita** | Cosa succede al traffico che non corrisponde a nessuna regola. |
| **Consenti peer-to-peer** | Permette ai peer della stessa istanza di raggiungersi. |
| **Consenti istanza-a-istanza** | Permette ai peer di istanze diverse di raggiungersi. |
| **Interfaccia WAN** | L'interfaccia che porta a Internet. Dentro il container di solito è `eth0`. |

**Ripristina il firewall alle impostazioni predefinite**, nella stessa pagina, sostituisce le tue regole con quelle originali.

## Regole {#rules}

Ci sono due gruppi di regole:

- **FORWARD** decide se il traffico passa. Azioni: accept, reject o drop.
- **POSTROUTING** gestisce la traduzione degli indirizzi (NAT) all'uscita del traffico. Masquerade fa sembrare che il traffico provenga dal server.

*Reject* comunica al mittente che la connessione è stata rifiutata, mentre *drop* la scarta in silenzio. Reject è più facile da diagnosticare, perché i client falliscono subito invece di aspettare.

### Creare una regola {#create-a-rule}

| Campo | Descrizione |
|---|---|
| **Interfaccia in ingresso**, **Interfaccia in uscita** | Da dove viene il traffico e dove va. `wg+` indica qualsiasi interfaccia WireGuard. |
| **IP di origine**, **IP di destinazione** | Un indirizzo o una rete. |
| **Peer di origine**, **Peer di destinazione** | Uno o più peer. La regola segue il loro indirizzo se cambia. |
| **Includi le reti del peer di origine**, **Includi le reti del peer di destinazione** | Include le reti annunciate da quei peer. |
| **Non origine**, **Non destinazione** | Corrisponde a tutto tranne ciò che hai selezionato. |
| **Protocollo**, **Porta di destinazione** | Una porta, come `443`, o un intervallo, come `8000:8080`. |
| **Azione della regola** | Cosa fare con il traffico. |
| **Ordinamento** | Le regole vengono eseguite dal numero più basso al più alto. Decide la prima corrispondenza. |

Puoi lasciare vuoti gli stati della connessione. Le risposte alle connessioni già accettate sono sempre consentite.

### Esempio: dare ai collaboratori esterni l'accesso a un solo server {#example-give-contractors-access-to-one-server}

Supponiamo che i collaboratori usino la rete `10.188.1.0/24` e debbano raggiungere solo un server web su `192.168.50.10`, dietro il peer di un ufficio:

1. Accetta: origine `10.188.1.0/24`, destinazione `192.168.50.10/32`, TCP, porta `443`, ordine `5`.
2. Rifiuta: origine `10.188.1.0/24`, ordine `6`.

Entrambe devono venire prima della regola originale che permette alla VPN di raggiungere Internet, che ha ordine 10.

Un [profilo del VPN Portal](../access/vpn-portal.md) con una rete riservata semplifica le cose, perché tutti i suoi dispositivi condividono un intervallo.

### Ordine di valutazione {#order-of-evaluation}

1. Connessioni stabilite
2. Query DNS verso la VPN
3. [Policy delle route applicate](../vpn/routing-templates.md#enforce-the-routes)
4. Port forwarding e le tue regole
5. Impostazioni tra peer e tra istanze
6. Policy di forward predefinita

Una regola accept quindi non può aprire una rete bloccata da una policy delle route applicata. Per vedere le regole generate dal pannello, attiva la visualizzazione delle regole automatiche nell'elenco.

## Applicare le modifiche {#apply-changes}

Le modifiche al firewall non vengono applicate al salvataggio. Quando hai finito, fai clic su **Aggiorna e riavvia il servizio** nell'avviso **Aggiornamento richiesto**. L'opzione di *ricarica* qui non basta: le regole vengono caricate all'avvio delle interfacce. I client connessi vengono interrotti per un momento.

## Port forwarding

Il port forwarding rende raggiungibile da Internet un servizio dietro la VPN, attraverso una porta del tuo server.

| Campo | Descrizione |
|---|---|
| **Protocollo**, **Porta** | La porta sul tuo server. |
| **Peer** | Il peer che esegue il servizio. |
| **Indirizzo IP**, **Istanza WireGuard** | Usali al posto di un peer, per un dispositivo che si trova dietro uno di essi. |
| **Port forward** | La porta sulla destinazione, se è diversa. |
| **Aggiungi regola di forward (consenti)** | Accetta il traffico nel firewall. Lascialo attivo, a meno che tu non scriva una tua regola. |
| **Masquerade dell'origine** | Fa sembrare che le connessioni provengano dal server. Usalo solo se la destinazione non riesce a rispondere attraverso la VPN, perché nasconde il vero indirizzo dei visitatori. |

La porta deve anche essere pubblicata nel file Compose. Le porte TCP da 8080 a 8089 lo sono già. La porta TCP 8000 e le porte UDP delle tue istanze non possono essere usate.

> [!TIP]
> Per le applicazioni web, usa piuttosto l'[App Gateway](../access/app-gateway.md). Aggiunge HTTPS e può richiedere un login.
