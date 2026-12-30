---
title: Harmonogram
description: Zezwalaj na dostęp do VPN tylko w określone dni i godziny.
weight: 50
source_hash: 0f835d3093bb
---

# Harmonogram

Harmonogram określa, *kiedy* można korzystać z VPN. Tworzysz profil harmonogramu z dniami i godzinami, w których dostęp jest dozwolony, na przykład w godzinach pracy, i używasz go w dwóch miejscach:

| Gdzie używany | Co kontroluje |
|---|---|
| [Peer](peers.md#schedule-access) | Kiedy to urządzenie może się łączyć |
| [Profil VPN Portal](../access/vpn-portal.md#session) | Kiedy użytkownicy mogą rozpocząć sesję i kiedy kończą się otwarte sesje |

Ten sam harmonogram może obsługiwać dowolną liczbę peerów i profili portalu. Do zarządzania harmonogramami potrzebujesz poziomu **Menedżer peerów**.

## Tworzenie harmonogramu {#create-a-schedule}

1. Przejdź do **Harmonogram** i kliknij **Dodaj profil**.
2. Nadaj nazwę, na przykład *Godziny pracy*, i zapisz.
3. Otwórz profil ponownie i kliknij **Dodaj przedział** dla każdego okresu, w którym dostęp jest dozwolony.

Przedział ma dzień i godzinę początku oraz dzień i godzinę końca. Wykres na stronie pokazuje, jak wygląda cały tydzień.

### Zasady dotyczące przedziałów {#rules-for-intervals}

- Każdy przedział trwa co najmniej 10 minut.
- Przedziały nie mogą się nakładać i muszą być oddalone o co najmniej 10 minut.
- Godziny są podane w strefie czasowej serwera, ustawionej w [`TIMEZONE`](../getting-started/environment-variables.md#general), a nie użytkownika.

> [!NOTE]
> Harmonogram bez przedziałów nie ogranicza dostępu.

## Przykłady {#examples}

**Godziny pracy, od poniedziałku do piątku**

| Początek | Koniec |
|---|---|
| Poniedziałek 08:00 | Poniedziałek 18:00 |
| Wtorek 08:00 | Wtorek 18:00 |
| Środa 08:00 | Środa 18:00 |
| Czwartek 08:00 | Czwartek 18:00 |
| Piątek 08:00 | Piątek 18:00 |

**Nocne okno serwisowe przechodzące przez północ**

| Początek | Koniec |
|---|---|
| Poniedziałek 22:00 | Wtorek 04:00 |
| Środa 22:00 | Czwartek 04:00 |

**Cały weekend**

| Początek | Koniec |
|---|---|
| Piątek 18:00 | Poniedziałek 08:00 |

## Użycie z peerem {#use-it-on-a-peer}

Otwórz peera i wybierz profil w polu **Harmonogram peera**. Odtąd peer jest wyłączany na końcu każdego przedziału i włączany na początku następnego, zwykle w ciągu minuty. Jego strona pokazuje oba momenty w polach **Następne włączenie** i **Następne wyłączenie**.

> [!IMPORTANT]
> Harmonogram działa na peera, gdy przedział się zaczyna lub kończy, a nie w chwili wyboru. Jeśli w sobotę przypiszesz *Godziny pracy* włączonemu peerowi, będzie mógł się łączyć aż do poniedziałku o 18:00. Aby zablokować go od razu, [zawieś peera](peers.md#suspend-a-peer) i zaplanuj ponowną aktywację na początek następnego przedziału.

Zawieszony peer pozostaje wyłączony także w zaplanowanych godzinach, dopóki go ponownie nie aktywujesz.

## Użycie w VPN Portal {#use-it-in-the-vpn-portal}

Wybierz harmonogram w polu **Profil harmonogramu**, na karcie **Sesja** w [profilu portalu](../access/vpn-portal.md#session). Zaczyna działać w ciągu minuty:

- Poza dozwolonymi godzinami użytkownicy mogą zalogować się do portalu, ale nie mogą aktywować dostępu. Strona informuje, kiedy znów będzie dostępny.
- Otwarte sesje kończą się razem z przedziałem, nawet jeśli ich czas jeszcze nie minął. Na przykład przy sesjach trwających 12 godzin i harmonogramie *Godziny pracy* osoba, która zaloguje się o 14:00, zostanie rozłączona o 18:00.

W następnym przedziale użytkownicy mogą ponownie aktywować dostęp.

## Zmiana lub usunięcie harmonogramu {#change-or-remove-a-schedule}

Zmiany przedziałów dotyczą wszystkiego, co używa harmonogramu. VPN Portal uwzględnia je w ciągu minuty, a peery od najbliższego początku lub końca przedziału.

Aby przestać ograniczać peera, otwórz go i wyczyść profil w polu **Harmonogram peera**. Jeśli peer był wyłączony przez harmonogram, zostanie od razu włączony.

> [!WARNING]
> Odłącz harmonogram od peerów, *zanim* usuniesz go lub jego ostatni przedział. W przeciwnym razie peer, który jest w tym momencie wyłączony, może taki pozostać. **Pokaż peery** na stronie harmonogramu pokazuje peery, które go używają.

Nie można usunąć harmonogramu używanego przez profil VPN Portal. Najpierw usuń go z profilu.

## Harmonogram czy zawieszenie? {#schedule-or-suspension}

| Chcesz... | Użyj |
|---|---|
| Zezwalać na dostęp w tych samych godzinach co tydzień | Harmonogramu |
| Zablokować urządzenie teraz lub w określonym dniu | [Zawieszenia peera](peers.md#suspend-a-peer) |
| Dać dostęp do określonej daty | **Ważne do** w [Gatekeeper](../access/gatekeeper.md#temporary-access) lub zaplanowanego zawieszenia peera |

## Peer jest wyłączony, choć powinien być włączony {#a-peer-is-off-when-it-should-be-on}

1. Sprawdź, czy peer nie jest zawieszony.
2. Porównaj czas serwera z harmonogramem. Błędna wartość `TIMEZONE` przesuwa wszystkie przedziały.
3. Sprawdź, czy działa kontener `wireguard-webadmin-cron`. To on stosuje harmonogramy.
