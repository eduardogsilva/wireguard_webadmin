---
title: Het VPN Portal gebruiken
description: Zo verbind je je telefoon of computer. Deel deze pagina met je gebruikers.
weight: 50
source_hash: d3b80a10f89a
---

# Het VPN Portal gebruiken

Deze handleiding is voor mensen die de VPN gebruiken. Je hebt het adres van je portal nodig, dat je van je beheerder krijgt. Het ziet eruit als `https://vpn.example.com/portal/staff/`.

## De eerste keer {#the-first-time}

1. Installeer de [WireGuard-app](https://www.wireguard.com/install/) op het apparaat dat je wilt verbinden.
2. Open het adres van het portal en log in.
3. Klik op **Apparaat toevoegen** en geef het een naam, zoals *Laptop van het werk*. Zie je **Wacht op goedkeuring**, kom dan terug zodra een beheerder het heeft goedgekeurd.
4. Open **QR-code en configuratiebestand**:
   - Op een **telefoon** open je het portal op een ander scherm en scan je de QR-code met de WireGuard-app.
   - Op een **computer** download je het bestand en importeer je het in de WireGuard-app.
5. Zet de tunnel aan in de WireGuard-app.

> [!IMPORTANT]
> De configuratie is persoonlijk. Stuur haar naar niemand en gebruik haar niet op een tweede apparaat. Voeg elk apparaat apart toe.

## De volgende keren {#the-next-times}

Je toegang verloopt na een tijd. Het portal laat zien wanneer. Zo krijg je haar terug:

1. Open het portal en log in.
2. Klik bij je apparaat op **Toegang activeren**.
3. Zet de tunnel aan in de WireGuard-app. Stond hij al aan, zet hem dan uit en weer aan.

Je houdt dezelfde configuratie, tenzij het portal aangeeft dat er elke keer een nieuwe wordt gemaakt.

## Wat de knoppen doen {#what-the-buttons-do}

| Knop | Wat hij doet |
|---|---|
| **Toegang activeren** | Laat je apparaat verbinden. De tunnel zet je nog steeds zelf aan in de WireGuard-app. |
| **Verlengen** | Verlengt je toegang zonder de verbinding te onderbreken. |
| **Toegang beëindigen** | Je apparaat kan niet meer verbinden totdat je de toegang weer activeert. |
| **Nieuwe configuratie genereren** | Vervangt de configuratie. De oude werkt dan niet meer, dus installeer de nieuwe. Gebruik dit als je het bestand kwijt bent of als iemand anders het heeft gezien. |
| **Verwijderen** | Verwijdert het apparaat uit je account. |

Misschien zie je ze niet allemaal. Dat hangt af van hoe je beheerder het portal heeft ingesteld.

## Er werkt iets niet {#something-is-not-working}

**De tunnel staat aan, maar er laadt niets.**
Waarschijnlijk is je toegang verlopen. Log in op het portal, activeer de toegang en zet de tunnel uit en weer aan.

**Ik krijg de e-mailcode niet.**
Kijk in je spammap en controleer of het adres goed is geschreven. Komt de code nog steeds niet, vraag je beheerder dan of je adres is toegestaan.

**Ik kan geen apparaat meer toevoegen.**
Je hebt de limiet bereikt. Verwijder een apparaat dat je niet meer gebruikt, of vraag het je beheerder.

**Het portal zegt dat de toegang niet beschikbaar is.**
Misschien is toegang alleen op bepaalde tijden toegestaan. Is er een planning, dan laat de pagina zien wanneer het weer open is.
