---
title: Externe servers als peers
description: Verbind deze server met een andere WireGuard-server.
weight: 30
source_hash: 98d46fbee96e
---

# Externe servers als peers

Normaal verbinden peers met jouw server. Heeft een peer een **Endpoint**, dan legt jouw server de verbinding. Gebruik dit om te verbinden met de router van een kantoor, een cloudnetwerk of een andere WireGuard-server.

## Eenmalig instellen {#set-it-up}

1. Maak een peer in de instantie die de verbinding gaat leggen.
2. Open **Sleutels** en vul de publieke sleutel van de externe server in. De pre-shared key is optioneel en moet aan beide kanten gelijk zijn.
3. Open **Endpoint** en vul het adres van de externe server in, zoals `office.example.com:51820`. Zet IPv6-adressen tussen vierkante haken: `[2001:db8::1]:51820`.
4. Stel als hoofdadres van de peer het adres in dat de externe server binnen de tunnel heeft. Het mag buiten het netwerk van je instantie liggen.
5. Voeg de netwerken die je erachter wilt bereiken toe als Allowed IPs aan de serverkant, bijvoorbeeld `192.168.50.0/24`.

Voeg op de externe server jouw instantie toe als peer: gebruik de publieke sleutel van de instantie en sta de netwerken van je VPN toe.

## Wat er anders is aan deze peers {#what-is-different-about-these-peers}

- Ze hebben geen configuratiebestand, QR-code of VPN-uitnodiging, omdat de externe server zijn eigen configuratie heeft.
- In een [spiegelcluster](../system/cluster.md) legt één server de verbinding. Kies die in **Verbonden server**, of laat het leeg voor de primaire server. Alleen peers die met diezelfde server verbonden zijn, kunnen de externe netwerken bereiken.

## Als er geen verbinding komt {#if-it-does-not-connect}

- Vergelijk de publieke sleutels. Elke kant heeft de publieke sleutel van de andere nodig.
- Controleer of de UDP-poort van de externe server openstaat voor internet.
- Controleer de routes aan de andere kant. Zonder route terug naar je VPN-netwerk komen antwoorden nooit aan.
- Controleer de [firewall](../network/firewall.md). Verkeer tussen twee instanties heeft **Instantie-naar-instantie toestaan** nodig, of een regel die het accepteert.
