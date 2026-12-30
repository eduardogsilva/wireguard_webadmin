---
title: VPN Portal
description: Nechajte ľudí prihlásiť sa a spravovať vlastný VPN prístup podľa pravidiel, ktoré určíte.
weight: 40
source_hash: 8179d594a2f7
---

# VPN Portal

Vo VPN Portal sa ľudia prihlásia na webovej stránke, pridajú svoje zariadenia a sami si aktivujú VPN prístup. Prístup trvá tak dlho, ako určíte, a skončí sa sám.

Pravidlá určujete v **profile**: kto ho môže používať, ako dlho, na koľkých zariadeniach a kam má prístup. Vytvorte profil pre každú skupinu s odlišnými potrebami, napríklad *Zamestnanci* a *Dodávatelia*.

| Úroveň | Čo môže |
|---|---|
| **Len na prezeranie** | Prezerať zariadenia a relácie |
| **Správca peer** | Schvaľovať, blokovať a odstraňovať zariadenia a ukončovať relácie |
| **Administrátor** | Spravovať profily |

## Vytvorenie profilu {#create-a-profile}

Najprv vytvorte v Gatekeeper aspoň jednu [metódu overenia](gatekeeper.md).

1. Prejdite do **VPN Portal > Profily** a pridajte profil.
2. Na karte **Profil** zadajte názov a **Adresa stránky**. S hodnotou `staff` ľudia otvárajú `https://vpn.example.com/portal/staff/`.
3. Vyberte inštanciu a metódy overenia. Pri miestnom hesle vyberte aj povolené skupiny.
4. Prejdite si ostatné karty a uložte.
5. Otvorte stránku v súkromnom okne prehliadača a prihláste sa, aby ste ju vyskúšali.
6. Pošlite adresu používateľom spolu s [používateľským návodom](vpn-portal-user-guide.md).

Verejný zoznam profilov neexistuje, takže ľudia potrebujú úplnú adresu.

> [!NOTE]
> Ak je panel chránený cez App Gateway, pridajte verejnú trasu pre `/portal`. Pozrite si [Ochrana samotného panela](app-gateway.md#protect-the-panel-itself).

## Nastavenia profilu {#profile-settings}

### Relácia {#session}

| Nastavenie | Popis |
|---|---|
| **Trvanie relácie (hodiny)** | Ako dlho trvá prístup od prihlásenia používateľa. Predvolene je to 12 hodín. |
| **Profil plánovania** | Povolí prístup len v dňoch a hodinách nastavených v časti [Plánovač](../vpn/scheduler.md). Otvorené relácie sa skončia spolu s povoleným obdobím. Pozrite si [Použitie vo VPN Portal](../vpn/scheduler.md#use-it-in-the-vpn-portal). |
| **Platný od**, **Platný do** | Dátumy, medzi ktorými profil funguje. |
| **Po skončení relácie** | **Pozastavenie peera** zachová konfiguráciu, takže nabudúce sa používateľ len znova prihlási. **Odstránenie peera** vyžaduje pre každú reláciu novú konfiguráciu a odstráni aj históriu prevádzky. |

Pozastavenie vyhovuje väčšine tímov. Peera odstraňujte, ak sa konfigurácia nikdy nesmie použiť dvakrát.

### Sieť {#network}

| Nastavenie | Popis |
|---|---|
| **Rezervovaná sieť** | Rozsah inštancie, ktorý používa len tento profil, napríklad `10.188.0.128/26`. |
| **Smerovacia šablóna** | [Trasy](../vpn/routing-templates.md) pre zariadenia. Prázdne pole použije predvolenú hodnotu inštancie. |
| **Rýchlostný profil** | [Rýchlostné limity](../vpn/speed-profiles.md) pre zariadenia. Prázdne pole použije predvolenú hodnotu inštancie. |
| **Skupina peerov** | Pridá zariadenia do [peer skupiny](../system/users.md#peer-groups), aby ich videli používatelia panela s obmedzeným prístupom. |

Vyhradená sieť je najjednoduchší spôsob, ako napísať pravidlá firewallu pre celý profil: použite rozsah ako zdroj. Zmeny týchto nastavení platia len pre nové zariadenia.

> [!IMPORTANT]
> Trasy zariadeniu len hovoria, čo má posielať cez VPN. Ak chcete naozaj obmedziť, kam sa používatelia dostanú, zapnite **Vynútiť Smerovaciu Politiku** v smerovacej šablóne alebo napíšte pravidlá firewallu.

### Zariadenia {#devices}

| Nastavenie | Popis |
|---|---|
| **Zariadenia na účet** | Koľko zariadení môže mať každá osoba. Predvolene 1 a `0` znamená bez limitu. |
| **Vyžadovať schválenie prvého zariadenia** | Nikto sa nepripojí, kým to neschválite. |
| **Povoliť žiadosti o ďalšie zariadenia** | Kto dosiahne limit, môže požiadať o ďalšie zariadenie, ktoré čaká na vaše schválenie. |
| **Zobraziť konfiguráciu iba raz** | Po otvorení konfigurácie používateľom vymaže súkromný kľúč zo servera. Ak ju stratí, vygeneruje si novú. |
| **Zabrániť používateľom odoberať svoje zariadenia** | Odstrániť ich môžu len administrátori. Užitočné na zachovanie histórie prevádzky. |
| **Odobrať nepoužívané zariadenia po (dňoch)** | Počíta sa od konca poslednej relácie. |

## Schvaľovanie zariadení {#approve-devices}

Zariadenia čakajúce na schválenie sa zobrazujú v časti **Žiadosti** a menu ukazuje ich počet. Každé schváľte alebo zamietnite. Používatelia nedostanú upozornenie: výsledok uvidia, keď sa na stránku vrátia.

## Správa zariadení {#manage-devices}

| Akcia | Výsledok |
|---|---|
| **Zablokovať** | Okamžite ukončí prístup. Zariadenie zostane v zozname a každé nové zariadenie tejto osoby vyžaduje schválenie. |
| **Odblokovať** | Osoba môže zariadenie znova používať. |
| **Odobrať** | Odstráni zariadenie, jeho konfiguráciu a históriu prevádzky. Osoba ho môže znova pridať. |

Ak chcete niekomu zabrániť v používaní VPN, vypnite jeho účet v [Gatekeeper](gatekeeper.md#temporary-access). Odstrániť len zariadenie nestačí, pretože osoba sa môže prihlásiť a pridať ho znova.

## Správa relácií {#manage-sessions}

**Relácie** zobrazuje prebiehajúce relácie a relácie za posledných 90 dní s dôvodom ukončenia. Ukončenie relácie v priebehu chvíle odreže prístup a osoba sa musí znova prihlásiť.

Relácie sa skončia aj samy, keď:

- dosiahnu časový limit alebo sa zatvorí okno rozvrhu;
- sa účet vypne, vyprší alebo zmizne z povoleného zoznamu či skupiny;
- sa zmení heslo alebo tajný kľúč TOTP používateľa;
- sa zmenia metódy overenia profilu;
- sa profil vypne.

Tieto kontroly prebiehajú každú minútu.
