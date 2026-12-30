---
title: E-mail
description: Koppel een SMTP-server om uitnodigingen en logincodes te versturen.
weight: 20
source_hash: 112a5c2588b3
---

# E-mail

WireGuard WebAdmin verstuurt e-mail via je eigen SMTP-server. Die wordt gebruikt voor:

- [VPN-uitnodigingen](../access/vpn-invite.md) per e-mail;
- inloggen met **E-mailcode**, in App Gateway en VPN Portal.

## Eenmalig instellen {#set-it-up}

Beheerders vinden deze instellingen onder **E-mail**.

| Veld | Beschrijving |
|---|---|
| **Host**, **Poort** | Het adres van de SMTP-server. Poort 587 is gebruikelijk met TLS, en 465 met SSL. |
| **Versleuteling** | TLS, SSL of geen. |
| **Gebruikersnaam**, **Wachtwoord** | Het account dat de berichten verstuurt. |
| **Afzenderadres** | De afzender die mensen zien. Veel providers eisen dat die bij het account past. |
| **Ingeschakeld** | Zet het versturen van e-mail aan. |

Stuur jezelf een [VPN-uitnodiging](../access/vpn-invite.md) om de instellingen te testen.

> [!IMPORTANT]
> Gebruik een account dat alleen hiervoor is, met een app-wachtwoord als je provider dat aanbiedt. Voor e-mailcodes bewaart de App Gateway een kopie van het wachtwoord, ook op clusterworkers die applicaties publiceren.

## Berichten worden niet verstuurd {#messages-are-not-sent}

- Veel cloudproviders blokkeren uitgaande SMTP-poorten, vaak 25 en soms 465 en 587. Vraag ze de poort te openen, of gebruik een alternatief van je e-maildienst, zoals 2525.
- Werkt de verbinding maar komen berichten niet aan, kijk dan in de spammap en controleer de SPF- en DKIM-records van je domein.
