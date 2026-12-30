---
title: Peery
description: Dodawaj urządzenia, przekazuj ich konfigurację i kontroluj dostęp.
weight: 20
source_hash: 0a390d87d9f1
---

# Peery

Peer to urządzenie, które łączy się z instancją. Utwórz osobnego peera dla każdego urządzenia: jeśli dwa urządzenia mają tę samą konfigurację, ciągle się nawzajem rozłączają.

Aby tworzyć lub zmieniać peery, potrzebujesz poziomu **Menedżer peerów**. Użytkownicy **Tylko podgląd** mogą przeglądać peery i pobierać ich konfigurację, która zawiera klucze prywatne.

## Lista peerów {#the-peer-list}

**Peery** pokazuje peery jednej instancji naraz. Przy każdym widać ostatni handshake, przepustowość, sumy transferu i adresy. Możesz wyszukiwać, filtrować według stanu, przełączać siatkę i listę oraz przeciągać peery w wybrane miejsce.

Peer jest widoczny jako aktywny, dopóki jego ostatni handshake jest niedawny. WireGuard komunikuje się tylko wtedy, gdy jest ruch, więc połączone, ale bezczynne urządzenie może wyglądać na nieaktywne.

## Tworzenie peera {#create-a-peer}

Kliknij **Utwórz peera**. Peer dostaje klucze, klucz współdzielony i następny wolny adres, a także domyślny szablon routingu i profil prędkości instancji. Potem możesz go dostosować na jego stronie.

## Przekazanie konfiguracji na urządzenie {#send-the-configuration-to-the-device}

- Wyświetl **Kod QR** i zeskanuj go w aplikacji WireGuard.
- Pobierz **plik konfiguracyjny** i zaimportuj go.
- Utwórz [zaproszenie VPN](../access/vpn-invite.md), aby wysłać tymczasowy link.

> [!NOTE]
> Zmiany tras, DNS, kluczy lub adresu serwera nie trafiają na już skonfigurowane urządzenia. Zainstaluj na nich konfigurację ponownie.

## Zawieszanie peera {#suspend-a-peer}

Zawieszony peer nie może się połączyć, ale zachowuje całą resztę: klucze, adres i historię ruchu. W sekcji **Stan peera** możesz:

- zawiesić go lub ponownie aktywować od razu;
- zaplanować jedno i drugie na później, z co najmniej 10-minutowym wyprzedzeniem;
- zanotować powód.

Do dostępu powtarzającego się co tydzień użyj harmonogramu.

## Planowanie dostępu {#schedule-access}

Aby peer mógł łączyć się tylko w określone dni i godziny, utwórz harmonogram w sekcji [Harmonogram](scheduler.md) i wybierz go w polu **Harmonogram peera**. Strona peera pokaże wtedy, kiedy zostanie włączony i wyłączony.

Harmonogram zaczyna działać przy najbliższej zmianie, więc nie blokuje peera od razu. Zobacz [Użycie z peerem](scheduler.md#use-it-on-a-peer).

## Adresy i trasy {#addresses-and-routes}

Peer ma dwie listy sieci, z których każda służy do czegoś innego.

### Allowed IPs na serwerze {#allowed-ips-on-the-server}

Mówią serwerowi, które adresy należą do peera.

- **Priorytet 0** to własny adres peera w sieci instancji.
- **Priorytet 1 lub wyższy** oznacza sieci *za* peerem. Dodaj tu `192.168.50.0/24`, jeśli peer jest routerem biura, do którego mają mieć dostęp inne peery.

Sieć może być kierowana tylko do jednego peera instancji i tylko do jednej instancji.

### Trasy na kliencie {#routes-on-the-client}

Mówią urządzeniu, jaki ruch wysyłać przez VPN, i są zapisane w jego pliku konfiguracyjnym. Bez tras klient wysyła wszystko (`0.0.0.0/0`).

Jeśli wiele peerów potrzebuje tych samych tras, użyj [szablonu routingu](routing-templates.md). Szablon może też uniemożliwić peerom posiadanie własnych tras.

> [!TIP]
> Aby peery miały dostęp do sieci biura, peer biura ogłasza ją po stronie serwera, a pozostałe peery potrzebują do niej trasy po stronie klienta.

## Inne ustawienia {#other-settings}

| Ustawienie | Opis |
|---|---|
| **Persistent Keepalive** | Sekundy między pakietami, które podtrzymują połączenie przez NAT. Domyślna wartość 25 sprawdza się w większości sieci. |
| **Profil prędkości** | [Limity](speed-profiles.md) pobierania i wysyłania. |
| **Klucze** | Zastępuje klucze. Urządzenie potrzebuje nowej konfiguracji, a historia ruchu zostaje zachowana. |
| **Endpoint** | Sprawia, że ten serwer łączy się ze [zdalnym serwerem WireGuard](remote-servers.md). |

Jeśli usuniesz klucz prywatny peera, panel nie wygeneruje już dla niego pełnej konfiguracji. Klucz trzeba będzie dodać na kliencie ręcznie.

## Usuwanie peera {#delete-a-peer}

Usunięcie peera usuwa też jego historię ruchu. Jeśli może być potrzebna, zawieś peera.
