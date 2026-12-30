---
title: API-overzicht
description: Maak een sleutel, stuur je eerste verzoek en verwerk de antwoorden.
weight: 10
source_hash: 2b1319ad0f00
---

# API-overzicht

Met de API kunnen andere systemen peers, uitnodigingen, DNS-records, Gatekeeper-accounts en het cluster beheren. Zo kan je HR-systeem VPN-toegang aanmaken voor een nieuwe medewerker en die uitschakelen bij vertrek.

Deze pagina gaat over sleutels, verzoeken en voorbeelden. Alle endpoints met methoden, velden en antwoorden staan in de [API-referentie](reference.md).

## Een sleutel maken {#create-a-key}

Beheerders maken sleutels in **API-sleutels**.

| Instelling | Beschrijving |
|---|---|
| **Toegestane instanties** | De instanties die de sleutel mag beheren. Selecteer je er geen, dan mag hij ze allemaal beheren. |
| **Cluster beheren** | Staat de endpoints van het cluster toe. |
| **Gatekeeper beheren** | Staat de endpoints van Gatekeeper toe. |
| **Ingeschakeld** | Zet dit uit om de sleutel op te schorten. |

Maak voor elk systeem een eigen sleutel, met alleen de rechten die het nodig heeft. Dan kun je er een intrekken zonder de andere te raken.

> [!WARNING]
> Een sleutel kan de privésleutels lezen van de peers die hij beheert. Bewaar hem zoals je een wachtwoord bewaart. Lekt hij uit, genereer het token dan opnieuw: het oude werkt meteen niet meer.

## Een verzoek sturen {#make-a-request}

Stuur de sleutel mee in de header `token`. Het basisadres is `/api/v2/`, en paden eindigen op een schuine streep.

```bash
curl -X POST https://vpn.example.com/api/v2/peer_list/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0"}'
```

Elk antwoord is JSON en heeft een veld `status`, met de waarde `success` of `error`. Fouten bevatten ook een `error_message`:

```json
{"status": "error", "error_message": "Invalid or missing WireGuard instance."}
```

| Code | Betekenis |
|---|---|
| `200` | Uitgevoerd |
| `201` | Aangemaakt |
| `400` | Er ontbreekt iets in het verzoek of iets is ongeldig |
| `403` | De sleutel is ongeldig, uitgeschakeld of heeft hier geen recht op |
| `404` | Het item bestaat niet |
| `405` | Het endpoint accepteert deze methode niet |
| `500` | De wijziging kon op de server niet worden voltooid |

## Voorbeeld: een peer aanmaken en een uitnodiging sturen {#example-create-a-peer-and-send-an-invite}

Maak de peer aan:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

Het antwoord bevat de `peer_uuid`. Gebruik die om de [uitnodiging](../access/vpn-invite.md) te maken en te versturen:

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "PEER_UUID", "email": "maria@example.com"}'
```

Het antwoord op het tweede verzoek bevat het wachtwoord van de uitnodiging. Geef het via een ander kanaal door aan de persoon.

## Voorbeeld: tijdelijke toegang tot het VPN Portal {#example-temporary-access-to-the-vpn-portal}

Laat een e-mailadres inloggen tot een bepaalde datum. Haal eerst de UUID van de authenticatiemethode op:

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Voeg daarna het adres toe:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["METHOD_UUID"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Wat je verder nog kunt doen, staat in de [API-referentie](reference.md#all-endpoints).

## Veel wijzigingen tegelijk {#many-changes-at-once}

Standaard wordt elke wijziging van een peer of DNS-record meteen toegepast. Doe je er veel, stuur dan `"skip_reload": true` mee in alle behalve de laatste, zodat de interface maar één keer wordt herladen.

## Als de App Gateway het paneel beschermt {#if-the-panel-is-protected-by-the-app-gateway}

Voeg een openbare route toe voor `/api`, zodat je verzoeken niet naar de loginpagina worden gestuurd. Zie [Het paneel zelf beschermen](../access/app-gateway.md#protect-the-panel-itself).
