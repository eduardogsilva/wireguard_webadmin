---
title: App Gateway
description: Publikujte webové aplikácie cez HTTPS a chráňte ich prihlásením.
weight: 20
source_hash: 3777b18db705
---

# App Gateway

App Gateway publikuje webové aplikácie cez váš server. Návštevníci otvoria `https://wiki.example.com` a server odovzdá požiadavku aplikácii, ktorá môže byť vo vašej sieti, za peerom alebo v inom kontajneri. Môžete tiež najprv vyžadovať prihlásenie, aj keď ho aplikácia sama nemá.

Je dostupný, ak inštalujete s [Compose súborom, ktorý obsahuje Caddy](../getting-started/installation.md). Spravujú ho administrátori a používatelia od úrovne **Len na prezeranie** vyššie si ho môžu prezerať.

## Publikovanie aplikácie {#publish-an-application}

Tento príklad publikuje wiki, ktorá beží na `http://10.188.0.20:3000`.

1. **Nasmerujte doménu na server.** Vytvorte DNS záznam pre `wiki.example.com`.
2. **Vytvorte aplikáciu.** V **App Gateway** otvorte **Aplikácie** a pridajte aplikáciu. Do poľa **Upstream** zadajte `http://10.188.0.20:3000`.
3. **Pridajte hosta.** Na stránke aplikácie kliknite na **Pridať hostiteľa**, zadajte `wiki.example.com` a vyberte typ [certifikátu](#certificates).
4. **Vyberte, kto ju môže otvoriť.** Vytvorte [prístupovú politiku](#access-policies). Potom na stránke aplikácie kliknite na **Nastaviť politiku** a vyberte ju ako predvolenú.

> [!IMPORTANT]
> Aplikácia bez predvolenej politiky odmietne každého návštevníka. Ak hneď po publikovaní vidíte stránku o zamietnutí prístupu, dôvod býva práve tento.

### Možnosti upstreamu {#upstream-options}

| Možnosť | Kedy ju použiť |
|---|---|
| **Povoliť neplatný/samopodpísaný certifikát** | Aplikácia používa HTTPS s vlastným certifikátom. Bežné pri routeroch a zariadeniach NAS. |
| **Odoslať adresu upstreamu ako Host** | Aplikácia vyberá stránku podľa jej názvu, ako zdieľaný hosting a cloudové služby. Inak nechajte vypnuté, aby aplikácia poznala svoju verejnú adresu. |

Upstream je len adresa s portom, bez cesty: `http://10.188.0.20:3000`, nie `http://10.188.0.20:3000/wiki`.

## Prístupové politiky {#access-policies}

| Typ | Výsledok |
|---|---|
| **Verejné** | Otvoriť ju môže ktokoľvek, bez prihlásenia |
| **Chránené** | Návštevníci sa prihlasujú metódami z [Gatekeeper](gatekeeper.md), ktoré vyberiete |
| **Odmietnuť** | Nemôže ju otvoriť nikto |

Pri chránenej politike vyberte metódy overenia a pri miestnom hesle aj povolené skupiny. Jedna politika môže chrániť viacero aplikácií.

Ako nastaviť dĺžku relácií, obmedziť pokusy o heslo, blokovať skenery alebo niekoho odhlásiť, nájdete na stránke [Bezpečnosť App Gateway](app-gateway-security.md).

## Trasy {#routes}

Trasami uplatníte na časť aplikácie inú politiku. Webová stránka môže byť napríklad verejná, kým jej administrácia vyžaduje prihlásenie:

| Trasa | Predpona cesty | Politika |
|---|---|---|
| Administrácia | `/admin` | Chránená |
| Všetko ostatné | *(predvolená politika)* | Verejná |

Platí najdlhšia zodpovedajúca cesta, takže `/admin/reports` má na stránkach, ktoré pokrýva, prednosť pred `/admin`. **Poradie** mení len poradie, v akom sa trasy zobrazujú. Cesta `/auth-gateway` je vyhradená pre prihlasovacie stránky.

## Certifikáty {#certificates}

| Typ | Ako to funguje |
|---|---|
| **Dôveryhodný certifikát (overenie cez HTTP)** | Doména musí smerovať na tento server a port 80 alebo 443 musí byť otvorený do internetu. Najjednoduchšia možnosť pre verejné aplikácie. |
| **Dôveryhodný certifikát (overenie cez DNS)** | Vlastníctvo domény preukáže DNS záznamom. Funguje pre interné aplikácie, ktoré nie sú dostupné z internetu. |
| **Samopodpísaný certifikát** | Funguje všade, ale prehliadače zobrazia varovanie. Jediná možnosť pre IP adresy. |

S možnosťou **Použiť samopodpísaný certifikát, ak dôveryhodný certifikát nie je možné vydať** zostane aplikácia dostupná, s varovaním prehliadača, kým nebude pripravený dôveryhodný certifikát.

Ak overenie zlyhá, najprv odstráňte príčinu a až potom kliknite na **Znova vyžiadať certifikát**. Let's Encrypt povoľuje len 5 neúspešných pokusov za hodinu pre každý názov hosta.

### Nastavenie overenia cez DNS {#set-up-dns-validation}

Overenie cez DNS momentálne podporuje Cloudflare.

1. V Cloudflare vytvorte API token s oprávneniami **Zone / Zone / Read** a **Zone / DNS / Edit** pre svoju doménu.
2. V časti **App Gateway > Poverenia DNS** pridajte poverenie s týmto tokenom.
3. Poverenie vyberte v nastaveniach hosta.

Ak vaša doména používa iného poskytovateľa DNS, overenie môžete aj tak delegovať na doménu spravovanú v Cloudflare. V povereniach vyplňte **Delegačná doména**, napríklad `acme.example.net`. Potom u svojho poskytovateľa jednorazovo vytvorte tento záznam pre každého hosta:

```text
_acme-challenge.wiki.example.com  CNAME  wiki.example.com.acme.example.net
```

## Ochrana samotného panela {#protect-the-panel-itself}

Aplikácia **wireguard_webadmin** je samotný panel. Existuje predvolene a jej hosty pochádzajú z `SERVER_ADDRESS` a `EXTRA_ALLOWED_HOSTS`. Použite chránenú politiku, aby bolo potrebné prihlásenie cez Gatekeeper skôr, než niekto vôbec uvidí prihlasovaciu stránku panela.

Niektoré adresy panela používajú ľudia alebo systémy, ktoré týmto prihlásením nemôžu prejsť. Tie, ktoré používate, nechajte otvorené pridaním trás s verejnou politikou:

| Predpona cesty | Potrebné pre |
|---|---|
| `/portal` | [VPN Portal](vpn-portal.md) |
| `/invite` | [VPN pozvánky](vpn-invite.md) |
| `/api` | [API](../api/overview.md) a workery [clustera](../system/cluster.md) |

Všetky majú vlastné overenie. *Verejná* tu znamená len to, že App Gateway nežiada ďalšie prihlásenie.

> [!TIP]
> Ak si omylom zablokujete prístup, môžete [politiku odstrániť z príkazového riadka](../troubleshooting/recovery.md#the-app-gateway-blocks-the-panel).

## Uplatnenie zmien {#apply-changes}

Zmeny sa uplatňujú automaticky. Ak je automatické uplatňovanie vypnuté, stránka zobrazí upozornenie s tlačidlom **Exportovať teraz**. Kým naň nekliknete, brána používa predchádzajúcu konfiguráciu.
