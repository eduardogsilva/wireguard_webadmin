---
title: Dokumentacja API
description: Wszystkie endpointy i metody, z polami, przykładami i odpowiedziami.
weight: 20
source_hash: b72e02b97441
---

# Dokumentacja API

Wszystkie ścieżki zaczynają się od `/api/v2/` i kończą ukośnikiem. Klucze i kody błędów opisuje [przegląd](overview.md). Panel ma też dokumentację zawsze zgodną z Twoją wersją, pod adresem `/manage_api/v2/docs/`.

## Wszystkie endpointy {#all-endpoints}

| Endpoint | Metody | Działanie |
|---|---|---|
| [`peer_list`](#peer_list) | `GET` `POST` | Wyświetla peery instancji |
| [`peer_detail`](#peer_detail) | `GET` `POST` | Pokazuje jednego peera, z jego kluczami i trasami |
| [`manage_peer`](#manage_peer) | `POST` `PUT` `DELETE` | Tworzy, zmienia i usuwa peery |
| [`peer_invite`](#peer_invite) | `POST` | Tworzy zaproszenie VPN i może wysłać je e-mailem |
| [`peer_traffic`](#peer_traffic) | `GET` `POST` | Pokazuje, ile peer pobrał i wysłał |
| [`wireguard_status`](#wireguard_status) | `GET` `POST` | Pokazuje bieżący stan interfejsów i peerów |
| [`manage_dns_record`](#manage_dns_record) | `POST` `PUT` `DELETE` | Tworzy, zmienia i usuwa rekordy DNS |
| [`manage_gatekeeper/options`](#manage_gatekeeperoptions) | `GET` | Wyświetla metody uwierzytelniania i grupy |
| [`manage_gatekeeper/user`](#manage_gatekeeperuser) | `GET` `POST` `PUT` `DELETE` | Zarządza użytkownikami z hasłem |
| [`manage_gatekeeper/email`](#manage_gatekeeperemail) | `GET` `POST` `PUT` `DELETE` | Zarządza dozwolonymi adresami e-mail |
| [`manage_gatekeeper/domain`](#manage_gatekeeperdomain) | `GET` `POST` `PUT` `DELETE` | Zarządza dozwolonymi domenami |
| [`manage_gatekeeper/ip`](#manage_gatekeeperip) | `GET` `POST` `PUT` `DELETE` | Zarządza listami adresów IP |
| [`manage_cluster/status`](#manage_clusterstatus) | `GET` `POST` | Pokazuje stan klastra |
| [`manage_cluster/manage_status`](#manage_clustermanage_status) | `PUT` `POST` | Włącza i wyłącza workery |

## Konwencje {#conventions}

- Przy `GET` wysyłaj pola jako parametry zapytania. Przy pozostałych metodach wysyłaj je jako JSON.
- Gdy endpoint przyjmuje do odczytu zarówno `GET`, jak i `POST`, obie metody działają tak samo.
- Instancje zapisuje się jako `wg0`, `wg1` i tak dalej.
- Daty są w formacie ISO 8601, na przykład `2026-01-31T18:00:00-03:00`. Bez przesunięcia obowiązuje strefa czasowa serwera.
- Gdy wybierasz peera przez `peer_uuid` lub `peer_public_key`, wyślij tylko jedno z nich.

## Peery {#peers}

### peer_list

`GET` lub `POST`. Wyświetla peery instancji.

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `instance` | string | Tak | Instancja, na przykład `wg0`. |

```bash
curl "https://vpn.example.com/api/v2/peer_list/?instance=wg0" \
  -H "token: YOUR_API_KEY"
```

Odpowiedź (`200`):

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

Peer może się połączyć tylko wtedy, gdy `suspended`, `disabled_by_schedule` i `disabled_by_session` mają wartość `false`.

### peer_detail

`GET` lub `POST`. Zwraca wszystkie informacje o jednym peerze.

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `instance` | string | Tak | Instancja, na przykład `wg0`. |
| `peer_uuid` lub `peer_public_key` | string | Tak | Wybiera peera. |

```bash
curl "https://vpn.example.com/api/v2/peer_detail/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" \
  -H "token: YOUR_API_KEY"
```

Odpowiedź (`200`):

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
> Odpowiedź zawiera klucz prywatny peera. Nie zapisuj jej w logach.

### manage_peer

Tworzy (`POST`), zmienia (`PUT`) i usuwa (`DELETE`) peery.

**POST: utworzenie peera**

Wymagane jest tylko `instance`. Klucze, adres i wartości domyślne instancji zostaną uzupełnione automatycznie.

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `instance` | string | Tak | Instancja, na przykład `wg0`. |
| `name` | string | Nie | Do 100 znaków. |
| `allowed_ip` | string | Nie | Adres główny. Jeśli go pominiesz, peer dostanie następny wolny. |
| `announced_networks` | list | Nie | Sieci za peerem, na przykład `["192.168.50.0/24"]`. Zastępuje bieżącą listę. |
| `client_routes` | list | Nie | Trasy klienta. Zastępuje bieżącą listę. Odrzucane, jeśli szablon routingu ma włączone **Zezwól na trasy niestandardowe peera**. |
| `routing_template_uuid` | string | Nie | [Szablon routingu](../vpn/routing-templates.md) z tej samej instancji. |
| `speed_profile_uuid` | string | Nie | [Profil prędkości](../vpn/speed-profiles.md). `null` oznacza brak limitu. |
| `public_key`, `private_key`, `pre_shared_key` | string | Nie | Klucze peera. |
| `persistent_keepalive` | integer | Nie | W sekundach. |
| `endpoint` | string | Nie | Adres [zdalnego serwera](../vpn/remote-servers.md) w formacie `host:port`. |
| `active_worker_uuid` | string | Nie | Worker, który łączy się z endpointem, w trybie lustrzanym. `null` oznacza serwer główny. |
| `skip_reload` | boolean | Nie | Zapisuje bez stosowania. Zobacz [Wiele zmian naraz](overview.md#many-changes-at-once). |

Jeśli wysyłasz własny `public_key`, wyślij też pasujący `private_key`. W przeciwnym razie konfiguracja peera powstanie z kluczem prywatnym, który do niego nie pasuje.

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

Odpowiedź (`201`):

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

**PUT: zmiana peera**

Zmieniają się tylko wysłane pola. Adresu głównego nie można tu zmienić.

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `instance` | string | Tak | Instancja, na przykład `wg0`. |
| `peer_uuid` lub `peer_public_key` | string | Tak | Wybiera peera. |
| `name` | string | Nie | Pusty ciąg go czyści. |
| `suspended` | boolean | Nie | `true` zawiesza peera, a `false` ponownie go aktywuje. |
| `suspend_reason` | string | Nie | Widoczny na stronie peera. |
| `announced_networks` | list | Nie | Sieci za peerem, na przykład `["192.168.50.0/24"]`. Zastępuje bieżącą listę. |
| `client_routes` | list | Nie | Trasy klienta. Zastępuje bieżącą listę. Odrzucane, jeśli szablon routingu ma włączone **Zezwól na trasy niestandardowe peera**. |
| `routing_template_uuid` | string | Nie | [Szablon routingu](../vpn/routing-templates.md) z tej samej instancji. |
| `speed_profile_uuid` | string | Nie | [Profil prędkości](../vpn/speed-profiles.md). `null` oznacza brak limitu. |
| `public_key`, `private_key`, `pre_shared_key` | string | Nie | Klucze peera. |
| `persistent_keepalive` | integer | Nie | W sekundach. |
| `endpoint` | string | Nie | Adres [zdalnego serwera](../vpn/remote-servers.md) w formacie `host:port`. |
| `active_worker_uuid` | string | Nie | Worker, który łączy się z endpointem, w trybie lustrzanym. `null` oznacza serwer główny. |
| `skip_reload` | boolean | Nie | Zapisuje bez stosowania. Zobacz [Wiele zmian naraz](overview.md#many-changes-at-once). |

Pusty `endpoint` ponownie zmienia peera w zwykłego.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "suspended": true, "suspend_reason": "On leave"}'
```

Odpowiedź (`200`):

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

**DELETE: usunięcie peera**

Usuwa także jego historię ruchu. Jeśli chcesz ją zachować, zawieś peera.

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `instance` | string | Tak | Instancja, na przykład `wg0`. |
| `peer_uuid` lub `peer_public_key` | string | Tak | Wybiera peera. |
| `skip_reload` | boolean | Nie | Zapisuje bez stosowania. Zobacz [Wiele zmian naraz](overview.md#many-changes-at-once). |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Odpowiedź (`200`):

```json
{
  "status": "success",
  "message": "Peer deleted successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "reload": {"success": true, "message": "..."}
}
```

> [!NOTE]
> Zmiana zostaje zapisana, nawet jeśli nie udało się zaktualizować interfejsu. Sprawdź `reload.success` w odpowiedzi: gdy ma wartość `false`, powód podaje `reload.message`.

### peer_invite

`POST`. Tworzy [zaproszenie VPN](../access/vpn-invite.md) dla peera. Jeśli peer już je ma, zostaje odnowione.

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `instance` | string | Tak | Instancja, na przykład `wg0`. |
| `peer_uuid` lub `peer_public_key` | string | Tak | Wybiera peera. |
| `email` | string | Nie | Wysyła zaproszenie na ten adres. W ustawieniach zaproszenia VPN musi być włączone **E-mail włączony**. |

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "email": "maria@example.com"}'
```

Odpowiedź (`200`):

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

Wysłana wiadomość nie zawiera hasła. Przekaż je innym kanałem. Peery z endpointem nie mają zaproszeń.

### peer_traffic

`GET` lub `POST`. Zwraca ruch peera w danym okresie, w bajtach.

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `instance` | string | Tak | Instancja, na przykład `wg0`. |
| `peer_uuid` lub `peer_public_key` | string | Tak | Wybiera peera. |
| `start` | string | Tak | Data albo data i godzina. |
| `end` | string | Nie | Jeśli pominiesz to pole, okres kończy się teraz. |

```bash
curl "https://vpn.example.com/api/v2/peer_traffic/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx&start=2026-11-01&end=2026-11-15" \
  -H "token: YOUR_API_KEY"
```

Odpowiedź (`200`):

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

`start` i `end` w odpowiedzi to faktycznie użyte granice. Mogą się nieco różnić od żądanych, bo [starsza historia](../vpn/traffic-history.md#how-long-it-is-kept) jest mniej szczegółowa. Odpowiedź zawiera `warning`, gdy rozdzielczość jest gorsza niż 5 minut lub dla części okresu brakuje danych.

W adresie zapisuj znak `+` z przesunięcia strefy czasowej jako `%2B`.

### wireguard_status

`GET` lub `POST`, bez pól. Zwraca bieżący stan wszystkich interfejsów, z peerami oznaczonymi kluczem publicznym.

```bash
curl https://vpn.example.com/api/v2/wireguard_status/ \
  -H "token: YOUR_API_KEY"
```

Odpowiedź (`200`):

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

- `latest-handshakes` to uniksowy znacznik czasu, a `0` oznacza, że peer nigdy się nie połączył.
- `transfer` jest w bajtach, z punktu widzenia serwera: `tx` to dane pobrane przez peera, a `rx` to dane przez niego wysłane. Liczniki zerują się po restarcie interfejsu, więc do sum używaj [`peer_traffic`](#peer_traffic).
- W klastrze `source_name`, `source_label` i `source_uuid` wskazują serwer, z którym peer łączył się ostatnio.
- Gdy pamięć podręczna stanu jest włączona, dane mogą być tak stare, jak wynosi [odstęp odświeżania](../getting-started/environment-variables.md#status-cache).

## DNS

### manage_dns_record

Tworzy (`POST`), zmienia (`PUT`) i usuwa (`DELETE`) [hosty statyczne](../network/dns.md#static-hosts), rozpoznawane po nazwie hosta.

**POST: utworzenie rekordu**

Odrzucane, jeśli nazwa hosta już istnieje.

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `hostname` | string | Tak | Przyjmuje symbole wieloznaczne, na przykład `*.example.com`. |
| `ip_address` | string | Tak | Adres IPv4. |
| `skip_reload` | boolean | Nie | Zapisuje bez stosowania. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.20"}'
```

Odpowiedź (`201`):

```json
{
  "status": "success",
  "message": "DNS record created successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.20",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**PUT: zmiana rekordu**

Zwraca `404`, jeśli nazwa hosta nie istnieje, chyba że wyślesz `create_if_missing`.

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `hostname` | string | Tak | Przyjmuje symbole wieloznaczne, na przykład `*.example.com`. |
| `ip_address` | string | Tak | Adres IPv4. |
| `create_if_missing` | boolean | Nie | Tworzy rekord, jeśli nie istnieje. |
| `skip_reload` | boolean | Nie | Zapisuje bez stosowania. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.21", "create_if_missing": true}'
```

Odpowiedź (`200`):

```json
{
  "status": "success",
  "message": "DNS record updated successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.21",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**DELETE: usunięcie rekordu**

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `hostname` | string | Tak | Przyjmuje symbole wieloznaczne, na przykład `*.example.com`. |
| `skip_reload` | boolean | Nie | Zapisuje bez stosowania. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com"}'
```

Odpowiedź (`200`):

```json
{
  "status": "success",
  "message": "DNS record deleted successfully.",
  "hostname": "intranet.example.com",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

## Gatekeeper

Te endpointy wymagają klucza z uprawnieniem **Zarządzanie Gatekeeperem**. Zarządzają osobami i adresami, które mogą się [logować](../access/gatekeeper.md) do VPN Portal i App Gateway. Metody uwierzytelniania i grupy tworzy się w panelu.

Wszystkie działają tak samo:

- `GET` wyświetla wszystko albo tylko to, co pasuje do wysłanych filtrów.
- `PUT` zmienia tylko wysłane pola.
- `DELETE` zwraca usunięte wpisy.

Użytkownicy, adresy e-mail, domeny i adresy IP mają wspólne pola opcjonalne, w `POST` i `PUT`:

| Pole | Typ | Opis |
|---|---|---|
| `enabled` | boolean | Nowe wpisy są domyślnie włączone. |
| `valid_from` | string | Data rozpoczęcia dostępu. `null` oznacza początek od razu. |
| `valid_to` | string | Data zakończenia dostępu. `null` oznacza brak wygaśnięcia. |

`POST`, `PUT` i `DELETE` przyjmują też `apply` (boolean). Jest potrzebne tylko wtedy, gdy [automatyczne stosowanie](../getting-started/environment-variables.md#applying-changes) jest wyłączone: `true` wysyła zmianę do App Gateway od razu, razem ze wszystkimi innymi oczekującymi zmianami. VPN Portal zawsze używa zmian natychmiast.

W odpowiedziach `access_status` ma wartość `active`, `scheduled`, `expired` lub `disabled`, a `gateway` informuje, czy zmiana została zastosowana w App Gateway.

### manage_gatekeeper/options

`GET`, bez pól. Wyświetla metody uwierzytelniania i grupy, z identyfikatorami UUID używanymi przez pozostałe endpointy.

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Odpowiedź (`200`):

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

`auth_type` ma wartość `local_password`, `totp`, `oidc`, `email_code` lub `ip_address`.

### manage_gatekeeper/user

Użytkownicy, którzy logują się [hasłem lokalnym](../access/gatekeeper.md#local-passwords). Hasła i sekrety TOTP nigdy nie są zwracane.

**GET: lista użytkowników**

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `uuid` | string | Nie | Tylko ten użytkownik. |
| `username` | string | Nie | Tylko ten użytkownik. |
| `group` | string | Nie | UUID grupy. Tylko jej członkowie. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/user/?username=maria" \
  -H "token: YOUR_API_KEY"
```

Odpowiedź (`200`):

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

**POST: utworzenie użytkownika**

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `username` | string | Tak | Nie można tego później zmienić. |
| `password` | string | Tak | Co najmniej 8 znaków, w tym wielka litera, mała litera i cyfra. |
| `groups` | list | Tak | Identyfikatory UUID grup. Przy pustej liście użytkownik nigdzie się nie zaloguje. |
| `email` | string | Nie | Tylko informacyjnie. Nie pozwala użytkownikowi logować się przez OIDC ani kodem e-mail. |
| `totp_secret` | string | Nie | Base32, co najmniej 26 znaków. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "password": "<PASSWORD>", "groups": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Odpowiedź (`201`):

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

**PUT: zmiana użytkownika**

Zmiana hasła lub sekretu TOTP kończy otwarte sesje użytkownika.

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `uuid` lub `username` | string | Tak | Wybiera użytkownika. |
| `password` | string | Nie | Nowe hasło. |
| `groups` | list | Nie | Zastępuje bieżącą listę. |
| `email` | string | Nie | Tylko informacyjnie. Nie pozwala użytkownikowi logować się przez OIDC ani kodem e-mail. |
| `totp_secret` | string | Nie | Pusty ciąg go usuwa. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "enabled": false}'
```

Odpowiedź (`200`):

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

**DELETE: usunięcie użytkownika**

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `uuid` lub `username` | string | Tak | Wybiera użytkownika. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria"}'
```

Odpowiedź (`200`):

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

Adresy e-mail, które mogą logować się przez OIDC lub kodem e-mail.

Każda metoda uwierzytelniania ma własny wpis. Jeśli wyślesz dwie metody, `POST` utworzy dwa wpisy, a `PUT` i `DELETE` zadziałają na oba. Jeśli w jednej z metod nie ma tego adresu e-mail, nic się nie zmienia, a odpowiedź to `404`.

**GET: lista adresów e-mail**

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `uuid` | string | Nie | Tylko ten wpis. |
| `email` | string | Nie | Tylko wpisy tego adresu e-mail. |
| `auth_method` | string | Nie | UUID metody. Tylko jej wpisy. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/email/?email=maria@example.com" \
  -H "token: YOUR_API_KEY"
```

Odpowiedź (`200`):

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

**POST: zezwolenie na adres e-mail**

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `email` | string | Tak | Nie można tego później zmienić. |
| `auth_methods` | list | Tak | Identyfikatory UUID metod OIDC lub kodu e-mail. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Odpowiedź (`201`):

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

**PUT: zmiana adresu e-mail**

Zmienia tylko `enabled`, `valid_from` i `valid_to`.

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `email` i `auth_methods` | string, list | Tak | Wybierają wpisy. |
| `uuid` | string | Nie | Wybiera jeden wpis. Użyj zamiast `email` i `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Odpowiedź (`200`):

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

**DELETE: usunięcie adresu e-mail**

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `email` i `auth_methods` | string, list | Tak | Wybierają wpisy. |
| `uuid` | string | Nie | Wybiera jeden wpis. Użyj zamiast `email` i `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Odpowiedź (`200`):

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

Odpowiedź zawiera `warning`, jeśli metoda zezwala na każde konto dostawcy, bo wtedy lista nie jest używana.

### manage_gatekeeper/domain

Domeny, których wszystkie adresy mogą logować się przez OIDC lub kodem e-mail. Subdomeny nie są uwzględnione.

Każda metoda uwierzytelniania ma własny wpis. Jeśli wyślesz dwie metody, `POST` utworzy dwa wpisy, a `PUT` i `DELETE` zadziałają na oba. Jeśli w jednej z metod nie ma tej domeny, nic się nie zmienia, a odpowiedź to `404`.

**GET: lista domen**

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `uuid` | string | Nie | Tylko ten wpis. |
| `domain` | string | Nie | Tylko wpisy tej domeny. |
| `auth_method` | string | Nie | UUID metody. Tylko jej wpisy. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/domain/?domain=example.com" \
  -H "token: YOUR_API_KEY"
```

Odpowiedź (`200`):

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

**POST: zezwolenie na domenę**

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `domain` | string | Tak | Nie można tego później zmienić. |
| `auth_methods` | list | Tak | Identyfikatory UUID metod OIDC lub kodu e-mail. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Odpowiedź (`201`):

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

**PUT: zmiana domeny**

Zmienia tylko `enabled`, `valid_from` i `valid_to`.

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `domain` i `auth_methods` | string, list | Tak | Wybierają wpisy. |
| `uuid` | string | Nie | Wybiera jeden wpis. Użyj zamiast `domain` i `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Odpowiedź (`200`):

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

**DELETE: usunięcie domeny**

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `domain` i `auth_methods` | string, list | Tak | Wybierają wpisy. |
| `uuid` | string | Nie | Wybiera jeden wpis. Użyj zamiast `domain` i `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Odpowiedź (`200`):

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

Odpowiedź zawiera `warning`, jeśli metoda zezwala na każde konto dostawcy, bo wtedy lista nie jest używana.

### manage_gatekeeper/ip

Wpisy [listy adresów IP](../access/gatekeeper.md#ip-address-lists).

**GET: lista adresów**

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `uuid` | string | Nie | Tylko ten wpis. |
| `address` | string | Nie | Tylko wpisy tego adresu. |
| `auth_method` | string | Nie | UUID listy. Tylko jej wpisy. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/ip/?address=203.0.113.0" \
  -H "token: YOUR_API_KEY"
```

Odpowiedź (`200`):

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

**POST: dodanie adresu**

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `address` | string | Tak | IPv4 lub IPv6. Nie można tego później zmienić. |
| `auth_method` | string | Tak | UUID listy adresów IP. |
| `action` | string | Tak | `allow` lub `deny`. |
| `prefix_length` | integer | Nie | Rozmiar sieci, na przykład `24`. Pomiń dla pojedynczego adresu. |
| `description` | string | Nie | Tylko informacyjnie. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"address": "203.0.113.0", "prefix_length": 24, "auth_method": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "action": "allow", "description": "Main office"}'
```

Odpowiedź (`201`):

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

**PUT: zmiana adresu**

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `address` i `auth_method` | string | Tak | Wybierają wpis. |
| `prefix_length` | integer | Dla sieci | Musi zgadzać się z wpisem. |
| `uuid` | string | Nie | Wybiera wpis. Użyj zamiast pól powyżej. |
| `action` | string | Nie | `allow` lub `deny`. |
| `description` | string | Nie | Tylko informacyjnie. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "enabled": false}'
```

Odpowiedź (`200`):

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

**DELETE: usunięcie adresu**

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `address` i `auth_method` | string | Tak | Wybierają wpis. |
| `prefix_length` | integer | Dla sieci | Musi zgadzać się z wpisem. |
| `uuid` | string | Nie | Wybiera wpis. Użyj zamiast pól powyżej. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Odpowiedź (`200`):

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

Te endpointy wymagają klucza z uprawnieniem **Zarządzaj klastrem**.

### manage_cluster/status

`GET` lub `POST`, bez pól. Zwraca stan klastra i każdego workera.

```bash
curl https://vpn.example.com/api/v2/manage_cluster/status/ \
  -H "token: YOUR_API_KEY"
```

Odpowiedź (`200`):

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

`PUT` lub `POST`. Włącza lub wyłącza workery oraz WireGuard na serwerze głównym w jednym żądaniu. Wszystko jest sprawdzane, zanim cokolwiek się zmieni.

| Pole | Typ | Wymagane | Opis |
|---|---|---|---|
| `workers` | object | Nie | UUID każdego workera, z wartością `true` lub `false`. |
| `primary_wireguard` | boolean | Nie | Włącza lub wyłącza WireGuard na serwerze głównym. Wyłączyć można go tylko w trybie lustrzanym. |
| `skip_reload` | boolean | Nie | Zapisuje bez uruchamiania i zatrzymywania interfejsów serwera głównego. |

Wyślij co najmniej `workers` lub `primary_wireguard`.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_cluster/manage_status/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"workers": {"xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": false}}'
```

Odpowiedź (`200`):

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

Workery synchronizują się mniej więcej raz na minutę. Zanim wyłączysz serwer główny, upewnij się, że jakiś worker jest online.

## Starsze API {#legacy-api}

Dla integracji, które już go używają, wciąż istnieje starsze API tylko do odczytu. Do wszystkiego nowego wybieraj endpointy opisane powyżej.

Jest domyślnie wyłączone. Aby je włączyć, utwórz w wolumenie `wireguard` plik `api_key` z losowym UUID:

```bash
docker exec wireguard-webadmin sh -c 'python -c "import uuid; print(uuid.uuid4())" > /etc/wireguard/api_key && cat /etc/wireguard/api_key'
```

Klucz jest częścią adresu i daje dostęp do wszystkich instancji. Wszystkie używają `GET`:

| Adres | Co zwraca |
|---|---|
| `/api/instance_info/?key=KEY` | Ustawienia instancji, takie jak port, adres i DNS |
| `/api/peer_list/?key=KEY` | Peery każdej instancji, z adresami i ostatnim handshake |
| `/api/wireguard_status/?key=KEY` | Bieżący stan, jak w [`wireguard_status`](#wireguard_status) |

Dwa pierwsze przyjmują `instance=wg0`, aby zwrócić tylko jedną instancję.

> [!WARNING]
> Klucze w adresach trafiają do logów serwerów i proxy. Usuń plik, aby wyłączyć to API.
