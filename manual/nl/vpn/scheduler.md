---
title: Planner
description: Sta VPN-toegang alleen op bepaalde dagen en tijden toe.
weight: 50
source_hash: 0f835d3093bb
---

# Planner

De planner bepaalt *wanneer* mensen de VPN kunnen gebruiken. Je maakt een planningsprofiel met de dagen en uren waarop toegang is toegestaan, zoals kantooruren, en gebruikt het op twee plekken:

| Gebruikt in | Wat het bepaalt |
|---|---|
| Een [peer](peers.md#schedule-access) | Wanneer dat apparaat kan verbinden |
| Een [profiel van het VPN Portal](../access/vpn-portal.md#session) | Wanneer mensen een sessie kunnen starten, en wanneer open sessies eindigen |

Dezelfde planning kan voor elk aantal peers en portalprofielen gelden. Je hebt het niveau **Peerbeheerder** nodig om planningen te beheren.

## Een planning maken {#create-a-schedule}

1. Ga naar **Planner** en klik op **Profiel toevoegen**.
2. Geef het een naam, zoals *Kantooruren*, en sla op.
3. Open het profiel opnieuw en klik op **Interval toevoegen** voor elke periode waarin toegang is toegestaan.

Een interval heeft een begindag en -tijd en een einddag en -tijd. De grafiek op de pagina toont hoe de week eruitziet.

### Regels voor intervallen {#rules-for-intervals}

- Elk interval duurt minstens 10 minuten.
- Intervallen mogen elkaar niet overlappen en moeten minstens 10 minuten uit elkaar liggen.
- De tijden volgen de tijdzone van de server, ingesteld in [`TIMEZONE`](../getting-started/environment-variables.md#general), en niet die van de gebruiker.

> [!NOTE]
> Een planning zonder intervallen beperkt de toegang niet.

## Voorbeelden {#examples}

**Kantooruren, maandag tot en met vrijdag**

| Begin | Einde |
|---|---|
| Maandag 08:00 | Maandag 18:00 |
| Dinsdag 08:00 | Dinsdag 18:00 |
| Woensdag 08:00 | Woensdag 18:00 |
| Donderdag 08:00 | Donderdag 18:00 |
| Vrijdag 08:00 | Vrijdag 18:00 |

**Nachtelijk onderhoudsvenster dat over middernacht loopt**

| Begin | Einde |
|---|---|
| Maandag 22:00 | Dinsdag 04:00 |
| Woensdag 22:00 | Donderdag 04:00 |

**Het hele weekend**

| Begin | Einde |
|---|---|
| Vrijdag 18:00 | Maandag 08:00 |

## Gebruiken bij een peer {#use-it-on-a-peer}

Open de peer en selecteer het profiel in **Peerplanning**. Vanaf dan wordt de peer aan het einde van elk interval uitgeschakeld en aan het begin van het volgende ingeschakeld, meestal binnen een minuut. Zijn pagina toont beide momenten in **Volgende inschakeling** en **Volgende uitschakeling**.

> [!IMPORTANT]
> Een planning werkt op een peer als een interval begint of eindigt, niet als je haar selecteert. Pas je *Kantooruren* op zaterdag toe op een ingeschakelde peer, dan kan die nog tot maandag om 18:00 verbinden. Wil je hem meteen blokkeren, [schort de peer dan op](peers.md#suspend-a-peer) en plan de heractivering voor het begin van het volgende interval.

Een opgeschorte peer blijft ook tijdens zijn geplande uren uit, totdat je hem weer activeert.

## Gebruiken in het VPN Portal {#use-it-in-the-vpn-portal}

Selecteer de planning in **Planningsprofiel**, op het tabblad **Sessie** van het [portalprofiel](../access/vpn-portal.md#session). Ze gaat binnen een minuut in:

- Buiten de toegestane uren kunnen mensen op het portal inloggen, maar de toegang niet activeren. De pagina vertelt wanneer die weer beschikbaar is.
- Open sessies eindigen samen met het interval, ook als hun duur nog niet is bereikt. Met sessies van 12 uur en *Kantooruren* wordt iemand die om 14:00 inlogt bijvoorbeeld om 18:00 losgekoppeld.

In het volgende interval kunnen mensen de toegang weer activeren.

## Een planning wijzigen of verwijderen {#change-or-remove-a-schedule}

Wijzigingen aan de intervallen gelden voor alles wat de planning gebruikt. Het VPN Portal volgt ze binnen een minuut, en peers vanaf het volgende begin of einde van een interval.

Wil je een peer niet meer beperken, open hem dan en maak het profiel in **Peerplanning** leeg. Was de peer door de planning uitgeschakeld, dan wordt hij meteen ingeschakeld.

> [!WARNING]
> Haal de planning van haar peers af *voordat* je haar of haar laatste interval verwijdert. Anders kan een peer die op dat moment is uitgeschakeld, dat blijven. **Peers weergeven**, op de pagina van de planning, toont de peers die haar gebruiken.

Een planning die door een profiel van het VPN Portal wordt gebruikt, kan niet worden verwijderd. Haal haar eerst uit het profiel.

## Planning of opschorting? {#schedule-or-suspension}

| Je wilt... | Gebruik |
|---|---|
| Elke week op dezelfde uren toegang toestaan | Een planning |
| Een apparaat nu blokkeren, of op een bepaalde datum | [De peer opschorten](peers.md#suspend-a-peer) |
| Toegang geven tot een bepaalde datum | **Geldig tot** in [Gatekeeper](../access/gatekeeper.md#temporary-access), of een geplande opschorting van de peer |

## Een peer staat uit terwijl hij aan zou moeten staan {#a-peer-is-off-when-it-should-be-on}

1. Controleer of de peer niet is opgeschort.
2. Vergelijk de tijd van de server met de planning. Een verkeerde `TIMEZONE` verschuift alle intervallen.
3. Controleer of de container `wireguard-webadmin-cron` draait. Die past de planningen toe.
