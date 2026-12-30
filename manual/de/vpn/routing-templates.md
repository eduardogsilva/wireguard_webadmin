---
title: Routenvorlagen
description: Dieselben Client-Routen für viele Peers verwenden und durchsetzen.
weight: 40
source_hash: 772971facc7f
---

# Routenvorlagen

Eine Routenvorlage legt fest, welchen Datenverkehr Clients durch das VPN schicken. Erstellen Sie sie einmal und wenden Sie sie auf beliebig viele Peers einer Instanz an.

Sie benötigen die Stufe **Administrator**, um Vorlagen zu verwalten. **Peer-Manager** können sie Peers zuweisen.

## Routentypen {#route-types}

| Typ | Clients schicken durch das VPN | Typische Verwendung |
|---|---|---|
| **Standard‑Route** | Den gesamten Datenverkehr (`0.0.0.0/0`) | Geräte in öffentlichen WLANs schützen |
| **Routen von Peers auf derselben Schnittstelle** | Datenverkehr zu Netzwerken, die Peers derselben Instanz ankündigen | Andere Büros erreichen |
| **Routen von allen Peers** | Datenverkehr zu Netzwerken, die Peers aller Instanzen ankündigen | Mehrere Instanzen, die zusammenarbeiten |
| **Benutzerdefinierte Routen** | Datenverkehr zu den Netzwerken, die Sie auflisten | Zugriff auf bestimmte Systeme geben |

Geben Sie eigene Routen zeilenweise als Netzwerkadressen in CIDR-Notation ein: `192.168.50.0/24`, nicht `192.168.50.10/24`. Für den gesamten Datenverkehr verwenden Sie **Standard‑Route** statt `0.0.0.0/0`.

## Optionen {#options}

- **Standardvorlage**: wird neuen Peers der Instanz zugewiesen. Jede Instanz kann eine haben.
- **Benutzerdefinierte Routen für Peers erlauben**: Einzelne Peers dürfen zusätzlich zu denen der Vorlage eigene Routen haben.
- **Routenrichtlinie erzwingen**: sperrt Datenverkehr zu jedem Netzwerk außerhalb der Routen. Siehe unten.

## Routen durchsetzen {#enforce-the-routes}

Routen in der Konfiguration des Clients sind nur Anweisungen an den Client. Jeder kann die Datei bearbeiten und ein weiteres Netzwerk eintragen. Kommt es auf die Einschränkung an, schalten Sie **Routenrichtlinie erzwingen** ein: Die Firewall des Servers lehnt dann alles außerhalb der Routen des Peers ab.

Sie können dies für eine Vorlage oder für die ganze Instanz aktivieren. DNS-Anfragen an das VPN funktionieren weiter, und Peers mit einer Standardroute werden nicht eingeschränkt.

## Nach der Änderung einer Vorlage {#after-changing-a-template}

Durchgesetzte Regeln ändern sich auf dem Server sofort, aber Geräte behalten die Routen der Konfiguration, die sie schon haben. Installieren Sie die Konfiguration auf den Clients neu, die die neuen Routen brauchen.
