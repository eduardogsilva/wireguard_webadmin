---
title: Sicurezza dell'App Gateway
description: Limiti di sessione, protezione dalla forza bruta, blocco degli scanner e sessioni attive.
weight: 30
source_hash: cef7a161b081
---

# Sicurezza dell'App Gateway

Queste impostazioni valgono per tutte le applicazioni. Un'applicazione può anche avere le proprie, che sostituiscono quelle globali.

I valori predefiniti vanno bene per la maggior parte delle installazioni.

## Sessioni {#sessions}

| Impostazione | Predefinito | Descrizione |
|---|---|---|
| **Durata della sessione** | 12 ore | Calcolata a partire dal login. Poi serve un nuovo login, anche se la persona sta usando l'applicazione. |
| **Timeout di inattività** | Disattivato | Termina la sessione dopo un periodo di inattività: almeno 10 minuti, oppure `0` per disattivarlo. |
| **Cookie di sessione persistente** |  | Mantiene l'accesso anche dopo la chiusura del browser. |

## Protezione dai tentativi di indovinare le password {#protection-against-password-guessing}

| Impostazione | Predefinito | Descrizione |
|---|---|---|
| **Limite di accessi (tentativi al minuto)** | 5 | Conta tutti i tentativi, giusti o sbagliati. |
| **Tentativi falliti all'ora, per IP** | 20 | Conta solo le password e i codici sbagliati. `0` significa nessun limite. |
| **Difficoltà del proof of work** | Normale | Fa risolvere al browser un piccolo calcolo prima del login. |
| **Raddoppia la difficoltà dopo ogni tentativo fallito** |  | Rallenta un indirizzo che continua a sbagliare. Torna alla normalità dopo 15 minuti senza errori. |

Il proof of work si svolge in background, di solito mentre la persona digita. Non ci sono immagini da riconoscere e nulla viene inviato a terzi, ma provare migliaia di password diventa costoso. Telefoni e computer meno recenti impiegano più tempo, quindi evita i livelli più alti per le applicazioni pubbliche.

## Bloccare gli scanner {#block-scanners}

Gli scanner automatici cercano file che non dovrebbero mai essere pubblici, come `/.env` o `/wp-admin/`. Quando **Blocca gli IP che richiedono un percorso honeypot** è attivo, chiedere uno di questi percorsi blocca l'indirizzo per un po': 60 minuti per impostazione predefinita.

- Usa solo percorsi che non esistono nella tua applicazione. Se pubblichi un sito WordPress, togli `/wp-admin/*` dall'elenco.
- Aggiungi le tue reti a **Reti esenti dal blocco degli scanner**, così un test di sicurezza non ti lascia fuori.

Questa opzione è disattivata per impostazione predefinita.

> [!WARNING]
> Dietro una CDN o un altro proxy, molti visitatori possono condividere un indirizzo, e un solo scanner potrebbe bloccarli tutti. In questo caso, lascia disattivato il blocco degli scanner e imposta **Tentativi falliti all'ora, per IP** su `0`.

## Sessioni attive {#active-sessions}

La scheda **Sessioni** elenca chi ha effettuato l'accesso. Una sessione risulta online se è stata usata negli ultimi 10 minuti. **Termina sessione** disconnette la persona su tutti i server del cluster.

Con OIDC, la persona potrebbe avere ancora una sessione aperta presso il provider, quindi può scegliere il proprio account e rientrare. Per revocare davvero l'accesso, disabilita o elimina la sua voce in [Gatekeeper](gatekeeper.md#temporary-access).

## IP con restrizioni {#restricted-ips}

La scheda **IP con restrizioni** elenca gli indirizzi bloccati o rallentati, e il motivo. Fai clic su **Sblocca IP** per rimuovere una restrizione, per esempio quando un collega ha sbagliato la password troppe volte. L'elenco si aggiorna ogni 30 secondi, quindi lo sblocco può richiedere un momento.

Gli indirizzi IPv6 sono raggruppati per rete `/64`, perché di solito una persona dispone di un'intera rete di quella dimensione.
