---
title: Firewall
description: Riaďte prevádzku medzi peermi, inštanciami, vašou sieťou a internetom.
weight: 20
source_hash: a49c49934916
---

# Firewall

Firewall riadi prevádzku, ktorá prechádza serverom: medzi peermi, medzi inštanciami a z VPN do vašej siete a internetu. Samotný server nechráni. Na to použite firewall hostiteľa alebo poskytovateľa cloudu.

Potrebujete úroveň **Správca WireGuard**.

## Čo je predvolene povolené {#what-is-allowed-by-default}

- Peeri majú cez server prístup do internetu.
- Peeri nemajú cez externé rozhranie servera prístup do súkromných sietí (`10.0.0.0/8`, `172.16.0.0/12` a `192.168.0.0/16`).
- Všetko ostatné sa riadi nastaveniami v časti **Predvolená politika**.

Ak majú mať peeri prístup do lokálnej siete samotného servera, pridajte pre ňu pravidlo **accept** s poradím `0`, aby bolo pred pravidlami, ktoré súkromné siete odmietajú.

## Predvolená politika {#default-policy}

| Nastavenie | Popis |
|---|---|
| **Predvolená politika presmerovania** | Čo sa stane s prevádzkou, ktorej nezodpovedá žiadne pravidlo. |
| **Povoliť peer-to-peer** | Umožní peerom tej istej inštancie komunikovať medzi sebou. |
| **Povoliť inštancia-to-inštancia** | Umožní peerom rôznych inštancií komunikovať medzi sebou. |
| **WAN rozhranie** | Rozhranie, ktoré vedie do internetu. V kontajneri to býva `eth0`. |

**Obnoviť firewall na predvolené nastavenia** na tej istej stránke nahradí vaše pravidlá pôvodnými.

## Pravidlá {#rules}

Existujú dve skupiny pravidiel:

- **FORWARD** rozhoduje, či prevádzka prejde. Akcie: accept, reject alebo drop.
- **POSTROUTING** zabezpečuje preklad adries (NAT) pri odchode prevádzky. Masquerade spôsobí, že prevádzka vyzerá, akoby prichádzala zo servera.

*Reject* oznámi odosielateľovi, že spojenie bolo odmietnuté, kým *drop* ho ticho zahodí. Pri reject sa problémy hľadajú ľahšie, pretože klient dostane chybu hneď a nečaká.

### Vytvorenie pravidla {#create-a-rule}

| Pole | Popis |
|---|---|
| **Vstupné rozhranie**, **Výstupné rozhranie** | Odkiaľ prevádzka prichádza a kam smeruje. `wg+` znamená ľubovoľné rozhranie WireGuard. |
| **Zdrojová IP**, **Cieľová IP** | Adresa alebo sieť. |
| **Zdrojový peer**, **Cieľový peer** | Jeden alebo viac peerov. Ak sa ich adresa zmení, pravidlo sa prispôsobí. |
| **Zahrnúť siete zdrojového peer**, **Zahrnúť siete cieľového peer** | Zahrnie siete, ktoré títo peeri oznamujú. |
| **Nie zdrojový**, **Nie cieľový** | Zodpovedá všetkému okrem toho, čo ste vybrali. |
| **Protokol**, **Cieľový port** | Port, napríklad `443`, alebo rozsah, napríklad `8000:8080`. |
| **Akcia pravidla** | Čo urobiť s prevádzkou. |
| **Poradie zoradenia** | Pravidlá sa vyhodnocujú od najnižšieho čísla po najvyššie. Rozhoduje prvá zhoda. |

Stavy spojenia môžete nechať prázdne. Odpovede na už prijaté spojenia sú vždy povolené.

### Príklad: prístup dodávateľov k jedinému serveru {#example-give-contractors-access-to-one-server}

Predpokladajme, že dodávatelia používajú sieť `10.188.1.0/24` a majú sa dostať len k webovému serveru `192.168.50.10` za peerom kancelárie:

1. Prijať: zdroj `10.188.1.0/24`, cieľ `192.168.50.10/32`, TCP, port `443`, poradie `5`.
2. Odmietnuť: zdroj `10.188.1.0/24`, poradie `6`.

Obe musia byť pred pôvodným pravidlom, ktoré púšťa VPN do internetu a má poradie 10.

Jednoduchšie je to s [profilom VPN Portal](../access/vpn-portal.md) s vyhradenou sieťou, pretože všetky jeho zariadenia majú spoločný rozsah.

### Poradie vyhodnocovania {#order-of-evaluation}

1. Nadviazané spojenia
2. DNS dopyty na VPN
3. [Vynútené politiky trás](../vpn/routing-templates.md#enforce-the-routes)
4. Presmerovanie portov a vaše pravidlá
5. Nastavenia medzi peermi a medzi inštanciami
6. Predvolená politika preposielania

Pravidlo accept preto neotvorí sieť, ktorú blokuje vynútená politika trás. Ak chcete vidieť pravidlá vytvorené panelom, zapnite v zozname zobrazenie automatických pravidiel.

## Uplatnenie zmien {#apply-changes}

Zmeny firewallu sa neuplatnia pri uložení. Keď skončíte, kliknite v upozornení **Aktualizácia potrebná** na **Aktualizovať a reštartovať službu**. *Opätovné načítanie* tu nestačí: pravidlá sa načítavajú pri spustení rozhraní. Pripojení klienti sa na chvíľu odpoja.

## Presmerovanie portov {#port-forwarding}

Presmerovanie portov sprístupní službu za VPN z internetu cez port vášho servera.

| Pole | Popis |
|---|---|
| **Protokol**, **Port** | Port na vašom serveri. |
| **Peer** | Peer, na ktorom služba beží. |
| **IP adresa**, **WireGuard Inštancia** | Použite namiesto peera pre zariadenie, ktoré sa nachádza za ním. |
| **Presmerovanie portov** | Port v cieli, ak je iný. |
| **Pridať pravidlo presmerovania (povoliť)** | Prijme prevádzku vo firewalle. Nechajte zapnuté, pokiaľ si nepíšete vlastné pravidlo. |
| **Maskovať zdroj** | Spôsobí, že spojenia vyzerajú, akoby prichádzali zo servera. Použite, len ak cieľ nedokáže odpovedať cez VPN, pretože sa tým skryje skutočná adresa návštevníkov. |

Port musí byť publikovaný aj v Compose súbore. TCP porty 8080 až 8089 už sú. TCP port 8000 a UDP porty vašich inštancií použiť nemožno.

> [!TIP]
> Na webové aplikácie je vhodnejší [App Gateway](../access/app-gateway.md). Pridá HTTPS a môže vyžadovať prihlásenie.
