---
title: Installatie
description: WireGuard WebAdmin installeren met Docker Compose.
weight: 20
source_hash: d157f6bf3d1d
---

# Installatie

WireGuard WebAdmin draait op Docker. Je kunt kiezen uit twee Compose-bestanden:

| Compose-bestand | Gebruik dit als |
|---|---|
| `docker-compose-caddy.yml` (aanbevolen) | Je HTTPS kant-en-klaar wilt, met functies zoals de App Gateway |
| `docker-compose-no-caddy.yml` | Je al een reverse proxy hebt die HTTPS afhandelt |

## Vereisten {#requirements}

- Een Linux-server met Docker en Docker Compose. De kernel moet WireGuard ondersteunen, zoals bij actuele distributies het geval is.
- Een domeinnaam die naar de server wijst, zoals `vpn.example.com`.
- Deze poorten, open in de firewall van de server en in die van je cloudprovider:

| Poort | Gebruikt voor |
|---|---|
| 80 en 443 TCP | Het paneel en gepubliceerde applicaties (met Caddy) |
| 51820-51839 UDP | WireGuard-instanties |
| 8080-8089 TCP | [Poortdoorsturing](../network/firewall.md#port-forwarding), alleen als je die gebruikt |

De bereiken voor WireGuard en poortdoorsturing komen uit het Compose-bestand. Pas daar de sectie `ports` aan als je andere nodig hebt.

## Installeren met Caddy {#install-with-caddy}

1. Maak een map en download het Compose-bestand:

   ```bash
   mkdir wireguard_webadmin && cd wireguard_webadmin
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

2. Maak in dezelfde map een bestand met de naam `.env`:

   ```env
   SERVER_ADDRESS=vpn.example.com
   DEBUG_MODE=False
   TIMEZONE=America/New_York
   ```

   `SERVER_ADDRESS` moet precies het adres zijn dat je in de browser typt, zonder `https://`. Zie [Omgevingsvariabelen](environment-variables.md) voor de andere instellingen.

3. Start de containers:

   ```bash
   docker compose up -d
   ```

4. Open `https://vpn.example.com` en maak de eerste beheerder aan.

> [!WARNING]
> Zolang het eerste account niet bestaat, kan iedereen die het paneel opent het aanmaken. Doe deze stap meteen nadat je de containers hebt gestart.

Caddy vraagt het certificaat zelf aan. Daarvoor moet het domein naar de server wijzen en moet poort 80 of 443 vanaf internet bereikbaar zijn. Is het certificaat nog niet klaar, wacht dan een minuut en herlaad de pagina.

## Installeren zonder Caddy {#install-without-caddy}

Volg dezelfde stappen met het andere bestand:

```bash
wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-no-caddy.yml
```

Het paneel luistert dan op `127.0.0.1:8000`, zodat alleen de server zelf het kan bereiken. Laat je reverse proxy naar dat adres wijzen en stel hem zo in dat hij:

- het paneel via HTTPS aanbiedt;
- de oorspronkelijke `Host`-header doorgeeft;
- het adres van de bezoeker meestuurt in `X-Forwarded-For`.

De App Gateway is niet beschikbaar in deze opzet. VPN Portal en VPN-uitnodiging werken nog steeds via je eigen proxy.

## Volgende stap {#next-step}

Ga verder met [Eerste stappen](first-steps.md) om je eerste apparaat te verbinden.
