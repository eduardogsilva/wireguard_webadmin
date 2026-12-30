---
title: VPN pozvánka
description: Pošlite niekomu dočasný odkaz na jeho VPN konfiguráciu.
weight: 60
source_hash: 7465ffd7f4bc
---

# VPN pozvánka

VPN pozvánka je dočasný odkaz na konfiguráciu peera. Človek ju otvorí, zadá heslo a dostane QR kód, konfiguračný súbor a odkazy na stiahnutie WireGuard.

Použite ju na odovzdanie jednej konfigurácie. Ak sa majú ľudia pravidelne vracať, zvážte [VPN Portal](vpn-portal.md).

## Prvé nastavenie {#set-it-up}

Administrátor to urobí raz, v časti **VPN pozvánka**.

| Nastavenie | Popis |
|---|---|
| **URL pozvánky** | Verejná adresa pozvánok. Musí používať HTTPS a končiť sa na `/invite/`, napríklad `https://vpn.example.com/invite/`. |
| **Požadovaná úroveň používateľa** | Najnižšia úroveň používateľa, ktorá môže vytvárať pozvánky. |
| **Expirácia (minúty)** | Ako dlho pozvánka platí, od 1 minúty do 24 hodín. Predvolene je to 30 minút. |
| **Náhodné heslo** | Pre každú pozvánku vytvorí iné heslo. Odporúča sa. Ak to vypnete, všetky pozvánky použijú **Predvolené heslo**. |

Môžete upraviť aj text webovej stránky, tlačidlá na stiahnutie a správy pre e-mail, WhatsApp a SMS. V správach sa `{invite_url}` zmení na odkaz a je povinné, `{expire_minutes}` sa zmení na dĺžku platnosti.

Ak chcete pozvánky posielať e-mailom, zapnite tu **E-mail povolený** a vyplňte [nastavenia e-mailu](../system/email.md).

## Odoslanie pozvánky {#send-an-invite}

1. V časti **Peeri** otvorte náhľad peera a kliknite na **VPN pozvánka**.
2. Zadajte e-mailovú adresu alebo telefónne číslo a vyberte spôsob odoslania, prípadne skopírujte text.
3. Heslo pošlite iným kanálom, napríklad telefonicky.

Heslo nie je súčasťou správy. Ak niekto odkaz zachytí, konfiguráciu aj tak neotvorí.

Pozvánku možno do vypršania otvoriť toľkokrát, koľko treba. Dovtedy ju môžete obnoviť alebo odstrániť. Odstránenie pozvánky nemá vplyv na peera: ak už bola konfigurácia stiahnutá, funguje ďalej.
