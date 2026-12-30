---
title: Entfernte Server als Peers
description: Diesen Server mit einem anderen WireGuard-Server verbinden.
weight: 30
source_hash: 98d46fbee96e
---

# Entfernte Server als Peers

Normalerweise verbinden sich Peers mit Ihrem Server. Hat ein Peer einen **Endpoint**, baut Ihr Server die Verbindung auf. So binden Sie den Router eines Büros, ein Cloud-Netzwerk oder einen anderen WireGuard-Server an.

## Ersteinrichtung {#set-it-up}

1. Erstellen Sie einen Peer in der Instanz, die die Verbindung aufbauen soll.
2. Öffnen Sie **Schlüssel** und tragen Sie den öffentlichen Schlüssel des entfernten Servers ein. Der Pre-Shared Key ist optional und muss auf beiden Seiten gleich sein.
3. Öffnen Sie **Endpoint** und tragen Sie die Adresse des entfernten Servers ein, zum Beispiel `office.example.com:51820`. IPv6-Adressen stehen in eckigen Klammern: `[2001:db8::1]:51820`.
4. Setzen Sie die Hauptadresse des Peers auf die Adresse, die der entfernte Server im Tunnel hat. Sie darf außerhalb des Netzwerks Ihrer Instanz liegen.
5. Fügen Sie die Netzwerke, die Sie darüber erreichen möchten, als erlaubte IPs auf der Serverseite hinzu, zum Beispiel `192.168.50.0/24`.

Fügen Sie auf dem entfernten Server Ihre Instanz als Peer hinzu: Verwenden Sie den öffentlichen Schlüssel der Instanz und erlauben Sie die Netzwerke Ihres VPN.

## Was bei diesen Peers anders ist {#what-is-different-about-these-peers}

- Sie haben keine Konfigurationsdatei, keinen QR-Code und keine VPN-Einladung, weil der entfernte Server seine eigene Konfiguration hat.
- In einem [Spiegel-Cluster](../system/cluster.md) baut ein einziger Server die Verbindung auf. Wählen Sie ihn unter **Verbundener Server** oder lassen Sie das Feld für den primären Server leer. Nur Peers, die mit demselben Server verbunden sind, erreichen die entfernten Netzwerke.

## Wenn keine Verbindung zustande kommt {#if-it-does-not-connect}

- Vergleichen Sie die öffentlichen Schlüssel. Jede Seite braucht den öffentlichen Schlüssel der anderen.
- Prüfen Sie, ob der UDP-Port des entfernten Servers aus dem Internet erreichbar ist.
- Prüfen Sie die Routen auf der entfernten Seite. Ohne Rückroute zu Ihrem VPN-Netzwerk kommen Antworten nie an.
- Prüfen Sie die [Firewall](../network/firewall.md). Datenverkehr zwischen zwei Instanzen braucht **Instanz‑zu‑Instanz zulassen** oder eine Regel, die ihn akzeptiert.
