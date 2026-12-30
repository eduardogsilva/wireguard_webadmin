---
title: E-mail
description: Podłącz serwer SMTP, aby wysyłać zaproszenia i kody logowania.
weight: 20
source_hash: 112a5c2588b3
---

# E-mail

WireGuard WebAdmin wysyła e-maile przez Twój własny serwer SMTP. Używa go do:

- [zaproszeń VPN](../access/vpn-invite.md) wysyłanych e-mailem;
- logowania metodą **Kod e-mail**, w App Gateway i VPN Portal.

## Pierwsza konfiguracja {#set-it-up}

Administratorzy znajdą te ustawienia w sekcji **E-mail**.

| Pole | Opis |
|---|---|
| **Host**, **Port** | Adres serwera SMTP. Port 587 jest typowy dla TLS, a 465 dla SSL. |
| **Szyfrowanie** | TLS, SSL lub brak. |
| **Nazwa użytkownika**, **Hasło** | Konto, które wysyła wiadomości. |
| **Adres nadawcy** | Nadawca widoczny dla odbiorców. Wielu dostawców wymaga, aby zgadzał się z kontem. |
| **Włączony** | Włącza wysyłanie e-maili. |

Aby przetestować ustawienia, wyślij sobie [zaproszenie VPN](../access/vpn-invite.md).

> [!IMPORTANT]
> Użyj osobnego konta tylko do tego celu, z hasłem aplikacji, jeśli dostawca je oferuje. Na potrzeby kodów e-mail App Gateway przechowuje kopię hasła, także na workerach klastra, które publikują aplikacje.

## Wiadomości nie są wysyłane {#messages-are-not-sent}

- Wielu dostawców chmury blokuje wychodzące porty SMTP, często 25, a czasem 465 i 587. Poproś o otwarcie portu lub użyj innego, który oferuje Twoja usługa e-mail, na przykład 2525.
- Jeśli połączenie działa, ale wiadomości nie docierają, sprawdź folder ze spamem oraz rekordy SPF i DKIM swojej domeny.
