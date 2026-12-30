---
title: Gatekeeper
description: Definisci chi può accedere alle tue applicazioni e al VPN Portal, e come.
weight: 10
source_hash: d17877532fa8
---

# Gatekeeper

Gatekeeper contiene gli account e i metodi di accesso usati dall'[App Gateway](app-gateway.md) e dal [VPN Portal](vpn-portal.md). Configurali una volta qui, poi selezionali dove ti servono.

Gli account di Gatekeeper non danno accesso al pannello. Quelli si gestiscono in [Gestione utenti](../system/users.md).

## Metodi di autenticazione {#authentication-methods}

| Metodo | Come accedono le persone |
|---|---|
| **Password locale** | Con un nome utente e una password creati in Gatekeeper |
| **Password monouso (TOTP)** | Con un codice di un'app di autenticazione, di solito come secondo passaggio |
| **OpenID Connect (OIDC)** | Con un account esistente, come Google o Microsoft |
| **Codice via email** | Con un codice di 6 cifre inviato al loro indirizzo email |
| **Elenco di indirizzi IP** | Nulla da digitare: l'accesso dipende dall'indirizzo da cui si connettono |

### Quali metodi si possono combinare {#which-methods-can-be-combined}

Tutto ciò che selezioni è obbligatorio. Password locale e TOTP insieme chiedono la password *e* il codice.

Scegli un modo per identificare la persona (password locale, OIDC o codice via email), poi aggiungi TOTP o un elenco di indirizzi IP se vuoi un controllo in più. Gli elenchi di indirizzi IP funzionano solo nell'App Gateway.

## Password locali {#local-passwords}

1. In **Metodi di autenticazione**, aggiungi un metodo di tipo **Password locale**. Ne basta uno.
2. In **Gruppi**, crea un gruppo, come *Supporto*.
3. In **Utenti**, crea gli utenti e aggiungili al gruppo.
4. Seleziona il metodo e il gruppo in una policy di accesso o in un profilo del VPN Portal.

Gli utenti senza gruppo non possono accedere da nessuna parte. Le password devono avere almeno 8 caratteri, con una lettera maiuscola, una minuscola e un numero.

L'indirizzo email di un utente è solo un tuo riferimento. Non gli permette di accedere con OIDC o con il codice via email.

## Codici di autenticazione (TOTP) {#authenticator-codes-totp}

Ci sono due modi per usare TOTP:

- **Un segreto per utente**, impostato nella scheda dell'utente. È la scelta migliore, perché puoi sostituire il segreto di una persona senza toccare gli altri.
- **Un segreto condiviso**, impostato nel metodo di autenticazione. Vale per chi non ne ha uno proprio, compreso chi accede con OIDC o con il codice via email.

Quando imposti un segreto, inserisci un codice dell'app di autenticazione per confermare che funziona.

## OpenID Connect

Devi registrare un'applicazione presso il tuo provider, che ti fornisce un client ID e un client secret.

1. Presso il provider, crea un'*applicazione web* e aggiungi gli indirizzi di reindirizzamento che ti servono:

   | Usato da | Indirizzo di reindirizzamento |
   |---|---|
   | App Gateway | `https://app.example.com/auth-gateway/login/oidc/callback`, uno per ogni hostname pubblicato |
   | VPN Portal | `https://vpn.example.com/portal/oidc/callback/`, all'indirizzo del pannello |

2. In Gatekeeper, aggiungi un metodo di tipo **OpenID Connect (OIDC)** con l'indirizzo dell'issuer, il client ID e il client secret.
3. In **Email e domini consentiti**, aggiungi chi può accedere.

Il provider rimanda il browser a questi indirizzi, quindi basta che siano raggiungibili dal browser dell'utente. Non devono essere aperti a Internet.

### Google

- Issuer: `https://accounts.google.com`
- Nella console di Google Cloud, configura la schermata di consenso e crea un client OAuth di tipo *Applicazione web*.
- Finché l'app di Google è in modalità di test, possono accedere solo gli utenti di test che indichi lì.

### Microsoft

- Issuer: `https://login.microsoftonline.com/<tenant-id>/v2.0`
- Usa l'ID del tuo tenant. Gli indirizzi condivisi `common`, `organizations` e `consumers` non sono accettati, perché consentono account di qualsiasi organizzazione.

### Consentire qualsiasi account del provider {#allow-any-account-of-the-provider}

Questa opzione ignora l'elenco delle email consentite. Usala solo con un provider i cui account sono tutti tuoi, come un server Keycloak gestito dalla tua azienda. Non è disponibile per Google, dove chiunque può creare un account.

## Codici via email {#email-codes}

La persona inserisce il proprio indirizzo email e riceve un codice valido per 10 minuti. Non c'è una password da ricordare, quindi questo metodo è comodo per gli ospiti.

Richiede [impostazioni email](../system/email.md) funzionanti e almeno una voce in **Email e domini consentiti**. La pagina di login non rivela se un indirizzo è consentito, quindi chi non riceve mai il codice potrebbe semplicemente non essere nell'elenco.

## Email e domini consentiti {#allowed-emails-and-domains}

OIDC e il codice via email accettano solo gli indirizzi elencati qui. Un elenco vuoto respinge tutti.

- Un'**email** consente una persona.
- Un **dominio** consente tutti i suoi indirizzi. I sottodomini non sono inclusi: `example.com` non copre `sales.example.com`.
- Un'email ha la precedenza sul suo dominio. Per bloccare una persona di un dominio consentito, aggiungi la sua email e disabilitala.

## Elenchi di indirizzi IP {#ip-address-lists}

Ogni voce consente o nega un indirizzo o una rete, come `203.0.113.0/24`. Se corrispondono più voci, vale la più specifica, quindi puoi consentire una rete e negare uno dei suoi indirizzi. Gli indirizzi che non corrispondono a nulla vengono respinti.

Se il server è dietro una CDN o un altro proxy, potrebbe vedere l'indirizzo del proxy invece di quello del visitatore. Verificalo prima di affidarti a un elenco di IP.

## Accesso temporaneo {#temporary-access}

Utenti, email, domini e indirizzi IP hanno tutti le stesse tre impostazioni:

| Impostazione | Descrizione |
|---|---|
| **Abilitato** | Disattivalo per sospendere l'accesso senza eliminare la voce. |
| **Valido dal** | L'accesso inizia in questo momento. Lascia vuoto per iniziare subito. |
| **Valido fino al** | L'accesso termina in questo momento. Lascia vuoto perché non scada mai. |

L'elenco mostra se ogni voce è attiva, programmata, scaduta o disabilitata. Perdere l'accesso chiude anche le sessioni aperte: l'App Gateway chiede un nuovo login alla richiesta successiva, e le sessioni del VPN Portal terminano entro circa un minuto.

> [!WARNING]
> Un indirizzo IP con l'azione **Nega** smette di bloccare quando è disabilitato o scaduto.
