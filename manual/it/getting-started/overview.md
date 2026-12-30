---
title: Panoramica
description: Le parti di WireGuard WebAdmin e come lavorano insieme.
weight: 10
source_hash: 1ed26aacdee4
---

# Panoramica

## Concetti principali {#main-concepts}

- **Istanza**: un'interfaccia WireGuard sul server, come `wg0`. Ogni istanza ha la propria porta, le proprie chiavi e la propria rete privata.
- **Peer**: un dispositivo o server remoto che appartiene a un'istanza. Un peer ha le proprie chiavi e un indirizzo nella rete dell'istanza.
- **Gatekeeper**: gestisce gli utenti di VPN Portal e App Gateway, e il modo in cui accedono: password, codici di autenticazione, provider OpenID Connect o codici via email.
- **App Gateway**: un reverse proxy che pubblica applicazioni web in HTTPS e può richiedere prima un login di Gatekeeper.
- **VPN Portal**: una pagina in cui le persone accedono con un account Gatekeeper e gestiscono il proprio accesso alla VPN.
- **Utenti del pannello**: gli account che gestiscono WireGuard WebAdmin. Sono separati dagli utenti di Gatekeeper: un utente del pannello non può accedere al VPN Portal, e un utente di Gatekeeper non può aprire il pannello.

## Quale funzionalità di accesso usare? {#which-access-feature-should-i-use}

| Funzionalità | Ideale per | Chi crea il peer |
|---|---|---|
| Download o codice QR | I tuoi dispositivi | Tu |
| [Invito VPN](../access/vpn-invite.md) | Inviare una configurazione a una persona | Tu |
| [VPN Portal](../access/vpn-portal.md) | Team, accesso temporaneo e accesso che richiede un login periodico | L'utente, entro le regole che imposti |
| [App Gateway](../access/app-gateway.md) | Applicazioni web che le persone aprono nel browser, senza VPN | Nessuno: non serve alcun peer |

### Il ruolo di Gatekeeper {#where-gatekeeper-fits-in}

VPN Portal e App Gateway non hanno utenti propri. Entrambi si affidano a [Gatekeeper](../access/gatekeeper.md), dove gestisci account, gruppi e metodi di accesso in un unico posto:

|  | Gatekeeper | VPN Portal | App Gateway |
|---|---|---|---|
| **Decide** | Chi sono le persone e come accedono | Chi ottiene l'accesso alla VPN, per quanto tempo e su quanti dispositivi | Chi può aprire ogni applicazione |
| **Tu crei** | Utenti, gruppi, email e domini consentiti, metodi di autenticazione | Profili | Applicazioni e policy di accesso |

Lo stesso account può funzionare in entrambi. Per esempio, chi è nel gruppo *Supporto* può usare la VPN e aprire il wiki interno con la stessa password. Quando disabiliti quell'account in Gatekeeper, perde l'accesso a entrambi.

Configura Gatekeeper prima di creare un profilo del VPN Portal o di proteggere un'applicazione. Le applicazioni pubbliche non ne hanno bisogno.

## Container {#containers}

| Container | Ruolo |
|---|---|
| `wireguard-webadmin` | Il pannello, le interfacce WireGuard e il firewall |
| `wireguard-webadmin-cron` | Esegue le attività programmate, come le pianificazioni dei peer e la fine delle sessioni del VPN Portal |
| `wireguard-webadmin-rrdtool` | Registra lo storico del traffico |
| `wireguard-webadmin-dns` | Risponde alle query DNS dei client VPN |
| `wireguard-webadmin-caddy` | Gestisce HTTPS e l'App Gateway |
| `wireguard-webadmin-auth-gateway` | Mostra la pagina di login delle applicazioni protette e controlla l'accesso |

Gli ultimi due fanno parte solo del file Compose che include Caddy.

## Applicazione delle modifiche {#applying-changes}

Per impostazione predefinita, la maggior parte delle modifiche ha effetto appena le salvi. Quando qualcosa deve ancora essere applicato, il pannello mostra un avviso con il pulsante per farlo.

Le modifiche alle istanze e al firewall sono l'eccezione. Mostrano l'avviso **Aggiornamento richiesto**, con due opzioni:

- **Aggiorna e ricarica il servizio** aggiorna i peer e mantiene attive le connessioni in corso.
- **Aggiorna e riavvia il servizio** arresta e avvia le interfacce. Usalo per una nuova istanza, un nuovo indirizzo o modifiche al firewall. I client connessi vengono interrotti per un momento.

Per controllare e applicare tu stesso ogni modifica, imposta [`DISABLE_AUTO_APPLY`](environment-variables.md#applying-changes) su `true`.
