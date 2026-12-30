---
title: Overzicht
description: De onderdelen van WireGuard WebAdmin en hoe ze samenwerken.
weight: 10
source_hash: 1ed26aacdee4
---

# Overzicht

## Belangrijkste begrippen {#main-concepts}

- **Instantie**: een WireGuard-interface op de server, zoals `wg0`. Elke instantie heeft een eigen poort, eigen sleutels en een eigen privénetwerk.
- **Peer**: een apparaat of externe server die bij een instantie hoort. Een peer heeft eigen sleutels en een adres in het netwerk van de instantie.
- **Gatekeeper**: beheert de gebruikers van VPN Portal en App Gateway, en hoe ze inloggen: met wachtwoorden, authenticatorcodes, OpenID Connect-providers of e-mailcodes.
- **App Gateway**: een reverse proxy die webapplicaties via HTTPS publiceert en eerst een Gatekeeper-login kan vereisen.
- **VPN Portal**: een pagina waar mensen inloggen met een Gatekeeper-account en hun eigen VPN-toegang beheren.
- **Paneelgebruikers**: de accounts die WireGuard WebAdmin beheren. Ze staan los van de Gatekeeper-gebruikers: een paneelgebruiker kan niet inloggen op het VPN Portal, en een Gatekeeper-gebruiker kan het paneel niet openen.

## Welke toegangsfunctie moet je gebruiken? {#which-access-feature-should-i-use}

| Functie | Het meest geschikt voor | Wie de peer aanmaakt |
|---|---|---|
| Download of QR-code | Je eigen apparaten | Jij |
| [VPN-uitnodiging](../access/vpn-invite.md) | Eén configuratie naar één persoon sturen | Jij |
| [VPN Portal](../access/vpn-portal.md) | Teams, tijdelijke toegang en toegang waarvoor regelmatig inloggen nodig is | De gebruiker, binnen de regels die jij instelt |
| [App Gateway](../access/app-gateway.md) | Webapplicaties die mensen in de browser openen, zonder VPN | Niemand: er is geen peer nodig |

### Hoe Gatekeeper hierin past {#where-gatekeeper-fits-in}

VPN Portal en App Gateway hebben geen eigen gebruikers. Beide leunen op [Gatekeeper](../access/gatekeeper.md), waar je accounts, groepen en loginmethoden op één plek beheert:

|  | Gatekeeper | VPN Portal | App Gateway |
|---|---|---|---|
| **Bepaalt** | Wie de mensen zijn en hoe ze inloggen | Wie VPN-toegang krijgt, hoe lang en op hoeveel apparaten | Wie elke applicatie kan openen |
| **Jij maakt** | Gebruikers, groepen, toegestane e-mailadressen en domeinen, authenticatiemethoden | Profielen | Applicaties en toegangsbeleid |

Hetzelfde account kan voor beide werken. Zo kan iemand in de groep *Support* met hetzelfde wachtwoord de VPN gebruiken en de interne wiki openen. Schakel je dat account uit in Gatekeeper, dan verliest die persoon de toegang tot allebei.

Stel Gatekeeper in voordat je een profiel van het VPN Portal maakt of een applicatie beschermt. Openbare applicaties hebben het niet nodig.

## Containers

| Container | Rol |
|---|---|
| `wireguard-webadmin` | Het paneel, de WireGuard-interfaces en de firewall |
| `wireguard-webadmin-cron` | Voert geplande taken uit, zoals planningen van peers en het einde van sessies van het VPN Portal |
| `wireguard-webadmin-rrdtool` | Legt de verkeersgeschiedenis vast |
| `wireguard-webadmin-dns` | Beantwoordt DNS-verzoeken van de VPN-clients |
| `wireguard-webadmin-caddy` | Verzorgt HTTPS en de App Gateway |
| `wireguard-webadmin-auth-gateway` | Toont de loginpagina van beschermde applicaties en controleert de toegang |

De laatste twee horen alleen bij het Compose-bestand met Caddy.

## Wijzigingen toepassen {#applying-changes}

Standaard gaan de meeste wijzigingen in zodra je opslaat. Moet er nog iets worden toegepast, dan toont het paneel een melding met de knop om dat te doen.

Wijzigingen aan instanties en de firewall zijn de uitzondering. Ze tonen de melding **Update vereist**, met twee opties:

- **Bijwerken en service herladen** werkt de peers bij en houdt bestaande verbindingen actief.
- **Bijwerken en service herstarten** stopt en start de interfaces. Gebruik dit bij een nieuwe instantie, een nieuw adres of wijzigingen aan de firewall. Verbonden clients worden even onderbroken.

Wil je elke wijziging zelf controleren en toepassen, zet dan [`DISABLE_AUTO_APPLY`](environment-variables.md#applying-changes) op `true`.
