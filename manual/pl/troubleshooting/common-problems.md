---
title: Typowe problemy
description: Przyczyny i rozwiązania najczęstszych problemów.
weight: 10
source_hash: ad62e41fecb1
---

# Typowe problemy

## Od czego zacząć {#where-to-look-first}

```bash
docker compose ps
docker compose logs --tail 100 wireguard-webadmin
```

Inne usługi, które warto sprawdzić, to `wireguard-webadmin-caddy` dla HTTPS i opublikowanych aplikacji, `wireguard-webadmin-auth-gateway` dla logowania, `wireguard-webadmin-dns` oraz `wireguard-webadmin-cron`.

## Panel {#the-panel}

### Błąd CSRF przy logowaniu {#csrf-error-when-signing-in}

`SERVER_ADDRESS` nie zgadza się z adresem w przeglądarce. Popraw go w pliku `.env` lub dodaj adres do `EXTRA_ALLOWED_HOSTS`, z portem, jeśli jest inny niż 443. Następnie uruchom `docker compose up -d`.

Jeśli używasz własnego reverse proxy, sprawdź, czy przekazuje oryginalny nagłówek `Host`.

### Przeglądarka ostrzega o certyfikacie {#the-browser-warns-about-the-certificate}

Zaufany certyfikat nie został wydany. Sprawdź, czy:

- domena wskazuje na ten serwer;
- port 80 lub 443 jest otwarty na internet;
- żaden inny program na serwerze nie używa tych portów.

Przyczynę znajdziesz w logu:

```bash
docker compose logs --tail 100 wireguard-webadmin-caddy
```

### "Please upgrade your docker compose file"

Kontenery są nowsze niż Twój plik Compose. Pobierz go ponownie, zgodnie z opisem w sekcji [Aktualizacja](../getting-started/upgrade-and-backup.md#upgrade).

### "Nie udało się zweryfikować przeglądarki" {#we-could-not-verify-your-browser}

Przed zalogowaniem przeglądarka rozwiązuje małe zadanie obliczeniowe, które spowalnia zgadywanie haseł. Odśwież stronę i spróbuj ponownie, z włączonym JavaScriptem i bez rozszerzeń blokujących skrypty pod tym adresem.

Jeśli to nie pomaga, otwórz szczegóły weryfikacji pod przyciskiem logowania i kliknij **Kopiuj szczegóły**. Dołącz je, gdy [zgłaszasz problem](https://github.com/eduardogsilva/wireguard_webadmin/issues). Tymczasem możesz [wyłączyć weryfikację](recovery.md#browser-verification-does-not-work).

## Połączenia WireGuard {#wireguard-connections}

### Klient się nie łączy {#the-client-does-not-connect}

Jeśli peer nigdy nie pokazuje handshake:

1. Sprawdź, czy port UDP instancji jest otwarty w zaporze serwera i w zaporze dostawcy chmury.
2. Sprawdź, czy port mieści się w zakresie opublikowanym w pliku Compose.
3. Sprawdź **Endpoint** w konfiguracji klienta. Musi to być publiczny adres Twojego serwera.
4. Sprawdź, czy peer nie jest zawieszony, poza swoim harmonogramem lub nie czeka na sesję VPN Portal.
5. Poszukaj powiadomienia **Wymagana aktualizacja**. Peer lub instancja mogły nie zostać jeszcze zastosowane.
6. Zainstaluj konfigurację ponownie, na wypadek gdyby zmieniły się klucze.

Niektóre sieci blokują UDP. Aby szybko to wykluczyć, spróbuj w innej sieci, na przykład przez dane komórkowe.

### Klient się łączy, ale nie ma internetu {#the-client-connects-but-has-no-internet-access}

1. Otwórz adres podany liczbowo, na przykład `https://1.1.1.1`. Jeśli się otwiera, problemem jest DNS: sprawdź serwery DNS instancji i [usługę DNS](../network/dns.md).
2. Jeśli się nie otwiera, sprawdź [zaporę](../network/firewall.md). Musi istnieć reguła masquerade oraz ta, która wpuszcza VPN do WAN, a **Interfejs WAN** musi być poprawny. **Przywróć domyślną zaporę** je przywraca, ale usuwa też Twoje własne reguły.
3. Sprawdź, czy trasy klienta obejmują internet. Przy własnych trasach przez VPN idą tylko podane sieci.

### Niektóre strony się otwierają, a inne zawieszają {#some-sites-open-and-others-do-not-load}

Zwykle to problem z MTU. Ustaw `WIREGUARD_MTU` na niższą wartość, na przykład `1380` lub `1280`, i [zainstaluj konfigurację ponownie](../getting-started/environment-variables.md#general) na kliencie.

### Dwa urządzenia ciągle się nawzajem rozłączają {#two-devices-keep-disconnecting-each-other}

Używają tej samej konfiguracji. Utwórz osobnego peera dla każdego urządzenia.

### Peer nie ma dostępu do sieci za innym peerem {#a-peer-cannot-reach-a-network-behind-another-peer}

Sprawdź po kolei:

1. Peer prowadzący do sieci ma ją w swoich Allowed IPs na serwerze.
2. Drugi peer ma do niej trasę i zainstalowaną aktualną konfigurację.
3. Urządzenie po drugiej stronie przekazuje ruch i wie, jak odpowiadać sieci VPN.
4. Nie blokuje jej żadna reguła zapory ani wymuszona zasada tras.

## Opublikowane aplikacje {#published-applications}

### Odmowa dostępu zaraz po publikacji {#access-denied-right-after-publishing}

Aplikacja nie ma domyślnej zasady. [Utwórz ją i wybierz](../access/app-gateway.md#access-policies).

### Błąd 502 {#502-error}

Serwer nie może połączyć się z aplikacją. Sprawdź adres upstreamu i użyj [konsoli](../system/console.md), aby wysłać do niego ping. Jeśli aplikacja używa HTTPS z własnym certyfikatem, włącz **Zezwól na nieprawidłowy/samopodpisany certyfikat**.

### Logowanie odrzuca wszystkich {#the-login-refuses-everyone}

Przy OIDC lub kodzie e-mail sprawdź, czy **Dozwolone e-maile i domeny** zawiera właściwe wpisy dla *tej* metody i czy są aktywne. Przy haśle lokalnym sprawdź, czy użytkownik należy do grupy dozwolonej przez zasadę.

### Dostawca zgłasza nieprawidłowy adres przekierowania {#the-provider-reports-an-invalid-redirect-address}

Zarejestruj u dostawcy dokładny adres, razem z `https://` i ścieżką. Każda opublikowana nazwa hosta potrzebuje własnego. Zobacz [OpenID Connect](../access/gatekeeper.md#openid-connect).

### Zbyt wiele nieudanych prób {#too-many-failed-attempts}

Adres został na pewien czas zablokowany. Administrator może go zwolnić w **App Gateway > Ograniczone adresy IP**.

## E-mail {#email}

### Kody lub zaproszenia nie docierają {#codes-or-invites-do-not-arrive}

Zobacz [Wiadomości nie są wysyłane](../system/email.md#messages-are-not-sent).

## Zgłaszanie problemu {#report-a-problem}

Otwórz zgłoszenie na [GitHub](https://github.com/eduardogsilva/wireguard_webadmin/issues), podając swoją wersję (widoczną w stopce panelu), czego się spodziewano i co się stało. Usuń klucze, tokeny i adresy z dołączanych logów.
