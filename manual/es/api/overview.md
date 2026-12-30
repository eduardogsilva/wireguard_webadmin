---
title: Visión general de la API
description: Cree una clave, haga su primera solicitud y procese las respuestas.
weight: 10
source_hash: 2b1319ad0f00
---

# Visión general de la API

La API permite que otros sistemas administren peers, invitaciones, registros DNS, cuentas de Gatekeeper y el cluster. Por ejemplo, su sistema de RR. HH. puede crear el acceso a la VPN de un nuevo empleado y deshabilitarlo cuando se marche.

Esta página trata de claves, solicitudes y ejemplos. Para ver todos los endpoints con sus métodos, campos y respuestas, consulte la [Referencia de la API](reference.md).

## Crear una clave {#create-a-key}

Los administradores crean las claves en **Claves de API**.

| Ajuste | Descripción |
|---|---|
| **Instancias permitidas** | Las instancias que la clave puede administrar. Si no selecciona ninguna, puede administrarlas todas. |
| **Gestionar cluster** | Permite usar los endpoints del cluster. |
| **Gestionar Gatekeeper** | Permite usar los endpoints de Gatekeeper. |
| **Habilitado** | Desactívelo para suspender la clave. |

Cree una clave para cada sistema, solo con los permisos que necesite. Así podrá revocar una sin afectar a las demás.

> [!WARNING]
> Una clave puede leer las claves privadas de los peers que administra. Guárdela como guardaría una contraseña. Si se filtra, vuelva a generar el token y el anterior dejará de funcionar de inmediato.

## Hacer una solicitud {#make-a-request}

Envíe la clave en el encabezado `token`. La dirección base es `/api/v2/`, y las rutas terminan con una barra.

```bash
curl -X POST https://vpn.example.com/api/v2/peer_list/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0"}'
```

Todas las respuestas son JSON y tienen un campo `status`, que es `success` o `error`. Los errores incluyen además `error_message`:

```json
{"status": "error", "error_message": "Invalid or missing WireGuard instance."}
```

| Código | Significado |
|---|---|
| `200` | Hecho |
| `201` | Creado |
| `400` | Falta algo en la solicitud o no es válido |
| `403` | La clave no es válida, está deshabilitada o no tiene permiso para hacer esto |
| `404` | El elemento no existe |
| `405` | El endpoint no acepta este método |
| `500` | El cambio no se pudo completar en el servidor |

## Ejemplo: crear un peer y enviar una invitación {#example-create-a-peer-and-send-an-invite}

Cree el peer:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

La respuesta contiene el `peer_uuid`. Úselo para crear y enviar la [invitación](../access/vpn-invite.md):

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "PEER_UUID", "email": "maria@example.com"}'
```

La respuesta a la segunda solicitud incluye la contraseña de la invitación. Envíesela a la persona por otro canal.

## Ejemplo: acceso temporal al VPN Portal {#example-temporary-access-to-the-vpn-portal}

Permita que un correo inicie sesión hasta una fecha determinada. Primero, obtenga el UUID del método de autenticación:

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Después, añada la dirección:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["METHOD_UUID"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Para todo lo demás que puede hacer, consulte la [Referencia de la API](reference.md#all-endpoints).

## Muchos cambios a la vez {#many-changes-at-once}

De forma predeterminada, cada cambio en un peer o un registro DNS se aplica al instante. Cuando haga muchos, envíe `"skip_reload": true` en todos menos en el último, para que la interfaz se recargue una sola vez.

## Si el panel está protegido por el App Gateway {#if-the-panel-is-protected-by-the-app-gateway}

Añada una ruta pública para `/api`, para que sus solicitudes no se envíen a la página de inicio de sesión. Consulte [Proteger el propio panel](../access/app-gateway.md#protect-the-panel-itself).
