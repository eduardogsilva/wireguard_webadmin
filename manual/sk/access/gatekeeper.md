---
title: Gatekeeper
description: Určte, kto a ako sa môže prihlásiť do vašich aplikácií a VPN Portal.
weight: 10
source_hash: d17877532fa8
---

# Gatekeeper

Gatekeeper uchováva účty a spôsoby prihlásenia, ktoré používajú [App Gateway](app-gateway.md) a [VPN Portal](vpn-portal.md). Nastavte ich tu raz a potom ich vyberte všade, kde ich potrebujete.

Účty Gatekeeper nedávajú prístup do panela. Tie sa spravujú inde: [Správa používateľov](../system/users.md).

## Metódy overenia {#authentication-methods}

| Metóda | Ako sa ľudia prihlasujú |
|---|---|
| **Miestne heslo** | Používateľským menom a heslom vytvorenými v Gatekeeper |
| **Jednorazové heslo (TOTP)** | Kódom z overovacej aplikácie, zvyčajne ako druhý krok |
| **OpenID Connect (OIDC)** | Existujúcim účtom, napríklad Google alebo Microsoft |
| **Kód e-mailom** | 6-miestnym kódom zaslaným na ich e-mailovú adresu |
| **Zoznam IP adries** | Nič sa nezadáva: prístup závisí od adresy, z ktorej sa pripájajú |

### Ktoré metódy možno kombinovať {#which-methods-can-be-combined}

Všetko, čo vyberiete, je povinné. Miestne heslo spolu s TOTP vyžaduje heslo *aj* kód.

Vyberte jeden spôsob určenia osoby (miestne heslo, OIDC alebo kód e-mailom) a ak chcete ďalšiu kontrolu, pridajte TOTP alebo zoznam IP adries. Zoznamy IP adries fungujú len v App Gateway.

## Miestne heslá {#local-passwords}

1. V časti **Metódy autentifikácie** pridajte metódu typu **Miestne heslo**. Stačí jedna.
2. V časti **Skupiny** vytvorte skupinu, napríklad *Podpora*.
3. V časti **Používatelia** vytvorte používateľov a pridajte ich do skupiny.
4. Metódu a skupinu vyberte v prístupovej politike alebo v profile VPN Portal.

Používatelia bez skupiny sa nemôžu prihlásiť nikde. Heslá musia mať aspoň 8 znakov vrátane veľkého písmena, malého písmena a číslice.

E-mail používateľa slúži len pre vašu informáciu. Neumožňuje prihlásiť sa cez OIDC ani kódom z e-mailu.

## Kódy z overovacej aplikácie (TOTP) {#authenticator-codes-totp}

TOTP možno používať dvoma spôsobmi:

- **Tajný kľúč pre každého používateľa**, nastavený pri používateľovi. Toto je lepšia voľba, pretože môžete vymeniť kľúč jednej osoby bez vplyvu na ostatných.
- **Spoločný tajný kľúč**, nastavený v metóde overenia. Platí pre každého, kto nemá vlastný, aj pre ľudí, ktorí sa prihlasujú cez OIDC alebo kódom z e-mailu.

Pri nastavovaní tajného kľúča zadajte kód z overovacej aplikácie, aby ste potvrdili, že funguje.

## OpenID Connect

U svojho poskytovateľa musíte zaregistrovať aplikáciu a on vám dá client ID a client secret.

1. U poskytovateľa vytvorte *webovú aplikáciu* a pridajte potrebné adresy presmerovania:

   | Používa | Adresa presmerovania |
   |---|---|
   | App Gateway | `https://app.example.com/auth-gateway/login/oidc/callback`, jedna pre každý publikovaný názov hosta |
   | VPN Portal | `https://vpn.example.com/portal/oidc/callback/`, na adrese panela |

2. V Gatekeeper pridajte metódu typu **OpenID Connect (OIDC)** s adresou issuera, client ID a client secret.
3. V časti **Povolené e-maily a domény** pridajte, kto sa môže prihlásiť.

Poskytovateľ vráti prehliadač na tieto adresy, takže ich musí dosiahnuť len prehliadač používateľa. Nemusia byť otvorené do internetu.

### Google

- Issuer: `https://accounts.google.com`
- V konzole Google Cloud nastavte obrazovku súhlasu a vytvorte OAuth klienta typu *Webová aplikácia*.
- Kým je aplikácia Google v testovacom režime, môžu sa prihlásiť len testovací používatelia, ktorých tam uvediete.

### Microsoft

- Issuer: `https://login.microsoftonline.com/<tenant-id>/v2.0`
- Použite ID vlastného tenanta. Spoločné adresy `common`, `organizations` a `consumers` sa neprijímajú, pretože povoľujú účty z akejkoľvek organizácie.

### Povolenie každého účtu poskytovateľa {#allow-any-account-of-the-provider}

Táto možnosť preskočí zoznam povolených e-mailov. Použite ju len pri poskytovateľovi, ktorého všetky účty sú vaše, napríklad pri serveri Keycloak vašej firmy. Pre Google nie je dostupná, pretože účet si tam môže vytvoriť ktokoľvek.

## Kódy z e-mailu {#email-codes}

Človek zadá svoju e-mailovú adresu a dostane kód platný 10 minút. Netreba si pamätať heslo, preto je táto metóda praktická pre hostí.

Vyžaduje funkčné [nastavenia e-mailu](../system/email.md) a aspoň jeden záznam v časti **Povolené e-maily a domény**. Prihlasovacia stránka neprezradí, či je adresa povolená, takže kto nikdy nedostane kód, možno jednoducho nie je v zozname.

## Povolené e-maily a domény {#allowed-emails-and-domains}

OIDC a kód z e-mailu prijímajú len adresy uvedené tu. Prázdny zoznam odmietne každého.

- **E-mail** povolí jednu osobu.
- **Doména** povolí všetky svoje adresy. Subdomény nie sú zahrnuté: `example.com` nepokrýva `sales.example.com`.
- E-mail má prednosť pred svojou doménou. Ak chcete zablokovať jednu osobu z povolenej domény, pridajte jej e-mail a vypnite ho.

## Zoznamy IP adries {#ip-address-lists}

Každý záznam povolí alebo zamietne adresu či sieť, napríklad `203.0.113.0/24`. Ak vyhovuje viacero záznamov, platí ten najkonkrétnejší, takže môžete povoliť sieť a zamietnuť jednu z jej adries. Adresy, ktorým nič nezodpovedá, sa odmietnu.

Ak je server za CDN alebo iným proxy, môže namiesto adresy návštevníka vidieť adresu proxy. Overte si to skôr, než sa na zoznam IP spoľahnete.

## Dočasný prístup {#temporary-access}

Používatelia, e-maily, domény a IP adresy majú rovnaké tri nastavenia:

| Nastavenie | Popis |
|---|---|
| **Povolené** | Vypnutím prístup pozastavíte bez odstránenia záznamu. |
| **Platné od** | Prístup sa začína v tomto okamihu. Nechajte prázdne, ak sa má začať hneď. |
| **Platné do** | Prístup sa končí v tomto okamihu. Nechajte prázdne, ak nemá nikdy vypršať. |

Zoznam ukazuje, či je záznam aktívny, naplánovaný, vypršaný alebo vypnutý. Strata prístupu ukončí aj otvorené relácie: App Gateway pri ďalšej požiadavke vyžiada nové prihlásenie a relácie VPN Portal sa skončia približne do minúty.

> [!WARNING]
> IP adresa s akciou **Odmietnuť** prestane byť blokovaná, keď je záznam vypnutý alebo vypršal.
