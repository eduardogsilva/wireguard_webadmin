---
title: Consola
description: Ejecute comandos de diagnóstico desde el panel.
weight: 40
source_hash: a318eee55a0a
---

# Consola

La consola ejecuta un conjunto fijo de comandos de diagnóstico en el servidor, sin necesidad de SSH. Está disponible para los usuarios con el [permiso **Consola**](users.md#additional-permissions).

| Botón | Qué muestra |
|---|---|
| **iptables** | Las reglas activas de firewall y NAT, con contadores de paquetes |
| **ifconfig** | Las interfaces de red y sus direcciones |
| **processes** | Qué se está ejecutando en el contenedor |
| **wg show** | El estado de WireGuard, con todos los peers |
| **free -m** | Uso de memoria |
| **top** | Uso de CPU y memoria de los procesos |
| **route -n** | La tabla de rutas |
| **traceroute**, **ping** | Si se puede llegar a una dirección, y por qué camino |
| **dns test** | Si el servicio DNS responde |
| **flush cache** | Vacía la caché de estado, para que la siguiente lectura sea nueva |

Los comandos se ejecutan dentro del contenedor `wireguard-webadmin`. Muestran su red, no la red del host.
