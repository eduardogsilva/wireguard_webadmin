---
title: Bežné problémy
description: Príčiny a riešenia najčastejších problémov.
weight: 10
source_hash: ad62e41fecb1
---

# Bežné problémy

## Kam sa pozrieť najskôr {#where-to-look-first}

```bash
docker compose ps
docker compose logs --tail 100 wireguard-webadmin
```

Ďalšie služby, ktoré možno budete musieť skontrolovať, sú `wireguard-webadmin-caddy` pre HTTPS a publikované aplikácie, `wireguard-webadmin-auth-gateway` pre prihlásenia, `wireguard-webadmin-dns` a `wireguard-webadmin-cron`.

## Panel {#the-panel}

### Chyba CSRF pri prihlásení {#csrf-error-when-signing-in}

`SERVER_ADDRESS` sa nezhoduje s adresou v prehliadači. Opravte ho v súbore `.env` alebo pridajte adresu do `EXTRA_ALLOWED_HOSTS`, aj s portom, ak nie je 443. Potom spustite `docker compose up -d`.

Ak používate vlastný reverzný proxy, skontrolujte, či odovzdáva pôvodnú hlavičku `Host`.

### Prehliadač varuje pred certifikátom {#the-browser-warns-about-the-certificate}

Dôveryhodný certifikát nebol vydaný. Skontrolujte, či:

- doména smeruje na tento server;
- je port 80 alebo 443 otvorený do internetu;
- tieto porty na serveri nepoužíva iný program.

Dôvod nájdete v logu:

```bash
docker compose logs --tail 100 wireguard-webadmin-caddy
```

### "Please upgrade your docker compose file"

Kontajnery sú novšie ako váš Compose súbor. Stiahnite ho znova podľa časti [Aktualizácia](../getting-started/upgrade-and-backup.md#upgrade).

### "Váš prehliadač sa nepodarilo overiť" {#we-could-not-verify-your-browser}

Pred prihlásením prehliadač vyrieši malý výpočet, ktorý spomaľuje hádanie hesiel. Obnovte stránku a skúste to znova so zapnutým JavaScriptom a bez rozšírení, ktoré na tejto adrese blokujú skripty.

Ak to stále zlyháva, otvorte podrobnosti overenia pod prihlasovacím tlačidlom a kliknite na **Kopírovať podrobnosti**. Priložte ich, keď budete [problém hlásiť](https://github.com/eduardogsilva/wireguard_webadmin/issues). Medzitým môžete [overenie vypnúť](recovery.md#browser-verification-does-not-work).

## Spojenia WireGuard {#wireguard-connections}

### Klient sa nepripojí {#the-client-does-not-connect}

Ak peer nikdy neukáže handshake:

1. Skontrolujte, či je UDP port inštancie otvorený vo firewalle servera aj u poskytovateľa cloudu.
2. Skontrolujte, či je port v rozsahu publikovanom v Compose súbore.
3. Skontrolujte **Koncový bod** v konfigurácii klienta. Musí to byť verejná adresa vášho servera.
4. Skontrolujte, či peer nie je pozastavený, mimo svojho rozvrhu alebo či nečaká na reláciu VPN Portal.
5. Hľadajte upozornenie **Aktualizácia potrebná**. Peer alebo inštancia možno ešte neboli uplatnené.
6. Nainštalujte konfiguráciu znova pre prípad, že sa zmenili kľúče.

Niektoré siete blokujú UDP. Rýchlo to vylúčite skúškou v inej sieti, napríklad cez mobilné dáta.

### Klient sa pripojí, ale nemá internet {#the-client-connects-but-has-no-internet-access}

1. Otvorte adresu zadanú číslami, napríklad `https://1.1.1.1`. Ak sa otvorí, problém je v DNS: skontrolujte DNS servery inštancie a [službu DNS](../network/dns.md).
2. Ak sa neotvorí, skontrolujte [firewall](../network/firewall.md). Musí existovať pravidlo masquerade a pravidlo, ktoré púšťa VPN do WAN, a **WAN rozhranie** musí byť správne. **Obnoviť firewall na predvolené nastavenia** ich obnoví, ale odstráni aj vaše vlastné pravidlá.
3. Skontrolujte, či trasy klienta zahŕňajú internet. S vlastnými trasami idú cez VPN len uvedené siete.

### Niektoré stránky sa otvoria a iné zamrznú {#some-sites-open-and-others-do-not-load}

Zvyčajne ide o problém s MTU. Nastavte `WIREGUARD_MTU` na nižšiu hodnotu, napríklad `1380` alebo `1280`, a na klientovi [nainštalujte konfiguráciu znova](../getting-started/environment-variables.md#general).

### Dve zariadenia sa navzájom odpájajú {#two-devices-keep-disconnecting-each-other}

Používajú tú istú konfiguráciu. Vytvorte samostatného peera pre každé zariadenie.

### Peer sa nedostane do siete za iným peerom {#a-peer-cannot-reach-a-network-behind-another-peer}

Skontrolujte postupne:

1. Peer, ktorý vedie k sieti, ju má na serveri medzi povolenými IP adresami.
2. Druhý peer má k nej trasu a nainštalovanú aktuálnu konfiguráciu.
3. Zariadenie v cieli preposiela prevádzku a vie, ako odpovedať sieti VPN.
4. Neblokuje ju žiadne pravidlo firewallu ani vynútená politika trás.

## Publikované aplikácie {#published-applications}

### Prístup zamietnutý hneď po publikovaní {#access-denied-right-after-publishing}

Aplikácia nemá predvolenú politiku. [Vytvorte ju a vyberte](../access/app-gateway.md#access-policies).

### Chyba 502 {#502-error}

Server sa nevie spojiť s aplikáciou. Skontrolujte adresu upstreamu a pošlite na ňu ping cez [konzolu](../system/console.md). Ak aplikácia používa HTTPS s vlastným certifikátom, zapnite **Povoliť neplatný/samopodpísaný certifikát**.

### Prihlásenie odmieta všetkých {#the-login-refuses-everyone}

Pri OIDC alebo kóde z e-mailu skontrolujte, či **Povolené e-maily a domény** obsahuje správne záznamy pre *túto* metódu a či sú aktívne. Pri miestnom hesle skontrolujte, či používateľ patrí do skupiny, ktorú politika povoľuje.

### Poskytovateľ hlási neplatnú adresu presmerovania {#the-provider-reports-an-invalid-redirect-address}

Zaregistrujte u poskytovateľa presnú adresu vrátane `https://` a cesty. Každý publikovaný názov hosta potrebuje vlastnú. Pozrite si [OpenID Connect](../access/gatekeeper.md#openid-connect).

### Príliš veľa neúspešných pokusov {#too-many-failed-attempts}

Adresa bola na čas zablokovaná. Administrátor ju môže uvoľniť v časti **App Gateway > Obmedzené IP**.

## E-mail {#email}

### Kódy alebo pozvánky neprichádzajú {#codes-or-invites-do-not-arrive}

Pozrite si [Správy sa neodosielajú](../system/email.md#messages-are-not-sent).

## Nahlásenie problému {#report-a-problem}

Otvorte hlásenie na [GitHub](https://github.com/eduardogsilva/wireguard_webadmin/issues) a uveďte svoju verziu, ktorá je v pätičke panela, čo ste očakávali a čo sa stalo. Z priložených logov odstráňte kľúče, tokeny a adresy.
