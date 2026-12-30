---
title: DNS
description: Beantwoord DNS-verzoeken van VPN-clients, geef interne hosts een naam en blokkeer ongewenste domeinen.
weight: 10
source_hash: 06213060a1cb
---

# DNS

De ingebouwde DNS-dienst beantwoordt de verzoeken van VPN-clients. Hij kan je interne hosts een naam geven en ongewenste domeinen blokkeren, en stuurt al het andere door naar de DNS-servers die jij kiest.

## Zorg dat clients hem gebruiken {#make-clients-use-it}

Zet in de [instantie](../vpn/instances.md) **Primaire DNS** op het interne adres van de instantie, zoals `10.188.0.1`. Bij nieuwe instanties is dat al zo. Clients die met een andere DNS-server zijn ingesteld, hebben de configuratie opnieuw nodig.

> [!NOTE]
> Stel je ook een openbare **Secundaire DNS** in, dan kunnen clients die op elk moment gebruiken en je interne namen en filters overslaan. Laat hem leeg als je daarop vertrouwt.

## Upstream-servers

**Primaire DNS** en **Secundaire DNS**, in de DNS-instellingen, zijn de servers die alles beantwoorden wat hier niet is vastgelegd. De standaardwaarden zijn `1.1.1.1` en `1.0.0.1`. Alleen beheerders kunnen ze wijzigen.

## Statische hosts {#static-hosts}

Voeg een hostnaam toe en het IP-adres waarnaar die moet verwijzen:

| Hostnaam | Geldt voor |
|---|---|
| `intranet.example.com` | Alleen die naam |
| `*.example.com` | `example.com` en alle subdomeinen ervan |

Namen hebben minstens twee delen nodig, dus `intranet` alleen wordt niet geaccepteerd. Wil je dat mensen alleen het eerste deel kunnen typen, stel dan **DNS-zoekdomeinen** in bij de instantie.

## Filterlijsten {#filter-lists}

Filterlijsten blokkeren domeinen, zoals die voor advertenties en malware. Er zitten een paar bekende lijsten bij, allemaal uitgeschakeld.

1. Werk de lijst bij om haar te downloaden.
2. Schakel haar in.

Je kunt je eigen lijst toevoegen met de URL ervan. Lijsten in de formaten *hosts* en *dnsmasq* worden ondersteund. Lijsten werken zichzelf niet bij, dus doe dat af en toe zelf.

Werkt een website niet meer nadat je een lijst hebt ingeschakeld, schakel de lijst dan uit om te controleren of dat de oorzaak is.

## Wijzigingen toepassen {#apply-changes}

Wijzigingen aan statische hosts en lijsten worden toegepast als je opslaat. Zie je een melding over openstaande wijzigingen, klik dan op **Toepassen**. Apparaten en browsers onthouden DNS-antwoorden een tijdje, dus het kan een paar minuten duren voordat een wijziging op een client te zien is.
