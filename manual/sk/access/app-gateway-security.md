---
title: Bezpečnosť App Gateway
description: Limity relácií, ochrana proti útokom hrubou silou, blokovanie skenerov a aktívne relácie.
weight: 30
source_hash: cef7a161b081
---

# Bezpečnosť App Gateway

Tieto nastavenia platia pre všetky aplikácie. Aplikácia môže mať aj vlastné, ktoré nahradia globálne.

Predvolené hodnoty vyhovujú väčšine inštalácií.

## Relácie {#sessions}

| Nastavenie | Predvolené | Popis |
|---|---|---|
| **Trvanie relácie** | 12 hodín | Počíta sa od prihlásenia. Potom je potrebné nové prihlásenie, aj keď človek aplikáciu práve používa. |
| **Časový limit nečinnosti** | Vypnuté | Ukončí reláciu po období nečinnosti: najmenej 10 minút, alebo `0` na vypnutie. |
| **Trvalý súbor cookie relácie** |  | Prihlásenie zostane aktívne aj po zatvorení prehliadača. |

## Ochrana proti hádaniu hesiel {#protection-against-password-guessing}

| Nastavenie | Predvolené | Popis |
|---|---|---|
| **Limit prihlásení (pokusy za minútu)** | 5 | Počíta všetky pokusy, správne aj nesprávne. |
| **Neúspešné pokusy za hodinu na jednu IP** | 20 | Počíta len nesprávne heslá a kódy. `0` znamená bez limitu. |
| **Náročnosť proof of work** | Normálna | Pred prihlásením nechá prehliadač vyriešiť malý výpočet. |
| **Zdvojnásobiť náročnosť po každom neúspešnom pokuse** |  | Spomalí adresu, z ktorej prichádzajú opakované neúspešné pokusy. Po 15 minútach bez chyby sa vráti do normálu. |

Proof of work beží na pozadí, zvyčajne počas písania. Nie sú tu žiadne obrázky na rozpoznávanie a nič sa neposiela tretím stranám, ale skúšanie tisícov hesiel sa predraží. Telefóny a staršie počítače potrebujú viac času, preto sa pri verejných aplikáciách vyhnite najvyšším úrovniam.

## Blokovanie skenerov {#block-scanners}

Automatické skenery hľadajú súbory, ktoré by nikdy nemali byť verejné, napríklad `/.env` alebo `/wp-admin/`. Keď je zapnuté **Blokovať IP, ktoré si vyžiadajú cestu honeypot**, požiadavka na jednu z týchto ciest adresu na čas zablokuje: predvolene na 60 minút.

- Používajte len cesty, ktoré vo vašej aplikácii neexistujú. Ak publikujete stránku na WordPresse, odstráňte zo zoznamu `/wp-admin/*`.
- Pridajte vlastné siete do **Siete vyňaté z blokovania skenerov**, aby vás bezpečnostný test neodstrihol od prístupu.

Táto možnosť je predvolene vypnutá.

> [!WARNING]
> Za CDN alebo iným proxy môže mať veľa návštevníkov spoločnú adresu a jediný skener by mohol zablokovať všetkých. V takom prípade nechajte blokovanie skenerov vypnuté a nastavte **Neúspešné pokusy za hodinu na jednu IP** na `0`.

## Aktívne relácie {#active-sessions}

Karta **Relácie** ukazuje, kto je prihlásený. Relácia sa zobrazuje ako online, ak bola použitá za posledných 10 minút. **Ukončiť reláciu** odhlási človeka na všetkých serveroch clustera.

Pri OIDC môže byť človek stále prihlásený u poskytovateľa, takže si môže vybrať svoj účet a vrátiť sa. Ak chcete prístup naozaj odobrať, vypnite alebo odstráňte jeho záznam v [Gatekeeper](gatekeeper.md#temporary-access).

## Obmedzené IP {#restricted-ips}

Karta **Obmedzené IP** zobrazuje adresy, ktoré sú blokované alebo spomalené, a dôvod. Kliknutím na **Uvoľniť IP** obmedzenie zrušíte, napríklad keď sa kolega príliš veľakrát pomýlil v hesle. Zoznam sa obnovuje každých 30 sekúnd, takže uvoľnenie môže chvíľu trvať.

Adresy IPv6 sa zoskupujú podľa siete `/64`, pretože jeden človek má zvyčajne celú sieť tejto veľkosti.
