---
title: Referencia de la API
description: Todos los endpoints y métodos, con campos, ejemplos y respuestas.
weight: 20
source_hash: b72e02b97441
---

# Referencia de la API

Todas las rutas empiezan por `/api/v2/` y terminan con una barra. Consulte la [visión general](overview.md) para las claves y los códigos de error. El panel también tiene una referencia que siempre corresponde a su versión, en `/manage_api/v2/docs/`.

## Todos los endpoints {#all-endpoints}

| Endpoint | Métodos | Qué hace |
|---|---|---|
| [`peer_list`](#peer_list) | `GET` `POST` | Lista los peers de una instancia |
| [`peer_detail`](#peer_detail) | `GET` `POST` | Muestra un peer, con sus claves y rutas |
| [`manage_peer`](#manage_peer) | `POST` `PUT` `DELETE` | Crea, cambia y elimina peers |
| [`peer_invite`](#peer_invite) | `POST` | Crea una invitación VPN y puede enviarla por correo |
| [`peer_traffic`](#peer_traffic) | `GET` `POST` | Muestra cuánto descargó y subió un peer |
| [`wireguard_status`](#wireguard_status) | `GET` `POST` | Muestra el estado en tiempo real de las interfaces y los peers |
| [`manage_dns_record`](#manage_dns_record) | `POST` `PUT` `DELETE` | Crea, cambia y elimina registros DNS |
| [`manage_gatekeeper/options`](#manage_gatekeeperoptions) | `GET` | Lista los métodos de autenticación y los grupos |
| [`manage_gatekeeper/user`](#manage_gatekeeperuser) | `GET` `POST` `PUT` `DELETE` | Administra usuarios con contraseña |
| [`manage_gatekeeper/email`](#manage_gatekeeperemail) | `GET` `POST` `PUT` `DELETE` | Administra los correos permitidos |
| [`manage_gatekeeper/domain`](#manage_gatekeeperdomain) | `GET` `POST` `PUT` `DELETE` | Administra los dominios permitidos |
| [`manage_gatekeeper/ip`](#manage_gatekeeperip) | `GET` `POST` `PUT` `DELETE` | Administra las listas de direcciones IP |
| [`manage_cluster/status`](#manage_clusterstatus) | `GET` `POST` | Muestra el estado del cluster |
| [`manage_cluster/manage_status`](#manage_clustermanage_status) | `PUT` `POST` | Habilita y deshabilita workers |

## Convenciones {#conventions}

- Con `GET`, envíe los campos como parámetros de consulta. Con los demás métodos, envíelos como JSON.
- Cuando un endpoint acepta tanto `GET` como `POST` para leer datos, ambos hacen lo mismo.
- Las instancias se escriben como `wg0`, `wg1`, etc.
- Las fechas usan el formato ISO 8601, como `2026-01-31T18:00:00-03:00`. Sin desfase horario, siguen la zona horaria del servidor.
- Cuando un peer se selecciona por `peer_uuid` o `peer_public_key`, envíe solo uno de los dos.

## Peers

### peer_list

`GET` o `POST`. Lista los peers de una instancia.

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `instance` | string | Sí | Instancia, como `wg0`. |

```bash
curl "https://vpn.example.com/api/v2/peer_list/?instance=wg0" \
  -H "token: YOUR_API_KEY"
```

Respuesta (`200`):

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

Un peer solo puede conectarse cuando `suspended`, `disabled_by_schedule` y `disabled_by_session` son todos `false`.

### peer_detail

`GET` o `POST`. Devuelve todo sobre un peer.

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `instance` | string | Sí | Instancia, como `wg0`. |
| `peer_uuid` o `peer_public_key` | string | Sí | Selecciona el peer. |

```bash
curl "https://vpn.example.com/api/v2/peer_detail/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" \
  -H "token: YOUR_API_KEY"
```

Respuesta (`200`):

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
> La respuesta incluye la clave privada del peer. No la escriba en los registros.

### manage_peer

Crea (`POST`), cambia (`PUT`) y elimina (`DELETE`) peers.

**POST: crear un peer**

Solo `instance` es obligatorio. Las claves, la dirección y los valores predeterminados de la instancia se rellenan automáticamente.

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `instance` | string | Sí | Instancia, como `wg0`. |
| `name` | string | No | Hasta 100 caracteres. |
| `allowed_ip` | string | No | Dirección principal. Si se omite, el peer recibe la siguiente libre. |
| `announced_networks` | list | No | Redes detrás del peer, como `["192.168.50.0/24"]`. Sustituye la lista actual. |
| `client_routes` | list | No | Rutas del cliente. Sustituye la lista actual. Se rechaza si la plantilla de enrutamiento tiene activado **Permitir Rutas Personalizadas del Par**. |
| `routing_template_uuid` | string | No | [Plantilla de enrutamiento](../vpn/routing-templates.md) de la misma instancia. |
| `speed_profile_uuid` | string | No | [Perfil de velocidad](../vpn/speed-profiles.md). `null` significa sin límite. |
| `public_key`, `private_key`, `pre_shared_key` | string | No | Claves del peer. |
| `persistent_keepalive` | integer | No | En segundos. |
| `endpoint` | string | No | Dirección de un [servidor remoto](../vpn/remote-servers.md), como `host:port`. |
| `active_worker_uuid` | string | No | Worker que se conecta al endpoint, en modo espejo. `null` significa el servidor primario. |
| `skip_reload` | boolean | No | Guarda sin aplicar. Consulte [Muchos cambios a la vez](overview.md#many-changes-at-once). |

Si envía su propia `public_key`, envíe también la `private_key` correspondiente. De lo contrario, la configuración del peer se crea con una clave privada que no corresponde.

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

Respuesta (`201`):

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

**PUT: cambiar un peer**

Solo cambian los campos que envíe. La dirección principal no se puede cambiar aquí.

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `instance` | string | Sí | Instancia, como `wg0`. |
| `peer_uuid` o `peer_public_key` | string | Sí | Selecciona el peer. |
| `name` | string | No | Una cadena vacía lo borra. |
| `suspended` | boolean | No | `true` suspende el peer, y `false` lo reactiva. |
| `suspend_reason` | string | No | Se muestra en la página del peer. |
| `announced_networks` | list | No | Redes detrás del peer, como `["192.168.50.0/24"]`. Sustituye la lista actual. |
| `client_routes` | list | No | Rutas del cliente. Sustituye la lista actual. Se rechaza si la plantilla de enrutamiento tiene activado **Permitir Rutas Personalizadas del Par**. |
| `routing_template_uuid` | string | No | [Plantilla de enrutamiento](../vpn/routing-templates.md) de la misma instancia. |
| `speed_profile_uuid` | string | No | [Perfil de velocidad](../vpn/speed-profiles.md). `null` significa sin límite. |
| `public_key`, `private_key`, `pre_shared_key` | string | No | Claves del peer. |
| `persistent_keepalive` | integer | No | En segundos. |
| `endpoint` | string | No | Dirección de un [servidor remoto](../vpn/remote-servers.md), como `host:port`. |
| `active_worker_uuid` | string | No | Worker que se conecta al endpoint, en modo espejo. `null` significa el servidor primario. |
| `skip_reload` | boolean | No | Guarda sin aplicar. Consulte [Muchos cambios a la vez](overview.md#many-changes-at-once). |

Un `endpoint` vacío convierte el peer de nuevo en uno normal.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "suspended": true, "suspend_reason": "On leave"}'
```

Respuesta (`200`):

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

**DELETE: eliminar un peer**

También elimina su historial de tráfico. Suspenda el peer si quiere conservarlo.

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `instance` | string | Sí | Instancia, como `wg0`. |
| `peer_uuid` o `peer_public_key` | string | Sí | Selecciona el peer. |
| `skip_reload` | boolean | No | Guarda sin aplicar. Consulte [Muchos cambios a la vez](overview.md#many-changes-at-once). |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Respuesta (`200`):

```json
{
  "status": "success",
  "message": "Peer deleted successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "reload": {"success": true, "message": "..."}
}
```

> [!NOTE]
> El cambio se guarda aunque no se haya podido actualizar la interfaz. Compruebe `reload.success` en la respuesta: cuando es `false`, `reload.message` indica el motivo.

### peer_invite

`POST`. Crea una [invitación VPN](../access/vpn-invite.md) para un peer. Si el peer ya tiene una, se renueva.

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `instance` | string | Sí | Instancia, como `wg0`. |
| `peer_uuid` o `peer_public_key` | string | Sí | Selecciona el peer. |
| `email` | string | No | Envía la invitación a esta dirección. **Correo habilitado** debe estar activado en los ajustes de la invitación VPN. |

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "email": "maria@example.com"}'
```

Respuesta (`200`):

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

El mensaje enviado por correo no contiene la contraseña. Envíela por otro canal. Los peers con endpoint no tienen invitaciones.

### peer_traffic

`GET` o `POST`. Devuelve el tráfico de un peer en un período, en bytes.

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `instance` | string | Sí | Instancia, como `wg0`. |
| `peer_uuid` o `peer_public_key` | string | Sí | Selecciona el peer. |
| `start` | string | Sí | Una fecha, o una fecha y hora. |
| `end` | string | No | Si se omite, el período termina ahora. |

```bash
curl "https://vpn.example.com/api/v2/peer_traffic/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx&start=2026-11-01&end=2026-11-15" \
  -H "token: YOUR_API_KEY"
```

Respuesta (`200`):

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

`start` y `end` en la respuesta son los límites realmente usados. Pueden diferir un poco de los solicitados, porque el [historial más antiguo](../vpn/traffic-history.md#how-long-it-is-kept) tiene menos detalle. La respuesta incluye un `warning` cuando la resolución es mayor de 5 minutos o cuando parte del período no tiene datos.

En una URL, escriba el `+` del desfase horario como `%2B`.

### wireguard_status

`GET` o `POST`, sin campos. Devuelve el estado en tiempo real de todas las interfaces, con los peers identificados por su clave pública.

```bash
curl https://vpn.example.com/api/v2/wireguard_status/ \
  -H "token: YOUR_API_KEY"
```

Respuesta (`200`):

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

- `latest-handshakes` es una marca de tiempo Unix, y `0` significa que el peer nunca se ha conectado.
- `transfer` está en bytes, visto desde el servidor: `tx` es lo que descargó el peer, y `rx`, lo que subió. Los contadores vuelven a cero cuando se reinicia la interfaz, así que use [`peer_traffic`](#peer_traffic) para los totales.
- En un cluster, `source_name`, `source_label` y `source_uuid` identifican el servidor al que se conectó el peer por última vez.
- Con la caché de estado activada, los datos pueden tener la antigüedad del [intervalo de actualización](../getting-started/environment-variables.md#status-cache).

## DNS

### manage_dns_record

Crea (`POST`), cambia (`PUT`) y elimina (`DELETE`) [hosts estáticos](../network/dns.md#static-hosts), identificados por su hostname.

**POST: crear un registro**

Se rechaza si el hostname ya existe.

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `hostname` | string | Sí | Acepta comodines, como `*.example.com`. |
| `ip_address` | string | Sí | Dirección IPv4. |
| `skip_reload` | boolean | No | Guarda sin aplicar. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.20"}'
```

Respuesta (`201`):

```json
{
  "status": "success",
  "message": "DNS record created successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.20",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**PUT: cambiar un registro**

Devuelve `404` si el hostname no existe, a menos que envíe `create_if_missing`.

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `hostname` | string | Sí | Acepta comodines, como `*.example.com`. |
| `ip_address` | string | Sí | Dirección IPv4. |
| `create_if_missing` | boolean | No | Crea el registro si no existe. |
| `skip_reload` | boolean | No | Guarda sin aplicar. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.21", "create_if_missing": true}'
```

Respuesta (`200`):

```json
{
  "status": "success",
  "message": "DNS record updated successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.21",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**DELETE: eliminar un registro**

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `hostname` | string | Sí | Acepta comodines, como `*.example.com`. |
| `skip_reload` | boolean | No | Guarda sin aplicar. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com"}'
```

Respuesta (`200`):

```json
{
  "status": "success",
  "message": "DNS record deleted successfully.",
  "hostname": "intranet.example.com",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

## Gatekeeper

Estos endpoints requieren una clave con **Gestionar Gatekeeper**. Administran las personas y direcciones que pueden [iniciar sesión](../access/gatekeeper.md) en el VPN Portal y el App Gateway. Los métodos de autenticación y los grupos se crean en el panel.

Todos funcionan igual:

- `GET` lista todo, o solo lo que coincide con los filtros enviados.
- `PUT` cambia solo los campos que envíe.
- `DELETE` devuelve los registros que se eliminaron.

Los usuarios, correos, dominios y direcciones IP comparten estos campos opcionales, en `POST` y `PUT`:

| Campo | Tipo | Descripción |
|---|---|---|
| `enabled` | boolean | Los registros nuevos están habilitados de forma predeterminada. |
| `valid_from` | string | Fecha en que empieza el acceso. `null` empieza de inmediato. |
| `valid_to` | string | Fecha en que termina el acceso. `null` no caduca nunca. |

`POST`, `PUT` y `DELETE` también aceptan `apply` (boolean). Solo hace falta cuando la [aplicación automática](../getting-started/environment-variables.md#applying-changes) está desactivada: `true` envía el cambio al App Gateway ahora, junto con cualquier otro cambio pendiente de este. El VPN Portal siempre usa los cambios de inmediato.

En las respuestas, `access_status` es `active`, `scheduled`, `expired` o `disabled`, y `gateway` indica si el cambio se aplicó al App Gateway.

### manage_gatekeeper/options

`GET`, sin campos. Lista los métodos de autenticación y los grupos, con los UUID que usan los demás endpoints.

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Respuesta (`200`):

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

`auth_type` es `local_password`, `totp`, `oidc`, `email_code` o `ip_address`.

### manage_gatekeeper/user

Usuarios que inician sesión con una [contraseña local](../access/gatekeeper.md#local-passwords). Las contraseñas y los secretos TOTP nunca se devuelven.

**GET: listar usuarios**

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `uuid` | string | No | Solo este usuario. |
| `username` | string | No | Solo este usuario. |
| `group` | string | No | UUID de un grupo. Solo sus miembros. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/user/?username=maria" \
  -H "token: YOUR_API_KEY"
```

Respuesta (`200`):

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

**POST: crear un usuario**

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `username` | string | Sí | No se puede cambiar después. |
| `password` | string | Sí | Al menos 8 caracteres, con una letra mayúscula, una minúscula y un número. |
| `groups` | list | Sí | UUID de los grupos. Con una lista vacía, el usuario no puede iniciar sesión en ningún sitio. |
| `email` | string | No | Solo como referencia. No permite que el usuario inicie sesión con OIDC ni con código por correo. |
| `totp_secret` | string | No | Base32, con al menos 26 caracteres. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "password": "<PASSWORD>", "groups": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Respuesta (`201`):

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

**PUT: cambiar un usuario**

Cambiar la contraseña o el secreto TOTP finaliza las sesiones abiertas del usuario.

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `uuid` o `username` | string | Sí | Selecciona el usuario. |
| `password` | string | No | Nueva contraseña. |
| `groups` | list | No | Sustituye la lista actual. |
| `email` | string | No | Solo como referencia. No permite que el usuario inicie sesión con OIDC ni con código por correo. |
| `totp_secret` | string | No | Una cadena vacía lo elimina. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "enabled": false}'
```

Respuesta (`200`):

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

**DELETE: eliminar un usuario**

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `uuid` o `username` | string | Sí | Selecciona el usuario. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria"}'
```

Respuesta (`200`):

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

Correos que pueden iniciar sesión con OIDC o código por correo.

Cada método de autenticación tiene su propio registro. Si envía dos métodos, `POST` crea dos registros, y `PUT` y `DELETE` actúan sobre ambos. Si uno de los métodos no tiene el correo, no se cambia nada y la respuesta es `404`.

**GET: listar correos**

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `uuid` | string | No | Solo este registro. |
| `email` | string | No | Solo los registros de este correo. |
| `auth_method` | string | No | UUID de un método. Solo sus registros. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/email/?email=maria@example.com" \
  -H "token: YOUR_API_KEY"
```

Respuesta (`200`):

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

**POST: permitir un correo**

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `email` | string | Sí | No se puede cambiar después. |
| `auth_methods` | list | Sí | UUID de métodos OIDC o de código por correo. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Respuesta (`201`):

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

**PUT: cambiar un correo**

Cambia solo `enabled`, `valid_from` y `valid_to`.

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `email` y `auth_methods` | string, list | Sí | Seleccionan los registros. |
| `uuid` | string | No | Selecciona un único registro. Úselo en lugar de `email` y `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Respuesta (`200`):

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

**DELETE: quitar un correo**

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `email` y `auth_methods` | string, list | Sí | Seleccionan los registros. |
| `uuid` | string | No | Selecciona un único registro. Úselo en lugar de `email` y `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Respuesta (`200`):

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

La respuesta incluye un `warning` si el método permite cualquier cuenta del proveedor, porque en ese caso no se usa la lista.

### manage_gatekeeper/domain

Dominios cuyas direcciones pueden iniciar sesión con OIDC o código por correo. Los subdominios no están incluidos.

Cada método de autenticación tiene su propio registro. Si envía dos métodos, `POST` crea dos registros, y `PUT` y `DELETE` actúan sobre ambos. Si uno de los métodos no tiene el dominio, no se cambia nada y la respuesta es `404`.

**GET: listar dominios**

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `uuid` | string | No | Solo este registro. |
| `domain` | string | No | Solo los registros de este dominio. |
| `auth_method` | string | No | UUID de un método. Solo sus registros. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/domain/?domain=example.com" \
  -H "token: YOUR_API_KEY"
```

Respuesta (`200`):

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

**POST: permitir un dominio**

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `domain` | string | Sí | No se puede cambiar después. |
| `auth_methods` | list | Sí | UUID de métodos OIDC o de código por correo. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Respuesta (`201`):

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

**PUT: cambiar un dominio**

Cambia solo `enabled`, `valid_from` y `valid_to`.

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `domain` y `auth_methods` | string, list | Sí | Seleccionan los registros. |
| `uuid` | string | No | Selecciona un único registro. Úselo en lugar de `domain` y `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Respuesta (`200`):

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

**DELETE: quitar un dominio**

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `domain` y `auth_methods` | string, list | Sí | Seleccionan los registros. |
| `uuid` | string | No | Selecciona un único registro. Úselo en lugar de `domain` y `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Respuesta (`200`):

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

La respuesta incluye un `warning` si el método permite cualquier cuenta del proveedor, porque en ese caso no se usa la lista.

### manage_gatekeeper/ip

Registros de una [lista de direcciones IP](../access/gatekeeper.md#ip-address-lists).

**GET: listar direcciones**

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `uuid` | string | No | Solo este registro. |
| `address` | string | No | Solo los registros de esta dirección. |
| `auth_method` | string | No | UUID de una lista. Solo sus registros. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/ip/?address=203.0.113.0" \
  -H "token: YOUR_API_KEY"
```

Respuesta (`200`):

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

**POST: añadir una dirección**

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `address` | string | Sí | IPv4 o IPv6. No se puede cambiar después. |
| `auth_method` | string | Sí | UUID de la lista de direcciones IP. |
| `action` | string | Sí | `allow` o `deny`. |
| `prefix_length` | integer | No | Tamaño de la red, como `24`. Omítalo para una sola dirección. |
| `description` | string | No | Solo como referencia. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"address": "203.0.113.0", "prefix_length": 24, "auth_method": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "action": "allow", "description": "Main office"}'
```

Respuesta (`201`):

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

**PUT: cambiar una dirección**

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `address` y `auth_method` | string | Sí | Seleccionan el registro. |
| `prefix_length` | integer | Para redes | Debe coincidir con el del registro. |
| `uuid` | string | No | Selecciona el registro. Úselo en lugar de los campos anteriores. |
| `action` | string | No | `allow` o `deny`. |
| `description` | string | No | Solo como referencia. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "enabled": false}'
```

Respuesta (`200`):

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

**DELETE: quitar una dirección**

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `address` y `auth_method` | string | Sí | Seleccionan el registro. |
| `prefix_length` | integer | Para redes | Debe coincidir con el del registro. |
| `uuid` | string | No | Selecciona el registro. Úselo en lugar de los campos anteriores. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Respuesta (`200`):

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

Estos endpoints requieren una clave con **Gestionar cluster**.

### manage_cluster/status

`GET` o `POST`, sin campos. Devuelve el estado del cluster y de cada worker.

```bash
curl https://vpn.example.com/api/v2/manage_cluster/status/ \
  -H "token: YOUR_API_KEY"
```

Respuesta (`200`):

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

`PUT` o `POST`. Habilita o deshabilita workers y WireGuard en el servidor primario, en una sola solicitud. Todo se comprueba antes de cambiar nada.

| Campo | Tipo | Obligatorio | Descripción |
|---|---|---|---|
| `workers` | object | No | UUID de cada worker, con `true` o `false`. |
| `primary_wireguard` | boolean | No | Activa o desactiva WireGuard en el servidor primario. Solo se puede desactivar en modo espejo. |
| `skip_reload` | boolean | No | Guarda sin iniciar ni detener las interfaces del servidor primario. |

Envíe al menos uno entre `workers` y `primary_wireguard`.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_cluster/manage_status/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"workers": {"xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": false}}'
```

Respuesta (`200`):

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

Los workers se sincronizan aproximadamente una vez por minuto. Si va a desactivar el servidor primario, asegúrese antes de que haya un worker en línea.

## API antigua {#legacy-api}

Todavía existe una API más antigua, de solo lectura, para las integraciones que ya la usan. Para cualquier cosa nueva, prefiera los endpoints anteriores.

Está desactivada de forma predeterminada. Para activarla, cree el archivo `api_key` con un UUID aleatorio en el volumen `wireguard`:

```bash
docker exec wireguard-webadmin sh -c 'python -c "import uuid; print(uuid.uuid4())" > /etc/wireguard/api_key && cat /etc/wireguard/api_key'
```

La clave va en la dirección y da acceso a todas las instancias. Todas estas usan `GET`:

| Dirección | Qué devuelve |
|---|---|
| `/api/instance_info/?key=KEY` | Ajustes de las instancias, como puerto, dirección y DNS |
| `/api/peer_list/?key=KEY` | Peers de cada instancia, con sus direcciones y el último handshake |
| `/api/wireguard_status/?key=KEY` | Estado en tiempo real, como en [`wireguard_status`](#wireguard_status) |

Las dos primeras aceptan `instance=wg0` para devolver una sola instancia.

> [!WARNING]
> Las claves en las direcciones acaban en los registros de servidores y proxies. Elimine el archivo para desactivar esta API.
