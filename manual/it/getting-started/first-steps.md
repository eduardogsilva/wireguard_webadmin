---
title: Primi passi
description: Crea un'istanza, aggiungi un peer e connetti un dispositivo.
weight: 30
source_hash: 2c185d1f8b91
---

# Primi passi

Questa guida ti porta da un pannello vuoto a un telefono o portatile connesso.

## 1. Crea un'istanza {#1-create-an-instance}

1. Vai in **WireGuard** e fai clic su **Crea istanza**.
2. Controlla **Indirizzo pubblico**. È l'indirizzo a cui si connettono i client, quindi deve essere un dominio o un indirizzo IP raggiungibile da Internet, come `vpn.example.com`.
3. Mantieni i valori suggeriti per il resto. Avrai la porta `51820` e la rete `10.188.0.0/24`, con il server su `10.188.0.1`.
4. Salva, poi fai clic su **Aggiorna e riavvia il servizio** nell'avviso in alto.

L'istanza ora compare nella pagina **Stato**.

## 2. Aggiungi un peer {#2-add-a-peer}

1. Vai in **Peer** e fai clic su **Crea peer**.
2. Il peer viene creato subito, con le chiavi e il prossimo indirizzo libero. Assegnagli un nome riconoscibile, come *Telefono di Maria*.

## 3. Connetti il dispositivo {#3-connect-the-device}

Installa l'[app WireGuard](https://www.wireguard.com/install/) sul dispositivo, poi apri il peer nel pannello:

- **Su un telefono**, mostra il codice QR e scansionalo dall'app WireGuard.
- **Su un computer**, scarica il file di configurazione e importalo nell'app.

Attiva il tunnel. Dopo qualche secondo, l'elenco dei peer mostra un **Ultimo handshake** recente.

> [!NOTE]
> Il file di configurazione contiene la chiave privata del dispositivo. Chi lo possiede può connettersi come quel dispositivo, quindi condividilo attraverso un canale sicuro o usa un [invito VPN](../access/vpn-invite.md).

## 4. Verifica la connessione {#4-check-the-connection}

Con il tunnel attivo, apri un sito qualsiasi. Per impostazione predefinita, tutto il traffico del dispositivo passa dalla VPN ed esce su Internet dal tuo server, e alle query DNS risponde il servizio DNS integrato.

Se si connette ma le pagine non si aprono, vedi [Risoluzione dei problemi](../troubleshooting/common-problems.md#the-client-connects-but-has-no-internet-access).

## E adesso? {#what-next}

- Invia solo parte del traffico attraverso la VPN con i [Template di routing](../vpn/routing-templates.md).
- Blocca pubblicità e malware con gli [elenchi di filtri DNS](../network/dns.md#filter-lists).
- Lascia che le persone gestiscano il proprio accesso con il [VPN Portal](../access/vpn-portal.md).
- Configura i [backup](upgrade-and-backup.md#back-up).
