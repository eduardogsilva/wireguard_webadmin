---
title: Cluster
description: Draai WireGuard op meerdere servers, beheerd vanuit één paneel.
weight: 30
source_hash: 740e3b41dc55
---

# Cluster

Een cluster heeft één **primaire server**, waarop het paneel draait, en een of meer **workers**. Je beheert alles op de primaire server, en de workers krijgen hun configuratie daarvandaan.

## Een modus kiezen {#choose-a-mode}

|  | Spiegel | Gedistribueerd |
|---|---|---|
| **Instanties** | Elke server draait ze allemaal | Elke instantie draait op één server |
| **Peers verbinden met** | Elke server | De server van hun instantie |
| **Geschikt voor** | Beschikbaarheid, en servers in meerdere regio's | Aparte locaties, of het verdelen van de belasting |

In spiegelmodus routeert elke server alleen naar de peers die ermee verbonden zijn. Twee peers op verschillende servers bereiken elkaar niet via de VPN, dus de gedistribueerde modus past beter als je vaste paden tussen locaties nodig hebt.

In gedistribueerde modus kun je firewallregels niet aan een specifieke interface zoals `wg0` koppelen. Gebruik in plaats daarvan adressen of `wg+`.

## Het cluster instellen {#set-up-the-cluster}

### 1. Zet het aan op de primaire server {#1-enable-it-on-the-primary-server}

Open **Cluster**, ga naar de instellingen, kies de modus en zet **Cluster ingeschakeld** aan. De [statuscache](../getting-started/environment-variables.md#status-cache) moet aanstaan, wat standaard het geval is.

### 2. Voeg een worker toe {#2-add-a-worker}

Voeg een worker toe en vul het formulier in:

| Veld | Beschrijving |
|---|---|
| **Naam** | Herkenbare naam van de worker. |
| **Hostnaam** | Het adres waarmee clients met deze worker verbinden. Het komt in hun configuratie te staan. |
| **Land**, **Stad** | Wordt getoond als mensen een server kiezen. |
| **Token** | Het geheim waarmee de worker zich identificeert. Behandel het als een wachtwoord. |
| **IP-vergrendeling**, **IP-adres** | Accepteert de worker alleen vanaf dat adres. |

### 3. Start de worker {#3-start-the-worker}

Op de andere server, waarop Docker is geïnstalleerd:

1. Maak een map en download een van de Compose-bestanden:

   | Bestand | Wat de worker draait |
   |---|---|
   | `cluster_node.yml` | WireGuard, firewall en DNS |
   | `cluster_node-gateway.yml` | Hetzelfde, plus de App Gateway. Heeft de poorten 80 en 443 nodig. |

   ```bash
   mkdir wireguard_worker && cd wireguard_worker
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/cluster_node.yml
   ```

2. Maak het bestand `.env`:

   ```env
   MASTER_SERVER_ADDRESS=https://vpn.example.com
   TOKEN=the-token-shown-in-the-panel
   TIMEZONE=America/New_York
   ```

3. Start hem:

   ```bash
   docker compose up -d
   ```

Open ook op deze server de UDP-poorten van je instanties. Binnen een minuut of twee staat de worker in het paneel als online en gesynchroniseerd.

> [!NOTE]
> Wordt het paneel door de App Gateway beschermd, voeg dan een openbare route toe voor `/api`. Workers kunnen niet langs een loginpagina.

### 4. Geef clients de juiste server {#4-give-clients-the-right-server}

Download je in spiegelmodus een configuratie of stuur je een uitnodiging, kies dan met welke server de client moet verbinden. In gedistribueerde modus kies je de **Server** van elke instantie in het formulier ervan, en gebruiken de configuraties die automatisch.

## Applicaties op workers publiceren {#publish-applications-on-workers}

Workers die `cluster_node-gateway.yml` gebruiken, kunnen applicaties van de [App Gateway](../access/app-gateway.md) publiceren. Selecteer ze in de applicatie.

- Laat het domein van de applicatie naar de worker wijzen.
- Gebruik DNS-validatie of een zelfondertekend certificaat. HTTP-validatie is niet beschikbaar op workers. De primaire server haalt de certificaten op en stuurt ze naar de workers.

## De primaire server alleen als paneel gebruiken {#use-the-primary-only-as-a-panel}

Zet in spiegelmodus **WireGuard inschakelen op primaire server** uit om de VPN aan de workers over te laten. De primaire server stopt dan zijn interfaces en wordt niet meer aan clients aangeboden.

## De workers controleren {#check-the-workers}

De lijst laat zien of elke worker online en gesynchroniseerd is. Een worker geldt als offline na 10 minuten zonder contact. Open er een om de status van elk deel van de configuratie en de diensten te zien.

| Melding | Wat te doen |
|---|---|
| **Worker is niet ingeschakeld** | Schakel hem in het paneel in. |
| **Cluster is niet ingeschakeld** | Zet **Cluster ingeschakeld** aan. |
| De IP-vergrendeling staat aan, maar het adres is anders | Corrigeer het **IP-adres**, of zet **IP-vergrendeling** uit. |
| **Worker-update is vereist** | [Werk de worker bij](#update-the-workers). |

Gaat de primaire server offline, dan blijven de workers draaien met de laatste configuratie die ze kregen. Een worker die je uitschakelt, zet zijn interfaces uit.

## Workers bijwerken {#update-the-workers}

Werk eerst de [primaire server](../getting-started/upgrade-and-backup.md) bij. Daarna op elke worker:

```bash
docker compose pull
docker compose up -d
```

> [!WARNING]
> Een worker die te oud is voor de primaire server, stopt zijn interfaces en gepubliceerde applicaties totdat je hem bijwerkt. Plan het bijwerken van de workers direct na dat van de primaire server.

## Wisselen tussen de Compose-bestanden {#switch-between-the-two-compose-files}

Download het andere bestand over `docker-compose.yml` heen en voer uit:

```bash
docker compose up -d --remove-orphans
```

## Een worker verwijderen {#remove-a-worker}

Verplaats in gedistribueerde modus eerst zijn instanties naar een andere server. Stop daarna de containers op de worker en verwijder hem uit het paneel.
