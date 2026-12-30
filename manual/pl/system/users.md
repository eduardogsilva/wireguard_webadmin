---
title: Użytkownicy i uprawnienia
description: Dawaj dostęp do panelu tylko w potrzebnym zakresie.
weight: 10
source_hash: 054cd61c4da6
---

# Użytkownicy i uprawnienia

Te konta zarządzają samym WireGuard WebAdmin. Dla osób, które korzystają tylko z VPN lub Twoich aplikacji, twórz konta w [Gatekeeper](../access/gatekeeper.md).

Administratorzy zarządzają użytkownikami w sekcji **Zarządzanie użytkownikami**.

## Poziomy użytkowników {#user-levels}

Każdy poziom obejmuje uprawnienia poprzednich.

| Poziom | Co dodaje |
|---|---|
| **Analityk debugowania** | Stan i lista peerów |
| **Tylko podgląd** | Szczegóły i konfiguracje peerów oraz odczyt App Gateway, Gatekeeper i VPN Portal |
| **Menedżer peerów** | Tworzenie i zmiana peerów, harmonogramów i profili prędkości oraz zarządzanie urządzeniami VPN Portal |
| **Menedżer WireGuard** | Podgląd instancji oraz zarządzanie DNS i zaporą |
| **Administrator** | Cała reszta, w tym instancje, użytkownicy, aplikacje, klaster i klucze API |

> [!WARNING]
> Użytkownicy **Tylko podgląd** mogą pobierać konfiguracje peerów, które zawierają klucze prywatne. Osobom, które powinny widzieć tylko stan, nadaj poziom **Analityk debugowania**.

## Dodatkowe uprawnienia {#additional-permissions}

| Uprawnienie | Opis |
|---|---|
| **Konsola** | Otwiera [konsolę](console.md), która pokazuje stan całego serwera. |
| **Przeładuj WireGuard**, **Zrestartuj WireGuard** | Udostępnia odpowiednie przyciski na stronie stanu i w powiadomieniu o aktualizacji. |
| **Rozszerzony filtr** | Dla użytkowników ograniczonych do grup peerów: ukrywa pozostałe peery także w danych o stanie. |

## Grupy peerów {#peer-groups}

Domyślnie użytkownik widzi wszystkie peery. Aby to ograniczyć:

1. Kliknij **Lista grup peerów**, a potem **Dodaj grupę peerów**.
2. Wybierz pojedyncze peery lub całe instancje, aby uwzględnić wszystkie ich peery.
3. Wybierz grupę w polu **Grupy peerów** w ustawieniach użytkownika.

Użytkownik bez wybranych grup ma dostęp do wszystkich peerów.

## Hasła {#passwords}

Hasła muszą mieć co najmniej 8 znaków. Gdy zmienisz hasło użytkownika, zostanie on wszędzie wylogowany.

Jeśli zaginie hasło jedynego administratora, [zresetuj je z wiersza poleceń](../troubleshooting/recovery.md#lost-administrator-password).
