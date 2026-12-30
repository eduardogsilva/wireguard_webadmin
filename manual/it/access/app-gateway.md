---
title: App Gateway
description: Pubblica applicazioni web in HTTPS e proteggile con un login.
weight: 20
source_hash: 3777b18db705
---

# App Gateway

L'App Gateway pubblica applicazioni web attraverso il tuo server. I visitatori aprono `https://wiki.example.com` e il server inoltra la richiesta all'applicazione, che può trovarsi nella tua rete, dietro un peer o in un altro container. Puoi anche richiedere prima un login, perfino se l'applicazione non ne ha uno.

È disponibile quando installi con il [file Compose che include Caddy](../getting-started/installation.md). Lo gestiscono gli amministratori, e gli utenti dal livello **Sola lettura** in su possono vederlo.

## Pubblicare un'applicazione {#publish-an-application}

Questo esempio pubblica un wiki in esecuzione su `http://10.188.0.20:3000`.

1. **Punta il dominio al server.** Crea un record DNS per `wiki.example.com`.
2. **Crea l'applicazione.** In **App Gateway**, apri **Applicazioni** e aggiungine una. In **Upstream**, inserisci `http://10.188.0.20:3000`.
3. **Aggiungi l'host.** Nella pagina dell'applicazione, fai clic su **Aggiungi host**, inserisci `wiki.example.com` e scegli il tipo di [certificato](#certificates).
4. **Scegli chi può aprirla.** Crea una [policy di accesso](#access-policies). Poi, nella pagina dell'applicazione, fai clic su **Imposta policy** e selezionala come predefinita.

> [!IMPORTANT]
> Un'applicazione senza policy predefinita respinge tutti i visitatori. Se vedi una pagina di accesso negato subito dopo la pubblicazione, di solito il motivo è questo.

### Opzioni dell'upstream {#upstream-options}

| Opzione | Quando usarla |
|---|---|
| **Consenti certificato non valido/autofirmato** | L'applicazione usa HTTPS con un certificato proprio. Frequente su router e dispositivi NAS. |
| **Invia l'indirizzo dell'upstream come Host** | L'applicazione sceglie il sito in base al nome, come fanno gli hosting condivisi e i servizi cloud. Negli altri casi lasciala disattivata, così l'applicazione conosce il proprio indirizzo pubblico. |

L'upstream è solo un indirizzo con una porta, senza percorso: `http://10.188.0.20:3000`, non `http://10.188.0.20:3000/wiki`.

## Policy di accesso {#access-policies}

| Tipo | Risultato |
|---|---|
| **Pubblica** | Chiunque può aprirla, senza login |
| **Protetta** | I visitatori accedono con i metodi di [Gatekeeper](gatekeeper.md) che selezioni |
| **Nega** | Nessuno può aprirla |

Per una policy protetta, seleziona i metodi di autenticazione e, con la password locale, i gruppi consentiti. La stessa policy può proteggere più applicazioni.

Per impostare la durata delle sessioni, limitare i tentativi di password, bloccare gli scanner o disconnettere qualcuno, vedi [Sicurezza dell'App Gateway](app-gateway-security.md).

## Route {#routes}

Usa le route per applicare una policy diversa a una parte dell'applicazione. Per esempio, un sito può essere pubblico mentre la sua area di amministrazione richiede un login:

| Route | Prefisso del percorso | Policy |
|---|---|---|
| Amministrazione | `/admin` | Protetta |
| Tutto il resto | *(policy predefinita)* | Pubblica |

Vale il percorso corrispondente più lungo, quindi `/admin/reports` ha la precedenza su `/admin` per le pagine che copre. **Ordine** cambia solo l'ordine in cui sono elencate le route. Il percorso `/auth-gateway` è riservato alle pagine di login.

## Certificati {#certificates}

| Tipo | Come funziona |
|---|---|
| **Certificato attendibile (validazione HTTP)** | Il dominio deve puntare a questo server e la porta 80 o 443 deve essere aperta a Internet. È l'opzione più semplice per le applicazioni pubbliche. |
| **Certificato attendibile (validazione DNS)** | Dimostra che il dominio è tuo tramite un record DNS. Funziona per le applicazioni interne non raggiungibili da Internet. |
| **Certificato autofirmato** | Funziona ovunque, ma i browser mostrano un avviso. È l'unica opzione per gli indirizzi IP. |

Con **Usa un certificato autofirmato se non è possibile emettere il certificato attendibile**, l'applicazione resta raggiungibile, con un avviso del browser, finché il certificato attendibile non è pronto.

Se la validazione fallisce, correggi la causa prima di fare clic su **Riprova certificato**. Let's Encrypt accetta solo 5 tentativi falliti all'ora per ogni hostname.

### Configurare la validazione DNS {#set-up-dns-validation}

Al momento la validazione DNS supporta Cloudflare.

1. In Cloudflare, crea un token API con i permessi **Zone / Zone / Read** e **Zone / DNS / Edit** per il tuo dominio.
2. In **App Gateway > Credenziali DNS**, aggiungi una credenziale con quel token.
3. Seleziona la credenziale nell'host.

Se il tuo dominio usa un altro provider DNS, puoi comunque delegare la validazione a un dominio ospitato su Cloudflare. Compila **Dominio di delega** nella credenziale, per esempio `acme.example.net`. Poi crea questo record una sola volta presso il tuo provider, per ogni host:

```text
_acme-challenge.wiki.example.com  CNAME  wiki.example.com.acme.example.net
```

## Proteggere il pannello stesso {#protect-the-panel-itself}

L'applicazione **wireguard_webadmin** è il pannello. Esiste già per impostazione predefinita, e i suoi host provengono da `SERVER_ADDRESS` e `EXTRA_ALLOWED_HOSTS`. Applica una policy protetta per richiedere un login di Gatekeeper prima ancora che qualcuno veda la pagina di login del pannello.

Alcuni indirizzi del pannello sono usati da persone o sistemi che non possono passare da quel login. Mantieni aperti quelli che usi aggiungendo route con una policy pubblica:

| Prefisso del percorso | Serve per |
|---|---|
| `/portal` | Il [VPN Portal](vpn-portal.md) |
| `/invite` | Gli [inviti VPN](vpn-invite.md) |
| `/api` | L'[API](../api/overview.md) e i worker di un [cluster](../system/cluster.md) |

Tutti hanno una propria autenticazione. Qui *pubblica* significa solo che l'App Gateway non chiede un altro login.

> [!TIP]
> Se un errore ti lascia fuori, puoi [rimuovere la policy dalla riga di comando](../troubleshooting/recovery.md#the-app-gateway-blocks-the-panel).

## Applicare le modifiche {#apply-changes}

Le modifiche vengono applicate automaticamente. Se l'applicazione automatica è disattivata, la pagina mostra un avviso con il pulsante **Esporta ora**. Finché non lo premi, il gateway continua a usare la configurazione precedente.
