---
title: Korzystanie z VPN Portal
description: Jak połączyć telefon lub komputer. Przekaż tę stronę swoim użytkownikom.
weight: 50
source_hash: d3b80a10f89a
---

# Korzystanie z VPN Portal

Ten przewodnik jest dla osób, które korzystają z VPN. Potrzebujesz adresu swojego portalu, który dostaniesz od administratora. Wygląda on tak: `https://vpn.example.com/portal/staff/`.

## Pierwszy raz {#the-first-time}

1. Zainstaluj [aplikację WireGuard](https://www.wireguard.com/install/) na urządzeniu, które chcesz połączyć.
2. Otwórz adres portalu i zaloguj się.
3. Kliknij **Dodaj urządzenie** i nadaj nazwę, na przykład *Laptop służbowy*. Jeśli widzisz **Oczekuje na zatwierdzenie**, wróć, gdy administrator zatwierdzi urządzenie.
4. Otwórz **Kod QR i plik konfiguracyjny**:
   - Jeśli łączysz **telefon**, otwórz portal na innym ekranie i zeskanuj kod QR w aplikacji WireGuard.
   - Jeśli łączysz **komputer**, pobierz plik i zaimportuj go w aplikacji WireGuard.
5. Włącz tunel w aplikacji WireGuard.

> [!IMPORTANT]
> Konfiguracja jest osobista. Nie wysyłaj jej nikomu i nie używaj jej na drugim urządzeniu. Każde urządzenie dodaj osobno.

## Kolejne razy {#the-next-times}

Twój dostęp po pewnym czasie wygasa. Portal pokazuje kiedy. Aby go odzyskać:

1. Otwórz portal i zaloguj się.
2. Kliknij **Aktywuj dostęp** przy swoim urządzeniu.
3. Włącz tunel w aplikacji WireGuard. Jeśli był już włączony, wyłącz go i włącz ponownie.

Konfiguracja pozostaje ta sama, chyba że portal informuje, że za każdym razem powstaje nowa.

## Do czego służą przyciski {#what-the-buttons-do}

| Przycisk | Działanie |
|---|---|
| **Aktywuj dostęp** | Pozwala urządzeniu się łączyć. Tunel nadal włączasz w aplikacji WireGuard. |
| **Przedłuż** | Przedłuża dostęp bez przerywania połączenia. |
| **Zakończ dostęp** | Uniemożliwia urządzeniu łączenie się, dopóki ponownie nie aktywujesz dostępu. |
| **Wygeneruj nową konfigurację** | Zastępuje konfigurację. Stara przestaje działać, więc zainstaluj nową. Użyj tego, jeśli plik zaginął lub widział go ktoś inny. |
| **Usuń** | Usuwa urządzenie z Twojego konta. |

Możesz nie widzieć ich wszystkich, zależnie od tego, jak administrator skonfigurował portal.

## Coś nie działa {#something-is-not-working}

**Tunel jest włączony, ale nic się nie ładuje.**
Twój dostęp prawdopodobnie wygasł. Zaloguj się do portalu, aktywuj go, a potem wyłącz i włącz tunel.

**Nie dostaję kodu e-mail.**
Sprawdź folder ze spamem i pisownię adresu. Jeśli kod nadal nie przychodzi, zapytaj administratora, czy Twój adres jest dozwolony.

**Nie mogę dodać kolejnego urządzenia.**
Limit urządzeń został osiągnięty. Usuń urządzenie, którego już nie używasz, lub zapytaj administratora.

**Portal informuje, że dostęp jest niedostępny.**
Dostęp może być dozwolony tylko w określonych godzinach. Jeśli obowiązuje harmonogram, strona pokazuje, kiedy znów będzie otwarty.
