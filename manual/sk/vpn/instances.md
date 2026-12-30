---
title: Inštancie
description: Vytvárajte a spravujte rozhrania WireGuard na serveri.
weight: 10
source_hash: fe242092ef06
---

# Inštancie

Inštancia je rozhranie WireGuard na serveri: `wg0`, `wg1` a tak ďalej. Väčšinou stačí jedna. Ďalšie vytvorte na oddelenie skupín, napríklad zamestnancov a dodávateľov.

Na prezeranie inštancií potrebujete úroveň **Správca WireGuard** a na ich zmenu **Administrátor**.

## Vytvorenie inštancie {#create-an-instance}

Prejdite do **WireGuard** a kliknite na **Vytvoriť inštanciu**. Formulár je už vyplnený novými kľúčmi a ďalším voľným ID, portom a sieťou.

| Pole | Popis |
|---|---|
| **Zobrazovací názov** | Názov pre vašu orientáciu. |
| **ID inštancie** | Číslo rozhrania. `0` vytvorí `wg0`. |
| **Súkromný kľúč**, **Verejný kľúč** | Kľúče servera. |
| **Verejná adresa** | Doména alebo IP adresa, ku ktorej sa klienti pripájajú. Zapíše sa do ich konfigurácie. |
| **Počúvací port** | UDP port. Musí byť jedinečný, publikovaný v Compose súbore a otvorený vo vašom firewalle. |
| **Interná IP adresa**, **Sieťová maska** | Adresa servera vo VPN a veľkosť siete. Siete sa nesmú prekrývať. |
| **Interval obnovenia webu** | Ako často sa obnovuje zoznam peerov, v sekundách. Pri zapnutej [vyrovnávacej pamäti stavu](../getting-started/environment-variables.md#status-cache) platí jej interval. |
| **Primárny DNS**, **Sekundárny DNS** | DNS servery pre klientov. Interná adresa inštancie používa [vstavanú službu DNS](../network/dns.md). |
| **Vyhľadávacie domény DNS** | Domény, ktoré klient skúša pri krátkom názve. S `example.com` sa pri otvorení `intranet` vyhľadá `intranet.example.com`. |
| **Vynútiť Smerovaciu Politiku** | Blokuje prevádzku do sietí, ktoré nie sú v trasách peera. Pozrite si [Smerovacie šablóny](routing-templates.md#enforce-the-routes). |
| **Predvolený rýchlostný profil** | [Rýchlostný profil](speed-profiles.md) priradený novým peerom. |

V distribuovanom [clusteri](../system/cluster.md) má formulár aj pole **Server**, ktorým vyberiete server prevádzkujúci inštanciu.

Po uložení zmenu uplatnite cez upozornenie **Aktualizácia potrebná**. Pri novej inštancii alebo novej adrese vyberte **Aktualizovať a reštartovať službu**.

## Zmena používanej inštancie {#change-an-instance-in-use}

Niektoré hodnoty sú súčasťou konfigurácie nainštalovanej na každom klientovi. Ak zmeníte verejný kľúč, verejnú adresu, port, internú adresu alebo DNS, klienti potrebujú novú konfiguráciu.

## Odstránenie inštancie {#delete-an-instance}

Otvorte inštanciu, kliknite na **Vymazať** a napíšte zobrazené potvrdenie, napríklad `delete wg0`. Inštanciu, ktorá má ešte peerov alebo profily [VPN Portal](../access/vpn-portal.md), nemožno odstrániť.
