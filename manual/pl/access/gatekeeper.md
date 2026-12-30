---
title: Gatekeeper
description: Określ, kto i w jaki sposób może logować się do Twoich aplikacji i VPN Portal.
weight: 10
source_hash: d17877532fa8
---

# Gatekeeper

Gatekeeper przechowuje konta i metody logowania używane przez [App Gateway](app-gateway.md) i [VPN Portal](vpn-portal.md). Skonfiguruj je tutaj raz, a potem wybieraj wszędzie tam, gdzie ich potrzebujesz.

Konta Gatekeeper nie dają dostępu do panelu. Konta panelu znajdziesz w sekcji [Zarządzanie użytkownikami](../system/users.md).

## Metody uwierzytelniania {#authentication-methods}

| Metoda | Jak logują się użytkownicy |
|---|---|
| **Hasło lokalne** | Nazwą użytkownika i hasłem utworzonymi w Gatekeeper |
| **Hasło jednorazowe (TOTP)** | Kodem z aplikacji uwierzytelniającej, zwykle jako drugi krok |
| **OpenID Connect (OIDC)** | Istniejącym kontem, na przykład Google lub Microsoft |
| **Kod e-mail** | 6-cyfrowym kodem wysłanym na ich adres e-mail |
| **Lista adresów IP** | Bez wpisywania czegokolwiek: dostęp zależy od adresu, z którego się łączą |

### Które metody można łączyć {#which-methods-can-be-combined}

Wszystko, co wybierzesz, jest wymagane. Hasło lokalne razem z TOTP oznacza, że trzeba podać hasło *i* kod.

Wybierz jeden sposób identyfikacji osoby (hasło lokalne, OIDC lub kod e-mail), a potem dodaj TOTP lub listę adresów IP, jeśli chcesz dodatkowej kontroli. Listy adresów IP działają tylko w App Gateway.

## Hasła lokalne {#local-passwords}

1. W sekcji **Metody uwierzytelniania** dodaj metodę typu **Hasło lokalne**. Wystarczy jedna.
2. W sekcji **Grupy** utwórz grupę, na przykład *Wsparcie*.
3. W sekcji **Użytkownicy** utwórz użytkowników i dodaj ich do grupy.
4. Wybierz metodę i grupę w zasadzie dostępu lub w profilu VPN Portal.

Użytkownicy bez grupy nigdzie się nie zalogują. Hasła muszą mieć co najmniej 8 znaków, w tym wielką literę, małą literę i cyfrę.

Adres e-mail użytkownika służy tylko do Twojej informacji. Nie pozwala logować się przez OIDC ani kodem e-mail.

## Kody z aplikacji uwierzytelniającej (TOTP) {#authenticator-codes-totp}

TOTP można używać na dwa sposoby:

- **Sekret dla każdego użytkownika**, ustawiony w jego danych. To lepszy wybór, bo możesz zmienić sekret jednej osoby bez wpływu na pozostałe.
- **Wspólny sekret**, ustawiony w metodzie uwierzytelniania. Służy wszystkim, którzy nie mają własnego, także osobom logującym się przez OIDC lub kodem e-mail.

Gdy ustawiasz sekret, wpisz kod z aplikacji uwierzytelniającej, aby potwierdzić, że działa.

## OpenID Connect

Musisz zarejestrować aplikację u swojego dostawcy, który poda Ci client ID i client secret.

1. U dostawcy utwórz *aplikację internetową* i dodaj potrzebne adresy przekierowania:

   | Używany przez | Adres przekierowania |
   |---|---|
   | App Gateway | `https://app.example.com/auth-gateway/login/oidc/callback`, po jednym dla każdej opublikowanej nazwy hosta |
   | VPN Portal | `https://vpn.example.com/portal/oidc/callback/`, pod adresem panelu |

2. W Gatekeeper dodaj metodę typu **OpenID Connect (OIDC)** z adresem issuera, client ID i client secret.
3. W sekcji **Dozwolone e-maile i domeny** dodaj osoby, które mogą się logować.

Dostawca odsyła przeglądarkę pod te adresy, więc musi mieć do nich dostęp tylko przeglądarka użytkownika. Nie muszą być otwarte na internet.

### Google

- Issuer: `https://accounts.google.com`
- W konsoli Google Cloud skonfiguruj ekran zgody i utwórz klienta OAuth typu *Aplikacja internetowa*.
- Dopóki aplikacja Google jest w trybie testowym, mogą się logować tylko podani tam użytkownicy testowi.

### Microsoft

- Issuer: `https://login.microsoftonline.com/<tenant-id>/v2.0`
- Użyj ID własnego tenanta. Wspólne adresy `common`, `organizations` i `consumers` nie są akceptowane, bo dopuszczają konta z dowolnej organizacji.

### Zezwalanie na każde konto dostawcy {#allow-any-account-of-the-provider}

Ta opcja pomija listę dozwolonych adresów e-mail. Używaj jej tylko z dostawcą, u którego wszystkie konta są Twoje, na przykład z serwerem Keycloak prowadzonym przez Twoją firmę. Nie jest dostępna dla Google, gdzie każdy może założyć konto.

## Kody e-mail {#email-codes}

Osoba wpisuje swój adres e-mail i otrzymuje kod ważny przez 10 minut. Nie trzeba pamiętać hasła, więc ta metoda jest wygodna dla gości.

Wymaga działających [ustawień e-mail](../system/email.md) i co najmniej jednego wpisu w **Dozwolone e-maile i domeny**. Strona logowania nie zdradza, czy adres jest dozwolony, więc osoby, do której nigdy nie dociera kod, może po prostu nie być na liście.

## Dozwolone adresy e-mail i domeny {#allowed-emails-and-domains}

OIDC i kod e-mail akceptują tylko adresy z tej listy. Pusta lista odrzuca wszystkich.

- **Adres e-mail** dopuszcza jedną osobę.
- **Domena** dopuszcza wszystkie swoje adresy. Subdomeny nie są uwzględnione: `example.com` nie obejmuje `sales.example.com`.
- Adres e-mail ma pierwszeństwo przed swoją domeną. Aby zablokować jedną osobę z dozwolonej domeny, dodaj jej adres e-mail i wyłącz go.

## Listy adresów IP {#ip-address-lists}

Każdy wpis zezwala na adres lub sieć albo ich odmawia, na przykład `203.0.113.0/24`. Gdy pasuje kilka wpisów, obowiązuje najbardziej szczegółowy, więc możesz zezwolić na sieć i odmówić jednemu z jej adresów. Adresy, które do niczego nie pasują, są odrzucane.

Jeśli serwer jest za siecią CDN lub innym proxy, może widzieć adres proxy zamiast adresu odwiedzającego. Sprawdź to, zanim zaczniesz polegać na liście adresów IP.

## Dostęp tymczasowy {#temporary-access}

Użytkownicy, adresy e-mail, domeny i adresy IP mają te same trzy ustawienia:

| Ustawienie | Opis |
|---|---|
| **Włączony** | Wyłącz, aby zawiesić dostęp bez usuwania wpisu. |
| **Ważne od** | Dostęp zaczyna się w tym momencie. Pozostaw puste, aby zaczął się od razu. |
| **Ważne do** | Dostęp kończy się w tym momencie. Pozostaw puste, aby nigdy nie wygasł. |

Lista pokazuje, czy każdy wpis jest aktywny, zaplanowany, wygasły czy wyłączony. Utrata dostępu kończy też otwarte sesje: App Gateway prosi o ponowne logowanie przy następnym żądaniu, a sesje VPN Portal kończą się w ciągu około minuty.

> [!WARNING]
> Adres IP z akcją **Odmowa** przestaje blokować, gdy jest wyłączony lub wygasł.
