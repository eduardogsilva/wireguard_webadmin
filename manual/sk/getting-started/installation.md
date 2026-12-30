---
title: Inštalácia
description: Inštalácia WireGuard WebAdmin pomocou Docker Compose.
weight: 20
source_hash: d157f6bf3d1d
---

# Inštalácia

WireGuard WebAdmin beží na Dockeri. Na výber sú dva Compose súbory:

| Compose súbor | Použite, keď |
|---|---|
| `docker-compose-caddy.yml` (odporúčaný) | Chcete hotové HTTPS a funkcie ako App Gateway |
| `docker-compose-no-caddy.yml` | Už máte reverzný proxy, ktorý sa stará o HTTPS |

## Požiadavky {#requirements}

- Linuxový server s Dockerom a Docker Compose. Jadro musí podporovať WireGuard, čo aktuálne distribúcie spĺňajú.
- Doménové meno smerujúce na server, napríklad `vpn.example.com`.
- Tieto porty, otvorené vo firewalle servera aj u vášho poskytovateľa cloudu:

| Port | Použitie |
|---|---|
| 80 a 443 TCP | Panel a publikované aplikácie (s Caddy) |
| 51820-51839 UDP | Inštancie WireGuard |
| 8080-8089 TCP | [Presmerovanie portov](../network/firewall.md#port-forwarding), len ak ho používate |

Rozsahy pre WireGuard a presmerovanie portov určuje Compose súbor. Ak potrebujete iné, zmeňte v ňom sekciu `ports`.

## Inštalácia s Caddy {#install-with-caddy}

1. Vytvorte adresár a stiahnite Compose súbor:

   ```bash
   mkdir wireguard_webadmin && cd wireguard_webadmin
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

2. V tom istom adresári vytvorte súbor s názvom `.env`:

   ```env
   SERVER_ADDRESS=vpn.example.com
   DEBUG_MODE=False
   TIMEZONE=America/New_York
   ```

   `SERVER_ADDRESS` musí byť presne tá adresa, ktorú budete písať do prehliadača, bez `https://`. Ostatné nastavenia nájdete na stránke [Premenné prostredia](environment-variables.md).

3. Spustite kontajnery:

   ```bash
   docker compose up -d
   ```

4. Otvorte `https://vpn.example.com` a vytvorte prvého administrátora.

> [!WARNING]
> Kým neexistuje prvý účet, môže ho vytvoriť ktokoľvek, kto otvorí panel. Urobte to hneď po spustení kontajnerov.

Caddy si o certifikát požiada sám. Doména preto musí smerovať na server a port 80 alebo 443 musí byť dostupný z internetu. Ak certifikát ešte nie je pripravený, počkajte minútu a obnovte stránku.

## Inštalácia bez Caddy {#install-without-caddy}

Postupujte rovnako s druhým súborom:

```bash
wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-no-caddy.yml
```

Panel potom počúva na `127.0.0.1:8000`, takže sa k nemu dostane len samotný server. Nasmerujte naň svoj reverzný proxy a nastavte ho tak, aby:

- sprístupňoval panel cez HTTPS;
- odovzdával pôvodnú hlavičku `Host`;
- posielal adresu návštevníka v `X-Forwarded-For`.

App Gateway v tomto variante nie je dostupný. VPN Portal a VPN pozvánky fungujú aj cez váš vlastný proxy.

## Ďalší krok {#next-step}

Pokračujte stránkou [Prvé kroky](first-steps.md) a pripojte prvé zariadenie.
