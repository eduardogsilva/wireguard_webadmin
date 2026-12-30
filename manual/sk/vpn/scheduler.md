---
title: Plánovač
description: Povoľte VPN prístup len v určité dni a hodiny.
weight: 50
source_hash: 0f835d3093bb
---

# Plánovač

Plánovač určuje, *kedy* môžu ľudia používať VPN. Vytvoríte profil plánovania s dňami a hodinami, keď je prístup povolený, napríklad s pracovnou dobou, a použijete ho na dvoch miestach:

| Kde sa používa | Čo riadi |
|---|---|
| [Peer](peers.md#schedule-access) | Kedy sa toto zariadenie môže pripojiť |
| [Profil VPN Portal](../access/vpn-portal.md#session) | Kedy môžu ľudia začať reláciu a kedy sa otvorené relácie skončia |

Ten istý rozvrh môže slúžiť ľubovoľnému počtu peerov a profilov portálu. Na správu rozvrhov potrebujete úroveň **Správca peer**.

## Vytvorenie rozvrhu {#create-a-schedule}

1. Prejdite do **Plánovač** a kliknite na **Pridať profil**.
2. Zadajte názov, napríklad *Pracovná doba*, a uložte.
3. Profil znova otvorte a kliknite na **Pridať interval** pre každé obdobie, keď je prístup povolený.

Interval má deň a čas začiatku a deň a čas konca. Graf na stránke ukazuje výsledný týždeň.

### Pravidlá pre intervaly {#rules-for-intervals}

- Každý interval trvá aspoň 10 minút.
- Intervaly sa nesmú prekrývať a musí byť medzi nimi aspoň 10 minút.
- Časy sa riadia časovým pásmom servera nastaveným v [`TIMEZONE`](../getting-started/environment-variables.md#general), nie pásmom používateľa.

> [!NOTE]
> Rozvrh bez intervalov prístup neobmedzuje.

## Príklady {#examples}

**Pracovná doba, pondelok až piatok**

| Začiatok | Koniec |
|---|---|
| Pondelok 08:00 | Pondelok 18:00 |
| Utorok 08:00 | Utorok 18:00 |
| Streda 08:00 | Streda 18:00 |
| Štvrtok 08:00 | Štvrtok 18:00 |
| Piatok 08:00 | Piatok 18:00 |

**Nočné okno údržby, ktoré prechádza cez polnoc**

| Začiatok | Koniec |
|---|---|
| Pondelok 22:00 | Utorok 04:00 |
| Streda 22:00 | Štvrtok 04:00 |

**Celý víkend**

| Začiatok | Koniec |
|---|---|
| Piatok 18:00 | Pondelok 08:00 |

## Použitie pri peerovi {#use-it-on-a-peer}

Otvorte peera a vyberte profil v poli **Plán peera**. Odvtedy sa peer na konci každého intervalu vypne a na začiatku ďalšieho zapne, zvyčajne do minúty. Jeho stránka ukazuje oba okamihy v poliach **Nasledujúce povolenie** a **Nasledujúce zakázanie**.

> [!IMPORTANT]
> Rozvrh pôsobí na peera, keď sa interval začína alebo končí, nie keď ho vyberiete. Ak v sobotu priradíte *Pracovná doba* zapnutému peerovi, môže sa pripájať až do pondelka 18:00. Ak ho chcete zablokovať hneď, [peera pozastavte](peers.md#suspend-a-peer) a opätovnú aktiváciu naplánujte na začiatok ďalšieho intervalu.

Pozastavený peer zostáva vypnutý aj počas naplánovaných hodín, kým ho znova neaktivujete.

## Použitie vo VPN Portal {#use-it-in-the-vpn-portal}

Rozvrh vyberte v poli **Profil plánovania** na karte **Relácia** v [profile portálu](../access/vpn-portal.md#session). Začne platiť do minúty:

- Mimo povolených hodín sa ľudia môžu prihlásiť do portálu, ale nemôžu aktivovať prístup. Stránka im povie, kedy bude znova dostupný.
- Otvorené relácie sa skončia spolu s intervalom, aj keď ich trvanie ešte neuplynulo. Napríklad pri reláciách na 12 hodín a rozvrhu *Pracovná doba* bude človek, ktorý sa prihlási o 14:00, odpojený o 18:00.

V ďalšom intervale si ľudia môžu prístup znova aktivovať.

## Zmena alebo odstránenie rozvrhu {#change-or-remove-a-schedule}

Zmeny intervalov sa týkajú všetkého, čo rozvrh používa. VPN Portal sa nimi riadi do minúty a peeri od najbližšieho začiatku alebo konca intervalu.

Ak chcete peera prestať obmedzovať, otvorte ho a vymažte profil v poli **Plán peera**. Ak bol peer vypnutý rozvrhom, hneď sa zapne.

> [!WARNING]
> Rozvrh odoberte peerom *skôr*, než ho alebo jeho posledný interval odstránite. Inak môže peer, ktorý je v tej chvíli vypnutý, vypnutý aj zostať. **Zobraziť Peerov** na stránke rozvrhu ukáže peerov, ktorí ho používajú.

Rozvrh, ktorý používa profil VPN Portal, nemožno odstrániť. Najprv ho odoberte z profilu.

## Rozvrh alebo pozastavenie? {#schedule-or-suspension}

| Chcete... | Použite |
|---|---|
| Povoliť prístup každý týždeň v rovnakých hodinách | Rozvrh |
| Zablokovať zariadenie teraz alebo v určitý dátum | [Pozastavenie peera](peers.md#suspend-a-peer) |
| Dať prístup do určitého dátumu | **Platné do** v [Gatekeeper](../access/gatekeeper.md#temporary-access) alebo naplánované pozastavenie peera |

## Peer je vypnutý, hoci má byť zapnutý {#a-peer-is-off-when-it-should-be-on}

1. Skontrolujte, či peer nie je pozastavený.
2. Porovnajte čas servera s rozvrhom. Nesprávny `TIMEZONE` posunie všetky intervaly.
3. Skontrolujte, či beží kontajner `wireguard-webadmin-cron`. Ten rozvrhy uplatňuje.
