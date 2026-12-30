---
title: Perfiles de velocidad
description: Limite la velocidad de descarga y subida de los peers.
weight: 60
source_hash: 06481304e93f
---

# Perfiles de velocidad

Un perfil de velocidad limita la rapidez con que un peer descarga y sube datos. Cada peer dispone del límite completo; no se reparte entre los peers que usan el perfil.

## Crear un perfil {#create-a-profile}

Vaya a **Perfiles de Velocidad** y haga clic en **Añadir Perfil**.

| Campo | Descripción |
|---|---|
| **Descarga (Mbit/s)** | Tráfico que llega al peer. `0` significa sin límite. |
| **Subida (Mbit/s)** | Tráfico que envía el peer. `0` significa sin límite. |
| **Ráfaga de descarga (MB)**, **Ráfaga de subida (MB)** | Datos que pueden pasar a toda velocidad antes de que se aplique el límite. |

Defina al menos uno de los dos límites.

Las velocidades están en mega*bits* por segundo, mientras que las herramientas de descarga suelen mostrar mega*bytes*. Un límite de 10 Mbit/s aparece como unos 1,25 MB/s.

Una ráfaga de 5 a 10 MB permite que las páginas web carguen rápido, mientras que las descargas largas se estabilizan en el límite.

## Aplicar un perfil {#apply-a-profile}

- **A un peer**: abra el peer y edite su límite de velocidad.
- **A los peers nuevos de una instancia**: selecciónelo como **Perfil de Velocidad Predeterminado** de la [instancia](instances.md). Los peers existentes no cambian.
- **A los usuarios del VPN Portal**: selecciónelo en el [perfil](../access/vpn-portal.md).

Los peers sin perfil no tienen límite.
