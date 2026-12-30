---
title: Documentación
description: Instale, configure y use WireGuard WebAdmin.
weight: 1
source_hash: 5474fea380d8
---

# Documentación de WireGuard WebAdmin

WireGuard WebAdmin es una interfaz web autoalojada para WireGuard. Administra sus servidores VPN y sus peers, y añade lo que suele acompañar a una VPN: firewall, DNS, historial de tráfico, acceso de autoservicio para los usuarios y un gateway que publica aplicaciones internas detrás de un inicio de sesión.

## Empiece aquí {#start-here}

1. [Visión general](getting-started/overview.md): qué hace cada parte y cómo encajan entre sí.
2. [Instalación](getting-started/installation.md): ponga los contenedores en marcha.
3. [Primeros pasos](getting-started/first-steps.md): de un panel vacío a un dispositivo conectado.

## Encuentre lo que necesita {#find-what-you-need}

| Quiero... | Lea |
|---|---|
| Añadir un teléfono o un portátil a la VPN | [Peers](vpn/peers.md) |
| Enviar a alguien su configuración de VPN | [Invitación VPN](access/vpn-invite.md) |
| Permitir que las personas inicien sesión y obtengan su propio acceso a la VPN | [VPN Portal](access/vpn-portal.md) |
| Permitir el acceso a la VPN solo a ciertas horas | [Programador](vpn/scheduler.md) |
| Publicar una aplicación web interna detrás de un inicio de sesión | [App Gateway](access/app-gateway.md) |
| Administrar los usuarios del VPN Portal y del App Gateway | [Gatekeeper](access/gatekeeper.md) |
| Iniciar sesión con Google, Microsoft u otro proveedor | [Gatekeeper: OpenID Connect](access/gatekeeper.md#openid-connect) |
| Controlar a qué pueden acceder los peers | [Firewall](network/firewall.md) y [Plantillas de enrutamiento](vpn/routing-templates.md) |
| Ejecutar WireGuard en más de un servidor | [Cluster](system/cluster.md) |
| Automatizar tareas | [Visión general de la API](api/overview.md) y [Referencia de la API](api/reference.md) |
| Resolver un problema | [Solución de problemas](troubleshooting/common-problems.md) |

## Todas las páginas {#all-pages}

### Introducción {#getting-started}

- [Visión general](getting-started/overview.md)
- [Instalación](getting-started/installation.md)
- [Primeros pasos](getting-started/first-steps.md)
- [Variables de entorno](getting-started/environment-variables.md)
- [Actualización y copia de seguridad](getting-started/upgrade-and-backup.md)

### WireGuard

- [Instancias](vpn/instances.md)
- [Peers](vpn/peers.md)
- [Servidores remotos como peers](vpn/remote-servers.md)
- [Plantillas de enrutamiento](vpn/routing-templates.md)
- [Programador](vpn/scheduler.md)
- [Perfiles de velocidad](vpn/speed-profiles.md)
- [Historial de tráfico](vpn/traffic-history.md)

### Acceso {#access}

- [Gatekeeper](access/gatekeeper.md)
- [App Gateway](access/app-gateway.md)
- [Seguridad del App Gateway](access/app-gateway-security.md)
- [VPN Portal](access/vpn-portal.md)
- [Cómo usar el VPN Portal](access/vpn-portal-user-guide.md)
- [Invitación VPN](access/vpn-invite.md)

### Red {#network}

- [DNS](network/dns.md)
- [Firewall](network/firewall.md)

### Sistema {#system}

- [Usuarios y permisos](system/users.md)
- [Correo](system/email.md)
- [Cluster](system/cluster.md)
- [Consola](system/console.md)

### API

- [Visión general de la API](api/overview.md)
- [Referencia de la API](api/reference.md)

### Solución de problemas {#troubleshooting}

- [Problemas comunes](troubleshooting/common-problems.md)
- [Recuperar el acceso](troubleshooting/recovery.md)
