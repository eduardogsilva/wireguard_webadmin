---
title: Peers
description: Geräte hinzufügen, ihre Konfiguration weitergeben und ihren Zugang steuern.
weight: 20
source_hash: 0a390d87d9f1
---

# Peers

Ein Peer ist ein Gerät, das sich mit einer Instanz verbindet. Erstellen Sie einen Peer pro Gerät: Teilen sich zwei Geräte eine Konfiguration, trennen sie sich ständig gegenseitig.

Sie benötigen die Stufe **Peer‑Manager**, um Peers zu erstellen oder zu ändern. Benutzer der Stufe **Nur Ansicht** können Peers sehen und ihre Konfiguration herunterladen, die private Schlüssel enthält.

## Die Peer-Liste {#the-peer-list}

**Peers** zeigt immer die Peers einer Instanz. Zu jedem sehen Sie den letzten Handshake, den Durchsatz, die übertragene Datenmenge und die Adressen. Sie können suchen, nach Status filtern, zwischen Raster und Liste wechseln und Peers in die gewünschte Reihenfolge ziehen.

Ein Peer gilt als aktiv, solange sein letzter Handshake nicht lange zurückliegt. WireGuard sendet nur, wenn es Datenverkehr gibt, deshalb kann ein verbundenes, aber ungenutztes Gerät inaktiv erscheinen.

## Einen Peer erstellen {#create-a-peer}

Klicken Sie auf **Peer erstellen**. Der Peer erhält Schlüssel, einen Pre-Shared Key und die nächste freie Adresse, dazu die Standard-Routenvorlage und das Standard-Geschwindigkeitsprofil der Instanz. Danach können Sie ihn auf seiner Seite anpassen.

## Die Konfiguration auf das Gerät bringen {#send-the-configuration-to-the-device}

- Zeigen Sie den **QR‑Code** an und scannen Sie ihn mit der WireGuard-App.
- Laden Sie die **Konfigurationsdatei** herunter und importieren Sie sie.
- Erstellen Sie eine [VPN-Einladung](../access/vpn-invite.md), um einen befristeten Link zu verschicken.

> [!NOTE]
> Änderungen an Routen, DNS, Schlüsseln oder der Adresse des Servers erreichen bereits eingerichtete Geräte nicht. Installieren Sie die Konfiguration dort neu.

## Einen Peer sperren {#suspend-a-peer}

Ein gesperrter Peer kann sich nicht verbinden, alles andere bleibt erhalten: Schlüssel, Adresse und Datenverkehrsverlauf. Unter **Peer-Status** können Sie:

- ihn jetzt sperren oder wieder aktivieren;
- eines von beidem für später planen, mindestens 10 Minuten im Voraus;
- einen Grund notieren.

Für Zugang, der sich jede Woche wiederholt, verwenden Sie stattdessen den Zeitplaner.

## Zugang zeitlich planen {#schedule-access}

Damit sich ein Peer nur an bestimmten Tagen und zu bestimmten Zeiten verbinden kann, erstellen Sie einen Zeitplan im [Zeitplaner](scheduler.md) und wählen Sie ihn unter **Peer-Zeitplan** aus. Die Seite des Peers zeigt dann, wann er aktiviert und deaktiviert wird.

Der Zeitplan greift ab seiner nächsten Änderung, er sperrt den Peer also nicht sofort. Siehe [Bei einem Peer verwenden](scheduler.md#use-it-on-a-peer).

## Adressen und Routen {#addresses-and-routes}

Ein Peer hat zwei Netzwerklisten mit unterschiedlichen Aufgaben.

### Erlaubte IPs auf dem Server {#allowed-ips-on-the-server}

Sie sagen dem Server, welche Adressen zum Peer gehören.

- **Priorität 0** ist die eigene Adresse des Peers im Netzwerk der Instanz.
- **Priorität 1 oder höher** steht für Netzwerke *hinter* dem Peer. Tragen Sie hier `192.168.50.0/24` ein, wenn der Peer der Router eines Büros ist, das andere Peers erreichen sollen.

Ein Netzwerk kann nur zu einem Peer innerhalb einer Instanz geleitet werden, und nur zu einer Instanz.

### Routen auf dem Client {#routes-on-the-client}

Sie sagen dem Gerät, welchen Datenverkehr es durch das VPN schicken soll, und stehen in seiner Konfigurationsdatei. Ohne Routen schickt der Client alles (`0.0.0.0/0`).

Brauchen viele Peers dieselben Routen, verwenden Sie eine [Routenvorlage](routing-templates.md). Eine Vorlage kann auch verhindern, dass Peers eigene Routen haben.

> [!TIP]
> Damit Peers das Netzwerk eines Büros erreichen, kündigt der Peer des Büros es auf der Serverseite an, und die anderen Peers brauchen auf der Clientseite eine Route dorthin.

## Weitere Einstellungen {#other-settings}

| Einstellung | Beschreibung |
|---|---|
| **Persistent Keepalive** | Sekunden zwischen den Paketen, die die Verbindung durch NAT offen halten. Der Standard von 25 passt für die meisten Netzwerke. |
| **Geschwindigkeitsprofil** | [Limits](speed-profiles.md) für Download und Upload. |
| **Schlüssel** | Ersetzt die Schlüssel. Das Gerät braucht die neue Konfiguration, der Datenverkehrsverlauf bleibt erhalten. |
| **Endpoint** | Lässt diesen Server die Verbindung zu einem [entfernten WireGuard-Server](remote-servers.md) aufbauen. |

Wenn Sie den privaten Schlüssel eines Peers entfernen, kann das Panel keine vollständige Konfiguration mehr für ihn erzeugen. Der Schlüssel muss dann am Client von Hand eingetragen werden.

## Einen Peer löschen {#delete-a-peer}

Mit dem Peer wird auch sein Datenverkehrsverlauf gelöscht. Wenn Sie ihn noch brauchen könnten, sperren Sie den Peer stattdessen.
