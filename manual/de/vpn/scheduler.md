---
title: Zeitplaner
description: VPN-Zugang nur an bestimmten Tagen und zu bestimmten Zeiten erlauben.
weight: 50
source_hash: 0f835d3093bb
---

# Zeitplaner

Der Zeitplaner steuert, *wann* Benutzer das VPN nutzen können. Sie erstellen ein Zeitplanprofil mit den Tagen und Uhrzeiten, zu denen der Zugang erlaubt ist, etwa den Bürozeiten, und verwenden es an zwei Stellen:

| Verwendet in | Was es steuert |
|---|---|
| Einem [Peer](peers.md#schedule-access) | Wann sich dieses Gerät verbinden kann |
| Einem [Profil des VPN Portal](../access/vpn-portal.md#session) | Wann Benutzer eine Sitzung starten können und wann offene Sitzungen enden |

Derselbe Zeitplan kann für beliebig viele Peers und Portal-Profile gelten. Sie benötigen die Stufe **Peer‑Manager**, um Zeitpläne zu verwalten.

## Einen Zeitplan erstellen {#create-a-schedule}

1. Gehen Sie zu **Zeitplaner** und klicken Sie auf **Profil hinzufügen**.
2. Vergeben Sie einen Namen, zum Beispiel *Bürozeiten*, und speichern Sie.
3. Öffnen Sie das Profil erneut und klicken Sie für jeden Zeitraum, in dem der Zugang erlaubt ist, auf **Intervall hinzufügen**.

Ein Intervall hat einen Tag und eine Uhrzeit für Beginn und Ende. Das Diagramm auf der Seite zeigt die daraus entstehende Woche.

### Regeln für Intervalle {#rules-for-intervals}

- Jedes Intervall dauert mindestens 10 Minuten.
- Intervalle dürfen sich nicht überschneiden und brauchen mindestens 10 Minuten Abstand.
- Die Uhrzeiten richten sich nach der in [`TIMEZONE`](../getting-started/environment-variables.md#general) festgelegten Zeitzone des Servers, nicht nach der des Benutzers.

> [!NOTE]
> Ein Zeitplan ohne Intervalle schränkt den Zugang nicht ein.

## Beispiele {#examples}

**Bürozeiten, Montag bis Freitag**

| Beginn | Ende |
|---|---|
| Montag 08:00 | Montag 18:00 |
| Dienstag 08:00 | Dienstag 18:00 |
| Mittwoch 08:00 | Mittwoch 18:00 |
| Donnerstag 08:00 | Donnerstag 18:00 |
| Freitag 08:00 | Freitag 18:00 |

**Nächtliches Wartungsfenster über Mitternacht**

| Beginn | Ende |
|---|---|
| Montag 22:00 | Dienstag 04:00 |
| Mittwoch 22:00 | Donnerstag 04:00 |

**Das ganze Wochenende**

| Beginn | Ende |
|---|---|
| Freitag 18:00 | Montag 08:00 |

## Bei einem Peer verwenden {#use-it-on-a-peer}

Öffnen Sie den Peer und wählen Sie das Profil unter **Peer-Zeitplan** aus. Von da an wird der Peer am Ende jedes Intervalls deaktiviert und zu Beginn des nächsten aktiviert, meist innerhalb einer Minute. Seine Seite zeigt beide Zeitpunkte unter **Nächste Aktivierung** und **Nächste Deaktivierung**.

> [!IMPORTANT]
> Ein Zeitplan wirkt auf einen Peer, wenn ein Intervall beginnt oder endet, nicht wenn Sie ihn auswählen. Weisen Sie einem aktivierten Peer am Samstag *Bürozeiten* zu, kann er sich noch bis Montag um 18:00 verbinden. Um ihn sofort zu sperren, [sperren Sie den Peer](peers.md#suspend-a-peer) und planen Sie die Reaktivierung für den Beginn des nächsten Intervalls.

Ein gesperrter Peer bleibt auch während seiner geplanten Zeiten aus, bis Sie ihn wieder aktivieren.

## Im VPN Portal verwenden {#use-it-in-the-vpn-portal}

Wählen Sie den Zeitplan unter **Zeitplanprofil** aus, im Tab **Sitzung** des [Portal-Profils](../access/vpn-portal.md#session). Er greift innerhalb einer Minute:

- Außerhalb der erlaubten Zeiten können sich Benutzer im Portal anmelden, aber den Zugang nicht aktivieren. Die Seite zeigt, wann er wieder verfügbar ist.
- Offene Sitzungen enden mit dem Intervall, auch wenn ihre Dauer noch nicht erreicht ist. Bei Sitzungen von 12 Stunden und *Bürozeiten* wird zum Beispiel jemand, der sich um 14:00 anmeldet, um 18:00 getrennt.

Im nächsten Intervall können Benutzer den Zugang wieder aktivieren.

## Einen Zeitplan ändern oder entfernen {#change-or-remove-a-schedule}

Änderungen an den Intervallen wirken auf alles, was den Zeitplan verwendet. Das VPN Portal folgt ihnen innerhalb einer Minute, Peers ab dem nächsten Beginn oder Ende eines Intervalls.

Um einen Peer nicht mehr einzuschränken, öffnen Sie ihn und leeren Sie das Profil unter **Peer-Zeitplan**. War der Peer durch den Zeitplan deaktiviert, wird er sofort aktiviert.

> [!WARNING]
> Entfernen Sie den Zeitplan von seinen Peers, *bevor* Sie ihn oder sein letztes Intervall löschen. Sonst kann ein Peer, der in diesem Moment deaktiviert ist, es bleiben. **Peers anzeigen** auf der Seite des Zeitplans zeigt, welche Peers ihn verwenden.

Ein Zeitplan, den ein Profil des VPN Portal verwendet, kann nicht gelöscht werden. Entfernen Sie ihn zuerst aus dem Profil.

## Zeitplan oder Sperre? {#schedule-or-suspension}

| Sie möchten... | Verwenden Sie |
|---|---|
| Jede Woche zu denselben Zeiten Zugang erlauben | Einen Zeitplan |
| Ein Gerät jetzt oder an einem bestimmten Datum sperren | [Den Peer sperren](peers.md#suspend-a-peer) |
| Zugang bis zu einem bestimmten Datum geben | **Gültig bis** in [Gatekeeper](../access/gatekeeper.md#temporary-access), oder eine geplante Sperre des Peers |

## Ein Peer ist aus, obwohl er an sein sollte {#a-peer-is-off-when-it-should-be-on}

1. Prüfen Sie, ob der Peer gesperrt ist.
2. Vergleichen Sie die Uhrzeit des Servers mit dem Zeitplan. Ein falscher `TIMEZONE`-Wert verschiebt alle Intervalle.
3. Prüfen Sie, ob der Container `wireguard-webadmin-cron` läuft. Er wendet die Zeitpläne an.
