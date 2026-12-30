---
title: Przegląd API
description: Utwórz klucz, wyślij pierwsze żądanie i obsłuż odpowiedzi.
weight: 10
source_hash: 2b1319ad0f00
---

# Przegląd API

API pozwala innym systemom zarządzać peerami, zaproszeniami, rekordami DNS, kontami Gatekeeper i klastrem. Na przykład Twój system HR może utworzyć dostęp do VPN dla nowego pracownika i wyłączyć go po jego odejściu.

Ta strona omawia klucze, żądania i przykłady. Wszystkie endpointy z metodami, polami i odpowiedziami opisuje [Dokumentacja API](reference.md).

## Tworzenie klucza {#create-a-key}

Administratorzy tworzą klucze w sekcji **Klucze API**.

| Ustawienie | Opis |
|---|---|
| **Dozwolone instancje** | Instancje, którymi klucz może zarządzać. Jeśli nie wybierzesz żadnej, może zarządzać wszystkimi. |
| **Zarządzaj klastrem** | Zezwala na endpointy klastra. |
| **Zarządzanie Gatekeeperem** | Zezwala na endpointy Gatekeeper. |
| **Włączony** | Wyłącz, aby zawiesić klucz. |

Utwórz osobny klucz dla każdego systemu, tylko z potrzebnymi uprawnieniami. Dzięki temu możesz unieważnić jeden bez wpływu na pozostałe.

> [!WARNING]
> Klucz może odczytywać klucze prywatne peerów, którymi zarządza. Przechowuj go tak jak hasło. Jeśli wycieknie, wygeneruj token ponownie: stary natychmiast przestaje działać.

## Wysyłanie żądania {#make-a-request}

Wyślij klucz w nagłówku `token`. Adres bazowy to `/api/v2/`, a ścieżki kończą się ukośnikiem.

```bash
curl -X POST https://vpn.example.com/api/v2/peer_list/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0"}'
```

Każda odpowiedź jest w formacie JSON i ma pole `status` o wartości `success` lub `error`. Błędy zawierają też `error_message`:

```json
{"status": "error", "error_message": "Invalid or missing WireGuard instance."}
```

| Kod | Znaczenie |
|---|---|
| `200` | Wykonano |
| `201` | Utworzono |
| `400` | W żądaniu czegoś brakuje lub coś jest nieprawidłowe |
| `403` | Klucz jest nieprawidłowy, wyłączony lub nie ma do tego uprawnień |
| `404` | Element nie istnieje |
| `405` | Endpoint nie przyjmuje tej metody |
| `500` | Nie udało się dokończyć zmiany na serwerze |

## Przykład: utworzenie peera i wysłanie zaproszenia {#example-create-a-peer-and-send-an-invite}

Utwórz peera:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

Odpowiedź zawiera `peer_uuid`. Użyj go, aby utworzyć i wysłać [zaproszenie](../access/vpn-invite.md):

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "PEER_UUID", "email": "maria@example.com"}'
```

Odpowiedź na drugie żądanie zawiera hasło zaproszenia. Przekaż je tej osobie innym kanałem.

## Przykład: tymczasowy dostęp do VPN Portal {#example-temporary-access-to-the-vpn-portal}

Pozwól adresowi e-mail logować się do określonej daty. Najpierw pobierz UUID metody uwierzytelniania:

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Następnie dodaj adres:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["METHOD_UUID"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Pozostałe możliwości opisuje [Dokumentacja API](reference.md#all-endpoints).

## Wiele zmian naraz {#many-changes-at-once}

Domyślnie każda zmiana peera lub rekordu DNS jest stosowana od razu. Gdy robisz ich wiele, wysyłaj `"skip_reload": true` we wszystkich oprócz ostatniej, aby interfejs przeładował się tylko raz.

## Jeśli panel jest chroniony przez App Gateway {#if-the-panel-is-protected-by-the-app-gateway}

Dodaj publiczną trasę dla `/api`, aby Twoje żądania nie trafiały na stronę logowania. Zobacz [Ochrona samego panelu](../access/app-gateway.md#protect-the-panel-itself).
