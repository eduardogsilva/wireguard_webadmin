---
title: Email
description: Collega un server SMTP per inviare inviti e codici di accesso.
weight: 20
source_hash: 112a5c2588b3
---

# Email

WireGuard WebAdmin invia le email attraverso il tuo server SMTP. Si usa per:

- gli [inviti VPN](../access/vpn-invite.md) inviati via email;
- gli accessi con **Codice via email**, in App Gateway e VPN Portal.

## Configurazione iniziale {#set-it-up}

Gli amministratori trovano queste impostazioni in **Email**.

| Campo | Descrizione |
|---|---|
| **Host**, **Porta** | L'indirizzo del server SMTP. La porta 587 è comune con TLS, e la 465 con SSL. |
| **Crittografia** | TLS, SSL o nessuna. |
| **Nome utente**, **Password** | L'account che invia i messaggi. |
| **Indirizzo mittente** | Il mittente che vedono le persone. Molti provider richiedono che corrisponda all'account. |
| **Abilitato** | Attiva l'invio delle email. |

Per provare le impostazioni, inviati un [invito VPN](../access/vpn-invite.md).

> [!IMPORTANT]
> Usa un account dedicato, con una password per le app se il tuo provider le offre. Per il codice via email, l'App Gateway conserva una copia della password, anche sui worker del cluster che pubblicano applicazioni.

## I messaggi non vengono inviati {#messages-are-not-sent}

- Molti provider cloud bloccano le porte SMTP in uscita, spesso la 25 e a volte la 465 e la 587. Chiedi di aprire la porta, oppure usa un'alternativa offerta dal tuo servizio email, come la 2525.
- Se la connessione funziona ma i messaggi non arrivano, controlla la cartella dello spam e i record SPF e DKIM del tuo dominio.
