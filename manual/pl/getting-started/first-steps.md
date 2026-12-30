---
title: Pierwsze kroki
description: Utwórz instancję, dodaj peera i połącz urządzenie.
weight: 30
source_hash: 2c185d1f8b91
---

# Pierwsze kroki

Ten przewodnik prowadzi od pustego panelu do połączonego telefonu lub laptopa.

## 1. Utwórz instancję {#1-create-an-instance}

1. Przejdź do **WireGuard** i kliknij **Utwórz instancję**.
2. Sprawdź **Adres publiczny**. Z tym adresem łączą się klienci, więc musi to być domena lub adres IP dostępny z internetu, na przykład `vpn.example.com`.
3. W pozostałych polach zostaw proponowane wartości. Otrzymasz port `51820` i sieć `10.188.0.0/24`, z serwerem pod adresem `10.188.0.1`.
4. Zapisz, a następnie kliknij **Zaktualizuj i zrestartuj usługę** w powiadomieniu u góry.

Instancja pojawi się teraz na stronie **Status**.

## 2. Dodaj peera {#2-add-a-peer}

1. Przejdź do **Peery** i kliknij **Utwórz peera**.
2. Peer powstaje od razu, z kluczami i następnym wolnym adresem. Nadaj mu nazwę, którą rozpoznasz, na przykład *Telefon Marii*.

## 3. Połącz urządzenie {#3-connect-the-device}

Zainstaluj [aplikację WireGuard](https://www.wireguard.com/install/) na urządzeniu, a potem otwórz peera w panelu:

- **Na telefonie** wyświetl kod QR i zeskanuj go w aplikacji WireGuard.
- **Na komputerze** pobierz plik konfiguracyjny i zaimportuj go w aplikacji.

Włącz tunel. Po kilku sekundach lista peerów pokaże niedawny **Ostatni handshake**.

> [!NOTE]
> Plik konfiguracyjny zawiera klucz prywatny urządzenia. Każdy, kto go ma, może się połączyć jako to urządzenie, więc przekaż go bezpiecznym kanałem lub użyj [zaproszenia VPN](../access/vpn-invite.md).

## 4. Sprawdź połączenie {#4-check-the-connection}

Przy włączonym tunelu otwórz dowolną stronę. Domyślnie cały ruch urządzenia przechodzi przez VPN i wychodzi do internetu z Twojego serwera, a na zapytania DNS odpowiada wbudowana usługa DNS.

Jeśli połączenie działa, ale strony się nie otwierają, zobacz [Rozwiązywanie problemów](../troubleshooting/common-problems.md#the-client-connects-but-has-no-internet-access).

## Co dalej? {#what-next}

- Wysyłaj przez VPN tylko część ruchu, korzystając z sekcji [Szablony routingu](../vpn/routing-templates.md).
- Blokuj reklamy i złośliwe oprogramowanie za pomocą [list filtrów DNS](../network/dns.md#filter-lists).
- Pozwól użytkownikom zarządzać własnym dostępem w [VPN Portal](../access/vpn-portal.md).
- Skonfiguruj [kopie zapasowe](upgrade-and-backup.md#back-up).
