---
title: Dokumentation
description: WireGuard WebAdmin installieren, konfigurieren und nutzen.
weight: 1
source_hash: 5474fea380d8
---

# Dokumentation zu WireGuard WebAdmin

WireGuard WebAdmin ist eine selbst gehostete Weboberfläche für WireGuard. Sie verwaltet Ihre VPN-Server und deren Peers und ergänzt, was zu einem VPN meist dazugehört: Firewall, DNS, Datenverkehrsverlauf, Self-Service-Zugang für Benutzer und ein Gateway, das interne Anwendungen hinter einer Anmeldung veröffentlicht.

## Hier beginnen {#start-here}

1. [Überblick](getting-started/overview.md): was die einzelnen Teile tun und wie sie zusammenspielen.
2. [Installation](getting-started/installation.md): die Container in Betrieb nehmen.
3. [Erste Schritte](getting-started/first-steps.md): vom leeren Panel zum verbundenen Gerät.

## Finden, was Sie brauchen {#find-what-you-need}

| Ich möchte... | Lesen Sie |
|---|---|
| Ein Telefon oder einen Laptop zum VPN hinzufügen | [Peers](vpn/peers.md) |
| Jemandem die VPN-Konfiguration schicken | [VPN-Einladung](access/vpn-invite.md) |
| Benutzer sich anmelden und den VPN-Zugang selbst einrichten lassen | [VPN Portal](access/vpn-portal.md) |
| VPN-Zugang nur zu bestimmten Zeiten erlauben | [Zeitplaner](vpn/scheduler.md) |
| Eine interne Webanwendung hinter einer Anmeldung veröffentlichen | [App Gateway](access/app-gateway.md) |
| Die Benutzer von VPN Portal und App Gateway verwalten | [Gatekeeper](access/gatekeeper.md) |
| Mit Google, Microsoft oder einem anderen Anbieter anmelden | [Gatekeeper: OpenID Connect](access/gatekeeper.md#openid-connect) |
| Steuern, was Peers erreichen können | [Firewall](network/firewall.md) und [Routenvorlagen](vpn/routing-templates.md) |
| WireGuard auf mehreren Servern betreiben | [Cluster](system/cluster.md) |
| Automatisieren | [API-Überblick](api/overview.md) und [API-Referenz](api/reference.md) |
| Ein Problem beheben | [Fehlerbehebung](troubleshooting/common-problems.md) |

## Alle Seiten {#all-pages}

### Einstieg {#getting-started}

- [Überblick](getting-started/overview.md)
- [Installation](getting-started/installation.md)
- [Erste Schritte](getting-started/first-steps.md)
- [Umgebungsvariablen](getting-started/environment-variables.md)
- [Aktualisierung und Backup](getting-started/upgrade-and-backup.md)

### WireGuard

- [Instanzen](vpn/instances.md)
- [Peers](vpn/peers.md)
- [Entfernte Server als Peers](vpn/remote-servers.md)
- [Routenvorlagen](vpn/routing-templates.md)
- [Zeitplaner](vpn/scheduler.md)
- [Geschwindigkeitsprofile](vpn/speed-profiles.md)
- [Datenverkehrsverlauf](vpn/traffic-history.md)

### Zugang {#access}

- [Gatekeeper](access/gatekeeper.md)
- [App Gateway](access/app-gateway.md)
- [Sicherheit des App Gateway](access/app-gateway-security.md)
- [VPN Portal](access/vpn-portal.md)
- [Das VPN Portal nutzen](access/vpn-portal-user-guide.md)
- [VPN-Einladung](access/vpn-invite.md)

### Netzwerk {#network}

- [DNS](network/dns.md)
- [Firewall](network/firewall.md)

### System

- [Benutzer und Berechtigungen](system/users.md)
- [E-Mail](system/email.md)
- [Cluster](system/cluster.md)
- [Konsole](system/console.md)

### API

- [API-Überblick](api/overview.md)
- [API-Referenz](api/reference.md)

### Fehlerbehebung {#troubleshooting}

- [Häufige Probleme](troubleshooting/common-problems.md)
- [Zugang wiederherstellen](troubleshooting/recovery.md)
