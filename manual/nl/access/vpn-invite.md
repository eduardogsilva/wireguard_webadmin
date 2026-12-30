---
title: VPN-uitnodiging
description: Stuur iemand een tijdelijke link naar zijn VPN-configuratie.
weight: 60
source_hash: 7465ffd7f4bc
---

# VPN-uitnodiging

Een VPN-uitnodiging is een tijdelijke link naar de configuratie van een peer. De persoon opent de link, voert een wachtwoord in en krijgt de QR-code, het configuratiebestand en links om WireGuard te downloaden.

Gebruik haar om één configuratie over te dragen. Moeten mensen regelmatig terugkomen, dan past het [VPN Portal](vpn-portal.md) beter.

## Eenmalig instellen {#set-it-up}

Een beheerder doet dit één keer, in **VPN-uitnodiging**.

| Instelling | Beschrijving |
|---|---|
| **Uitnodigings-URL** | Het openbare adres van de uitnodigingen. Het moet HTTPS gebruiken en eindigen op `/invite/`, zoals `https://vpn.example.com/invite/`. |
| **Vereist gebruikersniveau** | Het laagste gebruikersniveau dat uitnodigingen kan maken. |
| **Verlooptijd (minuten)** | Hoe lang een uitnodiging geldig is, van 1 minuut tot 24 uur. Standaard is dat 30 minuten. |
| **Willekeurig wachtwoord** | Maakt voor elke uitnodiging een ander wachtwoord. Aanbevolen. Als je dit uitzet, gebruiken alle uitnodigingen het **Standaardwachtwoord**. |

Je kunt ook de tekst van de webpagina, de downloadknoppen en de berichten voor e-mail, WhatsApp en sms aanpassen. In de berichten wordt `{invite_url}` de link, die verplicht is, en `{expire_minutes}` de geldigheidsduur.

Wil je uitnodigingen per e-mail sturen, zet dan hier **E-mail ingeschakeld** aan en vul de [e-mailinstellingen](../system/email.md) in.

## Een uitnodiging sturen {#send-an-invite}

1. Open in **Peers** het voorbeeld van de peer en klik op **VPN-uitnodiging**.
2. Vul een e-mailadres of telefoonnummer in en kies hoe je haar stuurt, of kopieer de tekst.
3. Geef het wachtwoord via een ander kanaal door, bijvoorbeeld telefonisch.

Het wachtwoord staat niet in het bericht. Wie de link onderschept, kan de configuratie dus nog steeds niet openen.

De uitnodiging kan tot ze verloopt zo vaak als nodig worden geopend. Daarvoor kun je haar vernieuwen of verwijderen. Een uitnodiging verwijderen heeft geen gevolgen voor de peer: is de configuratie al gedownload, dan blijft die werken.
