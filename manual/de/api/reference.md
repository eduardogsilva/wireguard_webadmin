---
title: API-Referenz
description: Alle Endpoints und Methoden mit Feldern, Beispielen und Antworten.
weight: 20
source_hash: b72e02b97441
---

# API-Referenz

Alle Pfade beginnen mit `/api/v2/` und enden mit einem Schrägstrich. Schlüssel und Fehlercodes stehen im [Überblick](overview.md). Das Panel enthält außerdem eine Referenz, die immer zu Ihrer Version passt, unter `/manage_api/v2/docs/`.

## Alle Endpoints {#all-endpoints}

| Endpoint | Methoden | Wirkung |
|---|---|---|
| [`peer_list`](#peer_list) | `GET` `POST` | Listet die Peers einer Instanz auf |
| [`peer_detail`](#peer_detail) | `GET` `POST` | Zeigt einen Peer mit seinen Schlüsseln und Routen |
| [`manage_peer`](#manage_peer) | `POST` `PUT` `DELETE` | Erstellt, ändert und löscht Peers |
| [`peer_invite`](#peer_invite) | `POST` | Erstellt eine VPN-Einladung und kann sie per E-Mail verschicken |
| [`peer_traffic`](#peer_traffic) | `GET` `POST` | Zeigt, wie viel ein Peer heruntergeladen und hochgeladen hat |
| [`wireguard_status`](#wireguard_status) | `GET` `POST` | Zeigt den Live-Status von Schnittstellen und Peers |
| [`manage_dns_record`](#manage_dns_record) | `POST` `PUT` `DELETE` | Erstellt, ändert und löscht DNS-Einträge |
| [`manage_gatekeeper/options`](#manage_gatekeeperoptions) | `GET` | Listet Authentifizierungsmethoden und Gruppen auf |
| [`manage_gatekeeper/user`](#manage_gatekeeperuser) | `GET` `POST` `PUT` `DELETE` | Verwaltet Benutzer mit Passwort |
| [`manage_gatekeeper/email`](#manage_gatekeeperemail) | `GET` `POST` `PUT` `DELETE` | Verwaltet erlaubte E-Mail-Adressen |
| [`manage_gatekeeper/domain`](#manage_gatekeeperdomain) | `GET` `POST` `PUT` `DELETE` | Verwaltet erlaubte Domains |
| [`manage_gatekeeper/ip`](#manage_gatekeeperip) | `GET` `POST` `PUT` `DELETE` | Verwaltet IP-Adresslisten |
| [`manage_cluster/status`](#manage_clusterstatus) | `GET` `POST` | Zeigt den Status des Clusters |
| [`manage_cluster/manage_status`](#manage_clustermanage_status) | `PUT` `POST` | Aktiviert und deaktiviert Worker |

## Konventionen {#conventions}

- Bei `GET` senden Sie Felder als Query-Parameter. Bei den anderen Methoden senden Sie sie als JSON.
- Akzeptiert ein Endpoint zum Lesen sowohl `GET` als auch `POST`, tun beide dasselbe.
- Instanzen werden als `wg0`, `wg1` und so weiter geschrieben.
- Datumsangaben verwenden ISO 8601, zum Beispiel `2026-01-31T18:00:00-03:00`. Ohne Offset gilt die Zeitzone des Servers.
- Wird ein Peer über `peer_uuid` oder `peer_public_key` ausgewählt, senden Sie nur eines von beiden.

## Peers

### peer_list

`GET` oder `POST`. Listet die Peers einer Instanz auf.

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `instance` | string | Ja | Instanz, zum Beispiel `wg0`. |

```bash
curl "https://vpn.example.com/api/v2/peer_list/?instance=wg0" \
  -H "token: YOUR_API_KEY"
```

Antwort (`200`):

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

Ein Peer kann sich nur verbinden, wenn `suspended`, `disabled_by_schedule` und `disabled_by_session` alle `false` sind.

### peer_detail

`GET` oder `POST`. Gibt alles zu einem Peer zurück.

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `instance` | string | Ja | Instanz, zum Beispiel `wg0`. |
| `peer_uuid` oder `peer_public_key` | string | Ja | Wählt den Peer aus. |

```bash
curl "https://vpn.example.com/api/v2/peer_detail/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" \
  -H "token: YOUR_API_KEY"
```

Antwort (`200`):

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
> Die Antwort enthält den privaten Schlüssel des Peers. Schreiben Sie sie nicht in Protokolle.

### manage_peer

Erstellt (`POST`), ändert (`PUT`) und löscht (`DELETE`) Peers.

**POST: einen Peer erstellen**

Nur `instance` ist erforderlich. Schlüssel, Adresse und die Standardwerte der Instanz werden für Sie ausgefüllt.

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `instance` | string | Ja | Instanz, zum Beispiel `wg0`. |
| `name` | string | Nein | Bis zu 100 Zeichen. |
| `allowed_ip` | string | Nein | Hauptadresse. Fehlt sie, erhält der Peer die nächste freie. |
| `announced_networks` | list | Nein | Netzwerke hinter dem Peer, zum Beispiel `["192.168.50.0/24"]`. Ersetzt die aktuelle Liste. |
| `client_routes` | list | Nein | Routen des Clients. Ersetzt die aktuelle Liste. Wird abgelehnt, wenn in der Routenvorlage **Benutzerdefinierte Routen für Peers erlauben** eingeschaltet ist. |
| `routing_template_uuid` | string | Nein | [Routenvorlage](../vpn/routing-templates.md) derselben Instanz. |
| `speed_profile_uuid` | string | Nein | [Geschwindigkeitsprofil](../vpn/speed-profiles.md). `null` bedeutet kein Limit. |
| `public_key`, `private_key`, `pre_shared_key` | string | Nein | Schlüssel des Peers. |
| `persistent_keepalive` | integer | Nein | In Sekunden. |
| `endpoint` | string | Nein | Adresse eines [entfernten Servers](../vpn/remote-servers.md), als `host:port`. |
| `active_worker_uuid` | string | Nein | Worker, der die Verbindung zum Endpoint aufbaut, im Spiegelmodus. `null` steht für den primären Server. |
| `skip_reload` | boolean | Nein | Speichert, ohne anzuwenden. Siehe [Viele Änderungen auf einmal](overview.md#many-changes-at-once). |

Wenn Sie einen eigenen `public_key` senden, senden Sie auch den passenden `private_key`. Sonst enthält die Konfiguration des Peers einen privaten Schlüssel, der nicht dazu passt.

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

Antwort (`201`):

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

**PUT: einen Peer ändern**

Nur die gesendeten Felder ändern sich. Die Hauptadresse lässt sich hier nicht ändern.

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `instance` | string | Ja | Instanz, zum Beispiel `wg0`. |
| `peer_uuid` oder `peer_public_key` | string | Ja | Wählt den Peer aus. |
| `name` | string | Nein | Eine leere Zeichenkette löscht ihn. |
| `suspended` | boolean | Nein | `true` sperrt den Peer, `false` aktiviert ihn wieder. |
| `suspend_reason` | string | Nein | Wird auf der Seite des Peers angezeigt. |
| `announced_networks` | list | Nein | Netzwerke hinter dem Peer, zum Beispiel `["192.168.50.0/24"]`. Ersetzt die aktuelle Liste. |
| `client_routes` | list | Nein | Routen des Clients. Ersetzt die aktuelle Liste. Wird abgelehnt, wenn in der Routenvorlage **Benutzerdefinierte Routen für Peers erlauben** eingeschaltet ist. |
| `routing_template_uuid` | string | Nein | [Routenvorlage](../vpn/routing-templates.md) derselben Instanz. |
| `speed_profile_uuid` | string | Nein | [Geschwindigkeitsprofil](../vpn/speed-profiles.md). `null` bedeutet kein Limit. |
| `public_key`, `private_key`, `pre_shared_key` | string | Nein | Schlüssel des Peers. |
| `persistent_keepalive` | integer | Nein | In Sekunden. |
| `endpoint` | string | Nein | Adresse eines [entfernten Servers](../vpn/remote-servers.md), als `host:port`. |
| `active_worker_uuid` | string | Nein | Worker, der die Verbindung zum Endpoint aufbaut, im Spiegelmodus. `null` steht für den primären Server. |
| `skip_reload` | boolean | Nein | Speichert, ohne anzuwenden. Siehe [Viele Änderungen auf einmal](overview.md#many-changes-at-once). |

Ein leerer `endpoint` macht den Peer wieder zu einem normalen Peer.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "suspended": true, "suspend_reason": "On leave"}'
```

Antwort (`200`):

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

**DELETE: einen Peer löschen**

Löscht auch seinen Datenverkehrsverlauf. Sperren Sie den Peer stattdessen, wenn Sie ihn behalten möchten.

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `instance` | string | Ja | Instanz, zum Beispiel `wg0`. |
| `peer_uuid` oder `peer_public_key` | string | Ja | Wählt den Peer aus. |
| `skip_reload` | boolean | Nein | Speichert, ohne anzuwenden. Siehe [Viele Änderungen auf einmal](overview.md#many-changes-at-once). |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Antwort (`200`):

```json
{
  "status": "success",
  "message": "Peer deleted successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "reload": {"success": true, "message": "..."}
}
```

> [!NOTE]
> Die Änderung wird auch dann gespeichert, wenn die Schnittstelle nicht aktualisiert werden konnte. Prüfen Sie `reload.success` in der Antwort: Bei `false` nennt `reload.message` den Grund.

### peer_invite

`POST`. Erstellt eine [VPN-Einladung](../access/vpn-invite.md) für einen Peer. Hat der Peer bereits eine, wird sie erneuert.

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `instance` | string | Ja | Instanz, zum Beispiel `wg0`. |
| `peer_uuid` oder `peer_public_key` | string | Ja | Wählt den Peer aus. |
| `email` | string | Nein | Schickt die Einladung an diese Adresse. **E‑Mail aktiviert** muss in den Einstellungen der VPN-Einladung eingeschaltet sein. |

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "email": "maria@example.com"}'
```

Antwort (`200`):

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

Die verschickte Nachricht enthält das Passwort nicht. Übermitteln Sie es auf einem anderen Weg. Für Peers mit Endpoint gibt es keine Einladungen.

### peer_traffic

`GET` oder `POST`. Gibt den Datenverkehr eines Peers in einem Zeitraum in Bytes zurück.

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `instance` | string | Ja | Instanz, zum Beispiel `wg0`. |
| `peer_uuid` oder `peer_public_key` | string | Ja | Wählt den Peer aus. |
| `start` | string | Ja | Ein Datum, oder Datum und Uhrzeit. |
| `end` | string | Nein | Fehlt es, endet der Zeitraum jetzt. |

```bash
curl "https://vpn.example.com/api/v2/peer_traffic/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx&start=2026-11-01&end=2026-11-15" \
  -H "token: YOUR_API_KEY"
```

Antwort (`200`):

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

`start` und `end` in der Antwort sind die tatsächlich verwendeten Grenzen. Sie können etwas von Ihrer Anfrage abweichen, weil der [ältere Verlauf](../vpn/traffic-history.md#how-long-it-is-kept) weniger detailliert ist. Die Antwort enthält eine `warning`, wenn die Auflösung gröber als 5 Minuten ist oder für einen Teil des Zeitraums keine Daten vorliegen.

Schreiben Sie das `+` eines Zeitzonen-Offsets in einem Query-String als `%2B`.

### wireguard_status

`GET` oder `POST`, ohne Felder. Gibt den Live-Status aller Schnittstellen zurück, die Peers sind über ihren öffentlichen Schlüssel gekennzeichnet.

```bash
curl https://vpn.example.com/api/v2/wireguard_status/ \
  -H "token: YOUR_API_KEY"
```

Antwort (`200`):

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

- `latest-handshakes` ist ein Unix-Zeitstempel, und `0` bedeutet, dass sich der Peer noch nie verbunden hat.
- `transfer` ist in Bytes angegeben, aus Sicht des Servers: `tx` ist, was der Peer heruntergeladen hat, und `rx`, was er hochgeladen hat. Die Zähler beginnen beim Neustart der Schnittstelle wieder bei null. Verwenden Sie für Summen deshalb [`peer_traffic`](#peer_traffic).
- In einem Cluster nennen `source_name`, `source_label` und `source_uuid` den Server, mit dem der Peer zuletzt verbunden war.
- Bei eingeschaltetem Status-Cache können die Daten so alt sein wie das [Aktualisierungsintervall](../getting-started/environment-variables.md#status-cache).

## DNS

### manage_dns_record

Erstellt (`POST`), ändert (`PUT`) und löscht (`DELETE`) [statische Hosts](../network/dns.md#static-hosts), die über ihren Hostnamen gekennzeichnet sind.

**POST: einen Eintrag erstellen**

Wird abgelehnt, wenn der Hostname bereits existiert.

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `hostname` | string | Ja | Akzeptiert Platzhalter wie `*.example.com`. |
| `ip_address` | string | Ja | IPv4-Adresse. |
| `skip_reload` | boolean | Nein | Speichert, ohne anzuwenden. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.20"}'
```

Antwort (`201`):

```json
{
  "status": "success",
  "message": "DNS record created successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.20",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**PUT: einen Eintrag ändern**

Gibt `404` zurück, wenn der Hostname nicht existiert, außer Sie senden `create_if_missing`.

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `hostname` | string | Ja | Akzeptiert Platzhalter wie `*.example.com`. |
| `ip_address` | string | Ja | IPv4-Adresse. |
| `create_if_missing` | boolean | Nein | Erstellt den Eintrag, wenn er nicht existiert. |
| `skip_reload` | boolean | Nein | Speichert, ohne anzuwenden. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.21", "create_if_missing": true}'
```

Antwort (`200`):

```json
{
  "status": "success",
  "message": "DNS record updated successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.21",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**DELETE: einen Eintrag löschen**

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `hostname` | string | Ja | Akzeptiert Platzhalter wie `*.example.com`. |
| `skip_reload` | boolean | Nein | Speichert, ohne anzuwenden. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com"}'
```

Antwort (`200`):

```json
{
  "status": "success",
  "message": "DNS record deleted successfully.",
  "hostname": "intranet.example.com",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

## Gatekeeper

Diese Endpoints erfordern einen Schlüssel mit **Gatekeeper verwalten**. Sie verwalten die Personen und Adressen, die sich beim VPN Portal und beim App Gateway [anmelden](../access/gatekeeper.md) dürfen. Authentifizierungsmethoden und Gruppen werden im Panel erstellt.

Alle funktionieren auf dieselbe Weise:

- `GET` listet alles auf, oder nur, was zu den gesendeten Filtern passt.
- `PUT` ändert nur die gesendeten Felder.
- `DELETE` gibt die gelöschten Einträge zurück.

Benutzer, E-Mail-Adressen, Domains und IP-Adressen haben diese optionalen Felder gemeinsam, bei `POST` und `PUT`:

| Feld | Typ | Beschreibung |
|---|---|---|
| `enabled` | boolean | Neue Einträge sind standardmäßig aktiviert. |
| `valid_from` | string | Datum, an dem der Zugang beginnt. `null` beginnt sofort. |
| `valid_to` | string | Datum, an dem der Zugang endet. `null` läuft nie ab. |

`POST`, `PUT` und `DELETE` akzeptieren auch `apply` (boolean). Es ist nur nötig, wenn das [automatische Anwenden](../getting-started/environment-variables.md#applying-changes) ausgeschaltet ist: `true` überträgt die Änderung sofort an das App Gateway, zusammen mit allen anderen ausstehenden Änderungen. Das VPN Portal verwendet Änderungen immer sofort.

In den Antworten ist `access_status` entweder `active`, `scheduled`, `expired` oder `disabled`, und `gateway` zeigt, ob die Änderung im App Gateway angewendet wurde.

### manage_gatekeeper/options

`GET`, ohne Felder. Listet Authentifizierungsmethoden und Gruppen mit den UUIDs auf, die die anderen Endpoints verwenden.

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Antwort (`200`):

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

`auth_type` ist `local_password`, `totp`, `oidc`, `email_code` oder `ip_address`.

### manage_gatekeeper/user

Benutzer, die sich mit einem [lokalen Passwort](../access/gatekeeper.md#local-passwords) anmelden. Passwörter und TOTP-Secrets werden nie zurückgegeben.

**GET: Benutzer auflisten**

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `uuid` | string | Nein | Nur dieser Benutzer. |
| `username` | string | Nein | Nur dieser Benutzer. |
| `group` | string | Nein | UUID einer Gruppe. Nur ihre Mitglieder. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/user/?username=maria" \
  -H "token: YOUR_API_KEY"
```

Antwort (`200`):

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

**POST: einen Benutzer erstellen**

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `username` | string | Ja | Kann später nicht geändert werden. |
| `password` | string | Ja | Mindestens 8 Zeichen mit einem Großbuchstaben, einem Kleinbuchstaben und einer Zahl. |
| `groups` | list | Ja | UUIDs der Gruppen. Bei einer leeren Liste kann sich der Benutzer nirgends anmelden. |
| `email` | string | Nein | Nur zur Information. Berechtigt nicht zur Anmeldung mit OIDC oder E-Mail-Code. |
| `totp_secret` | string | Nein | Base32, mit mindestens 26 Zeichen. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "password": "<PASSWORD>", "groups": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Antwort (`201`):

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

**PUT: einen Benutzer ändern**

Eine Änderung des Passworts oder des TOTP-Secrets beendet die offenen Sitzungen des Benutzers.

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `uuid` oder `username` | string | Ja | Wählt den Benutzer aus. |
| `password` | string | Nein | Neues Passwort. |
| `groups` | list | Nein | Ersetzt die aktuelle Liste. |
| `email` | string | Nein | Nur zur Information. Berechtigt nicht zur Anmeldung mit OIDC oder E-Mail-Code. |
| `totp_secret` | string | Nein | Eine leere Zeichenkette entfernt es. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "enabled": false}'
```

Antwort (`200`):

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

**DELETE: einen Benutzer löschen**

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `uuid` oder `username` | string | Ja | Wählt den Benutzer aus. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria"}'
```

Antwort (`200`):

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

E-Mail-Adressen, die sich mit OIDC oder E-Mail-Code anmelden dürfen.

Jede Authentifizierungsmethode hat ihren eigenen Eintrag. Wenn Sie zwei Methoden senden, erstellt `POST` zwei Einträge, und `PUT` und `DELETE` wirken auf beide. Fehlt die E-Mail-Adresse bei einer der Methoden, ändert sich nichts und die Antwort ist `404`.

**GET: E-Mail-Adressen auflisten**

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `uuid` | string | Nein | Nur dieser Eintrag. |
| `email` | string | Nein | Nur Einträge dieser E-Mail-Adresse. |
| `auth_method` | string | Nein | UUID einer Methode. Nur ihre Einträge. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/email/?email=maria@example.com" \
  -H "token: YOUR_API_KEY"
```

Antwort (`200`):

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

**POST: eine E-Mail-Adresse erlauben**

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `email` | string | Ja | Kann später nicht geändert werden. |
| `auth_methods` | list | Ja | UUIDs von OIDC- oder E-Mail-Code-Methoden. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Antwort (`201`):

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

**PUT: eine E-Mail-Adresse ändern**

Ändert nur `enabled`, `valid_from` und `valid_to`.

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `email` und `auth_methods` | string, list | Ja | Wählen die Einträge aus. |
| `uuid` | string | Nein | Wählt einen einzelnen Eintrag aus. Statt `email` und `auth_methods` verwenden. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Antwort (`200`):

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

**DELETE: eine E-Mail-Adresse entfernen**

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `email` und `auth_methods` | string, list | Ja | Wählen die Einträge aus. |
| `uuid` | string | Nein | Wählt einen einzelnen Eintrag aus. Statt `email` und `auth_methods` verwenden. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Antwort (`200`):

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

Die Antwort enthält eine `warning`, wenn die Methode jedes Konto des Anbieters zulässt, weil die Liste dann nicht verwendet wird.

### manage_gatekeeper/domain

Domains, deren Adressen sich alle mit OIDC oder E-Mail-Code anmelden dürfen. Subdomains sind nicht enthalten.

Jede Authentifizierungsmethode hat ihren eigenen Eintrag. Wenn Sie zwei Methoden senden, erstellt `POST` zwei Einträge, und `PUT` und `DELETE` wirken auf beide. Fehlt die Domain bei einer der Methoden, ändert sich nichts und die Antwort ist `404`.

**GET: Domains auflisten**

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `uuid` | string | Nein | Nur dieser Eintrag. |
| `domain` | string | Nein | Nur Einträge dieser Domain. |
| `auth_method` | string | Nein | UUID einer Methode. Nur ihre Einträge. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/domain/?domain=example.com" \
  -H "token: YOUR_API_KEY"
```

Antwort (`200`):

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

**POST: eine Domain erlauben**

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `domain` | string | Ja | Kann später nicht geändert werden. |
| `auth_methods` | list | Ja | UUIDs von OIDC- oder E-Mail-Code-Methoden. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Antwort (`201`):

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

**PUT: eine Domain ändern**

Ändert nur `enabled`, `valid_from` und `valid_to`.

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `domain` und `auth_methods` | string, list | Ja | Wählen die Einträge aus. |
| `uuid` | string | Nein | Wählt einen einzelnen Eintrag aus. Statt `domain` und `auth_methods` verwenden. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Antwort (`200`):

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

**DELETE: eine Domain entfernen**

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `domain` und `auth_methods` | string, list | Ja | Wählen die Einträge aus. |
| `uuid` | string | Nein | Wählt einen einzelnen Eintrag aus. Statt `domain` und `auth_methods` verwenden. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Antwort (`200`):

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

Die Antwort enthält eine `warning`, wenn die Methode jedes Konto des Anbieters zulässt, weil die Liste dann nicht verwendet wird.

### manage_gatekeeper/ip

Einträge einer [IP-Adressliste](../access/gatekeeper.md#ip-address-lists).

**GET: Adressen auflisten**

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `uuid` | string | Nein | Nur dieser Eintrag. |
| `address` | string | Nein | Nur Einträge dieser Adresse. |
| `auth_method` | string | Nein | UUID einer Liste. Nur ihre Einträge. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/ip/?address=203.0.113.0" \
  -H "token: YOUR_API_KEY"
```

Antwort (`200`):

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

**POST: eine Adresse hinzufügen**

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `address` | string | Ja | IPv4 oder IPv6. Kann später nicht geändert werden. |
| `auth_method` | string | Ja | UUID der IP-Adressliste. |
| `action` | string | Ja | `allow` oder `deny`. |
| `prefix_length` | integer | Nein | Größe des Netzwerks, zum Beispiel `24`. Bei einer einzelnen Adresse weglassen. |
| `description` | string | Nein | Nur zur Information. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"address": "203.0.113.0", "prefix_length": 24, "auth_method": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "action": "allow", "description": "Main office"}'
```

Antwort (`201`):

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

**PUT: eine Adresse ändern**

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `address` und `auth_method` | string | Ja | Wählen den Eintrag aus. |
| `prefix_length` | integer | Bei Netzwerken | Muss mit dem Eintrag übereinstimmen. |
| `uuid` | string | Nein | Wählt den Eintrag aus. Statt der obigen Felder verwenden. |
| `action` | string | Nein | `allow` oder `deny`. |
| `description` | string | Nein | Nur zur Information. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "enabled": false}'
```

Antwort (`200`):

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

**DELETE: eine Adresse entfernen**

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `address` und `auth_method` | string | Ja | Wählen den Eintrag aus. |
| `prefix_length` | integer | Bei Netzwerken | Muss mit dem Eintrag übereinstimmen. |
| `uuid` | string | Nein | Wählt den Eintrag aus. Statt der obigen Felder verwenden. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Antwort (`200`):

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

Diese Endpoints erfordern einen Schlüssel mit **Cluster verwalten**.

### manage_cluster/status

`GET` oder `POST`, ohne Felder. Gibt den Status des Clusters und jedes Workers zurück.

```bash
curl https://vpn.example.com/api/v2/manage_cluster/status/ \
  -H "token: YOUR_API_KEY"
```

Antwort (`200`):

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

`PUT` oder `POST`. Aktiviert oder deaktiviert Worker und WireGuard auf dem primären Server in einer einzigen Anfrage. Alles wird geprüft, bevor etwas geändert wird.

| Feld | Typ | Erforderlich | Beschreibung |
|---|---|---|---|
| `workers` | object | Nein | UUID jedes Workers, mit `true` oder `false`. |
| `primary_wireguard` | boolean | Nein | Schaltet WireGuard auf dem primären Server ein oder aus. Ausschalten ist nur im Spiegelmodus möglich. |
| `skip_reload` | boolean | Nein | Speichert, ohne die Schnittstellen des primären Servers zu starten oder zu stoppen. |

Senden Sie mindestens `workers` oder `primary_wireguard`.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_cluster/manage_status/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"workers": {"xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": false}}'
```

Antwort (`200`):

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

Worker synchronisieren sich etwa einmal pro Minute. Bevor Sie den primären Server ausschalten, vergewissern Sie sich, dass ein Worker online ist.

## Alte API {#legacy-api}

Für bestehende Integrationen gibt es noch eine ältere, rein lesende API. Verwenden Sie für alles Neue die Endpoints oben.

Sie ist standardmäßig ausgeschaltet. Zum Einschalten legen Sie im Volume `wireguard` die Datei `api_key` mit einer zufälligen UUID an:

```bash
docker exec wireguard-webadmin sh -c 'python -c "import uuid; print(uuid.uuid4())" > /etc/wireguard/api_key && cat /etc/wireguard/api_key'
```

Der Schlüssel steht in der Adresse und gibt Zugang zu allen Instanzen. Alle verwenden `GET`:

| Adresse | Rückgabe |
|---|---|
| `/api/instance_info/?key=KEY` | Einstellungen der Instanzen, etwa Port, Adresse und DNS |
| `/api/peer_list/?key=KEY` | Peers jeder Instanz mit ihren Adressen und dem letzten Handshake |
| `/api/wireguard_status/?key=KEY` | Live-Status, wie bei [`wireguard_status`](#wireguard_status) |

Die ersten beiden akzeptieren `instance=wg0`, um nur eine Instanz zurückzugeben.

> [!WARNING]
> Schlüssel in Adressen landen in Server- und Proxy-Protokollen. Löschen Sie die Datei, um diese API auszuschalten.
