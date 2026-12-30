---
title: Cluster
description: Esegui WireGuard su più server, gestiti da un unico pannello.
weight: 30
source_hash: 740e3b41dc55
---

# Cluster

Un cluster ha un **server primario**, che esegue il pannello, e uno o più **worker**. Gestisci tutto dal primario, e i worker ricevono da lì la configurazione.

## Scegliere una modalità {#choose-a-mode}

|  | Mirror | Distribuita |
|---|---|---|
| **Istanze** | Ogni server le esegue tutte | Ogni istanza gira su un solo server |
| **I peer si connettono a** | Qualsiasi server | Il server della loro istanza |
| **Adatta a** | Disponibilità, e server in più regioni | Sedi separate, o distribuzione del carico |

In modalità mirror, ogni server instrada solo verso i peer connessi a esso. Due peer su server diversi non si raggiungono attraverso la VPN, quindi la modalità distribuita è più adatta se ti servono percorsi fissi tra le sedi.

In modalità distribuita, le regole del firewall non possono essere legate a un'interfaccia specifica come `wg0`. Usa invece gli indirizzi o `wg+`.

## Configurare il cluster {#set-up-the-cluster}

### 1. Abilitalo sul server primario {#1-enable-it-on-the-primary-server}

Apri **Cluster**, vai alle impostazioni, scegli la modalità e attiva **Cluster abilitato**. La [cache di stato](../getting-started/environment-variables.md#status-cache) deve essere attiva, come lo è per impostazione predefinita.

### 2. Aggiungi un worker {#2-add-a-worker}

Aggiungi un worker e compila il modulo:

| Campo | Descrizione |
|---|---|
| **Nome** | Identifica il worker. |
| **Hostname** | L'indirizzo che i client usano per connettersi a questo worker. Viene scritto nella loro configurazione. |
| **Paese**, **Città** | Mostrati alle persone quando scelgono un server. |
| **Token** | Il segreto con cui il worker si identifica. Trattalo come una password. |
| **Blocco IP**, **Indirizzo IP** | Accetta il worker solo da quell'indirizzo. |

### 3. Avvia il worker {#3-start-the-worker}

Sull'altro server, con Docker installato:

1. Crea una directory e scarica uno dei file Compose:

   | File | Cosa esegue il worker |
   |---|---|
   | `cluster_node.yml` | WireGuard, firewall e DNS |
   | `cluster_node-gateway.yml` | Lo stesso, più l'App Gateway. Richiede le porte 80 e 443. |

   ```bash
   mkdir wireguard_worker && cd wireguard_worker
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/cluster_node.yml
   ```

2. Crea il file `.env`:

   ```env
   MASTER_SERVER_ADDRESS=https://vpn.example.com
   TOKEN=the-token-shown-in-the-panel
   TIMEZONE=America/New_York
   ```

3. Avvialo:

   ```bash
   docker compose up -d
   ```

Apri le porte UDP delle tue istanze anche su questo server. Entro un minuto o due, il worker risulta online e sincronizzato nel pannello.

> [!NOTE]
> Se il pannello è protetto dall'App Gateway, aggiungi una route pubblica per `/api`. I worker non possono passare da una pagina di login.

### 4. Dai ai client il server giusto {#4-give-clients-the-right-server}

Quando scarichi una configurazione o invii un invito in modalità mirror, scegli il server a cui deve connettersi il client. In modalità distribuita, scegli il **Server** di ogni istanza nel modulo dell'istanza: le configurazioni lo usano automaticamente.

## Pubblicare applicazioni sui worker {#publish-applications-on-workers}

I worker che usano `cluster_node-gateway.yml` possono pubblicare applicazioni dell'[App Gateway](../access/app-gateway.md). Selezionali nell'applicazione.

- Punta il dominio dell'applicazione al worker.
- Usa la validazione DNS o un certificato autofirmato. La validazione HTTP non è disponibile sui worker. Il server primario ottiene i certificati e li invia ai worker.

## Usare il primario solo come pannello {#use-the-primary-only-as-a-panel}

In modalità mirror, disattiva **Abilita WireGuard sul server primario** per lasciare la VPN ai worker. Il primario arresta le sue interfacce e non viene più proposto ai client.

## Controllare i worker {#check-the-workers}

L'elenco mostra se ogni worker è online e sincronizzato. Un worker è considerato offline dopo 10 minuti senza contatti. Aprine uno per vedere lo stato di ogni parte della sua configurazione e dei suoi servizi.

| Messaggio | Cosa fare |
|---|---|
| **Il worker non è abilitato** | Abilitalo nel pannello. |
| **Il cluster non è abilitato** | Attiva **Cluster abilitato**. |
| Il blocco IP è abilitato, ma l'indirizzo è diverso | Correggi l'**Indirizzo IP**, oppure disattiva **Blocco IP**. |
| **È necessario aggiornare il worker** | [Aggiorna il worker](#update-the-workers). |

Se il primario va offline, i worker continuano a funzionare con l'ultima configurazione ricevuta. Un worker che disabiliti spegne le sue interfacce.

## Aggiornare i worker {#update-the-workers}

Aggiorna prima il [server primario](../getting-started/upgrade-and-backup.md). Poi, su ogni worker:

```bash
docker compose pull
docker compose up -d
```

> [!WARNING]
> Un worker troppo vecchio per il server primario arresta le interfacce e le applicazioni pubblicate finché non lo aggiorni. Prevedi di aggiornare i worker subito dopo il primario.

## Passare da un file Compose all'altro {#switch-between-the-two-compose-files}

Scarica l'altro file al posto di `docker-compose.yml` ed esegui:

```bash
docker compose up -d --remove-orphans
```

## Rimuovere un worker {#remove-a-worker}

In modalità distribuita, sposta prima le sue istanze su un altro server. Poi arresta i container sul worker ed eliminalo dal pannello.
