---
title: Instancje
description: Twórz interfejsy WireGuard na serwerze i zarządzaj nimi.
weight: 10
source_hash: fe242092ef06
---

# Instancje

Instancja to interfejs WireGuard na serwerze: `wg0`, `wg1` i tak dalej. W większości przypadków wystarczy jedna. Utwórz więcej, aby rozdzielić grupy, na przykład pracowników i podwykonawców.

Aby przeglądać instancje, potrzebujesz poziomu **Menedżer WireGuard**, a aby je zmieniać, **Administrator**.

## Tworzenie instancji {#create-an-instance}

Przejdź do **WireGuard** i kliknij **Utwórz instancję**. Formularz jest już wypełniony nowymi kluczami oraz następnym wolnym ID, portem i siecią.

| Pole | Opis |
|---|---|
| **Nazwa wyświetlana** | Nazwa dla Twojej orientacji. |
| **ID instancji** | Numer interfejsu. `0` tworzy `wg0`. |
| **Klucz prywatny**, **Klucz publiczny** | Klucze serwera. |
| **Adres publiczny** | Domena lub adres IP, z którym łączą się klienci. Trafia do ich konfiguracji. |
| **Port nasłuchiwania** | Port UDP. Musi być unikalny, opublikowany w pliku Compose i otwarty w Twojej zaporze. |
| **Wewnętrzny adres IP**, **Maska sieci** | Adres serwera w VPN i rozmiar sieci. Sieci nie mogą się nakładać. |
| **Interwał odświeżania WWW** | Jak często odświeża się lista peerów, w sekundach. Gdy [pamięć podręczna stanu](../getting-started/environment-variables.md#status-cache) jest włączona, obowiązuje jej odstęp. |
| **Główny DNS**, **Zapasowy DNS** | Serwery DNS dla klientów. Wewnętrzny adres instancji korzysta z [wbudowanej usługi DNS](../network/dns.md). |
| **Domeny wyszukiwania DNS** | Domeny, które klient sprawdza dla krótkiej nazwy. Przy `example.com` otwarcie `intranet` wyszukuje `intranet.example.com`. |
| **Wymuszaj zasadę tras** | Blokuje ruch do sieci, których nie ma w trasach peera. Zobacz [Szablony routingu](routing-templates.md#enforce-the-routes). |
| **Domyślny profil prędkości** | [Profil prędkości](speed-profiles.md) przypisywany nowym peerom. |

W rozproszonym [klastrze](../system/cluster.md) formularz ma też pole **Serwer**, które wybiera serwer uruchamiający instancję.

Po zapisaniu użyj powiadomienia **Wymagana aktualizacja**, aby zastosować zmianę. Przy nowej instancji lub nowym adresie wybierz **Zaktualizuj i zrestartuj usługę**.

## Zmiana działającej instancji {#change-an-instance-in-use}

Niektóre wartości są częścią konfiguracji zainstalowanej na każdym kliencie. Jeśli zmienisz klucz publiczny, adres publiczny, port, adres wewnętrzny lub DNS, klienci będą potrzebować nowej konfiguracji.

## Usuwanie instancji {#delete-an-instance}

Otwórz instancję, kliknij **Usuń** i wpisz wyświetlone potwierdzenie, na przykład `delete wg0`. Nie można usunąć instancji, która ma jeszcze peery lub profile [VPN Portal](../access/vpn-portal.md).
