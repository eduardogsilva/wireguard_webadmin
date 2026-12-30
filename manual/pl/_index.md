---
title: Dokumentacja
description: Zainstaluj, skonfiguruj i używaj WireGuard WebAdmin.
weight: 1
source_hash: 5474fea380d8
---

# Dokumentacja WireGuard WebAdmin

WireGuard WebAdmin to samodzielnie hostowany interfejs WWW dla WireGuard. Zarządza serwerami VPN i ich peerami oraz dodaje to, co zwykle towarzyszy sieci VPN: zaporę, DNS, historię ruchu, samoobsługowy dostęp dla użytkowników i bramę, która publikuje wewnętrzne aplikacje za stroną logowania.

## Zacznij tutaj {#start-here}

1. [Przegląd](getting-started/overview.md): do czego służą poszczególne części i jak ze sobą współpracują.
2. [Instalacja](getting-started/installation.md): uruchom kontenery.
3. [Pierwsze kroki](getting-started/first-steps.md): od pustego panelu do połączonego urządzenia.

## Znajdź to, czego potrzebujesz {#find-what-you-need}

| Chcę... | Przeczytaj |
|---|---|
| Dodać telefon lub laptop do VPN | [Peery](vpn/peers.md) |
| Wysłać komuś jego konfigurację VPN | [Zaproszenie VPN](access/vpn-invite.md) |
| Pozwolić użytkownikom logować się i samodzielnie uzyskiwać dostęp do VPN | [VPN Portal](access/vpn-portal.md) |
| Zezwalać na dostęp do VPN tylko w określonych godzinach | [Harmonogram](vpn/scheduler.md) |
| Opublikować wewnętrzną aplikację WWW za stroną logowania | [App Gateway](access/app-gateway.md) |
| Zarządzać użytkownikami VPN Portal i App Gateway | [Gatekeeper](access/gatekeeper.md) |
| Logować się przez Google, Microsoft lub innego dostawcę | [Gatekeeper: OpenID Connect](access/gatekeeper.md#openid-connect) |
| Kontrolować, do czego mają dostęp peery | [Zapora](network/firewall.md) i [Szablony routingu](vpn/routing-templates.md) |
| Uruchomić WireGuard na kilku serwerach | [Cluster](system/cluster.md) |
| Automatyzować | [Przegląd API](api/overview.md) i [Dokumentacja API](api/reference.md) |
| Rozwiązać problem | [Rozwiązywanie problemów](troubleshooting/common-problems.md) |

## Wszystkie strony {#all-pages}

### Na początek {#getting-started}

- [Przegląd](getting-started/overview.md)
- [Instalacja](getting-started/installation.md)
- [Pierwsze kroki](getting-started/first-steps.md)
- [Zmienne środowiskowe](getting-started/environment-variables.md)
- [Aktualizacja i kopia zapasowa](getting-started/upgrade-and-backup.md)

### WireGuard

- [Instancje](vpn/instances.md)
- [Peery](vpn/peers.md)
- [Zdalne serwery jako peery](vpn/remote-servers.md)
- [Szablony routingu](vpn/routing-templates.md)
- [Harmonogram](vpn/scheduler.md)
- [Profile prędkości](vpn/speed-profiles.md)
- [Historia ruchu](vpn/traffic-history.md)

### Dostęp {#access}

- [Gatekeeper](access/gatekeeper.md)
- [App Gateway](access/app-gateway.md)
- [Bezpieczeństwo App Gateway](access/app-gateway-security.md)
- [VPN Portal](access/vpn-portal.md)
- [Korzystanie z VPN Portal](access/vpn-portal-user-guide.md)
- [Zaproszenie VPN](access/vpn-invite.md)

### Sieć {#network}

- [DNS](network/dns.md)
- [Zapora](network/firewall.md)

### System

- [Użytkownicy i uprawnienia](system/users.md)
- [E-mail](system/email.md)
- [Cluster](system/cluster.md)
- [Konsola](system/console.md)

### API

- [Przegląd API](api/overview.md)
- [Dokumentacja API](api/reference.md)

### Rozwiązywanie problemów {#troubleshooting}

- [Typowe problemy](troubleshooting/common-problems.md)
- [Odzyskiwanie dostępu](troubleshooting/recovery.md)
