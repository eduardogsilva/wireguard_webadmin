---
title: Historial de tráfico
description: Vea cuánto tráfico han usado los peers y las instancias a lo largo del tiempo.
weight: 70
source_hash: 5880b86ab9c9
---

# Historial de tráfico

El tráfico de cada peer e instancia se registra cada 5 minutos. Abra un peer o una instancia para ver su gráfico. El gráfico de un peer también muestra cuándo estuvo en línea, según sus handshakes.

## Cuánto tiempo se conserva {#how-long-it-is-kept}

Los datos más antiguos se promedian en intervalos más largos, para que el historial no crezca sin parar:

| Detalle | Se conserva unos |
|---|---|
| 5 minutos | 5 días |
| 30 minutos | 14 días |
| 2 horas | 64 días |
| 1 día | 2 años |

Un peer nuevo necesita unos minutos para mostrar sus primeros datos.

## Qué pasa con el historial cuando... {#what-happens-to-the-history-when}

- **cambia las claves de un peer**: se conserva.
- **suspende un peer**: se conserva.
- **elimina un peer**: también se elimina.

## Totales para facturación o informes {#totals-for-billing-or-reports}

El endpoint [`peer_traffic`](../api/reference.md#peer_traffic) devuelve los totales de descarga y subida de un peer entre dos fechas. Solicítelos mientras existan los datos detallados: los períodos más antiguos son menos exactos en sus extremos.
