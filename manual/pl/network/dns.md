---
title: DNS
description: Odpowiadaj na zapytania DNS klientów VPN, nadawaj nazwy wewnętrznym hostom i blokuj niechciane domeny.
weight: 10
source_hash: 06213060a1cb
---

# DNS

Wbudowana usługa DNS odpowiada na zapytania klientów VPN. Może nadawać nazwy Twoim wewnętrznym hostom i blokować niechciane domeny, a całą resztę przekazuje do wybranych przez Ciebie serwerów DNS.

## Jak skierować na nią klientów {#make-clients-use-it}

W [instancji](../vpn/instances.md) ustaw **Główny DNS** na wewnętrzny adres instancji, na przykład `10.188.0.1`. Nowe instancje mają tak od razu. Klienci skonfigurowani z innym serwerem DNS potrzebują konfiguracji ponownie.

> [!NOTE]
> Jeśli ustawisz też publiczny **Zapasowy DNS**, klienci mogą w każdej chwili pytać jego i pomijać Twoje wewnętrzne nazwy oraz filtry. Jeśli na nich polegasz, pozostaw to pole puste.

## Serwery nadrzędne {#upstream-servers}

**Główny DNS** i **Zapasowy DNS** w ustawieniach DNS to serwery, które odpowiadają na wszystko, czego tu nie zdefiniowano. Wartości domyślne to `1.1.1.1` i `1.0.0.1`. Mogą je zmieniać tylko administratorzy.

## Hosty statyczne {#static-hosts}

Dodaj nazwę hosta i adres IP, na który ma wskazywać:

| Nazwa hosta | Obejmuje |
|---|---|
| `intranet.example.com` | Tylko tę nazwę |
| `*.example.com` | `example.com` i wszystkie jej subdomeny |

Nazwy muszą mieć co najmniej dwie części, więc samo `intranet` nie jest akceptowane. Aby można było wpisywać tylko pierwszą część, ustaw **Domeny wyszukiwania DNS** w instancji.

## Listy filtrów {#filter-lists}

Listy filtrów blokują domeny, na przykład te z reklamami i złośliwym oprogramowaniem. W zestawie jest kilka znanych list, wszystkie wyłączone.

1. Zaktualizuj listę, aby ją pobrać.
2. Włącz ją.

Możesz dodać własną listę, podając jej adres URL. Obsługiwane są listy w formatach *hosts* i *dnsmasq*. Listy nie aktualizują się same, więc rób to od czasu do czasu.

Jeśli po włączeniu listy jakaś strona przestanie działać, wyłącz listę, aby potwierdzić przyczynę.

## Stosowanie zmian {#apply-changes}

Zmiany hostów statycznych i list są stosowane po zapisaniu. Jeśli widzisz powiadomienie o oczekujących zmianach, kliknij **Zastosuj**. Urządzenia i przeglądarki przez pewien czas pamiętają odpowiedzi DNS, więc zmiana może być widoczna na kliencie dopiero po kilku minutach.
