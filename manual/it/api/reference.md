---
title: Riferimento dell'API
description: Tutti gli endpoint e i metodi, con campi, esempi e risposte.
weight: 20
source_hash: b72e02b97441
---

# Riferimento dell'API

Tutti i percorsi iniziano con `/api/v2/` e terminano con una barra. Vedi la [panoramica](overview.md) per le chiavi e i codici di errore. Il pannello ha anche un riferimento sempre allineato alla tua versione, in `/manage_api/v2/docs/`.

## Tutti gli endpoint {#all-endpoints}

| Endpoint | Metodi | Cosa fa |
|---|---|---|
| [`peer_list`](#peer_list) | `GET` `POST` | Elenca i peer di un'istanza |
| [`peer_detail`](#peer_detail) | `GET` `POST` | Mostra un peer, con le sue chiavi e route |
| [`manage_peer`](#manage_peer) | `POST` `PUT` `DELETE` | Crea, modifica ed elimina peer |
| [`peer_invite`](#peer_invite) | `POST` | Crea un invito VPN e può inviarlo via email |
| [`peer_traffic`](#peer_traffic) | `GET` `POST` | Mostra quanto ha scaricato e caricato un peer |
| [`wireguard_status`](#wireguard_status) | `GET` `POST` | Mostra lo stato in tempo reale di interfacce e peer |
| [`manage_dns_record`](#manage_dns_record) | `POST` `PUT` `DELETE` | Crea, modifica ed elimina record DNS |
| [`manage_gatekeeper/options`](#manage_gatekeeperoptions) | `GET` | Elenca i metodi di autenticazione e i gruppi |
| [`manage_gatekeeper/user`](#manage_gatekeeperuser) | `GET` `POST` `PUT` `DELETE` | Gestisce gli utenti con password |
| [`manage_gatekeeper/email`](#manage_gatekeeperemail) | `GET` `POST` `PUT` `DELETE` | Gestisce gli indirizzi email consentiti |
| [`manage_gatekeeper/domain`](#manage_gatekeeperdomain) | `GET` `POST` `PUT` `DELETE` | Gestisce i domini consentiti |
| [`manage_gatekeeper/ip`](#manage_gatekeeperip) | `GET` `POST` `PUT` `DELETE` | Gestisce gli elenchi di indirizzi IP |
| [`manage_cluster/status`](#manage_clusterstatus) | `GET` `POST` | Mostra lo stato del cluster |
| [`manage_cluster/manage_status`](#manage_clustermanage_status) | `PUT` `POST` | Abilita e disabilita i worker |

## Convenzioni {#conventions}

- Con `GET`, invia i campi come parametri della query. Con gli altri metodi, inviali come JSON.
- Quando un endpoint accetta sia `GET` sia `POST` per leggere dati, fanno la stessa cosa.
- Le istanze si scrivono `wg0`, `wg1` e così via.
- Le date usano il formato ISO 8601, come `2026-01-31T18:00:00-03:00`. Senza offset, seguono il fuso orario del server.
- Quando un peer si seleziona con `peer_uuid` o `peer_public_key`, invia solo uno dei due.

## Peer {#peers}

### peer_list

`GET` o `POST`. Elenca i peer di un'istanza.

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `instance` | string | Sì | Istanza, come `wg0`. |

```bash
curl "https://vpn.example.com/api/v2/peer_list/?instance=wg0" \
  -H "token: YOUR_API_KEY"
```

Risposta (`200`):

```json
{
  "status": "success",
  "instance": "wg0",
  "peers": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "name": "Maria laptop",
      "public_key": "...",
      "suspended": false,
      "suspend_reason": "",
      "disabled_by_schedule": false,
      "disabled_by_session": false,
      "main_addresses": ["10.188.0.15"],
      "endpoint": "",
      "speed_profile_uuid": ""
    }
  ]
}
```

Un peer può connettersi solo quando `suspended`, `disabled_by_schedule` e `disabled_by_session` sono tutti `false`.

### peer_detail

`GET` o `POST`. Restituisce tutto su un peer.

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `instance` | string | Sì | Istanza, come `wg0`. |
| `peer_uuid` o `peer_public_key` | string | Sì | Seleziona il peer. |

```bash
curl "https://vpn.example.com/api/v2/peer_detail/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" \
  -H "token: YOUR_API_KEY"
```

Risposta (`200`):

```json
{
  "status": "success",
  "peer": {
    "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
    "name": "Maria laptop",
    "public_key": "...",
    "pre_shared_key": "...",
    "private_key": "...",
    "persistent_keepalive": 25,
    "routing_template_uuid": "...",
    "suspended": false,
    "suspend_reason": "",
    "disabled_by_schedule": false,
    "disabled_by_session": false,
    "enabled": true,
    "main_addresses": ["10.188.0.15"],
    "announced_networks": [],
    "client_routes": ["192.168.50.0/24"],
    "endpoint": "",
    "active_worker_uuid": "",
    "speed_profile_uuid": "",
    "instance": "wg0",
    "instance_uuid": "..."
  }
}
```

> [!WARNING]
> La risposta contiene la chiave privata del peer. Non scriverla nei log.

### manage_peer

Crea (`POST`), modifica (`PUT`) ed elimina (`DELETE`) peer.

**POST: creare un peer**

Solo `instance` è obbligatorio. Le chiavi, l'indirizzo e i valori predefiniti dell'istanza vengono compilati per te.

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `instance` | string | Sì | Istanza, come `wg0`. |
| `name` | string | No | Fino a 100 caratteri. |
| `allowed_ip` | string | No | Indirizzo principale. Se omesso, il peer riceve il prossimo libero. |
| `announced_networks` | list | No | Reti dietro il peer, come `["192.168.50.0/24"]`. Sostituisce l'elenco attuale. |
| `client_routes` | list | No | Route del client. Sostituisce l'elenco attuale. Rifiutato se il template di routing ha **Consenti route personalizzate dei peer** attivo. |
| `routing_template_uuid` | string | No | [Template di routing](../vpn/routing-templates.md) della stessa istanza. |
| `speed_profile_uuid` | string | No | [Profilo di velocità](../vpn/speed-profiles.md). `null` significa nessun limite. |
| `public_key`, `private_key`, `pre_shared_key` | string | No | Chiavi del peer. |
| `persistent_keepalive` | integer | No | In secondi. |
| `endpoint` | string | No | Indirizzo di un [server remoto](../vpn/remote-servers.md), nel formato `host:port`. |
| `active_worker_uuid` | string | No | Worker che si connette all'endpoint, in modalità mirror. `null` indica il server primario. |
| `skip_reload` | boolean | No | Salva senza applicare. Vedi [Molte modifiche in una volta](overview.md#many-changes-at-once). |

Se invii una tua `public_key`, invia anche la `private_key` corrispondente. Altrimenti la configurazione del peer viene creata con una chiave privata che non corrisponde.

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

Risposta (`201`):

```json
{
  "status": "success",
  "message": "Peer created successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "public_key": "...",
  "main_addresses": ["10.188.0.15"],
  "reload": {"success": true, "message": "..."}
}
```

**PUT: modificare un peer**

Cambiano solo i campi che invii. L'indirizzo principale non può essere modificato qui.

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `instance` | string | Sì | Istanza, come `wg0`. |
| `peer_uuid` o `peer_public_key` | string | Sì | Seleziona il peer. |
| `name` | string | No | Una stringa vuota lo cancella. |
| `suspended` | boolean | No | `true` sospende il peer, e `false` lo riattiva. |
| `suspend_reason` | string | No | Mostrato nella pagina del peer. |
| `announced_networks` | list | No | Reti dietro il peer, come `["192.168.50.0/24"]`. Sostituisce l'elenco attuale. |
| `client_routes` | list | No | Route del client. Sostituisce l'elenco attuale. Rifiutato se il template di routing ha **Consenti route personalizzate dei peer** attivo. |
| `routing_template_uuid` | string | No | [Template di routing](../vpn/routing-templates.md) della stessa istanza. |
| `speed_profile_uuid` | string | No | [Profilo di velocità](../vpn/speed-profiles.md). `null` significa nessun limite. |
| `public_key`, `private_key`, `pre_shared_key` | string | No | Chiavi del peer. |
| `persistent_keepalive` | integer | No | In secondi. |
| `endpoint` | string | No | Indirizzo di un [server remoto](../vpn/remote-servers.md), nel formato `host:port`. |
| `active_worker_uuid` | string | No | Worker che si connette all'endpoint, in modalità mirror. `null` indica il server primario. |
| `skip_reload` | boolean | No | Salva senza applicare. Vedi [Molte modifiche in una volta](overview.md#many-changes-at-once). |

Un `endpoint` vuoto fa tornare il peer un peer normale.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "suspended": true, "suspend_reason": "On leave"}'
```

Risposta (`200`):

```json
{
  "status": "success",
  "message": "Peer updated successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "public_key": "...",
  "main_addresses": ["10.188.0.15"],
  "reload": {"success": true, "message": "..."}
}
```

**DELETE: eliminare un peer**

Elimina anche il suo storico del traffico. Sospendi il peer se vuoi conservarlo.

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `instance` | string | Sì | Istanza, come `wg0`. |
| `peer_uuid` o `peer_public_key` | string | Sì | Seleziona il peer. |
| `skip_reload` | boolean | No | Salva senza applicare. Vedi [Molte modifiche in una volta](overview.md#many-changes-at-once). |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Risposta (`200`):

```json
{
  "status": "success",
  "message": "Peer deleted successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "reload": {"success": true, "message": "..."}
}
```

> [!NOTE]
> La modifica viene salvata anche se non è stato possibile aggiornare l'interfaccia. Controlla `reload.success` nella risposta: quando è `false`, `reload.message` indica il motivo.

### peer_invite

`POST`. Crea un [invito VPN](../access/vpn-invite.md) per un peer. Se il peer ne ha già uno, viene rinnovato.

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `instance` | string | Sì | Istanza, come `wg0`. |
| `peer_uuid` o `peer_public_key` | string | Sì | Seleziona il peer. |
| `email` | string | No | Invia l'invito a questo indirizzo. **Email abilitata** deve essere attivo nelle impostazioni dell'invito VPN. |

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "email": "maria@example.com"}'
```

Risposta (`200`):

```json
{
  "status": "success",
  "message": "Invite created. Email sent to maria@example.com.",
  "invite_data": {
    "url": "https://vpn.example.com/invite/?token=...",
    "password": "...",
    "expiration": "...",
    "email_subject": "...",
    "email_body": "...",
    "whatsapp_body": "...",
    "text_body": "...",
    "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
  }
}
```

Il messaggio inviato via email non contiene la password. Inviala attraverso un altro canale. I peer con un endpoint non hanno inviti.

### peer_traffic

`GET` o `POST`. Restituisce il traffico di un peer in un periodo, in byte.

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `instance` | string | Sì | Istanza, come `wg0`. |
| `peer_uuid` o `peer_public_key` | string | Sì | Seleziona il peer. |
| `start` | string | Sì | Una data, oppure data e ora. |
| `end` | string | No | Se omesso, il periodo termina adesso. |

```bash
curl "https://vpn.example.com/api/v2/peer_traffic/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx&start=2026-11-01&end=2026-11-15" \
  -H "token: YOUR_API_KEY"
```

Risposta (`200`):

```json
{
  "status": "success",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "instance": "wg0",
  "start": "2026-11-01T00:00:00-03:00",
  "end": "2026-11-15T00:00:00-03:00",
  "download_bytes": 123456789,
  "upload_bytes": 9876543,
  "resolution_seconds": 300
}
```

`start` ed `end` nella risposta sono i limiti effettivamente usati. Possono differire un po' dalla richiesta, perché lo [storico più vecchio](../vpn/traffic-history.md#how-long-it-is-kept) è meno dettagliato. La risposta contiene un `warning` quando la risoluzione supera i 5 minuti o una parte del periodo non ha dati.

In una query string, scrivi il `+` dell'offset del fuso orario come `%2B`.

### wireguard_status

`GET` o `POST`, senza campi. Restituisce lo stato in tempo reale di ogni interfaccia, con i peer identificati dalla chiave pubblica.

```bash
curl https://vpn.example.com/api/v2/wireguard_status/ \
  -H "token: YOUR_API_KEY"
```

Risposta (`200`):

```json
{
  "status": "success",
  "message": "WireGuard status retrieved from cache",
  "wg0": {
    "PEER_PUBLIC_KEY": {
      "allowed-ips": ["10.188.0.15/32"],
      "latest-handshakes": "1767112200",
      "transfer": {"tx": 123456789, "rx": 9876543},
      "endpoints": "203.0.113.10:51820"
    }
  },
  "cache_information": {
    "cache_enabled": true,
    "cache_hit": true,
    "created": "2026-12-30T12:00:00+00:00"
  }
}
```

- `latest-handshakes` è un timestamp Unix, e `0` significa che il peer non si è mai connesso.
- `transfer` è in byte, visto dal server: `tx` è quanto ha scaricato il peer, e `rx` quanto ha caricato. I contatori tornano a zero quando l'interfaccia si riavvia, quindi usa [`peer_traffic`](#peer_traffic) per i totali.
- In un cluster, `source_name`, `source_label` e `source_uuid` identificano il server a cui il peer si è connesso per ultimo.
- Con la cache di stato attiva, i dati possono essere vecchi quanto l'[intervallo di aggiornamento](../getting-started/environment-variables.md#status-cache).

## DNS

### manage_dns_record

Crea (`POST`), modifica (`PUT`) ed elimina (`DELETE`) [host statici](../network/dns.md#static-hosts), identificati dal loro hostname.

**POST: creare un record**

Rifiutato se l'hostname esiste già.

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `hostname` | string | Sì | Accetta caratteri jolly, come `*.example.com`. |
| `ip_address` | string | Sì | Indirizzo IPv4. |
| `skip_reload` | boolean | No | Salva senza applicare. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.20"}'
```

Risposta (`201`):

```json
{
  "status": "success",
  "message": "DNS record created successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.20",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**PUT: modificare un record**

Restituisce `404` se l'hostname non esiste, a meno che tu non invii `create_if_missing`.

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `hostname` | string | Sì | Accetta caratteri jolly, come `*.example.com`. |
| `ip_address` | string | Sì | Indirizzo IPv4. |
| `create_if_missing` | boolean | No | Crea il record se non esiste. |
| `skip_reload` | boolean | No | Salva senza applicare. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.21", "create_if_missing": true}'
```

Risposta (`200`):

```json
{
  "status": "success",
  "message": "DNS record updated successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.21",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**DELETE: eliminare un record**

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `hostname` | string | Sì | Accetta caratteri jolly, come `*.example.com`. |
| `skip_reload` | boolean | No | Salva senza applicare. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com"}'
```

Risposta (`200`):

```json
{
  "status": "success",
  "message": "DNS record deleted successfully.",
  "hostname": "intranet.example.com",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

## Gatekeeper

Questi endpoint richiedono una chiave con **Gestisci Gatekeeper**. Gestiscono le persone e gli indirizzi che possono [accedere](../access/gatekeeper.md) al VPN Portal e all'App Gateway. I metodi di autenticazione e i gruppi si creano nel pannello.

Funzionano tutti allo stesso modo:

- `GET` elenca tutto, o solo ciò che corrisponde ai filtri inviati.
- `PUT` modifica solo i campi inviati.
- `DELETE` restituisce le voci eliminate.

Utenti, email, domini e indirizzi IP condividono questi campi facoltativi, in `POST` e `PUT`:

| Campo | Tipo | Descrizione |
|---|---|---|
| `enabled` | boolean | Le nuove voci sono abilitate per impostazione predefinita. |
| `valid_from` | string | Data in cui inizia l'accesso. `null` inizia subito. |
| `valid_to` | string | Data in cui termina l'accesso. `null` non scade mai. |

`POST`, `PUT` e `DELETE` accettano anche `apply` (boolean). Serve solo quando l'[applicazione automatica](../getting-started/environment-variables.md#applying-changes) è disattivata: `true` invia subito la modifica all'App Gateway, insieme a tutte le sue altre modifiche in sospeso. Il VPN Portal usa sempre subito le modifiche.

Nelle risposte, `access_status` vale `active`, `scheduled`, `expired` o `disabled`, e `gateway` indica se la modifica è stata applicata all'App Gateway.

### manage_gatekeeper/options

`GET`, senza campi. Elenca i metodi di autenticazione e i gruppi, con gli UUID usati dagli altri endpoint.

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Risposta (`200`):

```json
{
  "status": "success",
  "auth_methods": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "name": "google",
      "display_name": "Google",
      "auth_type": "oidc"
    }
  ],
  "groups": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "name": "support",
      "display_name": "Support"
    }
  ]
}
```

`auth_type` vale `local_password`, `totp`, `oidc`, `email_code` o `ip_address`.

### manage_gatekeeper/user

Utenti che accedono con una [password locale](../access/gatekeeper.md#local-passwords). Le password e i segreti TOTP non vengono mai restituiti.

**GET: elencare gli utenti**

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `uuid` | string | No | Solo questo utente. |
| `username` | string | No | Solo questo utente. |
| `group` | string | No | UUID di un gruppo. Solo i suoi membri. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/user/?username=maria" \
  -H "token: YOUR_API_KEY"
```

Risposta (`200`):

```json
{
  "status": "success",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST: creare un utente**

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `username` | string | Sì | Non può essere modificato in seguito. |
| `password` | string | Sì | Almeno 8 caratteri, con una lettera maiuscola, una minuscola e un numero. |
| `groups` | list | Sì | UUID dei gruppi. Con un elenco vuoto, l'utente non può accedere da nessuna parte. |
| `email` | string | No | Solo come riferimento. Non permette all'utente di accedere con OIDC o con il codice via email. |
| `totp_secret` | string | No | Base32, con almeno 26 caratteri. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "password": "<PASSWORD>", "groups": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Risposta (`201`):

```json
{
  "status": "success",
  "message": "User created successfully.",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT: modificare un utente**

Cambiare la password o il segreto TOTP termina le sessioni aperte dell'utente.

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `uuid` o `username` | string | Sì | Seleziona l'utente. |
| `password` | string | No | Nuova password. |
| `groups` | list | No | Sostituisce l'elenco attuale. |
| `email` | string | No | Solo come riferimento. Non permette all'utente di accedere con OIDC o con il codice via email. |
| `totp_secret` | string | No | Una stringa vuota lo rimuove. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "enabled": false}'
```

Risposta (`200`):

```json
{
  "status": "success",
  "message": "User updated successfully.",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": false,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE: eliminare un utente**

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `uuid` o `username` | string | Sì | Seleziona l'utente. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria"}'
```

Risposta (`200`):

```json
{
  "status": "success",
  "message": "User deleted successfully.",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

### manage_gatekeeper/email

Indirizzi email che possono accedere con OIDC o con il codice via email.

Ogni metodo di autenticazione ha una propria voce. Se invii due metodi, `POST` crea due voci, mentre `PUT` e `DELETE` agiscono su entrambe. Se uno dei metodi non ha l'email, non cambia nulla e la risposta è `404`.

**GET: elencare le email**

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `uuid` | string | No | Solo questa voce. |
| `email` | string | No | Solo le voci di questa email. |
| `auth_method` | string | No | UUID di un metodo. Solo le sue voci. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/email/?email=maria@example.com" \
  -H "token: YOUR_API_KEY"
```

Risposta (`200`):

```json
{
  "status": "success",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST: consentire un'email**

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `email` | string | Sì | Non può essere modificato in seguito. |
| `auth_methods` | list | Sì | UUID di metodi OIDC o codice via email. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Risposta (`201`):

```json
{
  "status": "success",
  "message": "Email created successfully.",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT: modificare un'email**

Modifica solo `enabled`, `valid_from` e `valid_to`.

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `email` e `auth_methods` | string, list | Sì | Selezionano le voci. |
| `uuid` | string | No | Seleziona una singola voce. Usalo al posto di `email` e `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Risposta (`200`):

```json
{
  "status": "success",
  "message": "Email updated successfully.",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": false,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE: rimuovere un'email**

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `email` e `auth_methods` | string, list | Sì | Selezionano le voci. |
| `uuid` | string | No | Seleziona una singola voce. Usalo al posto di `email` e `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Risposta (`200`):

```json
{
  "status": "success",
  "message": "Email deleted successfully.",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

La risposta contiene un `warning` se il metodo consente qualsiasi account del provider, perché in quel caso l'elenco non viene usato.

### manage_gatekeeper/domain

Domini i cui indirizzi possono tutti accedere con OIDC o con il codice via email. I sottodomini non sono inclusi.

Ogni metodo di autenticazione ha una propria voce. Se invii due metodi, `POST` crea due voci, mentre `PUT` e `DELETE` agiscono su entrambe. Se uno dei metodi non ha il dominio, non cambia nulla e la risposta è `404`.

**GET: elencare i domini**

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `uuid` | string | No | Solo questa voce. |
| `domain` | string | No | Solo le voci di questo dominio. |
| `auth_method` | string | No | UUID di un metodo. Solo le sue voci. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/domain/?domain=example.com" \
  -H "token: YOUR_API_KEY"
```

Risposta (`200`):

```json
{
  "status": "success",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST: consentire un dominio**

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `domain` | string | Sì | Non può essere modificato in seguito. |
| `auth_methods` | list | Sì | UUID di metodi OIDC o codice via email. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Risposta (`201`):

```json
{
  "status": "success",
  "message": "Domain created successfully.",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT: modificare un dominio**

Modifica solo `enabled`, `valid_from` e `valid_to`.

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `domain` e `auth_methods` | string, list | Sì | Selezionano le voci. |
| `uuid` | string | No | Seleziona una singola voce. Usalo al posto di `domain` e `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Risposta (`200`):

```json
{
  "status": "success",
  "message": "Domain updated successfully.",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": false,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE: rimuovere un dominio**

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `domain` e `auth_methods` | string, list | Sì | Selezionano le voci. |
| `uuid` | string | No | Seleziona una singola voce. Usalo al posto di `domain` e `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Risposta (`200`):

```json
{
  "status": "success",
  "message": "Domain deleted successfully.",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

La risposta contiene un `warning` se il metodo consente qualsiasi account del provider, perché in quel caso l'elenco non viene usato.

### manage_gatekeeper/ip

Voci di un [elenco di indirizzi IP](../access/gatekeeper.md#ip-address-lists).

**GET: elencare gli indirizzi**

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `uuid` | string | No | Solo questa voce. |
| `address` | string | No | Solo le voci di questo indirizzo. |
| `auth_method` | string | No | UUID di un elenco. Solo le sue voci. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/ip/?address=203.0.113.0" \
  -H "token: YOUR_API_KEY"
```

Risposta (`200`):

```json
{
  "status": "success",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": null,
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST: aggiungere un indirizzo**

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `address` | string | Sì | IPv4 o IPv6. Non può essere modificato in seguito. |
| `auth_method` | string | Sì | UUID dell'elenco di indirizzi IP. |
| `action` | string | Sì | `allow` o `deny`. |
| `prefix_length` | integer | No | Dimensione della rete, come `24`. Omettilo per un singolo indirizzo. |
| `description` | string | No | Solo come riferimento. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"address": "203.0.113.0", "prefix_length": 24, "auth_method": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "action": "allow", "description": "Main office"}'
```

Risposta (`201`):

```json
{
  "status": "success",
  "message": "IP address created successfully.",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": null,
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT: modificare un indirizzo**

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `address` e `auth_method` | string | Sì | Selezionano la voce. |
| `prefix_length` | integer | Per le reti | Deve corrispondere alla voce. |
| `uuid` | string | No | Seleziona la voce. Usalo al posto dei campi sopra. |
| `action` | string | No | `allow` o `deny`. |
| `description` | string | No | Solo come riferimento. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "enabled": false}'
```

Risposta (`200`):

```json
{
  "status": "success",
  "message": "IP address updated successfully.",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": false,
      "valid_from": null,
      "valid_to": null,
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE: rimuovere un indirizzo**

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `address` e `auth_method` | string | Sì | Selezionano la voce. |
| `prefix_length` | integer | Per le reti | Deve corrispondere alla voce. |
| `uuid` | string | No | Seleziona la voce. Usalo al posto dei campi sopra. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Risposta (`200`):

```json
{
  "status": "success",
  "message": "IP address deleted successfully.",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": null,
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

## Cluster

Questi endpoint richiedono una chiave con **Gestisci cluster**.

### manage_cluster/status

`GET` o `POST`, senza campi. Restituisce lo stato del cluster e di ogni worker.

```bash
curl https://vpn.example.com/api/v2/manage_cluster/status/ \
  -H "token: YOUR_API_KEY"
```

Risposta (`200`):

```json
{
  "status": "success",
  "cluster": {
    "enabled": true,
    "mode": "mirror",
    "primary_wireguard": true,
    "primary_running_interfaces": ["wg0"]
  },
  "workers": {
    "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": {
      "name": "node-a",
      "enabled": true,
      "online": true,
      "last_seen": "2026-12-30T12:00:00+00:00",
      "worker_version": 20,
      "error_status": "",
      "sync_state": "synced"
    }
  }
}
```

### manage_cluster/manage_status

`PUT` o `POST`. Abilita o disabilita i worker e WireGuard sul server primario, in un'unica richiesta. Tutto viene controllato prima di qualsiasi modifica.

| Campo | Tipo | Obbligatorio | Descrizione |
|---|---|---|---|
| `workers` | object | No | UUID di ogni worker, con `true` o `false`. |
| `primary_wireguard` | boolean | No | Attiva o disattiva WireGuard sul server primario. Può essere disattivato solo in modalità mirror. |
| `skip_reload` | boolean | No | Salva senza avviare o arrestare le interfacce del server primario. |

Invia almeno uno tra `workers` e `primary_wireguard`.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_cluster/manage_status/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"workers": {"xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": false}}'
```

Risposta (`200`):

```json
{
  "status": "success",
  "message": "Cluster updated successfully.",
  "apply": {
    "success": true,
    "message": "Workers apply the changes on their next synchronization."
  },
  "workers": {
    "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": {"name": "node-a", "enabled": false, "changed": true}
  }
}
```

I worker si sincronizzano circa una volta al minuto. Se disattivi il server primario, assicurati prima che un worker sia online.

## API precedente {#legacy-api}

Esiste ancora un'API più vecchia, di sola lettura, per le integrazioni che già la usano. Per qualsiasi cosa nuova, preferisci gli endpoint sopra.

È disattivata per impostazione predefinita. Per attivarla, crea il file `api_key` con un UUID casuale nel volume `wireguard`:

```bash
docker exec wireguard-webadmin sh -c 'python -c "import uuid; print(uuid.uuid4())" > /etc/wireguard/api_key && cat /etc/wireguard/api_key'
```

La chiave va nell'indirizzo e dà accesso a tutte le istanze. Tutti questi usano `GET`:

| Indirizzo | Cosa restituisce |
|---|---|
| `/api/instance_info/?key=KEY` | Impostazioni delle istanze, come porta, indirizzo e DNS |
| `/api/peer_list/?key=KEY` | Peer di ogni istanza, con i loro indirizzi e l'ultimo handshake |
| `/api/wireguard_status/?key=KEY` | Stato in tempo reale, come in [`wireguard_status`](#wireguard_status) |

I primi due accettano `instance=wg0` per restituire una sola istanza.

> [!WARNING]
> Le chiavi negli indirizzi finiscono nei log di server e proxy. Elimina il file per disattivare questa API.
