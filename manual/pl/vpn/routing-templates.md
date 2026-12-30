---
title: Szablony routingu
description: Używaj tych samych tras klienta dla wielu peerów i wymuszaj je.
weight: 40
source_hash: 772971facc7f
---

# Szablony routingu

Szablon routingu określa, jaki ruch klienci wysyłają przez VPN. Utwórz go raz i przypisz dowolnej liczbie peerów instancji.

Do zarządzania szablonami potrzebujesz poziomu **Administrator**. **Menedżerowie peerów** mogą przypisywać je peerom.

## Typy tras {#route-types}

| Typ | Klienci wysyłają przez VPN | Typowe zastosowanie |
|---|---|---|
| **Trasa domyślna** | Cały ruch (`0.0.0.0/0`) | Ochrona urządzeń w publicznych sieciach Wi-Fi |
| **Trasy od peerów na tym samym interfejsie** | Ruch do sieci ogłaszanych przez peery tej samej instancji | Dostęp do innych biur |
| **Trasy od wszystkich peerów** | Ruch do sieci ogłaszanych przez peery wszystkich instancji | Kilka współpracujących instancji |
| **Trasy niestandardowe** | Ruch do podanych sieci | Dostęp do konkretnych systemów |

Własne trasy wpisuj po jednej w wierszu, jako adresy sieci w notacji CIDR: `192.168.50.0/24`, a nie `192.168.50.10/24`. Dla całego ruchu użyj **Trasa domyślna** zamiast `0.0.0.0/0`.

## Opcje {#options}

- **Szablon domyślny**: przypisywany nowym peerom instancji. Każda instancja może mieć jeden.
- **Zezwól na trasy niestandardowe peera**: pozwala poszczególnym peerom mieć własne trasy oprócz tych z szablonu.
- **Wymuszaj zasadę tras**: blokuje ruch do każdej sieci spoza tras. Zobacz niżej.

## Wymuszanie tras {#enforce-the-routes}

Trasy w konfiguracji klienta to tylko instrukcje dla klienta. Każdy może zmienić plik i dodać kolejną sieć. Jeśli ograniczenie jest ważne, włącz **Wymuszaj zasadę tras**: zapora serwera odrzuci wtedy wszystko poza trasami peera.

Możesz to włączyć w szablonie lub dla całej instancji. Zapytania DNS do VPN nadal działają, a peery z trasą domyślną nie są ograniczane.

## Po zmianie szablonu {#after-changing-a-template}

Wymuszane reguły zmieniają się na serwerze od razu, ale urządzenia zachowują trasy z konfiguracji, którą już mają. Zainstaluj ją ponownie na klientach, którzy potrzebują nowych tras.
