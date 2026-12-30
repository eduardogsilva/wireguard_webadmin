---
title: Zmienne środowiskowe
description: Wszystkie ustawienia dostępne w pliku .env.
weight: 40
source_hash: fc9fddfa94e2
---

# Zmienne środowiskowe

Te ustawienia znajdują się w pliku `.env`, obok `docker-compose.yml`. Po zmianie uruchom `docker compose up -d`, aby odtworzyć kontenery z nowymi wartościami.

## Adres i dostęp {#address-and-access}

| Zmienna | Domyślnie | Opis |
|---|---|---|
| `SERVER_ADDRESS` | Wymagane | Adres panelu wpisywany w przeglądarce, bez `https://`. Jeśli się nie zgadza, logowanie kończy się błędem CSRF. |
| `EXTRA_ALLOWED_HOSTS` | Puste | Inne adresy panelu, oddzielone przecinkami. Dodaj port, jeśli nie jest standardowy: `panel.example.com,10.188.0.1:8000`. |
| `VPN_CLIENTS_CAN_ACCESS_DJANGO` | `False` | Pozwala klientom VPN otwierać panel bezpośrednio na porcie 8000. |

Pozostaw `VPN_CLIENTS_CAN_ACCESS_DJANGO` wyłączone, chyba że potrzebujesz wejścia niezależnego od Caddy. Po włączeniu dodaj też adres do `EXTRA_ALLOWED_HOSTS`, na przykład `10.188.0.1:8000`. To połączenie nie używa HTTPS i omija każdą zasadę App Gateway chroniącą panel.

## Ogólne {#general}

| Zmienna | Domyślnie | Opis |
|---|---|---|
| `TIMEZONE` | Do ustawienia | Strefa czasowa serwera, na przykład `Europe/Berlin`. Obowiązuje dla harmonogramów i dat wygaśnięcia. |
| `DEBUG_MODE` | `False` | Pokazuje szczegółowe strony błędów. W środowisku produkcyjnym pozostaw wyłączone: ujawniają informacje wewnętrzne. |
| `WIREGUARD_MTU` | `1420` | MTU interfejsów i konfiguracji klientów, od 1280 do 9000. |

Po zmianie `WIREGUARD_MTU` zainstaluj konfigurację na klientach ponownie. Do tego czasu zachowują starą wartość.

## Stosowanie zmian {#applying-changes}

| Zmienna | Domyślnie | Opis |
|---|---|---|
| `DISABLE_AUTO_APPLY` | `False` | Ustaw `true`, aby stosować zmiany samodzielnie, za pomocą powiadomień w panelu. |

Harmonogramy peerów i sesje VPN Portal zawsze zaczynają się i kończą na czas, niezależnie od tego ustawienia.

## Pamięć podręczna stanu {#status-cache}

Panel odczytuje stan peerów w stałych odstępach i przechowuje ostatnie odczyty, dzięki czemu strony ładują się szybko i od razu pokazują przepustowość.

| Zmienna | Domyślnie | Opis |
|---|---|---|
| `WIREGUARD_STATUS_CACHE_ENABLED` | `True` | Włącza pamięć podręczną. Wymagają jej [klastry](../system/cluster.md). |
| `WIREGUARD_STATUS_CACHE_REFRESH_INTERVAL` | `60` | Sekundy między odczytami: `30`, `60`, `150` lub `300`. |
| `WIREGUARD_STATUS_CACHE_WEB_LOAD_PREVIOUS_COUNT` | `9` | Ile wcześniejszych odczytów wczytuje lista peerów, od 0 do 9. |
