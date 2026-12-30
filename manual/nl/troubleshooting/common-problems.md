---
title: Veelvoorkomende problemen
description: Oorzaken en oplossingen voor de problemen die het vaakst voorkomen.
weight: 10
source_hash: ad62e41fecb1
---

# Veelvoorkomende problemen

## Waar je eerst kijkt {#where-to-look-first}

```bash
docker compose ps
docker compose logs --tail 100 wireguard-webadmin
```

Andere diensten die je misschien moet controleren zijn `wireguard-webadmin-caddy` voor HTTPS en gepubliceerde applicaties, `wireguard-webadmin-auth-gateway` voor logins, `wireguard-webadmin-dns` en `wireguard-webadmin-cron`.

## Het paneel {#the-panel}

### CSRF-fout bij het inloggen {#csrf-error-when-signing-in}

`SERVER_ADDRESS` komt niet overeen met het adres in de browser. Corrigeer het in het bestand `.env`, of voeg het adres toe aan `EXTRA_ALLOWED_HOSTS`, met de poort als die niet 443 is. Voer daarna `docker compose up -d` uit.

Gebruik je een eigen reverse proxy, controleer dan of die de oorspronkelijke `Host`-header doorgeeft.

### De browser waarschuwt voor het certificaat {#the-browser-warns-about-the-certificate}

Het vertrouwde certificaat is niet uitgegeven. Controleer of:

- het domein naar deze server wijst;
- poort 80 of 443 openstaat voor internet;
- geen ander programma op de server die poorten gebruikt.

De reden staat in het logboek:

```bash
docker compose logs --tail 100 wireguard-webadmin-caddy
```

### "Please upgrade your docker compose file"

De containers zijn nieuwer dan je Compose-bestand. Download het opnieuw, zoals beschreven in [Bijwerken](../getting-started/upgrade-and-backup.md#upgrade).

### "We konden je browser niet verifiëren" {#we-could-not-verify-your-browser}

Voor het inloggen lost je browser een kleine berekening op die het raden van wachtwoorden vertraagt. Herlaad de pagina en probeer het opnieuw, met JavaScript aan en zonder extensies die op dit adres scripts blokkeren.

Blijft het mislukken, open dan de details van de verificatie onder de loginknop en klik op **Gegevens kopiëren**. Voeg ze toe als je [het probleem meldt](https://github.com/eduardogsilva/wireguard_webadmin/issues). In de tussentijd kun je [de verificatie uitzetten](recovery.md#browser-verification-does-not-work).

## WireGuard-verbindingen {#wireguard-connections}

### De client maakt geen verbinding {#the-client-does-not-connect}

Als de peer nooit een handshake toont:

1. Controleer of de UDP-poort van de instantie openstaat in de firewall van de server en in die van je cloudprovider.
2. Controleer of de poort in het bereik valt dat in het Compose-bestand is gepubliceerd.
3. Controleer het **Endpoint** in de configuratie van de client. Het moet een openbaar adres van je server zijn.
4. Controleer of de peer niet is opgeschort, buiten zijn planning valt of op een sessie van het VPN Portal wacht.
5. Kijk of de melding **Update vereist** er staat. Misschien is de peer of de instantie nog niet toegepast.
6. Installeer de configuratie opnieuw, voor het geval de sleutels zijn gewijzigd.

Sommige netwerken blokkeren UDP. Probeer een ander netwerk, zoals mobiele data, om dat snel uit te sluiten.

### De client maakt verbinding, maar heeft geen internet {#the-client-connects-but-has-no-internet-access}

1. Open een adres met cijfers, zoals `https://1.1.1.1`. Opent dat, dan ligt het aan DNS: controleer de DNS-servers van de instantie en de [DNS-dienst](../network/dns.md).
2. Opent het niet, controleer dan de [firewall](../network/firewall.md). De masquerade-regel en de regel die de VPN naar het WAN laat gaan, moeten er zijn, en **WAN-interface** moet kloppen. **Firewall terugzetten naar standaard** zet ze terug, maar verwijdert ook je eigen regels.
3. Controleer of internet in de routes van de client zit. Met eigen routes gaan alleen die netwerken via de VPN.

### Sommige sites openen en andere blijven hangen {#some-sites-open-and-others-do-not-load}

Dat is meestal een MTU-probleem. Zet `WIREGUARD_MTU` op een lagere waarde, zoals `1380` of `1280`, en [installeer de configuratie opnieuw](../getting-started/environment-variables.md#general) op de client.

### Twee apparaten verbreken steeds elkaars verbinding {#two-devices-keep-disconnecting-each-other}

Ze gebruiken dezelfde configuratie. Maak voor elk apparaat een eigen peer.

### Een peer kan een netwerk achter een andere peer niet bereiken {#a-peer-cannot-reach-a-network-behind-another-peer}

Controleer achtereenvolgens:

1. De peer die naar het netwerk leidt, heeft het in zijn Allowed IPs op de server.
2. De andere peer heeft er een route naartoe en heeft de huidige configuratie geïnstalleerd.
3. Het apparaat aan de andere kant stuurt verkeer door en weet hoe het het VPN-netwerk moet antwoorden.
4. Geen firewallregel of afgedwongen routebeleid blokkeert het.

## Gepubliceerde applicaties {#published-applications}

### Toegang geweigerd direct na het publiceren {#access-denied-right-after-publishing}

De applicatie heeft geen standaardbeleid. [Maak er een en selecteer het](../access/app-gateway.md#access-policies).

### Fout 502 {#502-error}

De server kan de applicatie niet bereiken. Controleer het upstream-adres en gebruik de [console](../system/console.md) om het te pingen. Gebruikt de applicatie HTTPS met een eigen certificaat, zet dan **Ongeldig/zelfondertekend certificaat toestaan** aan.

### De login weigert iedereen {#the-login-refuses-everyone}

Controleer bij OIDC of e-mailcode of **Toegestane e-mailadressen en domeinen** de juiste vermeldingen heeft voor *die* methode en of ze actief zijn. Controleer bij een lokaal wachtwoord of de gebruiker in een groep zit die het beleid toestaat.

### De provider meldt een ongeldig redirect-adres {#the-provider-reports-an-invalid-redirect-address}

Registreer bij de provider het exacte adres, inclusief `https://` en het pad. Elke gepubliceerde hostnaam heeft een eigen adres nodig. Zie [OpenID Connect](../access/gatekeeper.md#openid-connect).

### Te veel mislukte pogingen {#too-many-failed-attempts}

Het adres is een tijdje geblokkeerd. Een beheerder kan het vrijgeven in **App Gateway > Beperkte IP's**.

## E-mail {#email}

### Codes of uitnodigingen komen niet aan {#codes-or-invites-do-not-arrive}

Zie [Berichten worden niet verstuurd](../system/email.md#messages-are-not-sent).

## Een probleem melden {#report-a-problem}

Open een issue op [GitHub](https://github.com/eduardogsilva/wireguard_webadmin/issues) met je versie, die in de voettekst van het paneel staat, wat je verwachtte en wat er gebeurde. Verwijder sleutels, tokens en adressen uit de logs die je meestuurt.
