---
title: Používanie VPN Portal
description: Ako pripojiť telefón alebo počítač. Túto stránku dajte svojim používateľom.
weight: 50
source_hash: d3b80a10f89a
---

# Používanie VPN Portal

Tento návod je pre ľudí, ktorí používajú VPN. Potrebujete adresu svojho portálu, ktorú vám dá administrátor. Vyzerá takto: `https://vpn.example.com/portal/staff/`.

## Prvýkrát {#the-first-time}

1. Nainštalujte [aplikáciu WireGuard](https://www.wireguard.com/install/) na zariadenie, ktoré chcete pripojiť.
2. Otvorte adresu portálu a prihláste sa.
3. Kliknite na **Pridať zariadenie** a zadajte názov, napríklad *Pracovný notebook*. Ak vidíte **Čaká na schválenie**, vráťte sa, keď zariadenie schváli administrátor.
4. Otvorte **QR kód a konfiguračný súbor**:
   - Ak pripájate **telefón**, otvorte portál na inej obrazovke a naskenujte QR kód v aplikácii WireGuard.
   - Ak pripájate **počítač**, stiahnite súbor a importujte ho do aplikácie WireGuard.
5. Zapnite tunel v aplikácii WireGuard.

> [!IMPORTANT]
> Konfigurácia je osobná. Nikomu ju neposielajte a nepoužívajte ju na druhom zariadení. Každé zariadenie pridajte samostatne.

## Nabudúce {#the-next-times}

Váš prístup po čase vyprší. Portál ukazuje kedy. Ak ho chcete získať späť:

1. Otvorte portál a prihláste sa.
2. Pri svojom zariadení kliknite na **Aktivovať prístup**.
3. Zapnite tunel v aplikácii WireGuard. Ak už bol zapnutý, vypnite ho a znova zapnite.

Konfigurácia zostáva rovnaká, pokiaľ portál neuvádza, že sa zakaždým vytvára nová.

## Čo robia tlačidlá {#what-the-buttons-do}

| Tlačidlo | Čo robí |
|---|---|
| **Aktivovať prístup** | Umožní vášmu zariadeniu pripojiť sa. Tunel stále zapínate v aplikácii WireGuard. |
| **Predĺžiť** | Predĺži prístup bez prerušenia spojenia. |
| **Ukončiť prístup** | Zariadenie sa nebude môcť pripojiť, kým prístup znova neaktivujete. |
| **Vygenerovať novú konfiguráciu** | Nahradí konfiguráciu. Stará prestane fungovať, preto nainštalujte novú. Použite, ak ste súbor stratili alebo ho videl niekto iný. |
| **Odobrať** | Odstráni zariadenie z vášho účtu. |

Možno neuvidíte všetky, závisí to od toho, ako administrátor portál nastavil.

## Niečo nefunguje {#something-is-not-working}

**Tunel je zapnutý, ale nič sa nenačíta.**
Váš prístup pravdepodobne vypršal. Prihláste sa do portálu, aktivujte ho a potom tunel vypnite a znova zapnite.

**Nechodí mi kód e-mailom.**
Pozrite si priečinok so spamom a skontrolujte, či je adresa napísaná správne. Ak kód stále nepríde, spýtajte sa administrátora, či je vaša adresa povolená.

**Nemôžem pridať ďalšie zariadenie.**
Dosiahli ste limit. Odstráňte zariadenie, ktoré už nepoužívate, alebo sa obráťte na administrátora.

**Portál hlási, že prístup nie je dostupný.**
Prístup môže byť povolený len v určitých hodinách. Ak platí rozvrh, stránka ukazuje, kedy sa znova otvorí.
