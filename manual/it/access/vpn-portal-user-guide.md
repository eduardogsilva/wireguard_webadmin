---
title: Usare il VPN Portal
description: Come connettere il telefono o il computer. Condividi questa pagina con i tuoi utenti.
weight: 50
source_hash: d3b80a10f89a
---

# Usare il VPN Portal

Questa guida è per chi usa la VPN. Ti serve l'indirizzo del tuo portale, che ti fornisce l'amministratore. È simile a `https://vpn.example.com/portal/staff/`.

## La prima volta {#the-first-time}

1. Installa l'[app WireGuard](https://www.wireguard.com/install/) sul dispositivo che vuoi connettere.
2. Apri l'indirizzo del portale e accedi.
3. Fai clic su **Aggiungi dispositivo** e assegna un nome, come *Portatile di lavoro*. Se vedi **In attesa di approvazione**, torna quando un amministratore lo avrà approvato.
4. Apri **Codice QR e file di configurazione**:
   - Su un **telefono**, apri il portale su un altro schermo e scansiona il codice QR dall'app WireGuard.
   - Su un **computer**, scarica il file e importalo nell'app WireGuard.
5. Attiva il tunnel nell'app WireGuard.

> [!IMPORTANT]
> La configurazione è personale. Non inviarla a nessuno e non usarla su un secondo dispositivo. Aggiungi ogni dispositivo separatamente.

## Le volte successive {#the-next-times}

Il tuo accesso scade dopo un po'. Il portale mostra quando. Per riaverlo:

1. Apri il portale e accedi.
2. Fai clic su **Attiva accesso** sul tuo dispositivo.
3. Attiva il tunnel nell'app WireGuard. Se era già attivo, disattivalo e riattivalo.

La configurazione resta la stessa, a meno che il portale ti dica che ne viene generata una nuova ogni volta.

## Cosa fanno i pulsanti {#what-the-buttons-do}

| Pulsante | Cosa fa |
|---|---|
| **Attiva accesso** | Permette al tuo dispositivo di connettersi. Devi comunque attivare il tunnel nell'app WireGuard. |
| **Rinnova** | Prolunga l'accesso senza interrompere la connessione. |
| **Termina accesso** | Impedisce al tuo dispositivo di connettersi finché non lo riattivi. |
| **Genera nuova configurazione** | Sostituisce la configurazione. Quella vecchia smette di funzionare, quindi installa la nuova. Usalo se hai perso il file o se qualcun altro lo ha visto. |
| **Rimuovi** | Elimina il dispositivo dal tuo account. |

Potresti non vederli tutti, a seconda di come l'amministratore ha configurato il portale.

## Qualcosa non funziona {#something-is-not-working}

**Il tunnel è attivo, ma non si carica nulla.**
Probabilmente il tuo accesso è scaduto. Accedi al portale, attivalo, poi disattiva e riattiva il tunnel.

**Non ricevo il codice via email.**
Controlla la cartella dello spam e che l'indirizzo sia scritto bene. Se ancora non arriva, chiedi all'amministratore se il tuo indirizzo è consentito.

**Non riesco ad aggiungere un altro dispositivo.**
Hai raggiunto il limite. Rimuovi un dispositivo che non usi più, oppure chiedi all'amministratore.

**Il portale dice che l'accesso non è disponibile.**
L'accesso potrebbe essere consentito solo in certi orari. Se c'è un orario impostato, la pagina mostra quando riapre.
