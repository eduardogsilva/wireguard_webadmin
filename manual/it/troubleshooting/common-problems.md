---
title: Problemi comuni
description: Cause e soluzioni dei problemi più frequenti.
weight: 10
source_hash: ad62e41fecb1
---

# Problemi comuni

## Dove guardare per prima cosa {#where-to-look-first}

```bash
docker compose ps
docker compose logs --tail 100 wireguard-webadmin
```

Gli altri servizi che potresti dover controllare sono `wireguard-webadmin-caddy` per HTTPS e le applicazioni pubblicate, `wireguard-webadmin-auth-gateway` per i login, `wireguard-webadmin-dns` e `wireguard-webadmin-cron`.

## Il pannello {#the-panel}

### Errore CSRF durante il login {#csrf-error-when-signing-in}

`SERVER_ADDRESS` non corrisponde all'indirizzo nel browser. Correggilo nel file `.env`, oppure aggiungi l'indirizzo a `EXTRA_ALLOWED_HOSTS`, con la porta se non è la 443. Poi esegui `docker compose up -d`.

Se usi un tuo reverse proxy, controlla che passi l'header `Host` originale.

### Il browser avvisa di un problema con il certificato {#the-browser-warns-about-the-certificate}

Il certificato attendibile non è stato emesso. Controlla che:

- il dominio punti a questo server;
- la porta 80 o 443 sia aperta a Internet;
- nessun altro programma sul server usi quelle porte.

Il motivo è nel log:

```bash
docker compose logs --tail 100 wireguard-webadmin-caddy
```

### "Please upgrade your docker compose file"

I container sono più recenti del tuo file Compose. Scaricalo di nuovo, come descritto in [Aggiornare](../getting-started/upgrade-and-backup.md#upgrade).

### "Non è stato possibile verificare il browser" {#we-could-not-verify-your-browser}

Prima del login, il browser risolve un piccolo calcolo che rallenta chi cerca di indovinare le password. Ricarica la pagina e riprova, con JavaScript attivo e le estensioni che bloccano gli script disattivate per questo indirizzo.

Se continua a fallire, apri i dettagli della verifica sotto il pulsante di accesso e fai clic su **Copia dettagli**. Includili quando [segnali il problema](https://github.com/eduardogsilva/wireguard_webadmin/issues). Nel frattempo, puoi [disattivare la verifica](recovery.md#browser-verification-does-not-work).

## Connessioni WireGuard {#wireguard-connections}

### Il client non si connette {#the-client-does-not-connect}

Se il peer non mostra mai un handshake:

1. Controlla che la porta UDP dell'istanza sia aperta nel firewall del server e in quello del tuo provider cloud.
2. Controlla che la porta sia nell'intervallo pubblicato nel file Compose.
3. Controlla l'**Endpoint** nella configurazione del client. Deve essere un indirizzo pubblico del tuo server.
4. Controlla che il peer non sia sospeso, fuori dal suo orario o in attesa di una sessione del VPN Portal.
5. Cerca l'avviso **Aggiornamento richiesto**. Il peer o l'istanza potrebbe non essere ancora stato applicato.
6. Installa di nuovo la configurazione, nel caso le chiavi siano cambiate.

Alcune reti bloccano UDP. Provare un'altra rete, come i dati mobili, lo esclude rapidamente.

### Il client si connette ma non ha accesso a Internet {#the-client-connects-but-has-no-internet-access}

1. Apri un indirizzo numerico, come `https://1.1.1.1`. Se si apre, il problema è il DNS: controlla i server DNS dell'istanza e il [servizio DNS](../network/dns.md).
2. Se non si apre, controlla il [firewall](../network/firewall.md). La regola di masquerade e quella che permette alla VPN di raggiungere la WAN devono essere presenti, e **Interfaccia WAN** deve essere corretta. **Ripristina il firewall alle impostazioni predefinite** le ripristina, ma elimina anche le tue regole.
3. Controlla che le route del client includano Internet. Con route personalizzate, solo quelle reti usano la VPN.

### Alcuni siti si aprono e altri non si caricano {#some-sites-open-and-others-do-not-load}

Di solito è un problema di MTU. Imposta `WIREGUARD_MTU` su un valore più basso, come `1380` o `1280`, e [installa di nuovo la configurazione](../getting-started/environment-variables.md#general) sul client.

### Due dispositivi continuano a disconnettersi a vicenda {#two-devices-keep-disconnecting-each-other}

Usano la stessa configurazione. Crea un peer per ogni dispositivo.

### Un peer non raggiunge una rete dietro un altro peer {#a-peer-cannot-reach-a-network-behind-another-peer}

Controlla, in quest'ordine:

1. Il peer che porta alla rete la ha tra i suoi Allowed IPs sul server.
2. L'altro peer ha una route verso di essa e ha installato la configurazione attuale.
3. Il dispositivo di destinazione inoltra il traffico e sa come rispondere alla rete VPN.
4. Nessuna regola del firewall o policy delle route applicata la blocca.

## Applicazioni pubblicate {#published-applications}

### Accesso negato subito dopo la pubblicazione {#access-denied-right-after-publishing}

L'applicazione non ha una policy predefinita. [Creane una e selezionala](../access/app-gateway.md#access-policies).

### Errore 502 {#502-error}

Il server non riesce a raggiungere l'applicazione. Controlla l'indirizzo dell'upstream e usa la [console](../system/console.md) per fare un ping. Se l'applicazione usa HTTPS con un certificato proprio, attiva **Consenti certificato non valido/autofirmato**.

### Il login respinge tutti {#the-login-refuses-everyone}

Con OIDC o il codice via email, controlla che **Email e domini consentiti** contenga le voci giuste per *quel* metodo e che siano attive. Con la password locale, controlla che l'utente appartenga a un gruppo consentito dalla policy.

### Il provider segnala un indirizzo di reindirizzamento non valido {#the-provider-reports-an-invalid-redirect-address}

Registra l'indirizzo esatto presso il provider, compresi `https://` e il percorso. Ogni hostname pubblicato ha bisogno del proprio. Vedi [OpenID Connect](../access/gatekeeper.md#openid-connect).

### Troppi tentativi falliti {#too-many-failed-attempts}

L'indirizzo è stato bloccato per un po'. Un amministratore può sbloccarlo in **App Gateway > IP con restrizioni**.

## Email

### I codici o gli inviti non arrivano {#codes-or-invites-do-not-arrive}

Vedi [I messaggi non vengono inviati](../system/email.md#messages-are-not-sent).

## Segnalare un problema {#report-a-problem}

Apri una issue su [GitHub](https://github.com/eduardogsilva/wireguard_webadmin/issues) indicando la tua versione, mostrata nel piè di pagina del pannello, cosa ti aspettavi e cosa è successo. Togli chiavi, token e indirizzi da qualsiasi log che alleghi.
