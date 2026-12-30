---
title: Template di routing
description: Riutilizza le stesse route client su molti peer e rendile vincolanti.
weight: 40
source_hash: 772971facc7f
---

# Template di routing

Un template di routing definisce quale traffico i client inviano attraverso la VPN. Crealo una volta e applicalo a tutti i peer di un'istanza che vuoi.

Serve il livello **Amministratore** per gestire i template. I **gestori dei peer** possono applicarli ai peer.

## Tipi di route {#route-types}

| Tipo | I client inviano attraverso la VPN | Uso tipico |
|---|---|---|
| **Route predefinita** | Tutto il traffico (`0.0.0.0/0`) | Proteggere i dispositivi su Wi-Fi pubblici |
| **Route dai peer sulla stessa interfaccia** | Il traffico verso le reti annunciate dai peer della stessa istanza | Raggiungere altri uffici |
| **Route da tutti i peer** | Il traffico verso le reti annunciate dai peer di tutte le istanze | Più istanze che lavorano insieme |
| **Route personalizzate** | Il traffico verso le reti che elenchi | Dare accesso a sistemi specifici |

Inserisci le route personalizzate una per riga, come indirizzi di rete in notazione CIDR: `192.168.50.0/24`, non `192.168.50.10/24`. Per tutto il traffico, usa **Route predefinita** invece di `0.0.0.0/0`.

## Opzioni {#options}

- **Template predefinito**: assegnato ai nuovi peer dell'istanza. Ogni istanza può averne uno.
- **Consenti route personalizzate dei peer**: permette ai singoli peer di avere route proprie oltre a quelle del template.
- **Applica la policy delle route**: blocca il traffico verso qualsiasi rete fuori dalle route. Vedi sotto.

## Rendere vincolanti le route {#enforce-the-routes}

Le route nella configurazione del client sono solo istruzioni per il client. Chiunque può modificare il file e aggiungere un'altra rete. Se la restrizione è importante, attiva **Applica la policy delle route**: il firewall del server rifiuta tutto ciò che è fuori dalle route del peer.

Puoi abilitarla su un template o sull'intera istanza. Le query DNS verso la VPN continuano a funzionare, e i peer con una route predefinita non sono limitati.

## Dopo aver modificato un template {#after-changing-a-template}

Le regole applicate cambiano subito sul server, ma i dispositivi mantengono le route della configurazione che hanno già. Installa di nuovo la configurazione sui client che hanno bisogno delle nuove route.
