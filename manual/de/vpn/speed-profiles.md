---
title: Geschwindigkeitsprofile
description: Die Download- und Upload-Geschwindigkeit der Peers begrenzen.
weight: 60
source_hash: 06481304e93f
---

# Geschwindigkeitsprofile

Ein Geschwindigkeitsprofil begrenzt, wie schnell ein Peer herunterladen und hochladen kann. Jeder Peer erhält das volle Limit; es wird nicht zwischen den Peers aufgeteilt, die das Profil verwenden.

## Ein Profil erstellen {#create-a-profile}

Gehen Sie zu **Geschwindigkeitsprofile** und klicken Sie auf **Profil hinzufügen**.

| Feld | Beschreibung |
|---|---|
| **Download (Mbit/s)** | Datenverkehr, der beim Peer ankommt. `0` bedeutet kein Limit. |
| **Upload (Mbit/s)** | Datenverkehr, den der Peer sendet. `0` bedeutet kein Limit. |
| **Download-Burst (MB)**, **Upload-Burst (MB)** | Daten, die mit voller Geschwindigkeit durchgehen, bevor das Limit greift. |

Legen Sie mindestens eines der beiden Limits fest.

Geschwindigkeiten sind in Mega*bit* pro Sekunde angegeben, Download-Programme zeigen dagegen meist Mega*byte*. Ein Limit von 10 Mbit/s erscheint als etwa 1,25 MB/s.

Mit einem Burst von 5 bis 10 MB laden Webseiten schnell, während sich lange Downloads trotzdem beim Limit einpendeln.

## Ein Profil anwenden {#apply-a-profile}

- **Auf einen Peer**: Öffnen Sie den Peer und bearbeiten Sie sein Geschwindigkeitslimit.
- **Auf neue Peers einer Instanz**: Wählen Sie es als **Standard-Geschwindigkeitsprofil** der [Instanz](instances.md) aus. Bestehende Peers ändern sich nicht.
- **Auf Benutzer des VPN Portal**: Wählen Sie es im [Profil](../access/vpn-portal.md) aus.

Peers ohne Profil haben kein Limit.
