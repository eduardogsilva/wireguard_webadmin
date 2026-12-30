---
title: Instalacja
description: Zainstaluj WireGuard WebAdmin za pomocą Docker Compose.
weight: 20
source_hash: d157f6bf3d1d
---

# Instalacja

WireGuard WebAdmin działa na Dockerze. Do wyboru są dwa pliki Compose:

| Plik Compose | Użyj, gdy |
|---|---|
| `docker-compose-caddy.yml` (zalecany) | Chcesz mieć gotowe HTTPS i funkcje takie jak App Gateway |
| `docker-compose-no-caddy.yml` | Masz już reverse proxy, które obsługuje HTTPS |

## Wymagania {#requirements}

- Serwer z Linuksem, Dockerem i Docker Compose. Jądro musi obsługiwać WireGuard, co w aktualnych dystrybucjach jest standardem.
- Nazwa domeny wskazująca na serwer, na przykład `vpn.example.com`.
- Te porty, otwarte w zaporze serwera i w zaporze dostawcy chmury:

| Port | Do czego służy |
|---|---|
| 80 i 443 TCP | Panel i opublikowane aplikacje (z Caddy) |
| 51820-51839 UDP | Instancje WireGuard |
| 8080-8089 TCP | [Przekierowanie portów](../network/firewall.md#port-forwarding), tylko jeśli go używasz |

Zakresy dla WireGuard i przekierowania portów pochodzą z pliku Compose. Jeśli potrzebujesz innych, zmień w nim sekcję `ports`.

## Instalacja z Caddy {#install-with-caddy}

1. Utwórz katalog i pobierz plik Compose:

   ```bash
   mkdir wireguard_webadmin && cd wireguard_webadmin
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

2. Utwórz w tym samym katalogu plik o nazwie `.env`:

   ```env
   SERVER_ADDRESS=vpn.example.com
   DEBUG_MODE=False
   TIMEZONE=America/New_York
   ```

   `SERVER_ADDRESS` musi być dokładnie tym adresem, który wpiszesz w przeglądarce, bez `https://`. Pozostałe ustawienia opisuje strona [Zmienne środowiskowe](environment-variables.md).

3. Uruchom kontenery:

   ```bash
   docker compose up -d
   ```

4. Otwórz `https://vpn.example.com` i utwórz pierwszego administratora.

> [!WARNING]
> Dopóki nie istnieje pierwsze konto, może je utworzyć każdy, kto otworzy panel. Zrób to zaraz po uruchomieniu kontenerów.

Caddy sam wystąpi o certyfikat. Domena musi wtedy wskazywać na serwer, a port 80 lub 443 musi być dostępny z internetu. Jeśli certyfikat nie jest jeszcze gotowy, odczekaj minutę i odśwież stronę.

## Instalacja bez Caddy {#install-without-caddy}

Wykonaj te same kroki z drugim plikiem:

```bash
wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-no-caddy.yml
```

Panel nasłuchuje wtedy na `127.0.0.1:8000`, więc dostęp ma do niego tylko sam serwer. Skieruj swoje reverse proxy na ten adres i skonfiguruj je tak, aby:

- udostępniało panel przez HTTPS;
- przekazywało oryginalny nagłówek `Host`;
- wysyłało adres odwiedzającego w `X-Forwarded-For`.

App Gateway nie jest dostępny w tym wariancie. VPN Portal i zaproszenia VPN nadal działają przez Twoje własne proxy.

## Następny krok {#next-step}

Przejdź do strony [Pierwsze kroki](first-steps.md), aby połączyć pierwsze urządzenie.
