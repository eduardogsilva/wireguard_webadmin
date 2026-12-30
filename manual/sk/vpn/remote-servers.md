---
title: Vzdialené servery ako peeri
description: Prepojte tento server s iným serverom WireGuard.
weight: 30
source_hash: 98d46fbee96e
---

# Vzdialené servery ako peeri

Zvyčajne sa peeri pripájajú k vášmu serveru. Keď má peer **Koncový bod**, spojenie nadväzuje váš server. Takto sa prepojíte s routerom kancelárie, cloudovou sieťou alebo iným serverom WireGuard.

## Prvé nastavenie {#set-it-up}

1. Vytvorte peera v inštancii, ktorá bude spojenie nadväzovať.
2. Otvorte **Kľúče** a zadajte verejný kľúč vzdialeného servera. Vopred zdieľaný kľúč je nepovinný a na oboch stranách musí byť rovnaký.
3. Otvorte **Koncový bod** a zadajte adresu vzdialeného servera, napríklad `office.example.com:51820`. Adresy IPv6 píšte do hranatých zátvoriek: `[2001:db8::1]:51820`.
4. Ako hlavnú adresu peera nastavte adresu, ktorú má vzdialený server v tuneli. Môže byť mimo siete vašej inštancie.
5. Siete, do ktorých sa cezeň chcete dostať, pridajte medzi povolené IP adresy na strane servera, napríklad `192.168.50.0/24`.

Na vzdialenom serveri pridajte svoju inštanciu ako peera: použite verejný kľúč inštancie a povoľte siete svojej VPN.

## V čom sa títo peeri líšia {#what-is-different-about-these-peers}

- Nemajú konfiguračný súbor, QR kód ani VPN pozvánku, pretože vzdialený server má vlastnú konfiguráciu.
- V [zrkadlovom clusteri](../system/cluster.md) nadväzuje spojenie jeden server. Vyberte ho v poli **Pripojený server** alebo nechajte prázdne pre primárny server. Do vzdialených sietí sa dostanú len peeri pripojení k tomu istému serveru.

## Ak sa nepripojí {#if-it-does-not-connect}

- Porovnajte verejné kľúče. Každá strana musí mať verejný kľúč tej druhej.
- Skontrolujte, či je UDP port vzdialeného servera otvorený do internetu.
- Skontrolujte trasy na vzdialenej strane. Bez spätnej trasy do vašej VPN siete odpovede nikdy nedorazia.
- Skontrolujte [firewall](../network/firewall.md). Prevádzka medzi dvoma inštanciami vyžaduje **Povoliť inštancia-to-inštancia** alebo pravidlo, ktoré ju prijme.
