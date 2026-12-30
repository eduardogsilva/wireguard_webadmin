---
title: Erste Schritte
description: Eine Instanz erstellen, einen Peer hinzufügen und ein Gerät verbinden.
weight: 30
source_hash: 2c185d1f8b91
---

# Erste Schritte

Diese Anleitung führt Sie vom leeren Panel zum verbundenen Telefon oder Laptop.

## 1. Eine Instanz erstellen {#1-create-an-instance}

1. Gehen Sie zu **WireGuard** und klicken Sie auf **Instanz erstellen**.
2. Prüfen Sie **Öffentliche Adresse**. Mit dieser Adresse verbinden sich die Clients, sie muss also eine Domain oder IP-Adresse sein, die aus dem Internet erreichbar ist, zum Beispiel `vpn.example.com`.
3. Übernehmen Sie ansonsten die vorgeschlagenen Werte. Sie erhalten den Port `51820` und das Netzwerk `10.188.0.0/24`, mit dem Server unter `10.188.0.1`.
4. Speichern Sie und klicken Sie dann im Hinweis oben auf **Aktualisieren und Dienst neu starten**.

Die Instanz erscheint nun auf der Seite **Status**.

## 2. Einen Peer hinzufügen {#2-add-a-peer}

1. Gehen Sie zu **Peers** und klicken Sie auf **Peer erstellen**.
2. Der Peer wird sofort erstellt, mit Schlüsseln und der nächsten freien Adresse. Geben Sie ihm einen Namen, den Sie wiedererkennen, zum Beispiel *Marias Telefon*.

## 3. Das Gerät verbinden {#3-connect-the-device}

Installieren Sie die [WireGuard-App](https://www.wireguard.com/install/) auf dem Gerät und öffnen Sie dann den Peer im Panel:

- **Auf einem Telefon** zeigen Sie den QR-Code an und scannen ihn mit der WireGuard-App.
- **Auf einem Computer** laden Sie die Konfigurationsdatei herunter und importieren sie in die App.

Schalten Sie den Tunnel ein. Nach wenigen Sekunden zeigt die Peer-Liste einen aktuellen **Letzter Handshake**.

> [!NOTE]
> Die Konfigurationsdatei enthält den privaten Schlüssel des Geräts. Wer sie hat, kann sich als dieses Gerät verbinden. Geben Sie sie daher auf einem sicheren Weg weiter oder verwenden Sie eine [VPN-Einladung](../access/vpn-invite.md).

## 4. Die Verbindung prüfen {#4-check-the-connection}

Öffnen Sie bei eingeschaltetem Tunnel eine beliebige Website. Standardmäßig läuft der gesamte Datenverkehr des Geräts durch das VPN und geht über Ihren Server ins Internet, und der integrierte DNS-Dienst beantwortet die DNS-Anfragen.

Wenn die Verbindung steht, aber keine Seiten geladen werden, siehe [Fehlerbehebung](../troubleshooting/common-problems.md#the-client-connects-but-has-no-internet-access).

## Wie geht es weiter? {#what-next}

- Schicken Sie mit [Routenvorlagen](../vpn/routing-templates.md) nur einen Teil des Datenverkehrs durch das VPN.
- Blockieren Sie Werbung und Malware mit [DNS-Filterlisten](../network/dns.md#filter-lists).
- Lassen Sie Benutzer ihren Zugang über das [VPN Portal](../access/vpn-portal.md) selbst verwalten.
- Richten Sie [Backups](upgrade-and-backup.md#back-up) ein.
