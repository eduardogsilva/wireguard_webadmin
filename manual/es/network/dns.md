---
title: DNS
description: Responda a las consultas DNS de los clientes de la VPN, dé nombre a los hosts internos y bloquee dominios no deseados.
weight: 10
source_hash: 06213060a1cb
---

# DNS

El servicio DNS integrado responde a las consultas de los clientes de la VPN. Puede dar nombre a sus hosts internos y bloquear dominios no deseados, y reenvía todo lo demás a los servidores DNS que elija.

## Hacer que los clientes lo usen {#make-clients-use-it}

En la [instancia](../vpn/instances.md), ponga en **DNS primario** la dirección interna de la instancia, como `10.188.0.1`. Las instancias nuevas ya vienen así. Los clientes configurados con otro servidor DNS necesitan de nuevo la configuración.

> [!NOTE]
> Si también define un **DNS secundario** público, los clientes pueden consultarlo en cualquier momento y saltarse sus nombres internos y filtros. Déjelo vacío si depende de ellos.

## Servidores upstream {#upstream-servers}

**DNS primario** y **DNS secundario**, en los ajustes de DNS, son los servidores que responden a todo lo que no está definido aquí. Los valores predeterminados son `1.1.1.1` y `1.0.0.1`. Solo los administradores pueden cambiarlos.

## Hosts estáticos {#static-hosts}

Añada un hostname y la dirección IP a la que debe resolver:

| Hostname | Coincide con |
|---|---|
| `intranet.example.com` | Solo ese nombre |
| `*.example.com` | `example.com` y todos sus subdominios |

Los nombres necesitan al menos dos partes, así que `intranet` por sí solo no se acepta. Para que se pueda escribir solo la primera parte, configure **Dominios de búsqueda DNS** en la instancia.

## Listas de filtros {#filter-lists}

Las listas de filtros bloquean dominios, como los que se usan para anuncios y malware. Se incluyen algunas listas conocidas, todas deshabilitadas.

1. Actualice la lista para descargarla.
2. Habilítela.

Puede añadir su propia lista con su URL. Se admiten listas en los formatos *hosts* y *dnsmasq*. Las listas no se actualizan solas: actualícelas de vez en cuando.

Si un sitio deja de funcionar después de habilitar una lista, deshabilítela para confirmar la causa.

## Aplicar los cambios {#apply-changes}

Los cambios en los hosts estáticos y las listas se aplican al guardarlos. Si ve un aviso de cambios pendientes, haga clic en **Aplicar**. Los dispositivos y navegadores conservan las respuestas DNS durante un tiempo, así que un cambio puede tardar unos minutos en verse en un cliente.
