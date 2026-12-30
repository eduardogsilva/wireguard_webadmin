---
title: Pianificazione
description: Consenti l'accesso alla VPN solo in certi giorni e orari.
weight: 50
source_hash: 0f835d3093bb
---

# Pianificazione

La pianificazione controlla *quando* le persone possono usare la VPN. Crei un profilo di pianificazione con i giorni e gli orari in cui l'accesso è consentito, come l'orario d'ufficio, e lo usi in due posti:

| Usato in | Cosa controlla |
|---|---|
| Un [peer](peers.md#schedule-access) | Quando quel dispositivo può connettersi |
| Un [profilo del VPN Portal](../access/vpn-portal.md#session) | Quando le persone possono avviare una sessione, e quando terminano le sessioni aperte |

Lo stesso profilo di pianificazione può servire un numero qualsiasi di peer e di profili del portale. Serve il livello **Gestore dei peer** per gestire le pianificazioni.

## Creare una pianificazione {#create-a-schedule}

1. Vai in **Pianificazione** e fai clic su **Aggiungi profilo**.
2. Assegna un nome, come *Orario d'ufficio*, e salva.
3. Riapri il profilo e fai clic su **Aggiungi intervallo** per ogni periodo in cui l'accesso è consentito.

Un intervallo ha un giorno e un'ora di inizio, e un giorno e un'ora di fine. Il grafico nella pagina mostra la settimana risultante.

### Regole per gli intervalli {#rules-for-intervals}

- Ogni intervallo dura almeno 10 minuti.
- Gli intervalli non possono sovrapporsi e devono distare almeno 10 minuti tra loro.
- Gli orari seguono il fuso orario del server, impostato in [`TIMEZONE`](../getting-started/environment-variables.md#general), e non quello dell'utente.

> [!NOTE]
> Una pianificazione senza intervalli non limita l'accesso.

## Esempi {#examples}

**Orario d'ufficio, dal lunedì al venerdì**

| Inizio | Fine |
|---|---|
| Lunedì 08:00 | Lunedì 18:00 |
| Martedì 08:00 | Martedì 18:00 |
| Mercoledì 08:00 | Mercoledì 18:00 |
| Giovedì 08:00 | Giovedì 18:00 |
| Venerdì 08:00 | Venerdì 18:00 |

**Finestra di manutenzione notturna che supera la mezzanotte**

| Inizio | Fine |
|---|---|
| Lunedì 22:00 | Martedì 04:00 |
| Mercoledì 22:00 | Giovedì 04:00 |

**Tutto il fine settimana**

| Inizio | Fine |
|---|---|
| Venerdì 18:00 | Lunedì 08:00 |

## Usarla su un peer {#use-it-on-a-peer}

Apri il peer e seleziona il profilo in **Pianificazione del peer**. Da quel momento, il peer viene disabilitato alla fine di ogni intervallo e abilitato all'inizio del successivo, di solito entro un minuto. La sua pagina mostra entrambi i momenti in **Prossima abilitazione** e **Prossima disabilitazione**.

> [!IMPORTANT]
> Una pianificazione agisce su un peer quando un intervallo inizia o finisce, non quando la selezioni. Se applichi *Orario d'ufficio* a un peer abilitato di sabato, può ancora connettersi fino a lunedì alle 18:00. Per bloccarlo subito, [sospendi il peer](peers.md#suspend-a-peer) e programma la riattivazione per l'inizio del prossimo intervallo.

Un peer sospeso resta spento durante l'orario pianificato, finché non lo riattivi.

## Usarla nel VPN Portal {#use-it-in-the-vpn-portal}

Seleziona la pianificazione in **Profilo di pianificazione**, nella scheda **Sessione** del [profilo del portale](../access/vpn-portal.md#session). Ha effetto entro un minuto:

- Fuori dagli orari consentiti, le persone possono accedere al portale ma non attivare l'accesso alla VPN. La pagina indica quando sarà di nuovo disponibile.
- Le sessioni aperte terminano alla fine dell'intervallo, anche se la loro durata non è stata raggiunta. Per esempio, con sessioni di 12 ore e *Orario d'ufficio*, chi accede alle 14:00 viene disconnesso alle 18:00.

Le persone possono riattivare l'accesso nell'intervallo successivo.

## Modificare o rimuovere una pianificazione {#change-or-remove-a-schedule}

Le modifiche agli intervalli hanno effetto su tutto ciò che usa la pianificazione. Il VPN Portal le segue entro un minuto, e i peer a partire dal prossimo inizio o dalla prossima fine di un intervallo.

Per smettere di limitare un peer, aprilo e svuota il profilo in **Pianificazione del peer**. Se il peer era disabilitato dalla pianificazione, viene abilitato subito.

> [!WARNING]
> Togli la pianificazione dai suoi peer *prima* di eliminarla o di rimuovere il suo ultimo intervallo. Altrimenti, un peer che in quel momento è disabilitato può restarlo. **Mostra peer**, nella pagina della pianificazione, elenca i peer che la usano.

Una pianificazione usata da un profilo del VPN Portal non può essere eliminata. Rimuovila prima dal profilo.

## Pianificazione o sospensione? {#schedule-or-suspension}

| Vuoi... | Usa |
|---|---|
| Consentire l'accesso agli stessi orari ogni settimana | Una pianificazione |
| Bloccare un dispositivo ora, o in una data precisa | [Sospendere il peer](peers.md#suspend-a-peer) |
| Dare accesso fino a una certa data | **Valido fino al** in [Gatekeeper](../access/gatekeeper.md#temporary-access), o una sospensione programmata del peer |

## Un peer è spento quando dovrebbe essere attivo {#a-peer-is-off-when-it-should-be-on}

1. Controlla che il peer non sia sospeso.
2. Confronta l'ora del server con la pianificazione. Un `TIMEZONE` sbagliato sposta tutti gli intervalli.
3. Controlla che il container `wireguard-webadmin-cron` sia in esecuzione. È quello che applica le pianificazioni.
