---
title: Prvé kroky
description: Vytvorte inštanciu, pridajte peera a pripojte zariadenie.
weight: 30
source_hash: 2c185d1f8b91
---

# Prvé kroky

Tento návod vás prevedie od prázdneho panela k pripojenému telefónu alebo notebooku.

## 1. Vytvorte inštanciu {#1-create-an-instance}

1. Prejdite do **WireGuard** a kliknite na **Vytvoriť inštanciu**.
2. Skontrolujte **Verejná adresa**. Na túto adresu sa pripájajú klienti, takže to musí byť doména alebo IP adresa dostupná z internetu, napríklad `vpn.example.com`.
3. Ostatné nechajte na navrhnutých hodnotách. Dostanete port `51820` a sieť `10.188.0.0/24` so serverom na `10.188.0.1`.
4. Uložte a potom v upozornení hore kliknite na **Aktualizovať a reštartovať službu**.

Inštancia sa teraz zobrazuje na stránke **Stav**.

## 2. Pridajte peera {#2-add-a-peer}

1. Prejdite do **Peeri** a kliknite na **Vytvoriť peer**.
2. Peer sa vytvorí hneď, s kľúčmi a ďalšou voľnou adresou. Pomenujte ho tak, aby ste ho spoznali, napríklad *Máriin telefón*.

## 3. Pripojte zariadenie {#3-connect-the-device}

Nainštalujte [aplikáciu WireGuard](https://www.wireguard.com/install/) na zariadenie a potom otvorte peera v paneli:

- **Na telefóne**: zobrazte QR kód a naskenujte ho v aplikácii WireGuard.
- **Na počítači**: stiahnite konfiguračný súbor a importujte ho do aplikácie.

Zapnite tunel. Po niekoľkých sekundách zoznam peerov ukáže nedávny **Posledný handshake**.

> [!NOTE]
> Konfiguračný súbor obsahuje súkromný kľúč zariadenia. Kto ho má, môže sa pripojiť ako toto zariadenie, preto ho posielajte bezpečným kanálom alebo použite [VPN pozvánku](../access/vpn-invite.md).

## 4. Skontrolujte spojenie {#4-check-the-connection}

So zapnutým tunelom otvorte ľubovoľnú webovú stránku. Predvolene ide všetka prevádzka zariadenia cez VPN a do internetu odchádza z vášho servera, na DNS dopyty odpovedá vstavaná služba DNS.

Ak sa pripojí, ale stránky sa neotvárajú, pozrite si [Riešenie problémov](../troubleshooting/common-problems.md#the-client-connects-but-has-no-internet-access).

## Čo ďalej? {#what-next}

- Posielajte cez VPN len časť prevádzky: pozrite si [Smerovacie šablóny](../vpn/routing-templates.md).
- Blokujte reklamy a malvér pomocou [DNS filtrov](../network/dns.md#filter-lists).
- Nechajte ľudí spravovať vlastný prístup cez [VPN Portal](../access/vpn-portal.md).
- Nastavte [zálohy](upgrade-and-backup.md#back-up).
