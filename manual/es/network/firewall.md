---
title: Firewall
description: Controle el tráfico entre peers, instancias, su red e Internet.
weight: 20
source_hash: a49c49934916
---

# Firewall

El firewall controla el tráfico que pasa por el servidor: entre peers, entre instancias y desde la VPN hacia su red e Internet. No protege el servidor en sí. Para eso, use el firewall del host o de su proveedor de nube.

Necesita el nivel **Gestor de WireGuard**.

## Qué se permite de forma predeterminada {#what-is-allowed-by-default}

- Los peers pueden acceder a Internet a través del servidor.
- Los peers no pueden acceder a redes privadas (`10.0.0.0/8`, `172.16.0.0/12` y `192.168.0.0/16`) a través de la interfaz externa del servidor.
- Todo lo demás sigue los ajustes de **Política predeterminada**.

Para que los peers accedan a la red local del propio servidor, añada una regla **accept** para ella con el orden `0`, de modo que vaya antes de las reglas que rechazan las redes privadas.

## Política predeterminada {#default-policy}

| Ajuste | Descripción |
|---|---|
| **Política predeterminada de reenvío** | Qué pasa con el tráfico que no coincide con ninguna regla. |
| **Permitir tráfico entre peers** | Permite que los peers de la misma instancia se comuniquen entre sí. |
| **Permitir tráfico entre instancias** | Permite que los peers de instancias distintas se comuniquen entre sí. |
| **Interfaz WAN** | La interfaz que lleva a Internet. Dentro del contenedor suele ser `eth0`. |

**Restablecer firewall a valores predeterminados**, en la misma página, sustituye sus reglas por las originales.

## Reglas {#rules}

Hay dos grupos de reglas:

- **FORWARD** decide si el tráfico pasa. Acciones: accept, reject o drop.
- **POSTROUTING** se encarga de la traducción de direcciones (NAT) cuando el tráfico sale. Masquerade hace que el tráfico parezca provenir del servidor.

*Reject* avisa al remitente de que la conexión se rechazó, mientras que *drop* la descarta en silencio. Reject es más fácil de diagnosticar, porque los clientes fallan al instante en lugar de esperar.

### Crear una regla {#create-a-rule}

| Campo | Descripción |
|---|---|
| **Interfaz de entrada**, **Interfaz de salida** | De dónde viene el tráfico y adónde va. `wg+` significa cualquier interfaz de WireGuard. |
| **IP origen**, **IP destino** | Una dirección o una red. |
| **Peer de origen**, **Peer de destino** | Uno o más peers. La regla sigue su dirección si cambia. |
| **Incluir redes del peer de origen**, **Incluir redes del peer de destino** | Incluye las redes anunciadas por esos peers. |
| **No origen**, **No destino** | Coincide con todo excepto lo que seleccionó. |
| **Protocolo**, **Puerto de destino** | Un puerto, como `443`, o un rango, como `8000:8080`. |
| **Acción de la regla** | Qué hacer con el tráfico. |
| **Orden** | Las reglas se ejecutan del número más bajo al más alto. Decide la primera que coincide. |

Puede dejar vacíos los estados de conexión. Las respuestas a conexiones ya aceptadas siempre se permiten.

### Ejemplo: dar a los contratistas acceso a un servidor {#example-give-contractors-access-to-one-server}

Suponga que los contratistas usan la red `10.188.1.0/24` y solo deben acceder a un servidor web en `192.168.50.10`, detrás del peer de una oficina:

1. Aceptar: origen `10.188.1.0/24`, destino `192.168.50.10/32`, TCP, puerto `443`, orden `5`.
2. Rechazar: origen `10.188.1.0/24`, orden `6`.

Ambas deben ir antes de la regla original que permite a la VPN acceder a Internet, que tiene el orden 10.

Un [perfil del VPN Portal](../access/vpn-portal.md) con una red reservada lo facilita, porque todos sus dispositivos comparten un rango.

### Orden de evaluación {#order-of-evaluation}

1. Conexiones establecidas
2. Consultas DNS a la VPN
3. [Políticas de rutas forzadas](../vpn/routing-templates.md#enforce-the-routes)
4. Redirección de puertos y sus reglas
5. Ajustes entre peers y entre instancias
6. Política de reenvío predeterminada

Por tanto, una regla accept no puede abrir una red bloqueada por una política de rutas forzada. Para ver las reglas que genera el panel, active la visualización de las reglas automáticas en la lista.

## Aplicar los cambios {#apply-changes}

Los cambios en el firewall no se aplican al guardarlos. Cuando termine de editar, haga clic en **Actualizar y reiniciar servicio** en el aviso **Actualización requerida**. La opción de *recargar* no basta aquí: las reglas se cargan cuando se inician las interfaces. Los clientes conectados se interrumpen un momento.

## Redirección de puertos {#port-forwarding}

La redirección de puertos hace que un servicio detrás de la VPN sea accesible desde Internet, a través de un puerto de su servidor.

| Campo | Descripción |
|---|---|
| **Protocolo**, **Puerto** | El puerto en su servidor. |
| **Peer** | El peer que ejecuta el servicio. |
| **Dirección IP**, **Instancia de WireGuard** | Úselos en lugar de un peer, para un dispositivo que está detrás de uno. |
| **Redirección de puerto** | El puerto en el destino, si es distinto. |
| **Añadir regla de reenvío (permitir)** | Acepta el tráfico en el firewall. Manténgalo activado, a menos que escriba su propia regla. |
| **Enmascarar origen** | Hace que las conexiones parezcan provenir del servidor. Úselo solo si el destino no puede enviar las respuestas por la VPN, porque oculta la dirección real de los visitantes. |

El puerto también debe estar publicado en el archivo Compose. Los puertos TCP 8080 a 8089 ya lo están. El puerto TCP 8000 y los puertos UDP de sus instancias no se pueden usar.

> [!TIP]
> Para aplicaciones web, use mejor el [App Gateway](../access/app-gateway.md). Añade HTTPS y puede exigir un inicio de sesión.
