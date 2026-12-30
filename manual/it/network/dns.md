---
title: DNS
description: Rispondi alle query DNS dei client VPN, dai un nome agli host interni e blocca i domini indesiderati.
weight: 10
source_hash: 06213060a1cb
---

# DNS

Il servizio DNS integrato risponde alle query dei client VPN. Può dare un nome ai tuoi host interni e bloccare i domini indesiderati, e inoltra tutto il resto ai server DNS che scegli.

## Farlo usare ai client {#make-clients-use-it}

Nell'[istanza](../vpn/instances.md), imposta **DNS primario** sull'indirizzo interno dell'istanza, come `10.188.0.1`. Le nuove istanze sono già così. I client configurati con un altro server DNS hanno bisogno di nuovo della configurazione.

> [!NOTE]
> Se imposti anche un **DNS secondario** pubblico, i client possono interrogarlo in qualsiasi momento e saltare i tuoi nomi interni e i filtri. Lascialo vuoto se ne dipendi.

## Server upstream {#upstream-servers}

**DNS primario** e **DNS secondario**, nelle impostazioni DNS, sono i server che rispondono a tutto ciò che non è definito qui. I valori predefiniti sono `1.1.1.1` e `1.0.0.1`. Solo gli amministratori possono modificarli.

## Host statici {#static-hosts}

Aggiungi un hostname e l'indirizzo IP a cui deve risolvere:

| Hostname | Corrisponde a |
|---|---|
| `intranet.example.com` | Solo quel nome |
| `*.example.com` | `example.com` e tutti i suoi sottodomini |

I nomi devono avere almeno due parti, quindi `intranet` da solo non è accettato. Per poter digitare solo la prima parte, imposta **Domini di ricerca DNS** nell'istanza.

## Elenchi di filtri {#filter-lists}

Gli elenchi di filtri bloccano domini, come quelli usati per pubblicità e malware. Sono inclusi alcuni elenchi noti, tutti disabilitati.

1. Aggiorna l'elenco per scaricarlo.
2. Abilitalo.

Puoi aggiungere un tuo elenco tramite il suo URL. Sono supportati gli elenchi nei formati *hosts* e *dnsmasq*. Gli elenchi non si aggiornano da soli: aggiornali di tanto in tanto.

Se un sito smette di funzionare dopo aver abilitato un elenco, disabilitalo per confermare la causa.

## Applicare le modifiche {#apply-changes}

Le modifiche agli host statici e agli elenchi vengono applicate al salvataggio. Se vedi un avviso di modifiche in sospeso, fai clic su **Applica**. Dispositivi e browser conservano le risposte DNS per un po', quindi una modifica può richiedere qualche minuto per comparire su un client.
