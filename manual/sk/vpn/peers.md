---
title: Peeri
description: Pridávajte zariadenia, odovzdávajte ich konfiguráciu a riaďte ich prístup.
weight: 20
source_hash: 0a390d87d9f1
---

# Peeri

Peer je zariadenie, ktoré sa pripája k inštancii. Pre každé zariadenie vytvorte jedného peera: ak dve zariadenia zdieľajú konfiguráciu, navzájom sa odpájajú.

Na vytváranie a zmenu peerov potrebujete úroveň **Správca peer**. Používatelia **Len na prezeranie** môžu peerov prezerať a sťahovať ich konfiguráciu, ktorá obsahuje súkromné kľúče.

## Zoznam peerov {#the-peer-list}

**Peeri** zobrazuje vždy peerov jednej inštancie. Pri každom je posledný handshake, priepustnosť, celkový prenos a adresy. Môžete vyhľadávať, filtrovať podľa stavu, prepínať mriežku a zoznam a presúvať peerov do požadovaného poradia.

Peer sa zobrazuje ako aktívny, kým je jeho posledný handshake nedávny. WireGuard komunikuje len vtedy, keď je prevádzka, takže pripojené, ale nečinné zariadenie môže vyzerať neaktívne.

## Vytvorenie peera {#create-a-peer}

Kliknite na **Vytvoriť peer**. Peer dostane kľúče, vopred zdieľaný kľúč a ďalšiu voľnú adresu, spolu s predvolenou smerovacou šablónou a rýchlostným profilom inštancie. Potom ho môžete upraviť na jeho stránke.

## Odovzdanie konfigurácie zariadeniu {#send-the-configuration-to-the-device}

- Zobrazte **QR kód** a naskenujte ho v aplikácii WireGuard.
- Stiahnite **konfiguračný súbor** a importujte ho.
- Vytvorte [VPN pozvánku](../access/vpn-invite.md) a pošlite dočasný odkaz.

> [!NOTE]
> Zmeny trás, DNS, kľúčov alebo adresy servera sa na už nastavené zariadenia nedostanú. Nainštalujte na nich konfiguráciu znova.

## Pozastavenie peera {#suspend-a-peer}

Pozastavený peer sa nemôže pripojiť, ale všetko ostatné mu zostane: kľúče, adresa aj história prevádzky. V časti **Stav peera** môžete:

- hneď ho pozastaviť alebo znova aktivovať;
- naplánovať jedno či druhé na neskôr, aspoň 10 minút vopred;
- poznačiť si dôvod.

Na prístup, ktorý sa opakuje každý týždeň, použite plánovač.

## Plánovanie prístupu {#schedule-access}

Ak sa má peer pripájať len v určité dni a hodiny, vytvorte rozvrh v časti [Plánovač](scheduler.md) a vyberte ho v poli **Plán peera**. Stránka peera potom ukazuje, kedy sa zapne a vypne.

Rozvrh začne pôsobiť pri najbližšej zmene, takže peera nezablokuje hneď. Pozrite si [Použitie pri peerovi](scheduler.md#use-it-on-a-peer).

## Adresy a trasy {#addresses-and-routes}

Peer má dva zoznamy sietí a každý slúži na niečo iné.

### Povolené IP adresy na serveri {#allowed-ips-on-the-server}

Hovoria serveru, ktoré adresy patria peerovi.

- **Priorita 0** je vlastná adresa peera v sieti inštancie.
- **Priorita 1 alebo vyššia** označuje siete *za* peerom. Pridajte sem `192.168.50.0/24`, ak je peer router kancelárie, do ktorej sa majú dostať ostatní peeri.

Sieť možno smerovať len k jednému peerovi inštancie a len do jednej inštancie.

### Trasy na klientovi {#routes-on-the-client}

Hovoria zariadeniu, akú prevádzku má posielať cez VPN, a sú zapísané v jeho konfiguračnom súbore. Bez trás klient posiela všetko (`0.0.0.0/0`).

Ak veľa peerov potrebuje rovnaké trasy, použite [smerovaciu šablónu](routing-templates.md). Šablóna môže peerom aj zakázať vlastné trasy.

> [!TIP]
> Aby sa peeri dostali do siete kancelárie, peer kancelárie ju oznamuje na strane servera a ostatní peeri potrebujú trasu k nej na strane klienta.

## Ďalšie nastavenia {#other-settings}

| Nastavenie | Popis |
|---|---|
| **Trvalý keepalive** | Sekundy medzi paketmi, ktoré udržiavajú spojenie cez NAT otvorené. Predvolená hodnota 25 vyhovuje väčšine sietí. |
| **Rýchlostný profil** | [Limity](speed-profiles.md) sťahovania a odosielania. |
| **Kľúče** | Nahradí kľúče. Zariadenie potrebuje novú konfiguráciu a história prevádzky zostane zachovaná. |
| **Koncový bod** | Tento server sa bude pripájať k [vzdialenému serveru WireGuard](remote-servers.md). |

Ak peerovi odstránite súkromný kľúč, panel preň už nevytvorí úplnú konfiguráciu. Kľúč bude treba na klientovi doplniť ručne.

## Odstránenie peera {#delete-a-peer}

S peerom sa odstráni aj jeho história prevádzky. Ak by ste ju mohli potrebovať, peera radšej pozastavte.
