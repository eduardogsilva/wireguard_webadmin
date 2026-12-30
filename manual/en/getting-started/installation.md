---
title: Installation
description: Install WireGuard WebAdmin with Docker Compose.
weight: 20
---

# Installation

WireGuard WebAdmin runs on Docker. There are two Compose files to choose from:

| Compose file | Use it when |
|---|---|
| `docker-compose-caddy.yml` (recommended) | You want HTTPS set up for you, and features such as the App Gateway |
| `docker-compose-no-caddy.yml` | You already have a reverse proxy that handles HTTPS |

## Requirements

- A Linux server with Docker and Docker Compose. The kernel must support WireGuard, as current distributions do.
- A domain name that points to the server, such as `vpn.example.com`.
- These ports, open in the server's firewall and in your cloud provider's:

| Port | Used for |
|---|---|
| 80 and 443 TCP | The panel and published applications (with Caddy) |
| 51820-51839 UDP | WireGuard instances |
| 8080-8089 TCP | [Port forwarding](../network/firewall.md#port-forwarding), only if you use it |

The WireGuard and port forwarding ranges come from the Compose file. Edit its `ports` section if you need others.

## Install with Caddy

1. Create a directory and download the Compose file:

   ```bash
   mkdir wireguard_webadmin && cd wireguard_webadmin
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

2. Create a file named `.env` in the same directory:

   ```env
   SERVER_ADDRESS=vpn.example.com
   DEBUG_MODE=False
   TIMEZONE=America/New_York
   ```

   `SERVER_ADDRESS` must be exactly the address you will type in the browser, without `https://`. See [Environment variables](environment-variables.md) for the other settings.

3. Start the containers:

   ```bash
   docker compose up -d
   ```

4. Open `https://vpn.example.com` and create the first administrator.

> [!WARNING]
> Until the first account exists, anyone who opens the panel can create it. Do this step right after starting the containers.

Caddy requests the certificate on its own. This needs the domain to point to the server and port 80 or 443 to be reachable from the internet. If the certificate is not ready yet, wait a minute and reload the page.

## Install without Caddy

Follow the same steps with the other file:

```bash
wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-no-caddy.yml
```

The panel then listens on `127.0.0.1:8000`, so only the server itself can reach it. Point your reverse proxy to that address and have it:

- serve the panel over HTTPS;
- pass the original `Host` header;
- send the visitor's address in `X-Forwarded-For`.

The App Gateway is not available in this setup. The VPN Portal and VPN Invite still work through your own proxy.

## Next step

Continue with [First steps](first-steps.md) to connect your first device.
