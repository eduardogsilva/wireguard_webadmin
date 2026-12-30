---
title: Zapora
description: Kontroluj ruch między peerami, instancjami, Twoją siecią i internetem.
weight: 20
source_hash: a49c49934916
---

# Zapora

Zapora kontroluje ruch przechodzący przez serwer: między peerami, między instancjami oraz z VPN do Twojej sieci i internetu. Nie chroni samego serwera. Do tego użyj zapory hosta lub dostawcy chmury.

Potrzebujesz poziomu **Menedżer WireGuard**.

## Co jest domyślnie dozwolone {#what-is-allowed-by-default}

- Peery mają dostęp do internetu przez serwer.
- Peery nie mają dostępu do sieci prywatnych (`10.0.0.0/8`, `172.16.0.0/12` i `192.168.0.0/16`) przez zewnętrzny interfejs serwera.
- Cała reszta zależy od ustawień w **Zasada domyślna**.

Aby peery miały dostęp do sieci lokalnej samego serwera, dodaj dla niej regułę **accept** z kolejnością `0`, tak by znalazła się przed regułami odrzucającymi sieci prywatne.

## Zasada domyślna {#default-policy}

| Ustawienie | Opis |
|---|---|
| **Domyślna polityka przekazywania** | Co dzieje się z ruchem, do którego nie pasuje żadna reguła. |
| **Zezwól na ruch między peerami** | Pozwala peerom tej samej instancji komunikować się ze sobą. |
| **Zezwól na ruch między instancjami** | Pozwala peerom różnych instancji komunikować się ze sobą. |
| **Interfejs WAN** | Interfejs prowadzący do internetu. W kontenerze to zwykle `eth0`. |

**Przywróć domyślną zaporę** na tej samej stronie zastępuje Twoje reguły oryginalnymi.

## Reguły {#rules}

Są dwie grupy reguł:

- **FORWARD** decyduje, czy ruch przechodzi. Akcje: accept, reject lub drop.
- **POSTROUTING** odpowiada za translację adresów (NAT) dla wychodzącego ruchu. Masquerade sprawia, że ruch wygląda, jakby pochodził z serwera.

*Reject* informuje nadawcę o odmowie połączenia, a *drop* odrzuca je po cichu. Reject ułatwia diagnozowanie, bo klienci od razu dostają błąd, zamiast czekać.

### Tworzenie reguły {#create-a-rule}

| Pole | Opis |
|---|---|
| **Interfejs wejściowy**, **Interfejs wyjściowy** | Skąd pochodzi ruch i dokąd zmierza. `wg+` oznacza dowolny interfejs WireGuard. |
| **Źródłowy IP**, **Docelowy IP** | Adres lub sieć. |
| **Peer źródłowy**, **Peer docelowy** | Co najmniej jeden peer. Reguła uwzględnia zmiany jego adresu. |
| **Uwzględnij sieci peera źródłowego**, **Uwzględnij sieci peera docelowego** | Obejmuje sieci ogłaszane przez te peery. |
| **Nie źródło**, **Nie cel** | Pasuje do wszystkiego oprócz tego, co wybrano. |
| **Protokół**, **Port docelowy** | Port, na przykład `443`, lub zakres, na przykład `8000:8080`. |
| **Akcja reguły** | Co zrobić z ruchem. |
| **Kolejność sortowania** | Reguły są sprawdzane od najniższego do najwyższego numeru. Decyduje pierwsza pasująca. |

Stany połączenia możesz pozostawić puste. Odpowiedzi na już zaakceptowane połączenia są zawsze dozwolone.

### Przykład: dostęp podwykonawców do jednego serwera {#example-give-contractors-access-to-one-server}

Załóżmy, że podwykonawcy używają sieci `10.188.1.0/24` i powinni mieć dostęp tylko do serwera WWW `192.168.50.10`, za peerem biura:

1. Zaakceptuj: źródło `10.188.1.0/24`, cel `192.168.50.10/32`, TCP, port `443`, kolejność `5`.
2. Odrzuć: źródło `10.188.1.0/24`, kolejność `6`.

Obie muszą znaleźć się przed oryginalną regułą, która wpuszcza VPN do internetu i ma kolejność 10.

Ułatwia to [profil VPN Portal](../access/vpn-portal.md) z zarezerwowaną siecią, bo wszystkie jego urządzenia mają wspólny zakres.

### Kolejność sprawdzania {#order-of-evaluation}

1. Nawiązane połączenia
2. Zapytania DNS do VPN
3. [Wymuszone zasady tras](../vpn/routing-templates.md#enforce-the-routes)
4. Przekierowanie portów i Twoje reguły
5. Ustawienia między peerami i między instancjami
6. Domyślna zasada przekazywania

Reguła accept nie otworzy więc sieci zablokowanej przez wymuszoną zasadę tras. Aby zobaczyć reguły generowane przez panel, włącz na liście wyświetlanie reguł automatycznych.

## Stosowanie zmian {#apply-changes}

Zmiany w zaporze nie są stosowane przy zapisie. Gdy skończysz, kliknij **Zaktualizuj i zrestartuj usługę** w powiadomieniu **Wymagana aktualizacja**. Opcja *przeładowania* tu nie wystarczy: reguły są wczytywane przy uruchamianiu interfejsów. Połączeni klienci zostaną na chwilę rozłączeni.

## Przekierowanie portów {#port-forwarding}

Przekierowanie portów udostępnia w internecie usługę działającą za VPN, przez port Twojego serwera.

| Pole | Opis |
|---|---|
| **Protokół**, **Port** | Port na Twoim serwerze. |
| **Peer** | Peer, na którym działa usługa. |
| **Adres IP**, **Instancja WireGuard** | Użyj zamiast peera dla urządzenia, które znajduje się za nim. |
| **Przekierowanie portu** | Port w miejscu docelowym, jeśli jest inny. |
| **Dodaj regułę przekazywania (zezwól)** | Akceptuje ruch w zaporze. Pozostaw włączone, chyba że piszesz własną regułę. |
| **Maskuj źródło** | Sprawia, że połączenia wyglądają, jakby pochodziły z serwera. Używaj tylko wtedy, gdy cel nie może odpowiadać przez VPN, bo ukrywa to prawdziwy adres odwiedzających. |

Port musi być też opublikowany w pliku Compose. Porty TCP od 8080 do 8089 już są. Nie można użyć portu TCP 8000 ani portów UDP Twoich instancji.

> [!TIP]
> Dla aplikacji WWW lepszy będzie [App Gateway](../access/app-gateway.md). Dodaje HTTPS i może wymagać logowania.
