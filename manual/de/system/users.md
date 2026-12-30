---
title: Benutzer und Berechtigungen
description: Zugang zum Panel vergeben, beschränkt auf das Nötige.
weight: 10
source_hash: 054cd61c4da6
---

# Benutzer und Berechtigungen

Diese Konten verwalten WireGuard WebAdmin selbst. Für Personen, die nur das VPN oder Ihre Anwendungen nutzen, erstellen Sie stattdessen Konten in [Gatekeeper](../access/gatekeeper.md).

Administratoren verwalten Benutzer unter **Benutzerverwaltung**.

## Benutzerstufen {#user-levels}

Jede Stufe umfasst die Berechtigungen der vorherigen.

| Stufe | Kommt hinzu |
|---|---|
| **Debug‑Analyst** | Status und Peer-Liste |
| **Nur Ansicht** | Details und Konfigurationen der Peers sowie Lesezugriff auf App Gateway, Gatekeeper und VPN Portal |
| **Peer‑Manager** | Peers, Zeitpläne und Geschwindigkeitsprofile erstellen und ändern, Geräte des VPN Portal verwalten |
| **WireGuard‑Manager** | Instanzen einsehen, DNS und Firewall verwalten |
| **Administrator** | Alles andere, darunter Instanzen, Benutzer, Anwendungen, der Cluster und API-Schlüssel |

> [!WARNING]
> Benutzer der Stufe **Nur Ansicht** können Peer-Konfigurationen herunterladen, die private Schlüssel enthalten. Verwenden Sie **Debug‑Analyst** für Personen, die nur den Status sehen sollen.

## Zusätzliche Berechtigungen {#additional-permissions}

| Berechtigung | Beschreibung |
|---|---|
| **Konsole** | Öffnet die [Konsole](console.md), die den Status des gesamten Servers zeigt. |
| **WireGuard neu laden**, **WireGuard neu starten** | Erlaubt die entsprechenden Schaltflächen auf der Statusseite und im Aktualisierungshinweis. |
| **Erweiterter Filter** | Für Benutzer, die auf Peer-Gruppen beschränkt sind: blendet andere Peers auch in den Statusdaten aus. |

## Peer-Gruppen {#peer-groups}

Standardmäßig sieht ein Benutzer alle Peers. So schränken Sie das ein:

1. Klicken Sie auf **Peer‑Gruppen auflisten** und dann auf **Peer‑Gruppe hinzufügen**.
2. Wählen Sie einzelne Peers aus, oder ganze Instanzen, um alle ihre Peers einzuschließen.
3. Wählen Sie die Gruppe beim Benutzer unter **Peer‑Gruppen** aus.

Ein Benutzer ohne ausgewählte Gruppen hat Zugriff auf alle Peers.

## Passwörter {#passwords}

Passwörter brauchen mindestens 8 Zeichen. Wenn Sie das Passwort eines Benutzers ändern, wird er überall abgemeldet.

Wenn Sie das Passwort des einzigen Administrators verlieren, [setzen Sie es über die Befehlszeile zurück](../troubleshooting/recovery.md#lost-administrator-password).
