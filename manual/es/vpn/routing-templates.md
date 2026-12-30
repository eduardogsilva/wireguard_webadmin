---
title: Plantillas de enrutamiento
description: Reutilice las mismas rutas de cliente en muchos peers y hágalas obligatorias.
weight: 40
source_hash: 772971facc7f
---

# Plantillas de enrutamiento

Una plantilla de enrutamiento define qué tráfico envían los clientes por la VPN. Créela una vez y aplíquela a tantos peers de una instancia como quiera.

Necesita el nivel **Administrador** para administrar las plantillas. Los **gestores de peers** pueden aplicarlas a los peers.

## Tipos de ruta {#route-types}

| Tipo | Los clientes envían por la VPN | Uso típico |
|---|---|---|
| **Ruta predeterminada** | Todo el tráfico (`0.0.0.0/0`) | Proteger dispositivos en redes Wi-Fi públicas |
| **Rutas de Pares en la misma Interfaz** | Tráfico hacia las redes anunciadas por peers de la misma instancia | Acceder a otras oficinas |
| **Rutas de Todos los Pares** | Tráfico hacia las redes anunciadas por peers de todas las instancias | Varias instancias que trabajan juntas |
| **Rutas Personalizadas** | Tráfico hacia las redes que indique | Dar acceso a sistemas concretos |

Escriba las rutas personalizadas una por línea, como direcciones de red en notación CIDR: `192.168.50.0/24`, no `192.168.50.10/24`. Para todo el tráfico, use **Ruta predeterminada** en lugar de `0.0.0.0/0`.

## Opciones {#options}

- **Plantilla Predeterminada**: se asigna a los peers nuevos de la instancia. Cada instancia puede tener una.
- **Permitir Rutas Personalizadas del Par**: permite que peers individuales tengan rutas propias además de las de la plantilla.
- **Forzar Política de Enrutamiento**: bloquea el tráfico hacia cualquier red fuera de las rutas. Consulte más abajo.

## Hacer obligatorias las rutas {#enforce-the-routes}

Las rutas en la configuración del cliente son solo instrucciones para el cliente. Cualquiera puede editar el archivo y añadir otra red. Si la restricción importa, active **Forzar Política de Enrutamiento**: el firewall del servidor rechaza entonces todo lo que queda fuera de las rutas del peer.

Puede habilitarla en una plantilla o en toda la instancia. Las consultas DNS a la VPN siguen funcionando, y los peers con una ruta predeterminada no se restringen.

## Después de cambiar una plantilla {#after-changing-a-template}

Las reglas obligatorias cambian en el servidor al instante, pero los dispositivos conservan las rutas de la configuración que ya tienen. Vuelva a instalar la configuración en los clientes que necesiten las rutas nuevas.
