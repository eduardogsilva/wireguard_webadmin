---
title: DNS
description: Odpovedajte na DNS dopyty VPN klientov, pomenujte interných hostov a blokujte nežiaduce domény.
weight: 10
source_hash: 06213060a1cb
---

# DNS

Vstavaná služba DNS odpovedá na dopyty VPN klientov. Dokáže pomenovať vašich interných hostov a blokovať nežiaduce domény, všetko ostatné posiela DNS serverom, ktoré vyberiete.

## Ako ju nastaviť klientom {#make-clients-use-it}

V [inštancii](../vpn/instances.md) nastavte **Primárny DNS** na internú adresu inštancie, napríklad `10.188.0.1`. Nové inštancie to tak už majú. Klienti nastavení s iným DNS serverom potrebujú konfiguráciu znova.

> [!NOTE]
> Ak nastavíte aj verejný **Sekundárny DNS**, klienti sa ho môžu kedykoľvek opýtať a obísť vaše interné názvy a filtre. Ak sa na ne spoliehate, nechajte pole prázdne.

## Nadradené servery {#upstream-servers}

**Primárny DNS** a **Sekundárny DNS** v nastaveniach DNS sú servery, ktoré odpovedajú na všetko, čo tu nie je určené. Predvolené sú `1.1.1.1` a `1.0.0.1`. Meniť ich môžu len administrátori.

## Statickí hostia {#static-hosts}

Pridajte názov hosta a IP adresu, na ktorú má smerovať:

| Názov hosta | Zodpovedá |
|---|---|
| `intranet.example.com` | Len tomuto názvu |
| `*.example.com` | `example.com` a všetkým jeho subdoménam |

Názvy musia mať aspoň dve časti, takže samotné `intranet` sa neprijme. Ak majú ľudia písať len prvú časť, nastavte v inštancii **Vyhľadávacie domény DNS**.

## Zoznamy filtrov {#filter-lists}

Zoznamy filtrov blokujú domény, napríklad reklamné a škodlivé. Niekoľko známych zoznamov je už pridaných, všetky sú vypnuté.

1. Aktualizujte zoznam, aby sa stiahol.
2. Zapnite ho.

Vlastný zoznam môžete pridať pomocou jeho URL. Podporované sú formáty *hosts* a *dnsmasq*. Zoznamy sa neaktualizujú samy, preto ich z času na čas aktualizujte.

Ak po zapnutí zoznamu prestane fungovať nejaká stránka, zoznam vypnite, aby ste potvrdili príčinu.

## Uplatnenie zmien {#apply-changes}

Zmeny statických hostov a zoznamov sa uplatnia pri uložení. Ak vidíte upozornenie na čakajúce zmeny, kliknite na **Aplikovať**. Zariadenia a prehliadače si odpovede DNS nejaký čas pamätajú, takže zmena sa na klientovi môže prejaviť až o niekoľko minút.
