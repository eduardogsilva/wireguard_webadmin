---
title: Peers
description: Voeg apparaten toe, deel hun configuratie en regel hun toegang.
weight: 20
source_hash: 0a390d87d9f1
---

# Peers

Een peer is een apparaat dat met een instantie verbindt. Maak één peer per apparaat: delen twee apparaten een configuratie, dan verbreken ze steeds elkaars verbinding.

Je hebt het niveau **Peerbeheerder** nodig om peers te maken of te wijzigen. Gebruikers met **Alleen weergave** kunnen peers bekijken en hun configuratie downloaden, die privésleutels bevat.

## De peerlijst {#the-peer-list}

**Peers** toont de peers van één instantie tegelijk. Bij elke peer zie je de laatste handshake, de doorvoer, het totaal aan verkeer en de adressen. Je kunt zoeken, op status filteren, wisselen tussen raster en lijst en peers in de gewenste volgorde slepen.

Een peer staat als actief zolang zijn laatste handshake recent is. WireGuard praat alleen als er verkeer is, dus een verbonden maar stil apparaat kan inactief lijken.

## Een peer maken {#create-a-peer}

Klik op **Peer aanmaken**. De peer krijgt sleutels, een pre-shared key en het volgende vrije adres, samen met het standaard routeringssjabloon en snelheidsprofiel van de instantie. Daarna kun je hem op zijn pagina aanpassen.

## De configuratie op het apparaat zetten {#send-the-configuration-to-the-device}

- Toon de **QR-code** en scan hem met de WireGuard-app.
- Download het **configuratiebestand** en importeer het.
- Maak een [VPN-uitnodiging](../access/vpn-invite.md) om een tijdelijke link te sturen.

> [!NOTE]
> Wijzigingen aan routes, DNS, sleutels of het adres van de server komen niet terecht op apparaten die al zijn ingesteld. Installeer daar de configuratie opnieuw.

## Een peer opschorten {#suspend-a-peer}

Een opgeschorte peer kan niet verbinden, maar al het andere blijft bewaard: sleutels, adres en verkeersgeschiedenis. In **Peerstatus** kun je:

- hem nu opschorten of weer activeren;
- een van beide voor later plannen, minstens 10 minuten vooruit;
- een reden noteren.

Gebruik voor toegang die elke week terugkomt de planner.

## Toegang plannen {#schedule-access}

Wil je dat een peer alleen op bepaalde dagen en tijden kan verbinden, maak dan een planning in de [Planner](scheduler.md) en selecteer die in **Peerplanning**. De pagina van de peer laat dan zien wanneer hij wordt in- en uitgeschakeld.

De planning werkt vanaf de volgende wijziging, dus ze blokkeert de peer niet meteen. Zie [Gebruiken bij een peer](scheduler.md#use-it-on-a-peer).

## Adressen en routes {#addresses-and-routes}

Een peer heeft twee lijsten met netwerken, die elk iets anders doen.

### Allowed IPs op de server {#allowed-ips-on-the-server}

Ze vertellen de server welke adressen bij de peer horen.

- **Prioriteit 0** is het eigen adres van de peer, in het netwerk van de instantie.
- **Prioriteit 1 of hoger** staat voor netwerken *achter* de peer. Voeg hier `192.168.50.0/24` toe als de peer de router is van een kantoor dat andere peers moeten bereiken.

Een netwerk kan maar naar één peer van een instantie worden gerouteerd, en maar naar één instantie.

### Routes op de client {#routes-on-the-client}

Ze vertellen het apparaat welk verkeer het via de VPN moet sturen, en staan in zijn configuratiebestand. Zonder routes stuurt de client alles (`0.0.0.0/0`).

Hebben veel peers dezelfde routes nodig, gebruik dan een [routeringssjabloon](routing-templates.md). Een sjabloon kan ook voorkomen dat peers eigen routes hebben.

> [!TIP]
> Om peers het netwerk van een kantoor te laten bereiken, kondigt de peer van het kantoor het aan de serverkant aan, en hebben de andere peers aan de clientkant een route ernaartoe nodig.

## Andere instellingen {#other-settings}

| Instelling | Beschrijving |
|---|---|
| **Persistent Keepalive** | Seconden tussen de pakketten die de verbinding door NAT heen openhouden. De standaard van 25 past bij de meeste netwerken. |
| **Snelheidsprofiel** | [Limieten](speed-profiles.md) voor download en upload. |
| **Sleutels** | Vervangt de sleutels. Het apparaat heeft de nieuwe configuratie nodig, en de verkeersgeschiedenis blijft bewaard. |
| **Endpoint** | Laat deze server verbinden met een [externe WireGuard-server](remote-servers.md). |

Verwijder je de privésleutel van een peer, dan kan het paneel er geen volledige configuratie meer voor maken. De sleutel moet dan met de hand op de client worden ingevoerd.

## Een peer verwijderen {#delete-a-peer}

Als je een peer verwijdert, verdwijnt ook de verkeersgeschiedenis. Heb je die misschien nog nodig, schort de peer dan op.
