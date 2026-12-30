---
title: Przegląd
description: Części WireGuard WebAdmin i jak ze sobą współpracują.
weight: 10
source_hash: 1ed26aacdee4
---

# Przegląd

## Najważniejsze pojęcia {#main-concepts}

- **Instancja**: interfejs WireGuard na serwerze, na przykład `wg0`. Każda instancja ma własny port, klucze i sieć prywatną.
- **Peer**: urządzenie lub zdalny serwer należący do instancji. Peer ma własne klucze i adres w sieci instancji.
- **Gatekeeper**: zarządza użytkownikami VPN Portal i App Gateway oraz sposobem ich logowania: hasłami, kodami z aplikacji uwierzytelniającej, dostawcami OpenID Connect lub kodami e-mail.
- **App Gateway**: reverse proxy, które publikuje aplikacje WWW przez HTTPS i może najpierw wymagać logowania przez Gatekeeper.
- **VPN Portal**: strona, na której użytkownicy logują się kontem Gatekeeper i zarządzają własnym dostępem do VPN.
- **Użytkownicy panelu**: konta, które zarządzają WireGuard WebAdmin. Są oddzielone od użytkowników Gatekeeper: użytkownik panelu nie zaloguje się do VPN Portal, a użytkownik Gatekeeper nie otworzy panelu.

## Której funkcji dostępu użyć? {#which-access-feature-should-i-use}

| Funkcja | Najlepsza do | Kto tworzy peera |
|---|---|---|
| Pobranie pliku lub kod QR | Własnych urządzeń | Ty |
| [Zaproszenie VPN](../access/vpn-invite.md) | Wysłania jednej konfiguracji jednej osobie | Ty |
| [VPN Portal](../access/vpn-portal.md) | Zespołów, dostępu tymczasowego i dostępu wymagającego regularnego logowania | Użytkownik, w ramach ustalonych przez Ciebie reguł |
| [App Gateway](../access/app-gateway.md) | Aplikacji WWW otwieranych w przeglądarce, bez VPN | Nikt, peer nie jest potrzebny |

### Jaką rolę pełni Gatekeeper {#where-gatekeeper-fits-in}

VPN Portal i App Gateway nie mają własnych użytkowników. Oba korzystają z [Gatekeeper](../access/gatekeeper.md), gdzie w jednym miejscu zarządzasz kontami, grupami i metodami logowania:

|  | Gatekeeper | VPN Portal | App Gateway |
|---|---|---|---|
| **Decyduje** | Kim są użytkownicy i jak się logują | Kto dostaje dostęp do VPN, na jak długo i na ilu urządzeniach | Kto może otworzyć każdą aplikację |
| **Tworzysz** | Użytkowników, grupy, dozwolone adresy e-mail i domeny, metody uwierzytelniania | Profile | Aplikacje i zasady dostępu |

To samo konto może działać w obu miejscach. Na przykład osoba z grupy *Wsparcie* może tym samym hasłem korzystać z VPN i otwierać wewnętrzną wiki. Gdy wyłączysz to konto w Gatekeeper, straci dostęp do obu.

Skonfiguruj Gatekeeper, zanim utworzysz profil VPN Portal lub zabezpieczysz aplikację. Aplikacje publiczne go nie potrzebują.

## Kontenery {#containers}

| Kontener | Rola |
|---|---|
| `wireguard-webadmin` | Panel, interfejsy WireGuard i zapora |
| `wireguard-webadmin-cron` | Wykonuje zaplanowane zadania, takie jak harmonogramy peerów i kończenie sesji VPN Portal |
| `wireguard-webadmin-rrdtool` | Zapisuje historię ruchu |
| `wireguard-webadmin-dns` | Odpowiada na zapytania DNS klientów VPN |
| `wireguard-webadmin-caddy` | Obsługuje HTTPS i App Gateway |
| `wireguard-webadmin-auth-gateway` | Wyświetla stronę logowania chronionych aplikacji i sprawdza dostęp |

Dwa ostatnie są częścią tylko pliku Compose z Caddy.

## Stosowanie zmian {#applying-changes}

Domyślnie większość zmian działa od razu po zapisaniu. Gdy coś trzeba jeszcze zastosować, panel pokazuje powiadomienie z odpowiednim przyciskiem.

Wyjątkiem są zmiany w instancjach i zaporze. Pokazują one powiadomienie **Wymagana aktualizacja** z dwiema opcjami:

- **Zaktualizuj i przeładuj usługę** aktualizuje peery i utrzymuje bieżące połączenia.
- **Zaktualizuj i zrestartuj usługę** zatrzymuje i uruchamia interfejsy. Użyj przy nowej instancji, nowym adresie lub zmianach w zaporze. Połączeni klienci zostaną na chwilę rozłączeni.

Aby samodzielnie przeglądać i stosować każdą zmianę, ustaw [`DISABLE_AUTO_APPLY`](environment-variables.md#applying-changes) na `true`.
