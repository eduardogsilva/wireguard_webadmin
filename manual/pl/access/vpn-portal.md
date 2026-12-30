---
title: VPN Portal
description: Pozwól użytkownikom logować się i zarządzać własnym dostępem do VPN, w ramach ustalonych przez Ciebie reguł.
weight: 40
source_hash: 8179d594a2f7
---

# VPN Portal

W VPN Portal użytkownicy logują się na stronie WWW, dodają swoje urządzenia i sami aktywują dostęp do VPN. Dostęp trwa tyle, ile ustalisz, i kończy się automatycznie.

Reguły ustalasz w **profilu**: kto może go używać, jak długo, na ilu urządzeniach i do czego ma dostęp. Utwórz osobny profil dla każdej grupy o innych potrzebach, na przykład *Pracownicy* i *Podwykonawcy*.

| Poziom | Co może |
|---|---|
| **Tylko podgląd** | Przeglądać urządzenia i sesje |
| **Menedżer peerów** | Zatwierdzać, blokować i usuwać urządzenia oraz kończyć sesje |
| **Administrator** | Zarządzać profilami |

## Tworzenie profilu {#create-a-profile}

Najpierw utwórz co najmniej jedną [metodę uwierzytelniania](gatekeeper.md) w Gatekeeper.

1. Przejdź do **VPN Portal > Profile** i dodaj profil.
2. Na karcie **Profil** wpisz nazwę i **Adres strony**. Przy wartości `staff` użytkownicy otwierają `https://vpn.example.com/portal/staff/`.
3. Wybierz instancję i metody uwierzytelniania. Przy haśle lokalnym wybierz też dozwolone grupy.
4. Przejrzyj pozostałe karty i zapisz.
5. Otwórz stronę w prywatnym oknie przeglądarki i zaloguj się, aby ją przetestować.
6. Wyślij adres użytkownikom razem z [przewodnikiem użytkownika](vpn-portal-user-guide.md).

Nie ma publicznej listy profili, więc użytkownicy potrzebują pełnego adresu.

> [!NOTE]
> Jeśli panel jest chroniony przez App Gateway, dodaj publiczną trasę dla `/portal`. Zobacz [Ochrona samego panelu](app-gateway.md#protect-the-panel-itself).

## Ustawienia profilu {#profile-settings}

### Sesja {#session}

| Ustawienie | Opis |
|---|---|
| **Czas trwania sesji (godziny)** | Jak długo trwa dostęp, licząc od zalogowania użytkownika. Domyślnie 12 godzin. |
| **Profil harmonogramu** | Zezwala na dostęp tylko w dniach i godzinach ustawionych w sekcji [Harmonogram](../vpn/scheduler.md). Otwarte sesje kończą się razem z dozwolonym okresem. Zobacz [Użycie w VPN Portal](../vpn/scheduler.md#use-it-in-the-vpn-portal). |
| **Ważny od**, **Ważny do** | Daty, między którymi profil działa. |
| **Po zakończeniu sesji** | **Zawieszenie peera** zachowuje konfigurację, więc następnym razem użytkownik musi się tylko zalogować. **Usunięcie peera** wymaga nowej konfiguracji przy każdej sesji i usuwa także historię ruchu. |

Zawieszanie sprawdza się w większości zespołów. Usuwaj peera, gdy konfiguracja nie może być nigdy użyta dwukrotnie.

### Sieć {#network}

| Ustawienie | Opis |
|---|---|
| **Zarezerwowana sieć** | Zakres instancji używany tylko przez ten profil, na przykład `10.188.0.128/26`. |
| **Szablon routingu** | [Trasy](../vpn/routing-templates.md) dla urządzeń. Puste pole oznacza wartość domyślną instancji. |
| **Profil prędkości** | [Limity prędkości](../vpn/speed-profiles.md) dla urządzeń. Puste pole oznacza wartość domyślną instancji. |
| **Grupa peerów** | Dodaje urządzenia do [grupy peerów](../system/users.md#peer-groups), aby widzieli je użytkownicy panelu z ograniczonym dostępem. |

Zarezerwowana sieć to najprostszy sposób na reguły zapory dla całego profilu: użyj zakresu jako źródła. Zmiany tych ustawień dotyczą tylko nowych urządzeń.

> [!IMPORTANT]
> Trasy mówią urządzeniu tylko, co ma wysyłać przez VPN. Aby naprawdę ograniczyć, do czego użytkownicy mają dostęp, włącz **Wymuszaj zasadę tras** w szablonie routingu lub napisz reguły zapory.

### Urządzenia {#devices}

| Ustawienie | Opis |
|---|---|
| **Urządzenia na konto** | Ile urządzeń może mieć każda osoba. Domyślnie 1, a `0` oznacza brak limitu. |
| **Wymagaj zatwierdzenia pierwszego urządzenia** | Nikt się nie połączy, dopóki tego nie zatwierdzisz. |
| **Zezwalaj na prośby o kolejne urządzenia** | Osoby, które osiągną limit, mogą poprosić o kolejne urządzenie, które czeka na Twoje zatwierdzenie. |
| **Pokaż konfigurację tylko raz** | Usuwa klucz prywatny z serwera po otwarciu konfiguracji przez użytkownika. Jeśli ją zgubi, wygeneruje nową. |
| **Nie pozwalaj użytkownikom usuwać swoich urządzeń** | Tylko administratorzy mogą je usuwać. Przydatne, aby zachować historię ruchu. |
| **Usuwaj nieużywane urządzenia po (dniach)** | Liczone od końca ostatniej sesji. |

## Zatwierdzanie urządzeń {#approve-devices}

Urządzenia czekające na zatwierdzenie pojawiają się w sekcji **Prośby**, a menu pokazuje ich liczbę. Zatwierdź lub odrzuć każde z nich. Użytkownicy nie dostają powiadomienia: zobaczą wynik po powrocie na stronę.

## Zarządzanie urządzeniami {#manage-devices}

| Akcja | Wynik |
|---|---|
| **Zablokuj** | Natychmiast kończy dostęp. Urządzenie pozostaje na liście, a każde nowe urządzenie tej osoby wymaga zatwierdzenia. |
| **Odblokuj** | Pozwala tej osobie ponownie używać urządzenia. |
| **Usuń** | Usuwa urządzenie, jego konfigurację i historię ruchu. Osoba może je dodać ponownie. |

Aby uniemożliwić komuś korzystanie z VPN, wyłącz jego konto w [Gatekeeper](gatekeeper.md#temporary-access). Samo usunięcie urządzenia nie wystarczy, bo ta osoba mogłaby się zalogować i dodać je ponownie.

## Zarządzanie sesjami {#manage-sessions}

**Sesje** pokazuje trwające sesje i te z ostatnich 90 dni, wraz z powodem zakończenia każdej z nich. Zakończenie sesji odcina dostęp w ciągu kilku chwil, a osoba musi się ponownie zalogować, aby wrócić.

Sesje kończą się też same, gdy:

- osiągną limit czasu lub zamknie się okno harmonogramu;
- konto zostanie wyłączone, wygaśnie lub zniknie z dozwolonej listy albo grupy;
- zmieni się hasło lub sekret TOTP użytkownika;
- zmienią się metody uwierzytelniania profilu;
- profil zostanie wyłączony.

Te kontrole odbywają się co minutę.
