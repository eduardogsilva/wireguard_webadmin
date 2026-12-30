---
title: Gebruikers en rechten
description: Geef toegang tot het paneel, beperkt tot wat nodig is.
weight: 10
source_hash: 054cd61c4da6
---

# Gebruikers en rechten

Deze accounts beheren WireGuard WebAdmin zelf. Maak voor mensen die alleen de VPN of je applicaties gebruiken accounts aan in [Gatekeeper](../access/gatekeeper.md).

Beheerders beheren gebruikers in **Gebruikersbeheer**.

## Gebruikersniveaus {#user-levels}

Elk niveau bevat de rechten van de vorige.

| Niveau | Wat het toevoegt |
|---|---|
| **Debuganalist** | Status en peerlijst |
| **Alleen weergave** | Details en configuraties van peers, en leestoegang tot App Gateway, Gatekeeper en VPN Portal |
| **Peerbeheerder** | Peers, planningen en snelheidsprofielen maken en wijzigen, en apparaten van het VPN Portal beheren |
| **WireGuard-beheerder** | Instanties bekijken, en DNS en firewall beheren |
| **Beheerder** | Al het andere, waaronder instanties, gebruikers, applicaties, het cluster en API-sleutels |

> [!WARNING]
> Gebruikers met **Alleen weergave** kunnen peerconfiguraties downloaden, die privésleutels bevatten. Gebruik **Debuganalist** voor mensen die alleen de status mogen zien.

## Extra rechten {#additional-permissions}

| Toestemming | Beschrijving |
|---|---|
| **Console** | Opent de [console](console.md), die de status van de hele server toont. |
| **WireGuard herladen**, **WireGuard herstarten** | Staat de bijbehorende knoppen toe op de statuspagina en in de updatemelding. |
| **Uitgebreid filter** | Voor gebruikers die tot peergroepen zijn beperkt: verbergt andere peers ook in de statusgegevens. |

## Peergroepen {#peer-groups}

Standaard ziet een gebruiker alle peers. Zo beperk je dat:

1. Klik op **Peergroepen weergeven** en daarna op **Peergroep toevoegen**.
2. Selecteer losse peers, of hele instanties om al hun peers mee te nemen.
3. Selecteer de groep in **Peergroepen**, bij de gebruiker.

Een gebruiker zonder geselecteerde groepen heeft toegang tot alle peers.

## Wachtwoorden {#passwords}

Wachtwoorden hebben minstens 8 tekens nodig. Wijzig je het wachtwoord van een gebruiker, dan wordt die overal uitgelogd.

Ben je het wachtwoord van de enige beheerder kwijt, [stel het dan opnieuw in via de opdrachtregel](../troubleshooting/recovery.md#lost-administrator-password).
