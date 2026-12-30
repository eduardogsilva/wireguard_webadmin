---
title: VPN Portal
description: Permetti alle persone di accedere e gestire il proprio accesso alla VPN, entro le regole che imposti.
weight: 40
source_hash: 8179d594a2f7
---

# VPN Portal

Con il VPN Portal, le persone accedono a una pagina web, aggiungono i propri dispositivi e attivano da sole l'accesso alla VPN. L'accesso dura quanto decidi tu e termina da solo.

Le regole si definiscono in un **profilo**: chi può usarlo, per quanto tempo, su quanti dispositivi e cosa può raggiungere. Crea un profilo per ogni gruppo con esigenze diverse, come *Personale* e *Collaboratori esterni*.

| Livello | Cosa può fare |
|---|---|
| **Sola lettura** | Vedere dispositivi e sessioni |
| **Gestore dei peer** | Approvare, bloccare e rimuovere dispositivi, e terminare sessioni |
| **Amministratore** | Gestire i profili |

## Creare un profilo {#create-a-profile}

Prima di iniziare, crea almeno un [metodo di autenticazione](gatekeeper.md) in Gatekeeper.

1. Vai in **VPN Portal > Profili** e aggiungi un profilo.
2. In **Profilo**, inserisci un nome e un **Indirizzo della pagina**. Con `staff`, le persone aprono `https://vpn.example.com/portal/staff/`.
3. Seleziona l'istanza e i metodi di autenticazione. Con la password locale, seleziona anche i gruppi consentiti.
4. Controlla le altre schede e salva.
5. Apri la pagina in una finestra privata del browser e accedi per provarla.
6. Invia l'indirizzo ai tuoi utenti, insieme alla [guida per l'utente](vpn-portal-user-guide.md).

Non esiste un elenco pubblico dei profili, quindi le persone hanno bisogno dell'indirizzo completo.

> [!NOTE]
> Se il pannello è protetto dall'App Gateway, aggiungi una route pubblica per `/portal`. Vedi [Proteggere il pannello stesso](app-gateway.md#protect-the-panel-itself).

## Impostazioni del profilo {#profile-settings}

### Sessione {#session}

| Impostazione | Descrizione |
|---|---|
| **Durata della sessione (ore)** | Quanto dura l'accesso, a partire dal momento in cui l'utente effettua il login. Il valore predefinito è 12 ore. |
| **Profilo di pianificazione** | Consente l'accesso solo nei giorni e negli orari impostati nella [Pianificazione](../vpn/scheduler.md). Le sessioni aperte terminano alla fine del periodo consentito. Vedi [Usarla nel VPN Portal](../vpn/scheduler.md#use-it-in-the-vpn-portal). |
| **Valido dal**, **Valido fino al** | Date tra le quali il profilo funziona. |
| **Al termine della sessione** | **Sospendere il peer** mantiene la configurazione, quindi la volta successiva l'utente deve solo accedere di nuovo. **Eliminare il peer** richiede una nuova configurazione per ogni sessione ed elimina anche lo storico del traffico. |

La sospensione è la scelta giusta per la maggior parte dei team. Elimina il peer quando una configurazione non deve mai essere usata due volte.

### Rete {#network}

| Impostazione | Descrizione |
|---|---|
| **Rete riservata** | Un intervallo dell'istanza usato solo da questo profilo, come `10.188.0.128/26`. |
| **Template di routing** | Le [route](../vpn/routing-templates.md) dei dispositivi. Vuoto usa il valore predefinito dell'istanza. |
| **Profilo di Velocità** | I [limiti di velocità](../vpn/speed-profiles.md) dei dispositivi. Vuoto usa il valore predefinito dell'istanza. |
| **Gruppo di peer** | Aggiunge i dispositivi a un [gruppo di peer](../system/users.md#peer-groups), così gli utenti del pannello con accesso limitato possono vederli. |

Una rete riservata è il modo più semplice per scrivere regole del firewall per un intero profilo: usa l'intervallo come origine. Le modifiche a queste impostazioni valgono solo per i nuovi dispositivi.

> [!IMPORTANT]
> Le route dicono solo al dispositivo cosa inviare attraverso la VPN. Per limitare davvero ciò che gli utenti possono raggiungere, attiva **Applica la policy delle route** nel template di routing o scrivi regole del firewall.

### Dispositivi {#devices}

| Impostazione | Descrizione |
|---|---|
| **Dispositivi per account** | Quanti dispositivi può avere ogni persona. Il valore predefinito è 1, e `0` significa nessun limite. |
| **Richiedi l'approvazione per il primo dispositivo** | Nessuno si connette finché non lo approvi. |
| **Consenti richieste di altri dispositivi** | Chi raggiunge il limite può chiedere un altro dispositivo, che resta in attesa della tua approvazione. |
| **Mostra la configurazione una sola volta** | Cancella la chiave privata dal server dopo che l'utente ha aperto la configurazione. Se la perde, ne genera una nuova. |
| **Impedisci agli utenti di rimuovere i propri dispositivi** | Solo gli amministratori possono rimuoverli. Utile per conservare lo storico del traffico. |
| **Rimuovi i dispositivi inutilizzati dopo (giorni)** | Calcolati dalla fine dell'ultima sessione. |

## Approvare i dispositivi {#approve-devices}

I dispositivi in attesa di approvazione compaiono in **Richieste**, e il menu ne mostra il numero. Approva o rifiuta ciascuno. Gli utenti non vengono avvisati: vedono il risultato quando tornano sulla pagina.

## Gestire i dispositivi {#manage-devices}

| Azione | Risultato |
|---|---|
| **Blocca** | Termina subito l'accesso. Il dispositivo resta nell'elenco, e ogni nuovo dispositivo di quella persona richiede l'approvazione. |
| **Sblocca** | Permette alla persona di usare di nuovo il dispositivo. |
| **Rimuovi** | Elimina il dispositivo, la sua configurazione e il suo storico del traffico. La persona può aggiungerlo di nuovo. |

Per impedire a qualcuno di usare la VPN, disabilita il suo account in [Gatekeeper](gatekeeper.md#temporary-access). Rimuovere solo il dispositivo non basta, perché la persona potrebbe accedere e aggiungerlo di nuovo.

## Gestire le sessioni {#manage-sessions}

**Sessioni** elenca le sessioni in corso e quelle degli ultimi 90 giorni, con il motivo per cui ognuna è terminata. Terminare una sessione interrompe l'accesso in pochi istanti, e la persona deve accedere di nuovo per rientrare.

Le sessioni terminano anche da sole quando:

- raggiungono il limite di tempo o si chiude l'orario consentito;
- l'account viene disabilitato, scade o esce dall'elenco o dal gruppo consentito;
- cambia la password o il segreto TOTP dell'utente;
- cambiano i metodi di autenticazione del profilo;
- il profilo viene disabilitato.

Questi controlli vengono eseguiti ogni minuto.
