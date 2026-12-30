---
title: Visión general
description: Las partes de WireGuard WebAdmin y cómo funcionan juntas.
weight: 10
source_hash: 1ed26aacdee4
---

# Visión general

## Conceptos principales {#main-concepts}

- **Instancia**: una interfaz de WireGuard en el servidor, como `wg0`. Cada instancia tiene su propio puerto, sus claves y su red privada.
- **Peer**: un dispositivo o servidor remoto que pertenece a una instancia. Un peer tiene sus propias claves y una dirección en la red de la instancia.
- **Gatekeeper**: administra los usuarios del VPN Portal y del App Gateway, y cómo inician sesión: contraseñas, códigos de autenticación, proveedores OpenID Connect o códigos por correo.
- **App Gateway**: un proxy inverso que publica aplicaciones web por HTTPS y puede exigir antes un inicio de sesión de Gatekeeper.
- **VPN Portal**: una página donde las personas inician sesión con una cuenta de Gatekeeper y administran su propio acceso a la VPN.
- **Usuarios del panel**: las cuentas que administran WireGuard WebAdmin. Son independientes de los usuarios de Gatekeeper: un usuario del panel no puede iniciar sesión en el VPN Portal, y un usuario de Gatekeeper no puede abrir el panel.

## ¿Qué función de acceso debo usar? {#which-access-feature-should-i-use}

| Función | Ideal para | Quién crea el peer |
|---|---|---|
| Descarga o código QR | Sus propios dispositivos | Usted |
| [Invitación VPN](../access/vpn-invite.md) | Enviar una configuración a una persona | Usted |
| [VPN Portal](../access/vpn-portal.md) | Equipos, acceso temporal y acceso que exige iniciar sesión periódicamente | El usuario, dentro de las reglas que usted defina |
| [App Gateway](../access/app-gateway.md) | Aplicaciones web que las personas abren en un navegador, sin VPN | Nadie: no se necesita ningún peer |

### Dónde encaja Gatekeeper {#where-gatekeeper-fits-in}

El VPN Portal y el App Gateway no tienen usuarios propios. Ambos dependen de [Gatekeeper](../access/gatekeeper.md), donde administra cuentas, grupos y métodos de inicio de sesión en un solo lugar:

|  | Gatekeeper | VPN Portal | App Gateway |
|---|---|---|---|
| **Decide** | Quiénes son las personas y cómo inician sesión | Quién obtiene acceso a la VPN, durante cuánto tiempo y en cuántos dispositivos | Quién puede abrir cada aplicación |
| **Usted crea** | Usuarios, grupos, correos y dominios permitidos, métodos de autenticación | Perfiles | Aplicaciones y políticas de acceso |

La misma cuenta puede servir en ambos. Por ejemplo, alguien del grupo *Soporte* puede usar la VPN y abrir la wiki interna con la misma contraseña. Cuando deshabilita esa cuenta en Gatekeeper, la persona pierde el acceso a los dos.

Configure Gatekeeper antes de crear un perfil del VPN Portal o de proteger una aplicación. Las aplicaciones públicas no lo necesitan.

## Contenedores {#containers}

| Contenedor | Función |
|---|---|
| `wireguard-webadmin` | El panel, las interfaces de WireGuard y el firewall |
| `wireguard-webadmin-cron` | Ejecuta tareas programadas, como las programaciones de peers y el final de las sesiones del VPN Portal |
| `wireguard-webadmin-rrdtool` | Registra el historial de tráfico |
| `wireguard-webadmin-dns` | Responde a las consultas DNS de los clientes de la VPN |
| `wireguard-webadmin-caddy` | Se encarga de HTTPS y del App Gateway |
| `wireguard-webadmin-auth-gateway` | Muestra la página de inicio de sesión de las aplicaciones protegidas y comprueba el acceso |

Los dos últimos solo forman parte del archivo Compose que incluye Caddy.

## Aplicación de los cambios {#applying-changes}

De forma predeterminada, la mayoría de los cambios surten efecto en cuanto los guarda. Cuando queda algo por aplicar, el panel muestra un aviso con el botón para hacerlo.

Los cambios en las instancias y en el firewall son la excepción. Muestran el aviso **Actualización requerida**, con dos opciones:

- **Actualizar y recargar servicio** actualiza los peers y mantiene las conexiones actuales.
- **Actualizar y reiniciar servicio** detiene e inicia las interfaces. Úselo para una instancia nueva, una dirección nueva o cambios en el firewall. Los clientes conectados se interrumpen un momento.

Para revisar y aplicar cada cambio usted mismo, ponga [`DISABLE_AUTO_APPLY`](environment-variables.md#applying-changes) en `true`.
