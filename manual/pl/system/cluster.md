---
title: Cluster
description: Uruchom WireGuard na kilku serwerach i zarządzaj nimi z jednego panelu.
weight: 30
source_hash: 740e3b41dc55
---

# Cluster

Klaster ma jeden **serwer główny**, na którym działa panel, i co najmniej jeden **worker**. Wszystkim zarządzasz na serwerze głównym, a workery pobierają z niego konfigurację.

## Wybór trybu {#choose-a-mode}

|  | Lustrzany | Rozproszony |
|---|---|---|
| **Instancje** | Każdy serwer uruchamia wszystkie | Każda instancja działa na jednym serwerze |
| **Peery łączą się z** | Dowolnym serwerem | Serwerem swojej instancji |
| **Dobry do** | Dostępności i serwerów w kilku regionach | Osobnych lokalizacji lub rozłożenia obciążenia |

W trybie lustrzanym każdy serwer kieruje ruch tylko do połączonych z nim peerów. Dwa peery na różnych serwerach nie widzą się przez VPN, więc jeśli potrzebujesz stałych ścieżek między lokalizacjami, lepszy jest tryb rozproszony.

W trybie rozproszonym reguł zapory nie można powiązać z konkretnym interfejsem, takim jak `wg0`. Użyj zamiast tego adresów lub `wg+`.

## Konfiguracja klastra {#set-up-the-cluster}

### 1. Włącz go na serwerze głównym {#1-enable-it-on-the-primary-server}

Otwórz **Klaster**, przejdź do ustawień, wybierz tryb i włącz **Klaster włączony**. [Pamięć podręczna stanu](../getting-started/environment-variables.md#status-cache) musi być włączona, i domyślnie tak jest.

### 2. Dodaj workera {#2-add-a-worker}

Dodaj workera i wypełnij formularz:

| Pole | Opis |
|---|---|
| **Nazwa** | Identyfikuje workera. |
| **Nazwa hosta** | Adres, pod którym klienci łączą się z tym workerem. Trafia do ich konfiguracji. |
| **Kraj**, **Miasto** | Widoczne przy wyborze serwera. |
| **Token** | Sekret, którym worker się identyfikuje. Traktuj go jak hasło. |
| **Blokada IP**, **Adres IP** | Akceptuje workera tylko z tego adresu. |

### 3. Uruchom workera {#3-start-the-worker}

Na drugim serwerze, z zainstalowanym Dockerem:

1. Utwórz katalog i pobierz jeden z plików Compose:

   | Plik | Co uruchamia worker |
   |---|---|
   | `cluster_node.yml` | WireGuard, zaporę i DNS |
   | `cluster_node-gateway.yml` | To samo oraz App Gateway. Wymaga portów 80 i 443. |

   ```bash
   mkdir wireguard_worker && cd wireguard_worker
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/cluster_node.yml
   ```

2. Utwórz plik `.env`:

   ```env
   MASTER_SERVER_ADDRESS=https://vpn.example.com
   TOKEN=the-token-shown-in-the-panel
   TIMEZONE=America/New_York
   ```

3. Uruchom go:

   ```bash
   docker compose up -d
   ```

Na tym serwerze też otwórz porty UDP swoich instancji. W ciągu minuty lub dwóch worker pojawi się w panelu jako online i zsynchronizowany.

> [!NOTE]
> Jeśli panel jest chroniony przez App Gateway, dodaj publiczną trasę dla `/api`. Workery nie przejdą przez stronę logowania.

### 4. Podaj klientom właściwy serwer {#4-give-clients-the-right-server}

Gdy w trybie lustrzanym pobierasz konfigurację lub wysyłasz zaproszenie, wybierz serwer, z którym klient ma się łączyć. W trybie rozproszonym wybierz **Serwer** w formularzu każdej instancji, a konfiguracje użyją go automatycznie.

## Publikowanie aplikacji na workerach {#publish-applications-on-workers}

Workery używające `cluster_node-gateway.yml` mogą publikować aplikacje z [App Gateway](../access/app-gateway.md). Wybierz je w ustawieniach aplikacji.

- Skieruj domenę aplikacji na workera.
- Użyj weryfikacji DNS lub certyfikatu z podpisem własnym. Weryfikacja HTTP nie jest dostępna na workerach. Serwer główny uzyskuje certyfikaty i wysyła je do workerów.

## Serwer główny tylko jako panel {#use-the-primary-only-as-a-panel}

W trybie lustrzanym wyłącz **Włącz WireGuard na serwerze głównym**, aby zostawić VPN workerom. Serwer główny zatrzyma swoje interfejsy i nie będzie już proponowany klientom.

## Sprawdzanie workerów {#check-the-workers}

Lista pokazuje, czy każdy worker jest online i zsynchronizowany. Worker jest uznawany za offline po 10 minutach bez kontaktu. Otwórz go, aby zobaczyć stan każdej części jego konfiguracji i usług.

| Komunikat | Co zrobić |
|---|---|
| **Worker nie jest włączony** | Włącz go w panelu. |
| **Klaster nie jest włączony** | Włącz **Klaster włączony**. |
| Blokada IP jest włączona, ale adres jest inny | Popraw **Adres IP** lub wyłącz **Blokada IP**. |
| **Wymagana jest aktualizacja workera** | [Zaktualizuj workera](#update-the-workers). |

Gdy serwer główny przestaje działać, workery pracują dalej z ostatnią otrzymaną konfiguracją. Worker, którego wyłączysz, zatrzymuje swoje interfejsy.

## Aktualizacja workerów {#update-the-workers}

Najpierw zaktualizuj [serwer główny](../getting-started/upgrade-and-backup.md). Potem na każdym workerze:

```bash
docker compose pull
docker compose up -d
```

> [!WARNING]
> Worker zbyt stary dla serwera głównego zatrzymuje interfejsy i opublikowane aplikacje, dopóki go nie zaktualizujesz. Zaplanuj aktualizację workerów zaraz po serwerze głównym.

## Zmiana pliku Compose {#switch-between-the-two-compose-files}

Pobierz drugi plik w miejsce `docker-compose.yml` i uruchom:

```bash
docker compose up -d --remove-orphans
```

## Usuwanie workera {#remove-a-worker}

W trybie rozproszonym najpierw przenieś jego instancje na inny serwer. Potem zatrzymaj kontenery na workerze i usuń go z panelu.
