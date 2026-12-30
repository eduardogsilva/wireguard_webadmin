---
title: API-referentie
description: Alle endpoints en methoden, met velden, voorbeelden en antwoorden.
weight: 20
source_hash: b72e02b97441
---

# API-referentie

Alle paden beginnen met `/api/v2/` en eindigen op een schuine streep. Zie het [overzicht](overview.md) voor sleutels en foutcodes. Het paneel heeft ook een referentie die altijd bij jouw versie past, op `/manage_api/v2/docs/`.

## Alle endpoints {#all-endpoints}

| Endpoint | Methoden | Wat hij doet |
|---|---|---|
| [`peer_list`](#peer_list) | `GET` `POST` | Toont de peers van een instantie |
| [`peer_detail`](#peer_detail) | `GET` `POST` | Toont een peer, met zijn sleutels en routes |
| [`manage_peer`](#manage_peer) | `POST` `PUT` `DELETE` | Maakt, wijzigt en verwijdert peers |
| [`peer_invite`](#peer_invite) | `POST` | Maakt een VPN-uitnodiging en kan die per e-mail versturen |
| [`peer_traffic`](#peer_traffic) | `GET` `POST` | Toont hoeveel een peer heeft gedownload en geüpload |
| [`wireguard_status`](#wireguard_status) | `GET` `POST` | Toont de live status van interfaces en peers |
| [`manage_dns_record`](#manage_dns_record) | `POST` `PUT` `DELETE` | Maakt, wijzigt en verwijdert DNS-records |
| [`manage_gatekeeper/options`](#manage_gatekeeperoptions) | `GET` | Toont authenticatiemethoden en groepen |
| [`manage_gatekeeper/user`](#manage_gatekeeperuser) | `GET` `POST` `PUT` `DELETE` | Beheert gebruikers met een wachtwoord |
| [`manage_gatekeeper/email`](#manage_gatekeeperemail) | `GET` `POST` `PUT` `DELETE` | Beheert toegestane e-mailadressen |
| [`manage_gatekeeper/domain`](#manage_gatekeeperdomain) | `GET` `POST` `PUT` `DELETE` | Beheert toegestane domeinen |
| [`manage_gatekeeper/ip`](#manage_gatekeeperip) | `GET` `POST` `PUT` `DELETE` | Beheert lijsten met IP-adressen |
| [`manage_cluster/status`](#manage_clusterstatus) | `GET` `POST` | Toont de status van het cluster |
| [`manage_cluster/manage_status`](#manage_clustermanage_status) | `PUT` `POST` | Schakelt workers in en uit |

## Afspraken {#conventions}

- Bij `GET` stuur je velden als queryparameters. Bij de andere methoden stuur je ze als JSON.
- Accepteert een endpoint zowel `GET` als `POST` om gegevens te lezen, dan doen ze hetzelfde.
- Instanties schrijf je als `wg0`, `wg1` enzovoort.
- Datums gebruiken ISO 8601, zoals `2026-01-31T18:00:00-03:00`. Zonder offset volgen ze de tijdzone van de server.
- Selecteer je een peer met `peer_uuid` of `peer_public_key`, stuur dan maar één van de twee.

## Peers

### peer_list

`GET` of `POST`. Toont de peers van een instantie.

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `instance` | string | Ja | Instantie, zoals `wg0`. |

```bash
curl "https://vpn.example.com/api/v2/peer_list/?instance=wg0" \
  -H "token: YOUR_API_KEY"
```

Antwoord (`200`):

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

Een peer kan alleen verbinden als `suspended`, `disabled_by_schedule` en `disabled_by_session` allemaal `false` zijn.

### peer_detail

`GET` of `POST`. Geeft alles over één peer terug.

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `instance` | string | Ja | Instantie, zoals `wg0`. |
| `peer_uuid` of `peer_public_key` | string | Ja | Selecteert de peer. |

```bash
curl "https://vpn.example.com/api/v2/peer_detail/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" \
  -H "token: YOUR_API_KEY"
```

Antwoord (`200`):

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
> Het antwoord bevat de privésleutel van de peer. Schrijf het niet naar logbestanden.

### manage_peer

Maakt (`POST`), wijzigt (`PUT`) en verwijdert (`DELETE`) peers.

**POST: een peer aanmaken**

Alleen `instance` is verplicht. Sleutels, adres en de standaardwaarden van de instantie worden voor je ingevuld.

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `instance` | string | Ja | Instantie, zoals `wg0`. |
| `name` | string | Nee | Maximaal 100 tekens. |
| `allowed_ip` | string | Nee | Hoofdadres. Laat je het weg, dan krijgt de peer het volgende vrije adres. |
| `announced_networks` | list | Nee | Netwerken achter de peer, zoals `["192.168.50.0/24"]`. Vervangt de huidige lijst. |
| `client_routes` | list | Nee | Routes van de client. Vervangt de huidige lijst. Wordt geweigerd als in het routeringssjabloon **Aangepaste routes van peers toestaan** aanstaat. |
| `routing_template_uuid` | string | Nee | [Routeringssjabloon](../vpn/routing-templates.md) van dezelfde instantie. |
| `speed_profile_uuid` | string | Nee | [Snelheidsprofiel](../vpn/speed-profiles.md). `null` betekent geen limiet. |
| `public_key`, `private_key`, `pre_shared_key` | string | Nee | Sleutels van de peer. |
| `persistent_keepalive` | integer | Nee | In seconden. |
| `endpoint` | string | Nee | Adres van een [externe server](../vpn/remote-servers.md), als `host:port`. |
| `active_worker_uuid` | string | Nee | Worker die met het endpoint verbindt, in spiegelmodus. `null` is de primaire server. |
| `skip_reload` | boolean | Nee | Slaat op zonder toe te passen. Zie [Veel wijzigingen tegelijk](overview.md#many-changes-at-once). |

Stuur je een eigen `public_key`, stuur dan ook de bijbehorende `private_key`. Anders krijgt de configuratie van de peer een privésleutel die er niet bij past.

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

Antwoord (`201`):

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

**PUT: een peer wijzigen**

Alleen de velden die je stuurt, veranderen. Het hoofdadres kun je hier niet wijzigen.

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `instance` | string | Ja | Instantie, zoals `wg0`. |
| `peer_uuid` of `peer_public_key` | string | Ja | Selecteert de peer. |
| `name` | string | Nee | Een lege string wist hem. |
| `suspended` | boolean | Nee | `true` schort de peer op, en `false` activeert hem weer. |
| `suspend_reason` | string | Nee | Wordt getoond op de pagina van de peer. |
| `announced_networks` | list | Nee | Netwerken achter de peer, zoals `["192.168.50.0/24"]`. Vervangt de huidige lijst. |
| `client_routes` | list | Nee | Routes van de client. Vervangt de huidige lijst. Wordt geweigerd als in het routeringssjabloon **Aangepaste routes van peers toestaan** aanstaat. |
| `routing_template_uuid` | string | Nee | [Routeringssjabloon](../vpn/routing-templates.md) van dezelfde instantie. |
| `speed_profile_uuid` | string | Nee | [Snelheidsprofiel](../vpn/speed-profiles.md). `null` betekent geen limiet. |
| `public_key`, `private_key`, `pre_shared_key` | string | Nee | Sleutels van de peer. |
| `persistent_keepalive` | integer | Nee | In seconden. |
| `endpoint` | string | Nee | Adres van een [externe server](../vpn/remote-servers.md), als `host:port`. |
| `active_worker_uuid` | string | Nee | Worker die met het endpoint verbindt, in spiegelmodus. `null` is de primaire server. |
| `skip_reload` | boolean | Nee | Slaat op zonder toe te passen. Zie [Veel wijzigingen tegelijk](overview.md#many-changes-at-once). |

Een leeg `endpoint` maakt er weer een gewone peer van.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "suspended": true, "suspend_reason": "On leave"}'
```

Antwoord (`200`):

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

**DELETE: een peer verwijderen**

Verwijdert ook de verkeersgeschiedenis. Schort de peer op als je die wilt bewaren.

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `instance` | string | Ja | Instantie, zoals `wg0`. |
| `peer_uuid` of `peer_public_key` | string | Ja | Selecteert de peer. |
| `skip_reload` | boolean | Nee | Slaat op zonder toe te passen. Zie [Veel wijzigingen tegelijk](overview.md#many-changes-at-once). |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Antwoord (`200`):

```json
{
  "status": "success",
  "message": "Peer deleted successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "reload": {"success": true, "message": "..."}
}
```

> [!NOTE]
> De wijziging wordt ook opgeslagen als de interface niet kon worden bijgewerkt. Controleer `reload.success` in het antwoord: is het `false`, dan staat de reden in `reload.message`.

### peer_invite

`POST`. Maakt een [VPN-uitnodiging](../access/vpn-invite.md) voor een peer. Heeft de peer er al een, dan wordt die vernieuwd.

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `instance` | string | Ja | Instantie, zoals `wg0`. |
| `peer_uuid` of `peer_public_key` | string | Ja | Selecteert de peer. |
| `email` | string | Nee | Stuurt de uitnodiging naar dit adres. **E-mail ingeschakeld** moet aanstaan in de instellingen van de VPN-uitnodiging. |

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "email": "maria@example.com"}'
```

Antwoord (`200`):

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

Het verstuurde bericht bevat het wachtwoord niet. Geef het via een ander kanaal door. Peers met een endpoint hebben geen uitnodigingen.

### peer_traffic

`GET` of `POST`. Geeft het verkeer van een peer in een periode terug, in bytes.

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `instance` | string | Ja | Instantie, zoals `wg0`. |
| `peer_uuid` of `peer_public_key` | string | Ja | Selecteert de peer. |
| `start` | string | Ja | Een datum, of een datum en tijd. |
| `end` | string | Nee | Laat je het weg, dan eindigt de periode nu. |

```bash
curl "https://vpn.example.com/api/v2/peer_traffic/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx&start=2026-11-01&end=2026-11-15" \
  -H "token: YOUR_API_KEY"
```

Antwoord (`200`):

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

`start` en `end` in het antwoord zijn de grenzen die echt zijn gebruikt. Ze kunnen iets afwijken van je verzoek, omdat [oudere geschiedenis](../vpn/traffic-history.md#how-long-it-is-kept) minder gedetailleerd is. Het antwoord bevat een `warning` als de resolutie grover is dan 5 minuten of als er voor een deel van de periode geen gegevens zijn.

Schrijf de `+` van een tijdzone-offset in een querystring als `%2B`.

### wireguard_status

`GET` of `POST`, zonder velden. Geeft de live status van elke interface terug, met de peers aangeduid met hun publieke sleutel.

```bash
curl https://vpn.example.com/api/v2/wireguard_status/ \
  -H "token: YOUR_API_KEY"
```

Antwoord (`200`):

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

- `latest-handshakes` is een Unix-tijdstempel, en `0` betekent dat de peer nog nooit verbinding heeft gemaakt.
- `transfer` is in bytes, gezien vanaf de server: `tx` is wat de peer heeft gedownload en `rx` wat hij heeft geüpload. De tellers beginnen weer bij nul als de interface herstart, dus gebruik [`peer_traffic`](#peer_traffic) voor totalen.
- In een cluster geven `source_name`, `source_label` en `source_uuid` aan met welke server de peer het laatst verbonden was.
- Staat de statuscache aan, dan kunnen de gegevens zo oud zijn als het [verversingsinterval](../getting-started/environment-variables.md#status-cache).

## DNS

### manage_dns_record

Maakt (`POST`), wijzigt (`PUT`) en verwijdert (`DELETE`) [statische hosts](../network/dns.md#static-hosts), aangeduid met hun hostnaam.

**POST: een record aanmaken**

Wordt geweigerd als de hostnaam al bestaat.

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `hostname` | string | Ja | Accepteert jokertekens, zoals `*.example.com`. |
| `ip_address` | string | Ja | IPv4-adres. |
| `skip_reload` | boolean | Nee | Slaat op zonder toe te passen. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.20"}'
```

Antwoord (`201`):

```json
{
  "status": "success",
  "message": "DNS record created successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.20",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**PUT: een record wijzigen**

Geeft `404` terug als de hostnaam niet bestaat, tenzij je `create_if_missing` stuurt.

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `hostname` | string | Ja | Accepteert jokertekens, zoals `*.example.com`. |
| `ip_address` | string | Ja | IPv4-adres. |
| `create_if_missing` | boolean | Nee | Maakt het record aan als het niet bestaat. |
| `skip_reload` | boolean | Nee | Slaat op zonder toe te passen. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.21", "create_if_missing": true}'
```

Antwoord (`200`):

```json
{
  "status": "success",
  "message": "DNS record updated successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.21",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**DELETE: een record verwijderen**

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `hostname` | string | Ja | Accepteert jokertekens, zoals `*.example.com`. |
| `skip_reload` | boolean | Nee | Slaat op zonder toe te passen. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com"}'
```

Antwoord (`200`):

```json
{
  "status": "success",
  "message": "DNS record deleted successfully.",
  "hostname": "intranet.example.com",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

## Gatekeeper

Deze endpoints vereisen een sleutel met **Gatekeeper beheren**. Ze beheren de mensen en adressen die kunnen [inloggen](../access/gatekeeper.md) op het VPN Portal en de App Gateway. Authenticatiemethoden en groepen maak je in het paneel aan.

Ze werken allemaal hetzelfde:

- `GET` toont alles, of alleen wat past bij de filters die je stuurt.
- `PUT` wijzigt alleen de velden die je stuurt.
- `DELETE` geeft de verwijderde vermeldingen terug.

Gebruikers, e-mailadressen, domeinen en IP-adressen hebben deze optionele velden gemeen, in `POST` en `PUT`:

| Veld | Type | Beschrijving |
|---|---|---|
| `enabled` | boolean | Nieuwe vermeldingen zijn standaard ingeschakeld. |
| `valid_from` | string | Datum waarop de toegang begint. `null` begint meteen. |
| `valid_to` | string | Datum waarop de toegang eindigt. `null` verloopt nooit. |

`POST`, `PUT` en `DELETE` accepteren ook `apply` (boolean). Dat is alleen nodig als [automatisch toepassen](../getting-started/environment-variables.md#applying-changes) uitstaat: `true` stuurt de wijziging nu naar de App Gateway, samen met alle andere openstaande wijzigingen. Het VPN Portal gebruikt wijzigingen altijd meteen.

In antwoorden is `access_status` gelijk aan `active`, `scheduled`, `expired` of `disabled`, en `gateway` geeft aan of de wijziging op de App Gateway is toegepast.

### manage_gatekeeper/options

`GET`, zonder velden. Toont de authenticatiemethoden en groepen, met de UUID's die de andere endpoints gebruiken.

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Antwoord (`200`):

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

`auth_type` is `local_password`, `totp`, `oidc`, `email_code` of `ip_address`.

### manage_gatekeeper/user

Gebruikers die inloggen met een [lokaal wachtwoord](../access/gatekeeper.md#local-passwords). Wachtwoorden en TOTP-geheimen worden nooit teruggegeven.

**GET: gebruikers opvragen**

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `uuid` | string | Nee | Alleen deze gebruiker. |
| `username` | string | Nee | Alleen deze gebruiker. |
| `group` | string | Nee | UUID van een groep. Alleen de leden ervan. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/user/?username=maria" \
  -H "token: YOUR_API_KEY"
```

Antwoord (`200`):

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

**POST: een gebruiker aanmaken**

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `username` | string | Ja | Kan later niet worden gewijzigd. |
| `password` | string | Ja | Minstens 8 tekens, met een hoofdletter, een kleine letter en een cijfer. |
| `groups` | list | Ja | UUID's van de groepen. Met een lege lijst kan de gebruiker nergens inloggen. |
| `email` | string | Nee | Alleen ter referentie. De gebruiker kan er niet mee inloggen via OIDC of een e-mailcode. |
| `totp_secret` | string | Nee | Base32, met minstens 26 tekens. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "password": "<PASSWORD>", "groups": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Antwoord (`201`):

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

**PUT: een gebruiker wijzigen**

Als je het wachtwoord of het TOTP-geheim wijzigt, eindigen de open sessies van de gebruiker.

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `uuid` of `username` | string | Ja | Selecteert de gebruiker. |
| `password` | string | Nee | Nieuw wachtwoord. |
| `groups` | list | Nee | Vervangt de huidige lijst. |
| `email` | string | Nee | Alleen ter referentie. De gebruiker kan er niet mee inloggen via OIDC of een e-mailcode. |
| `totp_secret` | string | Nee | Een lege string verwijdert het. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "enabled": false}'
```

Antwoord (`200`):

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

**DELETE: een gebruiker verwijderen**

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `uuid` of `username` | string | Ja | Selecteert de gebruiker. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria"}'
```

Antwoord (`200`):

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

E-mailadressen die kunnen inloggen met OIDC of een e-mailcode.

Elke authenticatiemethode heeft een eigen vermelding. Stuur je twee methoden, dan maakt `POST` twee vermeldingen aan en werken `PUT` en `DELETE` op beide. Ontbreekt het e-mailadres bij een van de methoden, dan verandert er niets en is het antwoord `404`.

**GET: e-mailadressen opvragen**

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `uuid` | string | Nee | Alleen deze vermelding. |
| `email` | string | Nee | Alleen vermeldingen van dit e-mailadres. |
| `auth_method` | string | Nee | UUID van een methode. Alleen de vermeldingen ervan. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/email/?email=maria@example.com" \
  -H "token: YOUR_API_KEY"
```

Antwoord (`200`):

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

**POST: een e-mailadres toestaan**

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `email` | string | Ja | Kan later niet worden gewijzigd. |
| `auth_methods` | list | Ja | UUID's van OIDC- of e-mailcodemethoden. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Antwoord (`201`):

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

**PUT: een e-mailadres wijzigen**

Wijzigt alleen `enabled`, `valid_from` en `valid_to`.

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `email` en `auth_methods` | string, list | Ja | Selecteren de vermeldingen. |
| `uuid` | string | Nee | Selecteert één vermelding. Gebruik dit in plaats van `email` en `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Antwoord (`200`):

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

**DELETE: een e-mailadres verwijderen**

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `email` en `auth_methods` | string, list | Ja | Selecteren de vermeldingen. |
| `uuid` | string | Nee | Selecteert één vermelding. Gebruik dit in plaats van `email` en `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Antwoord (`200`):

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

Het antwoord bevat een `warning` als de methode elk account van de provider toestaat, omdat de lijst dan niet wordt gebruikt.

### manage_gatekeeper/domain

Domeinen waarvan alle adressen kunnen inloggen met OIDC of een e-mailcode. Subdomeinen horen er niet bij.

Elke authenticatiemethode heeft een eigen vermelding. Stuur je twee methoden, dan maakt `POST` twee vermeldingen aan en werken `PUT` en `DELETE` op beide. Ontbreekt het domein bij een van de methoden, dan verandert er niets en is het antwoord `404`.

**GET: domeinen opvragen**

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `uuid` | string | Nee | Alleen deze vermelding. |
| `domain` | string | Nee | Alleen vermeldingen van dit domein. |
| `auth_method` | string | Nee | UUID van een methode. Alleen de vermeldingen ervan. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/domain/?domain=example.com" \
  -H "token: YOUR_API_KEY"
```

Antwoord (`200`):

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

**POST: een domein toestaan**

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `domain` | string | Ja | Kan later niet worden gewijzigd. |
| `auth_methods` | list | Ja | UUID's van OIDC- of e-mailcodemethoden. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Antwoord (`201`):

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

**PUT: een domein wijzigen**

Wijzigt alleen `enabled`, `valid_from` en `valid_to`.

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `domain` en `auth_methods` | string, list | Ja | Selecteren de vermeldingen. |
| `uuid` | string | Nee | Selecteert één vermelding. Gebruik dit in plaats van `domain` en `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Antwoord (`200`):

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

**DELETE: een domein verwijderen**

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `domain` en `auth_methods` | string, list | Ja | Selecteren de vermeldingen. |
| `uuid` | string | Nee | Selecteert één vermelding. Gebruik dit in plaats van `domain` en `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Antwoord (`200`):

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

Het antwoord bevat een `warning` als de methode elk account van de provider toestaat, omdat de lijst dan niet wordt gebruikt.

### manage_gatekeeper/ip

Vermeldingen van een [lijst met IP-adressen](../access/gatekeeper.md#ip-address-lists).

**GET: adressen opvragen**

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `uuid` | string | Nee | Alleen deze vermelding. |
| `address` | string | Nee | Alleen vermeldingen van dit adres. |
| `auth_method` | string | Nee | UUID van een lijst. Alleen de vermeldingen ervan. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/ip/?address=203.0.113.0" \
  -H "token: YOUR_API_KEY"
```

Antwoord (`200`):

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

**POST: een adres toevoegen**

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `address` | string | Ja | IPv4 of IPv6. Kan later niet worden gewijzigd. |
| `auth_method` | string | Ja | UUID van de lijst met IP-adressen. |
| `action` | string | Ja | `allow` of `deny`. |
| `prefix_length` | integer | Nee | Grootte van het netwerk, zoals `24`. Laat weg voor één adres. |
| `description` | string | Nee | Alleen ter referentie. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"address": "203.0.113.0", "prefix_length": 24, "auth_method": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "action": "allow", "description": "Main office"}'
```

Antwoord (`201`):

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

**PUT: een adres wijzigen**

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `address` en `auth_method` | string | Ja | Selecteren de vermelding. |
| `prefix_length` | integer | Bij netwerken | Moet overeenkomen met de vermelding. |
| `uuid` | string | Nee | Selecteert de vermelding. Gebruik dit in plaats van de velden hierboven. |
| `action` | string | Nee | `allow` of `deny`. |
| `description` | string | Nee | Alleen ter referentie. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "enabled": false}'
```

Antwoord (`200`):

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

**DELETE: een adres verwijderen**

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `address` en `auth_method` | string | Ja | Selecteren de vermelding. |
| `prefix_length` | integer | Bij netwerken | Moet overeenkomen met de vermelding. |
| `uuid` | string | Nee | Selecteert de vermelding. Gebruik dit in plaats van de velden hierboven. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Antwoord (`200`):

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

Deze endpoints vereisen een sleutel met **Cluster beheren**.

### manage_cluster/status

`GET` of `POST`, zonder velden. Geeft de status van het cluster en van elke worker terug.

```bash
curl https://vpn.example.com/api/v2/manage_cluster/status/ \
  -H "token: YOUR_API_KEY"
```

Antwoord (`200`):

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

`PUT` of `POST`. Schakelt workers en WireGuard op de primaire server in of uit, in één verzoek. Alles wordt gecontroleerd voordat er iets verandert.

| Veld | Type | Verplicht | Beschrijving |
|---|---|---|---|
| `workers` | object | Nee | UUID van elke worker, met `true` of `false`. |
| `primary_wireguard` | boolean | Nee | Zet WireGuard op de primaire server aan of uit. Uitzetten kan alleen in spiegelmodus. |
| `skip_reload` | boolean | Nee | Slaat op zonder de interfaces van de primaire server te starten of te stoppen. |

Stuur minstens `workers` of `primary_wireguard`.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_cluster/manage_status/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"workers": {"xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": false}}'
```

Antwoord (`200`):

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

Workers synchroniseren ongeveer één keer per minuut. Zet je de primaire server uit, controleer dan eerst of er een worker online is.

## Oude API {#legacy-api}

Er bestaat nog een oudere API, alleen om te lezen, voor integraties die haar al gebruiken. Kies voor alles wat nieuw is de endpoints hierboven.

Ze staat standaard uit. Wil je haar aanzetten, maak dan in het volume `wireguard` het bestand `api_key` aan met een willekeurige UUID:

```bash
docker exec wireguard-webadmin sh -c 'python -c "import uuid; print(uuid.uuid4())" > /etc/wireguard/api_key && cat /etc/wireguard/api_key'
```

De sleutel staat in het adres en geeft toegang tot alle instanties. Ze gebruiken allemaal `GET`:

| Adres | Geeft terug |
|---|---|
| `/api/instance_info/?key=KEY` | Instellingen van de instanties, zoals poort, adres en DNS |
| `/api/peer_list/?key=KEY` | Peers van elke instantie, met hun adressen en laatste handshake |
| `/api/wireguard_status/?key=KEY` | Live status, zoals bij [`wireguard_status`](#wireguard_status) |

De eerste twee accepteren `instance=wg0` om maar één instantie terug te geven.

> [!WARNING]
> Sleutels in adressen komen in de logs van servers en proxy's terecht. Verwijder het bestand om deze API uit te zetten.
