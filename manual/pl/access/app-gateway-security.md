---
title: Bezpieczeństwo App Gateway
description: Limity sesji, ochrona przed atakami siłowymi, blokowanie skanerów i aktywne sesje.
weight: 30
source_hash: cef7a161b081
---

# Bezpieczeństwo App Gateway

Te ustawienia dotyczą wszystkich aplikacji. Aplikacja może też mieć własne, które zastępują globalne.

Wartości domyślne sprawdzają się w większości instalacji.

## Sesje {#sessions}

| Ustawienie | Domyślnie | Opis |
|---|---|---|
| **Czas trwania sesji** | 12 godzin | Liczone od zalogowania. Potem trzeba zalogować się ponownie, nawet w trakcie korzystania z aplikacji. |
| **Limit czasu bezczynności** | Wyłączone | Kończy sesję po okresie bezczynności: co najmniej 10 minut lub `0`, aby wyłączyć. |
| **Trwałe ciasteczko sesji** |  | Utrzymuje zalogowanie po zamknięciu przeglądarki. |

## Ochrona przed zgadywaniem haseł {#protection-against-password-guessing}

| Ustawienie | Domyślnie | Opis |
|---|---|---|
| **Limit logowań (próby na minutę)** | 5 | Liczy wszystkie próby, udane i nieudane. |
| **Nieudane próby na godzinę, na IP** | 20 | Liczy tylko błędne hasła i kody. `0` oznacza brak limitu. |
| **Trudność proof of work** | Normalny | Każe przeglądarce rozwiązać małe zadanie obliczeniowe przed zalogowaniem. |
| **Podwajaj trudność po każdej nieudanej próbie** |  | Spowalnia adres, z którego wciąż przychodzą nieudane próby. Wraca do normy po 15 minutach bez błędów. |

Proof of work działa w tle, zwykle podczas wpisywania danych. Nie ma obrazków do rozpoznawania i nic nie trafia do osób trzecich, ale sprawdzenie tysięcy haseł staje się kosztowne. Telefony i starsze komputery potrzebują więcej czasu, więc w publicznych aplikacjach unikaj najwyższych poziomów.

## Blokowanie skanerów {#block-scanners}

Automatyczne skanery szukają plików, które nigdy nie powinny być publiczne, na przykład `/.env` lub `/wp-admin/`. Gdy opcja **Blokuj adresy IP, które żądają ścieżki honeypot** jest włączona, żądanie jednej z tych ścieżek blokuje adres na pewien czas: domyślnie na 60 minut.

- Używaj tylko ścieżek, które nie istnieją w Twojej aplikacji. Jeśli publikujesz stronę na WordPressie, usuń `/wp-admin/*` z listy.
- Dodaj własne sieci do **Sieci wyłączone z blokowania skanerów**, aby test bezpieczeństwa nie odciął Ci dostępu.

Ta opcja jest domyślnie wyłączona.

> [!WARNING]
> Za siecią CDN lub innym proxy wielu odwiedzających może mieć wspólny adres, a jeden skaner mógłby zablokować wszystkich. W takim przypadku pozostaw blokowanie skanerów wyłączone i ustaw **Nieudane próby na godzinę, na IP** na `0`.

## Aktywne sesje {#active-sessions}

Karta **Sesje** pokazuje, kto jest zalogowany. Sesja jest widoczna jako online, jeśli była używana w ciągu ostatnich 10 minut. **Zakończ sesję** wylogowuje tę osobę na wszystkich serwerach klastra.

W przypadku OIDC ta osoba może być nadal zalogowana u dostawcy, więc może wybrać swoje konto i wrócić. Aby naprawdę odebrać dostęp, wyłącz lub usuń jej wpis w [Gatekeeper](gatekeeper.md#temporary-access).

## Ograniczone adresy IP {#restricted-ips}

Karta **Ograniczone adresy IP** pokazuje adresy zablokowane lub spowolnione oraz powód. Kliknij **Odblokuj IP**, aby znieść ograniczenie, na przykład gdy ktoś z zespołu zbyt wiele razy pomylił hasło. Lista odświeża się co 30 sekund, więc zwolnienie adresu może chwilę potrwać.

Adresy IPv6 są grupowane według sieci `/64`, ponieważ jedna osoba ma zwykle całą sieć tej wielkości.
