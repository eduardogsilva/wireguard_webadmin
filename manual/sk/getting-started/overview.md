---
title: Prehľad
description: Časti WireGuard WebAdmin a ako spolupracujú.
weight: 10
source_hash: 1ed26aacdee4
---

# Prehľad

## Hlavné pojmy {#main-concepts}

- **Inštancia**: rozhranie WireGuard na serveri, napríklad `wg0`. Každá inštancia má vlastný port, kľúče a súkromnú sieť.
- **Peer**: zariadenie alebo vzdialený server, ktorý patrí k inštancii. Peer má vlastné kľúče a adresu v sieti inštancie.
- **Gatekeeper**: spravuje používateľov VPN Portal a App Gateway a to, ako sa prihlasujú: heslami, kódmi z overovacej aplikácie, cez poskytovateľov OpenID Connect alebo kódmi z e-mailu.
- **App Gateway**: reverzný proxy, ktorý publikuje webové aplikácie cez HTTPS a môže najprv vyžadovať prihlásenie cez Gatekeeper.
- **VPN Portal**: stránka, kde sa ľudia prihlasujú účtom Gatekeeper a spravujú vlastný VPN prístup.
- **Používatelia panela**: účty, ktoré spravujú WireGuard WebAdmin. Sú oddelené od používateľov Gatekeeper: používateľ panela sa nemôže prihlásiť do VPN Portal a používateľ Gatekeeper nemôže otvoriť panel.

## Ktorú funkciu prístupu použiť? {#which-access-feature-should-i-use}

| Funkcia | Najvhodnejšia pre | Kto vytvorí peera |
|---|---|---|
| Stiahnutie súboru alebo QR kód | Vaše vlastné zariadenia | Vy |
| [VPN pozvánka](../access/vpn-invite.md) | Poslanie jednej konfigurácie jednej osobe | Vy |
| [VPN Portal](../access/vpn-portal.md) | Tímy, dočasný prístup a prístup, ktorý vyžaduje pravidelné prihlásenie | Používateľ, podľa pravidiel, ktoré určíte |
| [App Gateway](../access/app-gateway.md) | Webové aplikácie, ktoré ľudia otvárajú v prehliadači, bez VPN | Nikto, peer nie je potrebný |

### Akú úlohu má Gatekeeper {#where-gatekeeper-fits-in}

VPN Portal a App Gateway nemajú vlastných používateľov. Oba sa spoliehajú na [Gatekeeper](../access/gatekeeper.md), kde na jednom mieste spravujete účty, skupiny a spôsoby prihlásenia:

|  | Gatekeeper | VPN Portal | App Gateway |
|---|---|---|---|
| **Rozhoduje** | Kto sú títo ľudia a ako sa prihlasujú | Kto dostane VPN prístup, na ako dlho a na koľkých zariadeniach | Kto môže otvoriť ktorú aplikáciu |
| **Vytvárate** | Používateľov, skupiny, povolené e-maily a domény, metódy overenia | Profily | Aplikácie a prístupové politiky |

Ten istý účet môže fungovať v oboch. Napríklad človek zo skupiny *Podpora* môže s jedným heslom používať VPN aj otvoriť internú wiki. Keď tento účet v Gatekeeper vypnete, stratí prístup k obom.

Nastavte Gatekeeper skôr, než vytvoríte profil VPN Portal alebo ochránite aplikáciu. Verejné aplikácie ho nepotrebujú.

## Kontajnery {#containers}

| Kontajner | Úloha |
|---|---|
| `wireguard-webadmin` | Panel, rozhrania WireGuard a firewall |
| `wireguard-webadmin-cron` | Vykonáva plánované úlohy, napríklad rozvrhy peerov a ukončovanie relácií VPN Portal |
| `wireguard-webadmin-rrdtool` | Zaznamenáva históriu prevádzky |
| `wireguard-webadmin-dns` | Odpovedá na DNS dopyty VPN klientov |
| `wireguard-webadmin-caddy` | Zabezpečuje HTTPS a App Gateway |
| `wireguard-webadmin-auth-gateway` | Zobrazuje prihlasovaciu stránku chránených aplikácií a kontroluje prístup |

Posledné dva sú len v Compose súbore, ktorý obsahuje Caddy.

## Uplatňovanie zmien {#applying-changes}

Väčšina zmien sa predvolene prejaví hneď po uložení. Ak treba ešte niečo uplatniť, panel zobrazí upozornenie s príslušným tlačidlom.

Výnimkou sú zmeny inštancií a firewallu. Zobrazia upozornenie **Aktualizácia potrebná** s dvoma možnosťami:

- **Aktualizovať a znovu načítať službu** aktualizuje peerov a zachová prebiehajúce spojenia.
- **Aktualizovať a reštartovať službu** zastaví a spustí rozhrania. Použite pri novej inštancii, novej adrese alebo zmenách firewallu. Pripojení klienti sa na chvíľu odpoja.

Ak chcete každú zmenu skontrolovať a uplatniť sami, nastavte [`DISABLE_AUTO_APPLY`](environment-variables.md#applying-changes) na `true`.
