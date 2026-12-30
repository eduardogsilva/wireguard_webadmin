---
title: Variables de entorno
description: Todos los ajustes disponibles en el archivo .env.
weight: 40
source_hash: fc9fddfa94e2
---

# Variables de entorno

Estos ajustes están en el archivo `.env`, junto a `docker-compose.yml`. Después de editarlo, ejecute `docker compose up -d` para volver a crear los contenedores con los nuevos valores.

## Dirección y acceso {#address-and-access}

| Variable | Predeterminado | Descripción |
|---|---|---|
| `SERVER_ADDRESS` | Obligatorio | Dirección del panel tal como se escribe en el navegador, sin `https://`. Si no coincide, el inicio de sesión falla con un error de CSRF. |
| `EXTRA_ALLOWED_HOSTS` | Vacío | Otras direcciones del panel, separadas por comas. Añada el puerto si no es el estándar: `panel.example.com,10.188.0.1:8000`. |
| `VPN_CLIENTS_CAN_ACCESS_DJANGO` | `False` | Permite que los clientes de la VPN abran el panel directamente en el puerto 8000. |

Deje `VPN_CLIENTS_CAN_ACCESS_DJANGO` desactivado, a menos que necesite una vía de entrada que no dependa de Caddy. Si lo activa, añada también la dirección a `EXTRA_ALLOWED_HOSTS`, por ejemplo `10.188.0.1:8000`. Esa conexión no usa HTTPS y elude cualquier política del App Gateway que proteja el panel.

## General

| Variable | Predeterminado | Descripción |
|---|---|---|
| `TIMEZONE` | Defínalo usted | Zona horaria del servidor, como `Europe/Berlin`. Las programaciones y las fechas de caducidad la siguen. |
| `DEBUG_MODE` | `False` | Muestra páginas de error detalladas. Manténgalo desactivado en producción: revelan información interna. |
| `WIREGUARD_MTU` | `1420` | MTU de las interfaces y de las configuraciones de los clientes, de 1280 a 9000. |

Después de cambiar `WIREGUARD_MTU`, vuelva a instalar la configuración en los clientes. Hasta entonces, conservan el valor anterior.

## Aplicación de los cambios {#applying-changes}

| Variable | Predeterminado | Descripción |
|---|---|---|
| `DISABLE_AUTO_APPLY` | `False` | Póngalo en `true` para aplicar los cambios usted mismo, mediante los avisos del panel. |

Las programaciones de peers y las sesiones del VPN Portal siempre empiezan y terminan a su hora, sea cual sea este ajuste.

## Caché de estado {#status-cache}

El panel lee el estado de los peers a intervalos regulares y guarda las lecturas recientes, para que las páginas carguen rápido y muestren el rendimiento al instante.

| Variable | Predeterminado | Descripción |
|---|---|---|
| `WIREGUARD_STATUS_CACHE_ENABLED` | `True` | Activa la caché. Los [clusters](../system/cluster.md) la necesitan. |
| `WIREGUARD_STATUS_CACHE_REFRESH_INTERVAL` | `60` | Segundos entre lecturas: `30`, `60`, `150` o `300`. |
| `WIREGUARD_STATUS_CACHE_WEB_LOAD_PREVIOUS_COUNT` | `9` | Cuántas lecturas anteriores carga la lista de peers, de 0 a 9. |
