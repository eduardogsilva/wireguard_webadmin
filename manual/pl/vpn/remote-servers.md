---
title: Zdalne serwery jako peery
description: Połącz ten serwer z innym serwerem WireGuard.
weight: 30
source_hash: 98d46fbee96e
---

# Zdalne serwery jako peery

Zwykle to peery łączą się z Twoim serwerem. Gdy peer ma **Endpoint**, połączenie nawiązuje Twój serwer. W ten sposób połączysz się z routerem biura, siecią w chmurze lub innym serwerem WireGuard.

## Pierwsza konfiguracja {#set-it-up}

1. Utwórz peera w instancji, która będzie nawiązywać połączenie.
2. Otwórz **Klucze** i wpisz klucz publiczny zdalnego serwera. Klucz współdzielony jest opcjonalny i musi być taki sam po obu stronach.
3. Otwórz **Endpoint** i wpisz adres zdalnego serwera, na przykład `office.example.com:51820`. Adresy IPv6 podawaj w nawiasach kwadratowych: `[2001:db8::1]:51820`.
4. Jako adres główny peera ustaw adres zdalnego serwera w tunelu. Może być spoza sieci Twojej instancji.
5. Dodaj sieci, do których chcesz mieć przez niego dostęp, jako Allowed IPs po stronie serwera, na przykład `192.168.50.0/24`.

Na zdalnym serwerze dodaj swoją instancję jako peera: użyj klucza publicznego instancji i zezwól na sieci Twojego VPN.

## Czym różnią się te peery {#what-is-different-about-these-peers}

- Nie mają pliku konfiguracyjnego, kodu QR ani zaproszenia VPN, bo zdalny serwer ma własną konfigurację.
- W [klastrze lustrzanym](../system/cluster.md) połączenie nawiązuje jeden serwer. Wybierz go w polu **Połączony serwer** lub pozostaw puste dla serwera głównego. Do zdalnych sieci mają dostęp tylko peery połączone z tym samym serwerem.

## Jeśli połączenie nie działa {#if-it-does-not-connect}

- Porównaj klucze publiczne. Każda strona musi mieć klucz publiczny drugiej.
- Sprawdź, czy port UDP zdalnego serwera jest otwarty na internet.
- Sprawdź trasy po zdalnej stronie. Bez trasy powrotnej do Twojej sieci VPN odpowiedzi nigdy nie dotrą.
- Sprawdź [zaporę](../network/firewall.md). Ruch między dwiema instancjami wymaga **Zezwól na ruch między instancjami** lub reguły, która go akceptuje.
