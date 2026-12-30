---
title: Cluster
description: Run WireGuard on several servers, managed from one panel.
weight: 30
---

# Cluster

A cluster has one **primary server**, which runs the panel, and one or more **workers**. You manage everything on the primary, and the workers receive their configuration from it.

## Choose a mode

| | Mirror | Distributed |
|---|---|---|
| **Instances** | Every server runs all of them | Each instance runs on one server |
| **Peers connect to** | Any server | The server of their instance |
| **Good for** | Availability, and servers in several regions | Separate sites, or spreading the load |

In mirror mode, each server only routes to the peers connected to it. Two peers on different servers do not reach each other through the VPN, so distributed mode is a better fit if you need fixed paths between sites.

In distributed mode, firewall rules cannot be tied to a specific interface such as `wg0`. Use addresses or `wg+` instead.

## Set up the cluster

### 1. Enable it on the primary server

Open **Cluster**, go to the settings, choose the mode and turn on **Cluster Enabled**. The [status cache](../getting-started/environment-variables.md#status-cache) must be on, as it is by default.

### 2. Add a worker

Add a worker and fill in the form:

| Field | Description |
|---|---|
| **Name** | Identifies the worker. |
| **Hostname** | The address clients use to connect to this worker. It is written to their configuration. |
| **Country**, **City** | Shown to people when they choose a server. |
| **Token** | The secret the worker uses to identify itself. Treat it like a password. |
| **IP Lock**, **IP Address** | Accepts the worker only from that address. |

### 3. Start the worker

On the other server, with Docker installed:

1. Create a directory and download one of the Compose files:

   | File | What the worker runs |
   |---|---|
   | `cluster_node.yml` | WireGuard, firewall and DNS |
   | `cluster_node-gateway.yml` | The same, plus the App Gateway. Needs ports 80 and 443. |

   ```bash
   mkdir wireguard_worker && cd wireguard_worker
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/cluster_node.yml
   ```

2. Create the `.env` file:

   ```env
   MASTER_SERVER_ADDRESS=https://vpn.example.com
   TOKEN=the-token-shown-in-the-panel
   TIMEZONE=America/New_York
   ```

3. Start it:

   ```bash
   docker compose up -d
   ```

Open the UDP ports of your instances on this server too. Within a minute or two, the worker appears as online and synchronized in the panel.

> [!NOTE]
> If the panel is protected by the App Gateway, add a public route for `/api`. Workers cannot go through a login page.

### 4. Give clients the right server

When you download a configuration or send an invite in mirror mode, choose the server the client should connect to. In distributed mode, choose the **Server** of each instance in the instance form, and configurations use it automatically.

## Publish applications on workers

Workers that use `cluster_node-gateway.yml` can publish [App Gateway](../access/app-gateway.md) applications. Select them in the application.

- Point the domain of the application to the worker.
- Use DNS validation or a self-signed certificate. HTTP validation is not available on workers. The primary server gets the certificates and sends them to the workers.

## Use the primary only as a panel

In mirror mode, turn off **Primary Enable WireGuard** to leave the VPN to the workers. The primary then stops its interfaces, and is no longer offered to clients.

## Check the workers

The list shows whether each worker is online and synchronized. A worker is considered offline after 10 minutes without contact. Open one to see the state of each part of its configuration and of its services.

| Message | What to do |
|---|---|
| **Worker is not enabled** | Enable it in the panel. |
| **Cluster is not enabled** | Turn on **Cluster Enabled**. |
| IP lock is enabled, but the address is different | Correct the **IP Address**, or turn off **IP Lock**. |
| **Worker update is required** | [Update the worker](#update-the-workers). |

If the primary goes offline, workers keep running with the last configuration they received. A worker that you disable shuts down its interfaces.

## Update the workers

Upgrade the [primary server](../getting-started/upgrade-and-backup.md) first. Then, on each worker:

```bash
docker compose pull
docker compose up -d
```

> [!WARNING]
> A worker that is too old for the primary server stops its interfaces and published applications until you update it. Plan to update the workers right after the primary.

## Switch between the two Compose files

Download the other file over `docker-compose.yml` and run:

```bash
docker compose up -d --remove-orphans
```

## Remove a worker

In distributed mode, first move its instances to another server. Then stop the containers on the worker and delete it from the panel.
