---
title: Eerste stappen
description: Maak een instantie, voeg een peer toe en verbind een apparaat.
weight: 30
source_hash: 2c185d1f8b91
---

# Eerste stappen

Deze handleiding brengt je van een leeg paneel naar een verbonden telefoon of laptop.

## 1. Maak een instantie {#1-create-an-instance}

1. Ga naar **WireGuard** en klik op **Instantie aanmaken**.
2. Controleer **Openbaar adres**. Met dit adres verbinden de clients, dus het moet een domein of IP-adres zijn dat vanaf internet bereikbaar is, zoals `vpn.example.com`.
3. Houd voor de rest de voorgestelde waarden aan. Je krijgt poort `51820` en het netwerk `10.188.0.0/24`, met de server op `10.188.0.1`.
4. Sla op en klik daarna op **Bijwerken en service herstarten** in de melding bovenaan.

De instantie staat nu op de pagina **Status**.

## 2. Voeg een peer toe {#2-add-a-peer}

1. Ga naar **Peers** en klik op **Peer aanmaken**.
2. De peer wordt meteen aangemaakt, met sleutels en het volgende vrije adres. Geef hem een naam die je herkent, zoals *Telefoon van Maria*.

## 3. Verbind het apparaat {#3-connect-the-device}

Installeer de [WireGuard-app](https://www.wireguard.com/install/) op het apparaat en open daarna de peer in het paneel:

- **Op een telefoon** toon je de QR-code en scan je die met de WireGuard-app.
- **Op een computer** download je het configuratiebestand en importeer je het in de app.

Zet de tunnel aan. Na een paar seconden toont de peerlijst een recente **Laatste handshake**.

> [!NOTE]
> Het configuratiebestand bevat de privésleutel van het apparaat. Wie het heeft, kan verbinden als dat apparaat, dus deel het via een veilig kanaal of gebruik een [VPN-uitnodiging](../access/vpn-invite.md).

## 4. Controleer de verbinding {#4-check-the-connection}

Open een willekeurige website terwijl de tunnel aanstaat. Standaard gaat al het verkeer van het apparaat door de VPN en via je server naar internet, en beantwoordt de ingebouwde DNS-dienst de DNS-verzoeken.

Is er verbinding maar openen pagina's niet, zie dan [Probleemoplossing](../troubleshooting/common-problems.md#the-client-connects-but-has-no-internet-access).

## Wat nu? {#what-next}

- Stuur met [Routeringssjablonen](../vpn/routing-templates.md) maar een deel van het verkeer door de VPN.
- Blokkeer advertenties en malware met [DNS-filterlijsten](../network/dns.md#filter-lists).
- Laat mensen hun eigen toegang beheren met het [VPN Portal](../access/vpn-portal.md).
- Stel [back-ups](upgrade-and-backup.md#back-up) in.
