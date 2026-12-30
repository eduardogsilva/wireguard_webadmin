---
title: Zaproszenie VPN
description: Wyślij komuś tymczasowy link do jego konfiguracji VPN.
weight: 60
source_hash: 7465ffd7f4bc
---

# Zaproszenie VPN

Zaproszenie VPN to tymczasowy link do konfiguracji peera. Osoba otwiera go, wpisuje hasło i otrzymuje kod QR, plik konfiguracyjny oraz linki do pobrania WireGuard.

Używaj go do przekazania jednej konfiguracji. Jeśli użytkownicy mają wracać regularnie, rozważ [VPN Portal](vpn-portal.md).

## Pierwsza konfiguracja {#set-it-up}

Administrator robi to raz, w sekcji **Zaproszenie VPN**.

| Ustawienie | Opis |
|---|---|
| **URL zaproszenia** | Publiczny adres zaproszeń. Musi używać HTTPS i kończyć się na `/invite/`, na przykład `https://vpn.example.com/invite/`. |
| **Wymagany poziom użytkownika** | Najniższy poziom użytkownika, który może tworzyć zaproszenia. |
| **Wygaśnięcie (minuty)** | Jak długo ważne jest zaproszenie, od 1 minuty do 24 godzin. Domyślnie 30 minut. |
| **Losowe hasło** | Tworzy inne hasło dla każdego zaproszenia. Zalecane. Jeśli to wyłączysz, wszystkie zaproszenia używają **Domyślne hasło**. |

Możesz też zmienić tekst strony, przyciski pobierania oraz wiadomości e-mail, WhatsApp i SMS. W wiadomościach `{invite_url}` zamienia się w link i jest wymagane, a `{expire_minutes}` zamienia się w czas ważności.

Aby wysyłać zaproszenia e-mailem, włącz tutaj **E-mail włączony** i wypełnij [ustawienia e-mail](../system/email.md).

## Wysyłanie zaproszenia {#send-an-invite}

1. W sekcji **Peery** otwórz podgląd peera i kliknij **Zaproszenie VPN**.
2. Wpisz adres e-mail lub numer telefonu i wybierz sposób wysyłki albo skopiuj tekst.
3. Przekaż hasło innym kanałem, na przykład telefonicznie.

Wiadomość nie zawiera hasła. Jeśli ktoś przechwyci link, i tak nie otworzy konfiguracji.

Zaproszenie można otwierać dowolną liczbę razy, dopóki nie wygaśnie. Wcześniej możesz je odnowić lub usunąć. Usunięcie zaproszenia nie wpływa na peera: jeśli konfiguracja została już pobrana, nadal działa.
