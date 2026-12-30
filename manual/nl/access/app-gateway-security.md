---
title: Beveiliging van de App Gateway
description: Sessielimieten, bescherming tegen brute force, blokkeren van scanners en actieve sessies.
weight: 30
source_hash: cef7a161b081
---

# Beveiliging van de App Gateway

Deze instellingen gelden voor alle applicaties. Een applicatie kan ook eigen instellingen hebben, die de algemene vervangen.

De standaardwaarden zijn geschikt voor de meeste installaties.

## Sessies {#sessions}

| Instelling | Standaard | Beschrijving |
|---|---|---|
| **Sessieduur** | 12 uur | Geteld vanaf het inloggen. Daarna moet er opnieuw worden ingelogd, ook als iemand de applicatie op dat moment gebruikt. |
| **Time-out bij inactiviteit** | Uit | Beëindigt de sessie na een tijd zonder activiteit: minstens 10 minuten, of `0` om dit uit te zetten. |
| **Permanente sessiecookie** |  | Houdt mensen ingelogd nadat ze de browser hebben gesloten. |

## Bescherming tegen het raden van wachtwoorden {#protection-against-password-guessing}

| Instelling | Standaard | Beschrijving |
|---|---|---|
| **Inloglimiet (pogingen per minuut)** | 5 | Telt alle pogingen, goed of fout. |
| **Mislukte pogingen per uur, per IP** | 20 | Telt alleen verkeerde wachtwoorden en codes. `0` betekent geen limiet. |
| **Moeilijkheid van de proof of work** | Normaal | Laat de browser een kleine berekening oplossen voor het inloggen. |
| **Moeilijkheid verdubbelen na elke mislukte poging** |  | Vertraagt een adres dat steeds mislukte pogingen doet. Na 15 minuten zonder fouten is alles weer normaal. |

De proof of work draait op de achtergrond, meestal terwijl iemand typt. Er zijn geen plaatjes om te herkennen en er gaat niets naar derden, maar duizenden wachtwoorden proberen wordt wel duur. Telefoons en oudere computers doen er langer over, dus vermijd de hoogste niveaus voor openbare applicaties.

## Scanners blokkeren {#block-scanners}

Automatische scanners zoeken naar bestanden die nooit openbaar horen te zijn, zoals `/.env` of `/wp-admin/`. Als **IP's blokkeren die een honeypotpad opvragen** aanstaat, wordt een adres dat zo'n pad opvraagt een tijdje geblokkeerd: standaard 60 minuten.

- Gebruik alleen paden die niet in je applicatie bestaan. Publiceer je een WordPress-site, haal dan `/wp-admin/*` uit de lijst.
- Zet je eigen netwerken in **Netwerken die zijn vrijgesteld van de scannerblokkering**, zodat een beveiligingstest je niet buitensluit.

Deze optie staat standaard uit.

> [!WARNING]
> Achter een CDN of andere proxy kunnen veel bezoekers één adres delen, waardoor één scanner iedereen kan blokkeren. Laat het blokkeren van scanners dan uit en zet **Mislukte pogingen per uur, per IP** op `0`.

## Actieve sessies {#active-sessions}

Op het tabblad **Sessies** zie je wie er is ingelogd. Een sessie staat als online als ze in de afgelopen 10 minuten is gebruikt. **Sessie beëindigen** logt de persoon uit op alle servers van het cluster.

Bij OIDC kan iemand nog bij de provider zijn ingelogd, zodat die een account kan kiezen en terugkomt. Wil je de toegang echt intrekken, schakel dan de vermelding in [Gatekeeper](gatekeeper.md#temporary-access) uit of verwijder die.

## Beperkte IP's {#restricted-ips}

Op het tabblad **Beperkte IP's** staan de adressen die zijn geblokkeerd of vertraagd, en waarom. Klik op **IP vrijgeven** om een beperking op te heffen, bijvoorbeeld als een collega te vaak een verkeerd wachtwoord heeft ingevoerd. De lijst wordt elke 30 seconden ververst, dus het vrijgeven kan even duren.

IPv6-adressen worden per `/64`-netwerk gegroepeerd, omdat één persoon meestal een heel netwerk van die grootte heeft.
