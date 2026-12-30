---
title: VPN Portal
description: Laat mensen inloggen en hun eigen VPN-toegang beheren, binnen de regels die jij instelt.
weight: 40
source_hash: 8179d594a2f7
---

# VPN Portal

Met het VPN Portal loggen mensen in op een webpagina, voegen ze hun apparaten toe en activeren ze zelf hun VPN-toegang. De toegang duurt zo lang als jij bepaalt en eindigt vanzelf.

De regels leg je vast in een **profiel**: wie het mag gebruiken, hoe lang, met hoeveel apparaten en wat ze kunnen bereiken. Maak een profiel voor elke groep met andere behoeften, zoals *Medewerkers* en *Externen*.

| Niveau | Wat het mag |
|---|---|
| **Alleen weergave** | Apparaten en sessies bekijken |
| **Peerbeheerder** | Apparaten goedkeuren, blokkeren en verwijderen, en sessies beëindigen |
| **Beheerder** | Profielen beheren |

## Een profiel maken {#create-a-profile}

Maak vooraf minstens één [authenticatiemethode](gatekeeper.md) aan in Gatekeeper.

1. Ga naar **VPN Portal > Profielen** en voeg een profiel toe.
2. Vul in **Profiel** een naam en een **Paginaadres** in. Met `staff` openen mensen `https://vpn.example.com/portal/staff/`.
3. Selecteer de instantie en de authenticatiemethoden. Selecteer bij een lokaal wachtwoord ook de toegestane groepen.
4. Loop de andere tabbladen na en sla op.
5. Open de pagina in een privévenster van je browser en log in om haar te testen.
6. Stuur het adres naar je gebruikers, samen met de [handleiding voor gebruikers](vpn-portal-user-guide.md).

Er is geen openbare lijst met profielen, dus mensen hebben het volledige adres nodig.

> [!NOTE]
> Wordt het paneel door de App Gateway beschermd, voeg dan een openbare route toe voor `/portal`. Zie [Het paneel zelf beschermen](app-gateway.md#protect-the-panel-itself).

## Profielinstellingen {#profile-settings}

### Sessie {#session}

| Instelling | Beschrijving |
|---|---|
| **Sessieduur (uren)** | Hoe lang de toegang duurt, geteld vanaf het moment dat de gebruiker inlogt. Standaard is dat 12 uur. |
| **Planningsprofiel** | Staat toegang alleen toe op de dagen en tijden die in de [Planner](../vpn/scheduler.md) zijn ingesteld. Open sessies eindigen samen met de toegestane periode. Zie [Gebruiken in het VPN Portal](../vpn/scheduler.md#use-it-in-the-vpn-portal). |
| **Geldig vanaf**, **Geldig tot** | De datums waartussen het profiel werkt. |
| **Wanneer de sessie eindigt** | **De peer opschorten** behoudt de configuratie, zodat de gebruiker de volgende keer alleen opnieuw hoeft in te loggen. **De peer verwijderen** vraagt voor elke sessie een nieuwe configuratie en verwijdert ook de verkeersgeschiedenis. |

Opschorten past bij de meeste teams. Verwijder de peer als een configuratie nooit twee keer gebruikt mag worden.

### Netwerk {#network}

| Instelling | Beschrijving |
|---|---|
| **Gereserveerd netwerk** | Een bereik van de instantie dat alleen dit profiel gebruikt, zoals `10.188.0.128/26`. |
| **Routeringssjabloon** | De [routes](../vpn/routing-templates.md) voor de apparaten. Leeg geldt de standaard van de instantie. |
| **Snelheidsprofiel** | De [snelheidslimieten](../vpn/speed-profiles.md) voor de apparaten. Leeg geldt de standaard van de instantie. |
| **Peergroep** | Voegt de apparaten toe aan een [peergroep](../system/users.md#peer-groups), zodat paneelgebruikers met beperkte toegang ze kunnen zien. |

Een gereserveerd netwerk is de makkelijkste manier om firewallregels voor een heel profiel te schrijven: gebruik het bereik als bron. Wijzigingen in deze instellingen gelden alleen voor nieuwe apparaten.

> [!IMPORTANT]
> Routes vertellen het apparaat alleen wat het via de VPN moet sturen. Wil je echt beperken wat gebruikers kunnen bereiken, zet dan **Routebeleid afdwingen** aan in het routeringssjabloon of schrijf firewallregels.

### Apparaten {#devices}

| Instelling | Beschrijving |
|---|---|
| **Apparaten per account** | Hoeveel apparaten iedere persoon mag hebben. Standaard is dat 1, en `0` betekent geen limiet. |
| **Goedkeuring vereisen voor het eerste apparaat** | Niemand maakt verbinding voordat jij het goedkeurt. |
| **Aanvragen voor meer apparaten toestaan** | Mensen die de limiet bereiken, kunnen om nog een apparaat vragen, dat op je goedkeuring wacht. |
| **De configuratie maar één keer tonen** | Wist de privésleutel van de server nadat de gebruiker de configuratie heeft geopend. Raakt die kwijt, dan maakt de gebruiker een nieuwe aan. |
| **Voorkomen dat gebruikers hun apparaten verwijderen** | Alleen beheerders kunnen ze verwijderen. Handig om de verkeersgeschiedenis te bewaren. |
| **Ongebruikte apparaten verwijderen na (dagen)** | Geteld vanaf het einde van de laatste sessie. |

## Apparaten goedkeuren {#approve-devices}

Apparaten die op goedkeuring wachten, staan in **Aanvragen**, en het menu toont hoeveel het er zijn. Keur elk apparaat goed of wijs het af. De gebruikers krijgen geen bericht: ze zien het resultaat als ze de pagina weer openen.

## Apparaten beheren {#manage-devices}

| Actie | Resultaat |
|---|---|
| **Blokkeren** | Beëindigt de toegang meteen. Het apparaat blijft in de lijst staan, en elk nieuw apparaat van die persoon moet worden goedgekeurd. |
| **Deblokkeren** | Laat de persoon het apparaat weer gebruiken. |
| **Verwijderen** | Verwijdert het apparaat, de configuratie en de verkeersgeschiedenis. De persoon kan het opnieuw toevoegen. |

Wil je dat iemand de VPN niet meer kan gebruiken, schakel dan het account uit in [Gatekeeper](gatekeeper.md#temporary-access). Alleen het apparaat verwijderen is niet genoeg, want de persoon kan inloggen en het opnieuw toevoegen.

## Sessies beheren {#manage-sessions}

**Sessies** toont de lopende sessies en die van de afgelopen 90 dagen, met de reden waarom elke sessie eindigde. Beëindig je een sessie, dan stopt de toegang binnen enkele ogenblikken en moet de persoon opnieuw inloggen.

Sessies eindigen ook vanzelf wanneer:

- ze hun tijdslimiet bereiken of de planning sluit;
- het account wordt uitgeschakeld, verloopt of uit de toegestane lijst of groep verdwijnt;
- het wachtwoord of TOTP-geheim van de gebruiker verandert;
- de authenticatiemethoden van het profiel veranderen;
- het profiel wordt uitgeschakeld.

Deze controles draaien elke minuut.
