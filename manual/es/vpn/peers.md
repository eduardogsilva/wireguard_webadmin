---
title: Peers
description: Añada dispositivos, comparta su configuración y controle su acceso.
weight: 20
source_hash: 0a390d87d9f1
---

# Peers

Un peer es un dispositivo que se conecta a una instancia. Cree un peer por dispositivo: si dos dispositivos comparten una configuración, se desconectan continuamente entre sí.

Necesita el nivel **Gestor de peers** para crear o cambiar peers. Los usuarios **Solo lectura** pueden ver los peers y descargar su configuración, que incluye claves privadas.

## La lista de peers {#the-peer-list}

**Peers** muestra los peers de una instancia cada vez. Cada uno muestra su último handshake, el rendimiento, los totales transferidos y las direcciones. Puede buscar, filtrar por estado, alternar entre cuadrícula y lista, y arrastrar los peers en el orden que prefiera.

Un peer aparece como activo mientras su último handshake es reciente. WireGuard solo se comunica cuando hay tráfico, así que un dispositivo conectado pero inactivo puede parecer desconectado.

## Crear un peer {#create-a-peer}

Haga clic en **Crear peer**. El peer recibe sus claves, una clave precompartida y la siguiente dirección libre, junto con la plantilla de enrutamiento y el perfil de velocidad predeterminados de la instancia. Después puede ajustarlo en su página.

## Enviar la configuración al dispositivo {#send-the-configuration-to-the-device}

- Muestre el **Código QR** y escanéelo con la aplicación WireGuard.
- Descargue el **archivo de configuración** e impórtelo.
- Cree una [invitación VPN](../access/vpn-invite.md) para enviar un enlace temporal.

> [!NOTE]
> Los cambios en las rutas, el DNS, las claves o la dirección del servidor no llegan a los dispositivos ya configurados. Vuelva a instalar la configuración en ellos.

## Suspender un peer {#suspend-a-peer}

Suspender impide que un peer se conecte y conserva todo lo demás: sus claves, su dirección y su historial de tráfico. En **Estado de Peer** puede:

- suspenderlo o reactivarlo ahora;
- programar cualquiera de las dos cosas para más tarde, con al menos 10 minutos de antelación;
- anotar un motivo.

Para un acceso que se repite cada semana, use mejor el programador.

## Programar el acceso {#schedule-access}

Para que un peer solo se conecte ciertos días y a ciertas horas, cree una programación en el [Programador](scheduler.md) y selecciónela en **Agenda del peer**. La página del peer muestra entonces cuándo se habilitará y deshabilitará.

La programación empieza a actuar en su próximo cambio de estado, así que no bloquea el peer de inmediato. Consulte [Usarlo en un peer](scheduler.md#use-it-on-a-peer).

## Direcciones y rutas {#addresses-and-routes}

Un peer tiene dos listas de redes, y hacen cosas distintas.

### IP permitidas en el servidor {#allowed-ips-on-the-server}

Indican al servidor qué direcciones pertenecen al peer.

- **Prioridad 0** es la dirección del propio peer, dentro de la red de la instancia.
- **Prioridad 1 o superior** son redes *detrás* del peer. Añada `192.168.50.0/24` aquí si el peer es el router de una oficina y otros peers necesitan acceder a ella.

Una red solo se puede enrutar hacia un peer de una instancia, y hacia una sola instancia.

### Rutas en el cliente {#routes-on-the-client}

Indican al dispositivo qué tráfico enviar por la VPN y se escriben en su archivo de configuración. Sin rutas, el cliente lo envía todo (`0.0.0.0/0`).

Si muchos peers necesitan las mismas rutas, use una [plantilla de enrutamiento](routing-templates.md). Una plantilla también puede impedir que los peers tengan rutas propias.

> [!TIP]
> Para que los peers accedan a la red de una oficina, el peer de la oficina la anuncia en el lado del servidor, y los demás peers necesitan una ruta hacia ella en el lado del cliente.

## Otros ajustes {#other-settings}

| Ajuste | Descripción |
|---|---|
| **Keepalive persistente** | Segundos entre los paquetes que mantienen abierta la conexión a través de NAT. El valor predeterminado de 25 sirve para la mayoría de las redes. |
| **Perfil de velocidad** | [Límites](speed-profiles.md) de descarga y subida. |
| **Claves** | Sustituye las claves. El dispositivo necesita la nueva configuración, y su historial de tráfico se conserva. |
| **Endpoint** | Hace que este servidor se conecte a un [servidor WireGuard remoto](remote-servers.md). |

Si quita la clave privada de un peer, el panel ya no puede generar una configuración completa para él. El cliente debe añadir la clave a mano.

## Eliminar un peer {#delete-a-peer}

Eliminar un peer también elimina su historial de tráfico. Si puede necesitar el historial, suspenda el peer en su lugar.
