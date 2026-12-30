---
title: App Gateway
description: Publiceer webapplicaties via HTTPS en bescherm ze met een login.
weight: 20
source_hash: 3777b18db705
---

# App Gateway

De App Gateway publiceert webapplicaties via je server. Bezoekers openen `https://wiki.example.com` en de server stuurt het verzoek door naar de applicatie, die in je netwerk, achter een peer of in een andere container kan staan. Je kunt ook eerst een login vereisen, zelfs als de applicatie er zelf geen heeft.

Hij is beschikbaar als je installeert met het [Compose-bestand met Caddy](../getting-started/installation.md). Beheerders beheren hem, en gebruikers vanaf niveau **Alleen weergave** kunnen hem bekijken.

## Een applicatie publiceren {#publish-an-application}

In dit voorbeeld publiceer je een wiki die draait op `http://10.188.0.20:3000`.

1. **Laat het domein naar de server wijzen.** Maak een DNS-record voor `wiki.example.com`.
2. **Maak de applicatie aan.** Open in **App Gateway** het onderdeel **Applicaties** en voeg er een toe. Vul bij **Upstream** `http://10.188.0.20:3000` in.
3. **Voeg de host toe.** Klik op de pagina van de applicatie op **Host toevoegen**, vul `wiki.example.com` in en kies het type [certificaat](#certificates).
4. **Kies wie hem mag openen.** Maak een [toegangsbeleid](#access-policies). Klik daarna op de pagina van de applicatie op **Beleid instellen** en selecteer het als standaard.

> [!IMPORTANT]
> Een applicatie zonder standaardbeleid weigert elke bezoeker. Zie je direct na het publiceren een pagina dat de toegang is geweigerd, dan is dit meestal de reden.

### Upstream-opties {#upstream-options}

| Optie | Wanneer gebruiken |
|---|---|
| **Ongeldig/zelfondertekend certificaat toestaan** | De applicatie gebruikt HTTPS met een eigen certificaat. Gebruikelijk bij routers en NAS-apparaten. |
| **Upstream-adres als Host verzenden** | De applicatie kiest de site op basis van de naam, zoals shared hosting en clouddiensten doen. Laat dit anders uit, zodat de applicatie haar openbare adres kent. |

De upstream is alleen een adres met een poort, zonder pad: `http://10.188.0.20:3000`, niet `http://10.188.0.20:3000/wiki`.

## Toegangsbeleid {#access-policies}

| Type | Resultaat |
|---|---|
| **Openbaar** | Iedereen kan hem openen, zonder login |
| **Beveiligd** | Bezoekers loggen in met de [Gatekeeper](gatekeeper.md)-methoden die je selecteert |
| **Weigeren** | Niemand kan hem openen |

Selecteer voor een beschermd beleid de authenticatiemethoden en, bij een lokaal wachtwoord, de toegestane groepen. Eén beleid kan meerdere applicaties beschermen.

Hoe lang sessies duren, wachtwoordpogingen beperken, scanners blokkeren of iemand uitloggen: zie [Beveiliging van de App Gateway](app-gateway-security.md).

## Routes

Gebruik routes om voor een deel van de applicatie een ander beleid te laten gelden. Zo kan een website openbaar zijn terwijl het beheergedeelte een login vereist:

| Route | Padprefix | Beleid |
|---|---|---|
| Beheer | `/admin` | Beschermd |
| Al het andere | *(standaardbeleid)* | Openbaar |

Het langste passende pad geldt, dus `/admin/reports` gaat vóór `/admin` voor de pagina's die het omvat. **Volgorde** verandert alleen de volgorde waarin de routes worden getoond. Het pad `/auth-gateway` is gereserveerd voor de loginpagina's.

## Certificaten {#certificates}

| Type | Hoe het werkt |
|---|---|
| **Vertrouwd certificaat (HTTP-validatie)** | Het domein moet naar deze server wijzen en poort 80 of 443 moet open staan voor internet. De eenvoudigste keuze voor openbare applicaties. |
| **Vertrouwd certificaat (DNS-validatie)** | Bewijst met een DNS-record dat het domein van jou is. Werkt voor interne applicaties die niet vanaf internet bereikbaar zijn. |
| **Zelfondertekend certificaat** | Werkt overal, maar browsers tonen een waarschuwing. De enige optie voor IP-adressen. |

Met **Gebruik een zelfondertekend certificaat als het vertrouwde certificaat niet kan worden uitgegeven** blijft de applicatie bereikbaar, met een browserwaarschuwing, totdat het vertrouwde certificaat klaar is.

Als de validatie mislukt, los dan eerst de oorzaak op voordat je op **Certificaat opnieuw proberen** klikt. Let's Encrypt accepteert maar 5 mislukte pogingen per uur voor elke hostnaam.

### DNS-validatie instellen {#set-up-dns-validation}

DNS-validatie ondersteunt momenteel Cloudflare.

1. Maak in Cloudflare een API-token met de rechten **Zone / Zone / Read** en **Zone / DNS / Edit** voor je domein.
2. Voeg in **App Gateway > DNS-inloggegevens** inloggegevens toe met dat token.
3. Selecteer de inloggegevens in de host.

Gebruikt je domein een andere DNS-provider, dan kun je de validatie toch delegeren aan een domein dat bij Cloudflare staat. Vul **Delegatiedomein** in bij de inloggegevens, bijvoorbeeld `acme.example.net`. Maak daarna bij je provider eenmalig dit record aan voor elke host:

```text
_acme-challenge.wiki.example.com  CNAME  wiki.example.com.acme.example.net
```

## Het paneel zelf beschermen {#protect-the-panel-itself}

De applicatie **wireguard_webadmin** is het paneel. Die bestaat standaard al, en de hosts komen uit `SERVER_ADDRESS` en `EXTRA_ALLOWED_HOSTS`. Met een beschermd beleid is een Gatekeeper-login nodig voordat iemand de loginpagina van het paneel zelfs maar ziet.

Sommige adressen van het paneel worden gebruikt door mensen of systemen die niet via die login kunnen. Houd de adressen die je gebruikt open door routes met een openbaar beleid toe te voegen:

| Padprefix | Nodig voor |
|---|---|
| `/portal` | Het [VPN Portal](vpn-portal.md) |
| `/invite` | [VPN-uitnodigingen](vpn-invite.md) |
| `/api` | De [API](../api/overview.md) en de workers van een [cluster](../system/cluster.md) |

Ze hebben allemaal hun eigen authenticatie. *Openbaar* betekent hier alleen dat de App Gateway niet om een extra login vraagt.

> [!TIP]
> Sluit een fout je buiten, dan kun je [het beleid via de opdrachtregel verwijderen](../troubleshooting/recovery.md#the-app-gateway-blocks-the-panel).

## Wijzigingen toepassen {#apply-changes}

Wijzigingen worden automatisch toegepast. Staat automatisch toepassen uit, dan toont de pagina een melding met de knop **Nu exporteren**. Zolang je er niet op klikt, blijft de gateway de vorige configuratie gebruiken.
