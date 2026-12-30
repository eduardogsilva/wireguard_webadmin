---
title: App Gateway
description: Publikuj aplikacje WWW przez HTTPS i chroń je logowaniem.
weight: 20
source_hash: 3777b18db705
---

# App Gateway

App Gateway publikuje aplikacje WWW przez Twój serwer. Odwiedzający otwierają `https://wiki.example.com`, a serwer przekazuje żądanie do aplikacji, która może działać w Twojej sieci, za peerem lub w innym kontenerze. Możesz też wymagać wcześniejszego logowania, nawet jeśli sama aplikacja go nie ma.

Jest dostępny, gdy instalujesz z użyciem [pliku Compose zawierającego Caddy](../getting-started/installation.md). Zarządzają nim administratorzy, a użytkownicy od poziomu **Tylko podgląd** wzwyż mogą go przeglądać.

## Publikowanie aplikacji {#publish-an-application}

Ten przykład publikuje wiki działającą pod adresem `http://10.188.0.20:3000`.

1. **Skieruj domenę na serwer.** Utwórz rekord DNS dla `wiki.example.com`.
2. **Utwórz aplikację.** W **App Gateway** otwórz **Aplikacje** i dodaj aplikację. W polu **Upstream** wpisz `http://10.188.0.20:3000`.
3. **Dodaj host.** Na stronie aplikacji kliknij **Dodaj host**, wpisz `wiki.example.com` i wybierz typ [certyfikatu](#certificates).
4. **Wybierz, kto może ją otworzyć.** Utwórz [zasadę dostępu](#access-policies). Następnie na stronie aplikacji kliknij **Ustaw zasadę** i wybierz ją jako domyślną.

> [!IMPORTANT]
> Aplikacja bez domyślnej zasady odrzuca wszystkich odwiedzających. Jeśli zaraz po publikacji widzisz stronę z odmową dostępu, zwykle to jest przyczyną.

### Opcje upstreamu {#upstream-options}

| Opcja | Kiedy używać |
|---|---|
| **Zezwól na nieprawidłowy/samopodpisany certyfikat** | Aplikacja używa HTTPS z własnym certyfikatem. Typowe dla routerów i urządzeń NAS. |
| **Wysyłaj adres upstreamu jako Host** | Aplikacja wybiera stronę na podstawie nazwy, jak hosting współdzielony i usługi chmurowe. W innych przypadkach pozostaw wyłączone, aby aplikacja znała swój publiczny adres. |

Upstream to tylko adres z portem, bez ścieżki: `http://10.188.0.20:3000`, a nie `http://10.188.0.20:3000/wiki`.

## Zasady dostępu {#access-policies}

| Typ | Wynik |
|---|---|
| **Publiczna** | Każdy może ją otworzyć, bez logowania |
| **Chroniona** | Odwiedzający logują się wybranymi metodami z [Gatekeeper](gatekeeper.md) |
| **Odmowa** | Nikt nie może jej otworzyć |

Dla zasady chronionej wybierz metody uwierzytelniania, a przy haśle lokalnym także dozwolone grupy. Jedna zasada może chronić kilka aplikacji.

Jak ustawić czas trwania sesji, ograniczyć próby podania hasła, blokować skanery lub kogoś wylogować, opisuje strona [Bezpieczeństwo App Gateway](app-gateway-security.md).

## Trasy {#routes}

Tras używaj, aby zastosować inną zasadę do części aplikacji. Na przykład strona może być publiczna, a jej panel administracyjny może wymagać logowania:

| Trasa | Prefiks ścieżki | Zasada |
|---|---|---|
| Administracja | `/admin` | Chroniona |
| Cała reszta | *(zasada domyślna)* | Publiczna |

Obowiązuje najdłuższa pasująca ścieżka, więc `/admin/reports` ma pierwszeństwo przed `/admin` na stronach, które obejmuje. **Kolejność** zmienia tylko kolejność tras na liście. Ścieżka `/auth-gateway` jest zarezerwowana dla stron logowania.

## Certyfikaty {#certificates}

| Typ | Jak to działa |
|---|---|
| **Zaufany certyfikat (walidacja HTTP)** | Domena musi wskazywać na ten serwer, a port 80 lub 443 musi być otwarty na internet. Najprostsza opcja dla aplikacji publicznych. |
| **Zaufany certyfikat (walidacja DNS)** | Potwierdza rekordem DNS, że domena należy do Ciebie. Działa dla aplikacji wewnętrznych, niedostępnych z internetu. |
| **Certyfikat samopodpisany** | Działa wszędzie, ale przeglądarki pokazują ostrzeżenie. Jedyna opcja dla adresów IP. |

Dzięki opcji **Użyj certyfikatu samopodpisanego, jeśli nie można wystawić zaufanego certyfikatu** aplikacja pozostaje dostępna, z ostrzeżeniem przeglądarki, dopóki zaufany certyfikat nie będzie gotowy.

Jeśli weryfikacja się nie powiedzie, usuń przyczynę, zanim klikniesz **Ponów certyfikat**. Let's Encrypt dopuszcza tylko 5 nieudanych prób na godzinę dla każdej nazwy hosta.

### Konfiguracja weryfikacji DNS {#set-up-dns-validation}

Weryfikacja DNS obsługuje obecnie Cloudflare.

1. W Cloudflare utwórz token API z uprawnieniami **Zone / Zone / Read** i **Zone / DNS / Edit** dla swojej domeny.
2. W **App Gateway > Poświadczenia DNS** dodaj poświadczenia z tym tokenem.
3. Wybierz te poświadczenia w ustawieniach hosta.

Jeśli Twoja domena korzysta z innego dostawcy DNS, nadal możesz delegować weryfikację do domeny utrzymywanej w Cloudflare. Wypełnij pole **Domena delegowana** w poświadczeniach, na przykład `acme.example.net`. Następnie utwórz u swojego dostawcy ten rekord, jednorazowo dla każdego hosta:

```text
_acme-challenge.wiki.example.com  CNAME  wiki.example.com.acme.example.net
```

## Ochrona samego panelu {#protect-the-panel-itself}

Aplikacja **wireguard_webadmin** to panel. Istnieje domyślnie, a jej hosty pochodzą z `SERVER_ADDRESS` i `EXTRA_ALLOWED_HOSTS`. Zastosuj zasadę chronioną, aby wymagać logowania przez Gatekeeper, zanim ktokolwiek zobaczy stronę logowania panelu.

Z niektórych adresów panelu korzystają osoby lub systemy, które nie mogą przejść przez to logowanie. Pozostaw otwarte te, których używasz, dodając trasy z zasadą publiczną:

| Prefiks ścieżki | Potrzebne dla |
|---|---|
| `/portal` | [VPN Portal](vpn-portal.md) |
| `/invite` | [Zaproszenia VPN](vpn-invite.md) |
| `/api` | [API](../api/overview.md) i workery [klastra](../system/cluster.md) |

Wszystkie mają własne uwierzytelnianie. *Publiczna* oznacza tu tylko tyle, że App Gateway nie prosi o dodatkowe logowanie.

> [!TIP]
> Jeśli przez pomyłkę odetniesz sobie dostęp, możesz [usunąć zasadę z wiersza poleceń](../troubleshooting/recovery.md#the-app-gateway-blocks-the-panel).

## Stosowanie zmian {#apply-changes}

Zmiany są stosowane automatycznie. Jeśli automatyczne stosowanie jest wyłączone, strona pokazuje powiadomienie z przyciskiem **Eksportuj teraz**. Dopóki go nie klikniesz, brama używa poprzedniej konfiguracji.
