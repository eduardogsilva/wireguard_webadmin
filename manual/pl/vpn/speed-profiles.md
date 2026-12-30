---
title: Profile prędkości
description: Ogranicz prędkość pobierania i wysyłania peerów.
weight: 60
source_hash: 06481304e93f
---

# Profile prędkości

Profil prędkości ogranicza, jak szybko peer może pobierać i wysyłać dane. Każdy peer ma do dyspozycji pełny limit; nie jest on dzielony między peery używające profilu.

## Tworzenie profilu {#create-a-profile}

Przejdź do **Profile prędkości** i kliknij **Dodaj profil**.

| Pole | Opis |
|---|---|
| **Pobieranie (Mbit/s)** | Ruch docierający do peera. `0` oznacza brak limitu. |
| **Wysyłanie (Mbit/s)** | Ruch wysyłany przez peera. `0` oznacza brak limitu. |
| **Burst pobierania (MB)**, **Burst wysyłania (MB)** | Dane, które mogą przejść z pełną prędkością, zanim zadziała limit. |

Ustaw co najmniej jeden z dwóch limitów.

Prędkości podaje się w mega*bitach* na sekundę, a programy do pobierania zwykle pokazują mega*bajty*. Limit 10 Mbit/s widać jako około 1,25 MB/s.

Burst od 5 do 10 MB pozwala stronom szybko się ładować, a długie pobierania i tak ustabilizują się na poziomie limitu.

## Przypisywanie profilu {#apply-a-profile}

- **Peerowi**: otwórz peera i zmień jego limit prędkości.
- **Nowym peerom instancji**: wybierz go jako **Domyślny profil prędkości** [instancji](instances.md). Istniejące peery się nie zmieniają.
- **Użytkownikom VPN Portal**: wybierz go w [profilu](../access/vpn-portal.md).

Peery bez profilu nie mają limitu.
