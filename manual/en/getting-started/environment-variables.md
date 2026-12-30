---
title: Environment variables
description: Every setting available in the .env file.
weight: 40
---

# Environment variables

These settings live in the `.env` file, next to `docker-compose.yml`. After editing it, run `docker compose up -d` to recreate the containers with the new values.

## Address and access

| Variable | Default | Description |
|---|---|---|
| `SERVER_ADDRESS` | Required | Address of the panel as typed in the browser, without `https://`. If it does not match, sign-in fails with a CSRF error. |
| `EXTRA_ALLOWED_HOSTS` | Empty | Other addresses for the panel, separated by commas. Add the port if it is not the standard one: `panel.example.com,10.188.0.1:8000`. |
| `VPN_CLIENTS_CAN_ACCESS_DJANGO` | `False` | Lets VPN clients open the panel directly on port 8000. |

Leave `VPN_CLIENTS_CAN_ACCESS_DJANGO` off unless you need a way in that does not depend on Caddy. When you turn it on, also add the address to `EXTRA_ALLOWED_HOSTS`, for example `10.188.0.1:8000`. That connection does not use HTTPS, and it bypasses any App Gateway policy that protects the panel.

## General

| Variable | Default | Description |
|---|---|---|
| `TIMEZONE` | Set it yourself | Time zone of the server, such as `Europe/Berlin`. Schedules and expiration dates follow it. |
| `DEBUG_MODE` | `False` | Shows detailed error pages. Keep it off in production: they reveal internal information. |
| `WIREGUARD_MTU` | `1420` | MTU of the interfaces and of the client configurations, from 1280 to 9000. |

After changing `WIREGUARD_MTU`, install the configuration again on the clients. They keep the old value until then.

## Applying changes

| Variable | Default | Description |
|---|---|---|
| `DISABLE_AUTO_APPLY` | `False` | Set it to `true` to apply changes yourself, using the notices in the panel. |

Peer schedules and VPN Portal sessions always start and end on time, whatever this setting says.

## Status cache

The panel reads the state of the peers at regular intervals and keeps recent readings, so pages load quickly and show throughput right away.

| Variable | Default | Description |
|---|---|---|
| `WIREGUARD_STATUS_CACHE_ENABLED` | `True` | Turns the cache on. [Clusters](../system/cluster.md) require it. |
| `WIREGUARD_STATUS_CACHE_REFRESH_INTERVAL` | `60` | Seconds between readings: `30`, `60`, `150` or `300`. |
| `WIREGUARD_STATUS_CACHE_WEB_LOAD_PREVIOUS_COUNT` | `9` | How many earlier readings the peer list loads, from 0 to 9. |
