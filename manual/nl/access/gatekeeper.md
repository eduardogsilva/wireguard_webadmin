---
title: Gatekeeper
description: Bepaal wie kan inloggen op je applicaties en het VPN Portal, en hoe.
weight: 10
source_hash: d17877532fa8
---

# Gatekeeper

Gatekeeper bevat de accounts en loginmethoden die de [App Gateway](app-gateway.md) en het [VPN Portal](vpn-portal.md) gebruiken. Stel ze hier één keer in en selecteer ze overal waar je ze nodig hebt.

Gatekeeper-accounts geven geen toegang tot het paneel. Die accounts beheer je in [Gebruikersbeheer](../system/users.md).

## Authenticatiemethoden {#authentication-methods}

| Methode | Hoe mensen inloggen |
|---|---|
| **Lokaal wachtwoord** | Met een gebruikersnaam en wachtwoord die in Gatekeeper zijn aangemaakt |
| **Eenmalig wachtwoord (TOTP)** | Met een code uit een authenticator-app, meestal als tweede stap |
| **OpenID Connect (OIDC)** | Met een bestaand account, zoals Google of Microsoft |
| **E-mailcode** | Met een code van 6 cijfers die naar hun e-mailadres wordt gestuurd |
| **Lijst met IP-adressen** | Niets in te typen: de toegang hangt af van het adres waarvandaan ze verbinden |

### Welke methoden kun je combineren {#which-methods-can-be-combined}

Alles wat je selecteert is verplicht. Lokaal wachtwoord en TOTP samen vragen om het wachtwoord *en* de code.

Kies één manier om de persoon te identificeren (lokaal wachtwoord, OIDC of e-mailcode) en voeg TOTP of een lijst met IP-adressen toe als je een extra controle wilt. Lijsten met IP-adressen werken alleen in de App Gateway.

## Lokale wachtwoorden {#local-passwords}

1. Voeg in **Authenticatiemethoden** een methode van het type **Lokaal wachtwoord** toe. Eén is genoeg.
2. Maak in **Groepen** een groep, zoals *Support*.
3. Maak in **Gebruikers** de gebruikers aan en voeg ze toe aan de groep.
4. Selecteer de methode en de groep in een toegangsbeleid of een profiel van het VPN Portal.

Gebruikers zonder groep kunnen nergens inloggen. Wachtwoorden hebben minstens 8 tekens nodig, met een hoofdletter, een kleine letter en een cijfer.

Het e-mailadres van een gebruiker is alleen ter referentie. Je kunt er niet mee inloggen via OIDC of een e-mailcode.

## Authenticatorcodes (TOTP) {#authenticator-codes-totp}

Je kunt TOTP op twee manieren gebruiken:

- **Een geheim per gebruiker**, ingesteld bij de gebruiker. Dit is de beste keuze, omdat je het geheim van één persoon kunt vervangen zonder de anderen te raken.
- **Een gedeeld geheim**, ingesteld in de authenticatiemethode. Het geldt voor iedereen die geen eigen geheim heeft, ook voor mensen die inloggen met OIDC of een e-mailcode.

Als je een geheim instelt, voer dan een code uit de authenticator-app in om te bevestigen dat het werkt.

## OpenID Connect

Je moet een applicatie registreren bij je provider. Je krijgt dan een client ID en een client secret.

1. Maak bij je provider een *webapplicatie* aan en voeg de redirect-adressen toe die je nodig hebt:

   | Gebruikt door | Redirect-adres |
   |---|---|
   | App Gateway | `https://app.example.com/auth-gateway/login/oidc/callback`, één voor elke gepubliceerde hostnaam |
   | VPN Portal | `https://vpn.example.com/portal/oidc/callback/`, op het adres van het paneel |

2. Voeg in Gatekeeper een methode van het type **OpenID Connect (OIDC)** toe met het adres van de issuer, de client ID en het client secret.
3. Voeg in **Toegestane e-mailadressen en domeinen** toe wie er mag inloggen.

De provider stuurt de browser terug naar deze adressen, dus alleen de browser van de gebruiker moet ze kunnen bereiken. Ze hoeven niet open te staan voor internet.

### Google

- Issuer: `https://accounts.google.com`
- Stel in de Google Cloud-console het toestemmingsscherm in en maak een OAuth-client van het type *Webapplicatie*.
- Zolang de Google-app in testmodus staat, kunnen alleen de testgebruikers die je daar opgeeft inloggen.

### Microsoft

- Issuer: `https://login.microsoftonline.com/<tenant-id>/v2.0`
- Gebruik je eigen tenant-ID. De gedeelde adressen `common`, `organizations` en `consumers` worden niet geaccepteerd, omdat ze accounts van elke organisatie toelaten.

### Elk account van de provider toestaan {#allow-any-account-of-the-provider}

Deze optie slaat de lijst met toegestane e-mailadressen over. Gebruik haar alleen bij een provider waarvan alle accounts van jou zijn, zoals een Keycloak-server van je eigen bedrijf. Ze is niet beschikbaar voor Google, waar iedereen een account kan aanmaken.

## E-mailcodes {#email-codes}

De persoon vult een e-mailadres in en krijgt een code die 10 minuten geldig is. Er is geen wachtwoord om te onthouden, dus deze methode is handig voor gasten.

Hiervoor heb je werkende [e-mailinstellingen](../system/email.md) en minstens één vermelding in **Toegestane e-mailadressen en domeinen** nodig. De loginpagina verraadt niet of een adres is toegestaan, dus wie nooit een code krijgt, staat misschien gewoon niet op de lijst.

## Toegestane e-mailadressen en domeinen {#allowed-emails-and-domains}

OIDC en e-mailcode accepteren alleen de adressen die hier staan. Een lege lijst weigert iedereen.

- Een **e-mailadres** laat één persoon toe.
- Een **domein** laat alle adressen ervan toe. Subdomeinen horen er niet bij: `example.com` geldt niet voor `sales.example.com`.
- Een e-mailadres gaat vóór zijn domein. Wil je één persoon van een toegestaan domein blokkeren, voeg dan het e-mailadres toe en schakel het uit.

## Lijsten met IP-adressen {#ip-address-lists}

Elke vermelding staat een adres of netwerk toe of weigert het, zoals `203.0.113.0/24`. Passen er meerdere, dan geldt de meest specifieke. Zo kun je een netwerk toestaan en één van de adressen weigeren. Adressen die nergens bij passen, worden geweigerd.

Staat de server achter een CDN of andere proxy, dan ziet hij misschien het adres van de proxy in plaats van dat van de bezoeker. Controleer dit voordat je op een IP-lijst vertrouwt.

## Tijdelijke toegang {#temporary-access}

Gebruikers, e-mailadressen, domeinen en IP-adressen hebben allemaal dezelfde drie instellingen:

| Instelling | Beschrijving |
|---|---|
| **Ingeschakeld** | Zet dit uit om de toegang op te schorten zonder de vermelding te verwijderen. |
| **Geldig vanaf** | De toegang begint op dit moment. Laat leeg om meteen te beginnen. |
| **Geldig tot** | De toegang eindigt op dit moment. Laat leeg om nooit te verlopen. |

De lijst laat zien of elke vermelding actief, gepland, verlopen of uitgeschakeld is. Wie de toegang verliest, verliest ook open sessies: de App Gateway vraagt bij het volgende verzoek om een nieuwe login, en sessies van het VPN Portal eindigen binnen ongeveer een minuut.

> [!WARNING]
> Een IP-adres met de actie **Weigeren** blokkeert niet meer als het is uitgeschakeld of verlopen.
