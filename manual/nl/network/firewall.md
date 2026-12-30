---
title: Firewall
description: Bepaal welk verkeer er tussen peers, instanties, je netwerk en internet mag.
weight: 20
source_hash: a49c49934916
---

# Firewall

De firewall regelt het verkeer dat door de server gaat: tussen peers, tussen instanties, en van de VPN naar je netwerk en internet. Hij beschermt de server zelf niet. Gebruik daarvoor de firewall van de host of van je cloudprovider.

Je hebt het niveau **WireGuard-beheerder** nodig.

## Wat standaard is toegestaan {#what-is-allowed-by-default}

- Peers kunnen via de server internet bereiken.
- Peers kunnen geen privénetwerken (`10.0.0.0/8`, `172.16.0.0/12` en `192.168.0.0/16`) bereiken via de externe interface van de server.
- Al het andere volgt de instellingen in **Standaardbeleid**.

Wil je dat peers het lokale netwerk van de server zelf bereiken, voeg daar dan een **accept**-regel voor toe met sorteervolgorde `0`, zodat die vóór de regels komt die privénetwerken weigeren.

## Standaardbeleid {#default-policy}

| Instelling | Beschrijving |
|---|---|
| **Standaard forwardbeleid** | Wat er gebeurt met verkeer waarvoor geen regel geldt. |
| **Peer-naar-peer toestaan** | Laat peers van dezelfde instantie elkaar bereiken. |
| **Instantie-naar-instantie toestaan** | Laat peers van verschillende instanties elkaar bereiken. |
| **WAN-interface** | De interface die naar internet leidt. In de container is dat meestal `eth0`. |

**Firewall terugzetten naar standaard**, op dezelfde pagina, vervangt je regels door de oorspronkelijke.

## Regels {#rules}

Er zijn twee groepen regels:

- **FORWARD** bepaalt of verkeer doorgaat. Acties: accept, reject of drop.
- **POSTROUTING** regelt de adresvertaling (NAT) als verkeer naar buiten gaat. Masquerade laat het verkeer eruitzien alsof het van de server komt.

*Reject* vertelt de afzender dat de verbinding is geweigerd, terwijl *drop* haar stilletjes weggooit. Reject maakt problemen makkelijker te vinden, omdat clients meteen een fout krijgen in plaats van te wachten.

### Een regel maken {#create-a-rule}

| Veld | Beschrijving |
|---|---|
| **Inkomende interface**, **Uitgaande interface** | Waar het verkeer vandaan komt en waar het heen gaat. `wg+` staat voor elke WireGuard-interface. |
| **Bron-IP**, **Bestemmings-IP** | Een adres of een netwerk. |
| **Bronpeer**, **Bestemmingspeer** | Een of meer peers. De regel volgt hun adres als dat verandert. |
| **Netwerken van bronpeer opnemen**, **Netwerken van bestemmingspeer opnemen** | Neemt de netwerken mee die deze peers aankondigen. |
| **Niet bron**, **Niet bestemming** | Geldt voor alles behalve wat je hebt geselecteerd. |
| **Protocol**, **Bestemmingspoort** | Een poort, zoals `443`, of een bereik, zoals `8000:8080`. |
| **Regelactie** | Wat er met het verkeer moet gebeuren. |
| **Sorteervolgorde** | Regels lopen van het laagste naar het hoogste nummer. De eerste die past, beslist. |

De verbindingsstatussen kun je leeg laten. Antwoorden op al geaccepteerde verbindingen zijn altijd toegestaan.

### Voorbeeld: externen toegang geven tot één server {#example-give-contractors-access-to-one-server}

Stel dat externen het netwerk `10.188.1.0/24` gebruiken en alleen een webserver op `192.168.50.10` mogen bereiken, achter de peer van een kantoor:

1. Accepteren: bron `10.188.1.0/24`, bestemming `192.168.50.10/32`, TCP, poort `443`, sorteervolgorde `5`.
2. Weigeren: bron `10.188.1.0/24`, sorteervolgorde `6`.

Beide moeten vóór de oorspronkelijke regel komen die de VPN naar internet laat gaan. Die heeft sorteervolgorde 10.

Een [profiel van het VPN Portal](../access/vpn-portal.md) met een gereserveerd netwerk maakt dit makkelijker, omdat alle apparaten ervan één bereik delen.

### Volgorde van controle {#order-of-evaluation}

1. Bestaande verbindingen
2. DNS-verzoeken naar de VPN
3. [Afgedwongen routebeleid](../vpn/routing-templates.md#enforce-the-routes)
4. Poortdoorsturing en je eigen regels
5. Instellingen tussen peers en tussen instanties
6. Standaardbeleid voor doorsturen

Een accept-regel kan dus geen netwerk openen dat door afgedwongen routebeleid is geblokkeerd. Wil je de regels zien die het paneel genereert, zet dan in de regellijst de weergave van automatische regels aan.

## Wijzigingen toepassen {#apply-changes}

Wijzigingen aan de firewall worden niet toegepast bij het opslaan. Ben je klaar, klik dan op **Bijwerken en service herstarten** in de melding **Update vereist**. De optie om te *herladen* is hier niet genoeg: de regels worden geladen als de interfaces starten. Verbonden clients worden even onderbroken.

## Poortdoorsturing {#port-forwarding}

Poortdoorsturing maakt een dienst achter de VPN vanaf internet bereikbaar, via een poort op je server.

| Veld | Beschrijving |
|---|---|
| **Protocol**, **Poort** | De poort op je server. |
| **Peer** | De peer waarop de dienst draait. |
| **IP-adres**, **WireGuard-instantie** | Gebruik dit in plaats van een peer, voor een apparaat dat erachter staat. |
| **Poortdoorsturing** | De poort op de bestemming, als die anders is. |
| **Forward-regel toevoegen (toestaan)** | Accepteert het verkeer in de firewall. Laat dit aan, tenzij je zelf een regel schrijft. |
| **Bron maskeren (masquerade)** | Laat verbindingen eruitzien alsof ze van de server komen. Gebruik dit alleen als de bestemming niet via de VPN kan antwoorden, want het verbergt het echte adres van de bezoekers. |

De poort moet ook in het Compose-bestand zijn gepubliceerd. De TCP-poorten 8080 tot en met 8089 zijn dat al. TCP-poort 8000 en de UDP-poorten van je instanties kun je niet gebruiken.

> [!TIP]
> Gebruik voor webapplicaties liever de [App Gateway](../access/app-gateway.md). Die voegt HTTPS toe en kan een login vereisen.
