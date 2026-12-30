---
title: Referencia API
description: Všetky endpointy a metódy s poľami, príkladmi a odpoveďami.
weight: 20
source_hash: b72e02b97441
---

# Referencia API

Všetky cesty sa začínajú na `/api/v2/` a končia lomkou. Kľúče a chybové kódy nájdete v [prehľade](overview.md). Panel obsahuje aj referenciu, ktorá vždy zodpovedá vašej verzii, na adrese `/manage_api/v2/docs/`.

## Všetky endpointy {#all-endpoints}

| Endpoint | Metódy | Čo robí |
|---|---|---|
| [`peer_list`](#peer_list) | `GET` `POST` | Zobrazí peerov inštancie |
| [`peer_detail`](#peer_detail) | `GET` `POST` | Zobrazí jedného peera s jeho kľúčmi a trasami |
| [`manage_peer`](#manage_peer) | `POST` `PUT` `DELETE` | Vytvára, mení a odstraňuje peerov |
| [`peer_invite`](#peer_invite) | `POST` | Vytvorí VPN pozvánku a môže ju poslať e-mailom |
| [`peer_traffic`](#peer_traffic) | `GET` `POST` | Ukáže, koľko peer stiahol a odoslal |
| [`wireguard_status`](#wireguard_status) | `GET` `POST` | Zobrazí aktuálny stav rozhraní a peerov |
| [`manage_dns_record`](#manage_dns_record) | `POST` `PUT` `DELETE` | Vytvára, mení a odstraňuje DNS záznamy |
| [`manage_gatekeeper/options`](#manage_gatekeeperoptions) | `GET` | Zobrazí metódy overenia a skupiny |
| [`manage_gatekeeper/user`](#manage_gatekeeperuser) | `GET` `POST` `PUT` `DELETE` | Spravuje používateľov s heslom |
| [`manage_gatekeeper/email`](#manage_gatekeeperemail) | `GET` `POST` `PUT` `DELETE` | Spravuje povolené e-mailové adresy |
| [`manage_gatekeeper/domain`](#manage_gatekeeperdomain) | `GET` `POST` `PUT` `DELETE` | Spravuje povolené domény |
| [`manage_gatekeeper/ip`](#manage_gatekeeperip) | `GET` `POST` `PUT` `DELETE` | Spravuje zoznamy IP adries |
| [`manage_cluster/status`](#manage_clusterstatus) | `GET` `POST` | Zobrazí stav clustera |
| [`manage_cluster/manage_status`](#manage_clustermanage_status) | `PUT` `POST` | Zapína a vypína workery |

## Konvencie {#conventions}

- Pri `GET` posielajte polia ako parametre dopytu. Pri ostatných metódach ich posielajte ako JSON.
- Ak endpoint na čítanie údajov prijíma `GET` aj `POST`, robia to isté.
- Inštancie sa zapisujú ako `wg0`, `wg1` a tak ďalej.
- Dátumy používajú formát ISO 8601, napríklad `2026-01-31T18:00:00-03:00`. Bez posunu platí časové pásmo servera.
- Ak peera vyberáte pomocou `peer_uuid` alebo `peer_public_key`, pošlite len jedno z nich.

## Peeri {#peers}

### peer_list

`GET` alebo `POST`. Zobrazí peerov inštancie.

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `instance` | string | Áno | Inštancia, napríklad `wg0`. |

```bash
curl "https://vpn.example.com/api/v2/peer_list/?instance=wg0" \
  -H "token: YOUR_API_KEY"
```

Odpoveď (`200`):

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

Peer sa môže pripojiť, len keď sú `suspended`, `disabled_by_schedule` aj `disabled_by_session` nastavené na `false`.

### peer_detail

`GET` alebo `POST`. Vráti všetko o jednom peerovi.

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `instance` | string | Áno | Inštancia, napríklad `wg0`. |
| `peer_uuid` alebo `peer_public_key` | string | Áno | Vyberá peera. |

```bash
curl "https://vpn.example.com/api/v2/peer_detail/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" \
  -H "token: YOUR_API_KEY"
```

Odpoveď (`200`):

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
> Odpoveď obsahuje súkromný kľúč peera. Nezapisujte ju do logov.

### manage_peer

Vytvára (`POST`), mení (`PUT`) a odstraňuje (`DELETE`) peerov.

**POST: vytvorenie peera**

Povinné je len `instance`. Kľúče, adresa a predvolené hodnoty inštancie sa vyplnia za vás.

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `instance` | string | Áno | Inštancia, napríklad `wg0`. |
| `name` | string | Nie | Najviac 100 znakov. |
| `allowed_ip` | string | Nie | Hlavná adresa. Ak ju vynecháte, peer dostane ďalšiu voľnú. |
| `announced_networks` | list | Nie | Siete za peerom, napríklad `["192.168.50.0/24"]`. Nahradí aktuálny zoznam. |
| `client_routes` | list | Nie | Trasy klienta. Nahradí aktuálny zoznam. Odmietne sa, ak má smerovacia šablóna zapnuté **Povoliť Vlastné Trasy Peera**. |
| `routing_template_uuid` | string | Nie | [Smerovacia šablóna](../vpn/routing-templates.md) z tej istej inštancie. |
| `speed_profile_uuid` | string | Nie | [Rýchlostný profil](../vpn/speed-profiles.md). `null` znamená bez limitu. |
| `public_key`, `private_key`, `pre_shared_key` | string | Nie | Kľúče peera. |
| `persistent_keepalive` | integer | Nie | V sekundách. |
| `endpoint` | string | Nie | Adresa [vzdialeného servera](../vpn/remote-servers.md) v tvare `host:port`. |
| `active_worker_uuid` | string | Nie | Worker, ktorý sa pripája k endpointu, v zrkadlovom režime. `null` je primárny server. |
| `skip_reload` | boolean | Nie | Uloží bez uplatnenia. Pozrite si [Veľa zmien naraz](overview.md#many-changes-at-once). |

Ak posielate vlastný `public_key`, pošlite aj zodpovedajúci `private_key`. Inak sa konfigurácia peera vytvorí so súkromným kľúčom, ktorý k nemu nepatrí.

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

Odpoveď (`201`):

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

**PUT: zmena peera**

Zmenia sa len odoslané polia. Hlavnú adresu tu zmeniť nemožno.

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `instance` | string | Áno | Inštancia, napríklad `wg0`. |
| `peer_uuid` alebo `peer_public_key` | string | Áno | Vyberá peera. |
| `name` | string | Nie | Prázdny reťazec ho vymaže. |
| `suspended` | boolean | Nie | `true` peera pozastaví a `false` ho znova aktivuje. |
| `suspend_reason` | string | Nie | Zobrazuje sa na stránke peera. |
| `announced_networks` | list | Nie | Siete za peerom, napríklad `["192.168.50.0/24"]`. Nahradí aktuálny zoznam. |
| `client_routes` | list | Nie | Trasy klienta. Nahradí aktuálny zoznam. Odmietne sa, ak má smerovacia šablóna zapnuté **Povoliť Vlastné Trasy Peera**. |
| `routing_template_uuid` | string | Nie | [Smerovacia šablóna](../vpn/routing-templates.md) z tej istej inštancie. |
| `speed_profile_uuid` | string | Nie | [Rýchlostný profil](../vpn/speed-profiles.md). `null` znamená bez limitu. |
| `public_key`, `private_key`, `pre_shared_key` | string | Nie | Kľúče peera. |
| `persistent_keepalive` | integer | Nie | V sekundách. |
| `endpoint` | string | Nie | Adresa [vzdialeného servera](../vpn/remote-servers.md) v tvare `host:port`. |
| `active_worker_uuid` | string | Nie | Worker, ktorý sa pripája k endpointu, v zrkadlovom režime. `null` je primárny server. |
| `skip_reload` | boolean | Nie | Uloží bez uplatnenia. Pozrite si [Veľa zmien naraz](overview.md#many-changes-at-once). |

Prázdny `endpoint` z neho znova urobí bežného peera.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "suspended": true, "suspend_reason": "On leave"}'
```

Odpoveď (`200`):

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

**DELETE: odstránenie peera**

Odstráni aj jeho históriu prevádzky. Ak si ju chcete nechať, peera pozastavte.

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `instance` | string | Áno | Inštancia, napríklad `wg0`. |
| `peer_uuid` alebo `peer_public_key` | string | Áno | Vyberá peera. |
| `skip_reload` | boolean | Nie | Uloží bez uplatnenia. Pozrite si [Veľa zmien naraz](overview.md#many-changes-at-once). |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Odpoveď (`200`):

```json
{
  "status": "success",
  "message": "Peer deleted successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "reload": {"success": true, "message": "..."}
}
```

> [!NOTE]
> Zmena sa uloží, aj keď sa rozhranie nepodarilo aktualizovať. Skontrolujte `reload.success` v odpovedi: ak je `false`, dôvod uvádza `reload.message`.

### peer_invite

`POST`. Vytvorí [VPN pozvánku](../access/vpn-invite.md) pre peera. Ak ju peer už má, obnoví sa.

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `instance` | string | Áno | Inštancia, napríklad `wg0`. |
| `peer_uuid` alebo `peer_public_key` | string | Áno | Vyberá peera. |
| `email` | string | Nie | Pošle pozvánku na túto adresu. V nastaveniach VPN pozvánky musí byť zapnuté **E-mail povolený**. |

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "email": "maria@example.com"}'
```

Odpoveď (`200`):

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

Odoslaná správa neobsahuje heslo. Pošlite ho iným kanálom. Peeri s endpointom pozvánky nemajú.

### peer_traffic

`GET` alebo `POST`. Vráti prevádzku peera za obdobie v bajtoch.

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `instance` | string | Áno | Inštancia, napríklad `wg0`. |
| `peer_uuid` alebo `peer_public_key` | string | Áno | Vyberá peera. |
| `start` | string | Áno | Dátum alebo dátum a čas. |
| `end` | string | Nie | Ak ho vynecháte, obdobie sa končí teraz. |

```bash
curl "https://vpn.example.com/api/v2/peer_traffic/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx&start=2026-11-01&end=2026-11-15" \
  -H "token: YOUR_API_KEY"
```

Odpoveď (`200`):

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

`start` a `end` v odpovedi sú skutočne použité hranice. Môžu sa mierne líšiť od požiadavky, pretože [staršia história](../vpn/traffic-history.md#how-long-it-is-kept) je menej podrobná. Odpoveď obsahuje `warning`, ak je rozlíšenie hrubšie ako 5 minút alebo pre časť obdobia chýbajú údaje.

V reťazci dopytu píšte znak `+` z posunu časového pásma ako `%2B`.

### wireguard_status

`GET` alebo `POST`, bez polí. Vráti aktuálny stav všetkých rozhraní, peeri sú označení verejným kľúčom.

```bash
curl https://vpn.example.com/api/v2/wireguard_status/ \
  -H "token: YOUR_API_KEY"
```

Odpoveď (`200`):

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

- `latest-handshakes` je unixová časová značka a `0` znamená, že sa peer nikdy nepripojil.
- `transfer` je v bajtoch z pohľadu servera: `tx` je to, čo peer stiahol, a `rx` to, čo odoslal. Počítadlá sa pri reštarte rozhrania vynulujú, preto na súčty použite [`peer_traffic`](#peer_traffic).
- V clusteri `source_name`, `source_label` a `source_uuid` určujú server, ku ktorému sa peer naposledy pripojil.
- Pri zapnutej vyrovnávacej pamäti stavu môžu byť údaje staré ako [interval obnovovania](../getting-started/environment-variables.md#status-cache).

## DNS

### manage_dns_record

Vytvára (`POST`), mení (`PUT`) a odstraňuje (`DELETE`) [statických hostov](../network/dns.md#static-hosts), určených názvom hosta.

**POST: vytvorenie záznamu**

Odmietne sa, ak názov hosta už existuje.

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `hostname` | string | Áno | Prijíma zástupné znaky, napríklad `*.example.com`. |
| `ip_address` | string | Áno | Adresa IPv4. |
| `skip_reload` | boolean | Nie | Uloží bez uplatnenia. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.20"}'
```

Odpoveď (`201`):

```json
{
  "status": "success",
  "message": "DNS record created successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.20",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**PUT: zmena záznamu**

Vráti `404`, ak názov hosta neexistuje, pokiaľ nepošlete `create_if_missing`.

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `hostname` | string | Áno | Prijíma zástupné znaky, napríklad `*.example.com`. |
| `ip_address` | string | Áno | Adresa IPv4. |
| `create_if_missing` | boolean | Nie | Vytvorí záznam, ak neexistuje. |
| `skip_reload` | boolean | Nie | Uloží bez uplatnenia. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.21", "create_if_missing": true}'
```

Odpoveď (`200`):

```json
{
  "status": "success",
  "message": "DNS record updated successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.21",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**DELETE: odstránenie záznamu**

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `hostname` | string | Áno | Prijíma zástupné znaky, napríklad `*.example.com`. |
| `skip_reload` | boolean | Nie | Uloží bez uplatnenia. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com"}'
```

Odpoveď (`200`):

```json
{
  "status": "success",
  "message": "DNS record deleted successfully.",
  "hostname": "intranet.example.com",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

## Gatekeeper

Tieto endpointy vyžadujú kľúč s oprávnením **Spravovať Gatekeeper**. Spravujú osoby a adresy, ktoré sa môžu [prihlásiť](../access/gatekeeper.md) do VPN Portal a App Gateway. Metódy overenia a skupiny sa vytvárajú v paneli.

Všetky fungujú rovnako:

- `GET` zobrazí všetko, alebo len to, čo zodpovedá odoslaným filtrom.
- `PUT` zmení len odoslané polia.
- `DELETE` vráti odstránené záznamy.

Používatelia, e-maily, domény a IP adresy majú spoločné tieto nepovinné polia, v `POST` aj `PUT`:

| Pole | Typ | Popis |
|---|---|---|
| `enabled` | boolean | Nové záznamy sú predvolene zapnuté. |
| `valid_from` | string | Dátum začiatku prístupu. `null` začne hneď. |
| `valid_to` | string | Dátum konca prístupu. `null` nikdy nevyprší. |

`POST`, `PUT` a `DELETE` prijímajú aj `apply` (boolean). Potrebné je len vtedy, keď je [automatické uplatňovanie](../getting-started/environment-variables.md#applying-changes) vypnuté: `true` pošle zmenu do App Gateway hneď, spolu so všetkými ostatnými čakajúcimi zmenami. VPN Portal používa zmeny vždy okamžite.

V odpovediach má `access_status` hodnotu `active`, `scheduled`, `expired` alebo `disabled` a `gateway` uvádza, či bola zmena uplatnená v App Gateway.

### manage_gatekeeper/options

`GET`, bez polí. Zobrazí metódy overenia a skupiny s UUID, ktoré používajú ostatné endpointy.

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Odpoveď (`200`):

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

`auth_type` má hodnotu `local_password`, `totp`, `oidc`, `email_code` alebo `ip_address`.

### manage_gatekeeper/user

Používatelia, ktorí sa prihlasujú [miestnym heslom](../access/gatekeeper.md#local-passwords). Heslá a tajné kľúče TOTP sa nikdy nevracajú.

**GET: zoznam používateľov**

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `uuid` | string | Nie | Len tento používateľ. |
| `username` | string | Nie | Len tento používateľ. |
| `group` | string | Nie | UUID skupiny. Len jej členovia. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/user/?username=maria" \
  -H "token: YOUR_API_KEY"
```

Odpoveď (`200`):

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

**POST: vytvorenie používateľa**

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `username` | string | Áno | Neskôr sa nedá zmeniť. |
| `password` | string | Áno | Aspoň 8 znakov vrátane veľkého písmena, malého písmena a číslice. |
| `groups` | list | Áno | UUID skupín. S prázdnym zoznamom sa používateľ nemôže prihlásiť nikde. |
| `email` | string | Nie | Len pre informáciu. Neumožňuje používateľovi prihlásiť sa cez OIDC ani kódom z e-mailu. |
| `totp_secret` | string | Nie | Base32, aspoň 26 znakov. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "password": "<PASSWORD>", "groups": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Odpoveď (`201`):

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

**PUT: zmena používateľa**

Zmena hesla alebo tajného kľúča TOTP ukončí otvorené relácie používateľa.

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `uuid` alebo `username` | string | Áno | Vyberá používateľa. |
| `password` | string | Nie | Nové heslo. |
| `groups` | list | Nie | Nahradí aktuálny zoznam. |
| `email` | string | Nie | Len pre informáciu. Neumožňuje používateľovi prihlásiť sa cez OIDC ani kódom z e-mailu. |
| `totp_secret` | string | Nie | Prázdny reťazec ho odstráni. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "enabled": false}'
```

Odpoveď (`200`):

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

**DELETE: odstránenie používateľa**

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `uuid` alebo `username` | string | Áno | Vyberá používateľa. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria"}'
```

Odpoveď (`200`):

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

E-mailové adresy, ktoré sa môžu prihlásiť cez OIDC alebo kódom z e-mailu.

Každá metóda overenia má vlastný záznam. Ak pošlete dve metódy, `POST` vytvorí dva záznamy a `PUT` a `DELETE` zapôsobia na oba. Ak v jednej z metód e-mail nie je, nič sa nezmení a odpoveď je `404`.

**GET: zoznam e-mailov**

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `uuid` | string | Nie | Len tento záznam. |
| `email` | string | Nie | Len záznamy tohto e-mailu. |
| `auth_method` | string | Nie | UUID metódy. Len jej záznamy. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/email/?email=maria@example.com" \
  -H "token: YOUR_API_KEY"
```

Odpoveď (`200`):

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

**POST: povolenie e-mailu**

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `email` | string | Áno | Neskôr sa nedá zmeniť. |
| `auth_methods` | list | Áno | UUID metód OIDC alebo kódu e-mailom. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Odpoveď (`201`):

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

**PUT: zmena e-mailu**

Mení len `enabled`, `valid_from` a `valid_to`.

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `email` a `auth_methods` | string, list | Áno | Vyberajú záznamy. |
| `uuid` | string | Nie | Vyberá jeden záznam. Použite namiesto `email` a `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Odpoveď (`200`):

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

**DELETE: odstránenie e-mailu**

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `email` a `auth_methods` | string, list | Áno | Vyberajú záznamy. |
| `uuid` | string | Nie | Vyberá jeden záznam. Použite namiesto `email` a `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Odpoveď (`200`):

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

Odpoveď obsahuje `warning`, ak metóda povoľuje každý účet poskytovateľa, pretože vtedy sa zoznam nepoužíva.

### manage_gatekeeper/domain

Domény, z ktorých všetkých adries sa možno prihlásiť cez OIDC alebo kódom z e-mailu. Subdomény nie sú zahrnuté.

Každá metóda overenia má vlastný záznam. Ak pošlete dve metódy, `POST` vytvorí dva záznamy a `PUT` a `DELETE` zapôsobia na oba. Ak v jednej z metód doména nie je, nič sa nezmení a odpoveď je `404`.

**GET: zoznam domén**

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `uuid` | string | Nie | Len tento záznam. |
| `domain` | string | Nie | Len záznamy tejto domény. |
| `auth_method` | string | Nie | UUID metódy. Len jej záznamy. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/domain/?domain=example.com" \
  -H "token: YOUR_API_KEY"
```

Odpoveď (`200`):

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

**POST: povolenie domény**

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `domain` | string | Áno | Neskôr sa nedá zmeniť. |
| `auth_methods` | list | Áno | UUID metód OIDC alebo kódu e-mailom. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Odpoveď (`201`):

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

**PUT: zmena domény**

Mení len `enabled`, `valid_from` a `valid_to`.

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `domain` a `auth_methods` | string, list | Áno | Vyberajú záznamy. |
| `uuid` | string | Nie | Vyberá jeden záznam. Použite namiesto `domain` a `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Odpoveď (`200`):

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

**DELETE: odstránenie domény**

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `domain` a `auth_methods` | string, list | Áno | Vyberajú záznamy. |
| `uuid` | string | Nie | Vyberá jeden záznam. Použite namiesto `domain` a `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Odpoveď (`200`):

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

Odpoveď obsahuje `warning`, ak metóda povoľuje každý účet poskytovateľa, pretože vtedy sa zoznam nepoužíva.

### manage_gatekeeper/ip

Záznamy [zoznamu IP adries](../access/gatekeeper.md#ip-address-lists).

**GET: zoznam adries**

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `uuid` | string | Nie | Len tento záznam. |
| `address` | string | Nie | Len záznamy tejto adresy. |
| `auth_method` | string | Nie | UUID zoznamu. Len jeho záznamy. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/ip/?address=203.0.113.0" \
  -H "token: YOUR_API_KEY"
```

Odpoveď (`200`):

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

**POST: pridanie adresy**

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `address` | string | Áno | IPv4 alebo IPv6. Neskôr sa nedá zmeniť. |
| `auth_method` | string | Áno | UUID zoznamu IP adries. |
| `action` | string | Áno | `allow` alebo `deny`. |
| `prefix_length` | integer | Nie | Veľkosť siete, napríklad `24`. Pri jednej adrese vynechajte. |
| `description` | string | Nie | Len pre informáciu. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"address": "203.0.113.0", "prefix_length": 24, "auth_method": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "action": "allow", "description": "Main office"}'
```

Odpoveď (`201`):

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

**PUT: zmena adresy**

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `address` a `auth_method` | string | Áno | Vyberajú záznam. |
| `prefix_length` | integer | Pri sieťach | Musí zodpovedať záznamu. |
| `uuid` | string | Nie | Vyberá záznam. Použite namiesto polí vyššie. |
| `action` | string | Nie | `allow` alebo `deny`. |
| `description` | string | Nie | Len pre informáciu. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "enabled": false}'
```

Odpoveď (`200`):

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

**DELETE: odstránenie adresy**

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `address` a `auth_method` | string | Áno | Vyberajú záznam. |
| `prefix_length` | integer | Pri sieťach | Musí zodpovedať záznamu. |
| `uuid` | string | Nie | Vyberá záznam. Použite namiesto polí vyššie. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Odpoveď (`200`):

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

Tieto endpointy vyžadujú kľúč s oprávnením **Spravovať cluster**.

### manage_cluster/status

`GET` alebo `POST`, bez polí. Vráti stav clustera a každého workera.

```bash
curl https://vpn.example.com/api/v2/manage_cluster/status/ \
  -H "token: YOUR_API_KEY"
```

Odpoveď (`200`):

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

`PUT` alebo `POST`. Zapne alebo vypne workery a WireGuard na primárnom serveri jednou požiadavkou. Pred akoukoľvek zmenou sa všetko skontroluje.

| Pole | Typ | Povinné | Popis |
|---|---|---|---|
| `workers` | object | Nie | UUID každého workera s hodnotou `true` alebo `false`. |
| `primary_wireguard` | boolean | Nie | Zapne alebo vypne WireGuard na primárnom serveri. Vypnúť ho možno len v zrkadlovom režime. |
| `skip_reload` | boolean | Nie | Uloží bez spustenia či zastavenia rozhraní primárneho servera. |

Pošlite aspoň `workers` alebo `primary_wireguard`.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_cluster/manage_status/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"workers": {"xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": false}}'
```

Odpoveď (`200`):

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

Workery sa synchronizujú približne raz za minútu. Skôr než vypnete primárny server, uistite sa, že je niektorý worker online.

## Staršie API {#legacy-api}

Pre integrácie, ktoré ho už používajú, stále existuje staršie API len na čítanie. Na všetko nové používajte endpointy uvedené vyššie.

Predvolene je vypnuté. Ak ho chcete zapnúť, vytvorte vo zväzku `wireguard` súbor `api_key` s náhodným UUID:

```bash
docker exec wireguard-webadmin sh -c 'python -c "import uuid; print(uuid.uuid4())" > /etc/wireguard/api_key && cat /etc/wireguard/api_key'
```

Kľúč je súčasťou adresy a dáva prístup ku všetkým inštanciám. Všetky používajú `GET`:

| Adresa | Čo vráti |
|---|---|
| `/api/instance_info/?key=KEY` | Nastavenia inštancií, napríklad port, adresa a DNS |
| `/api/peer_list/?key=KEY` | Peeri každej inštancie s adresami a posledným handshake |
| `/api/wireguard_status/?key=KEY` | Aktuálny stav, ako pri [`wireguard_status`](#wireguard_status) |

Prvé dve prijímajú `instance=wg0`, aby vrátili len jednu inštanciu.

> [!WARNING]
> Kľúče v adresách končia v logoch serverov a proxy. Ak chcete toto API vypnúť, súbor odstráňte.
