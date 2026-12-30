---
title: VPN Portal
description: Lassen Sie Benutzer sich anmelden und ihren VPN-Zugang selbst verwalten, nach den Regeln, die Sie festlegen.
weight: 40
source_hash: 8179d594a2f7
---

# VPN Portal

Im VPN Portal melden sich Benutzer auf einer Webseite an, fügen ihre Geräte hinzu und aktivieren ihren VPN-Zugang selbst. Der Zugang dauert so lange, wie Sie festlegen, und endet von allein.

Die Regeln stehen in einem **Profil**: wer es nutzen darf, wie lange, mit wie vielen Geräten und was erreichbar ist. Erstellen Sie ein Profil für jede Gruppe mit eigenen Anforderungen, zum Beispiel *Mitarbeiter* und *Externe*.

| Stufe | Darf |
|---|---|
| **Nur Ansicht** | Geräte und Sitzungen sehen |
| **Peer‑Manager** | Geräte genehmigen, sperren und entfernen sowie Sitzungen beenden |
| **Administrator** | Profile verwalten |

## Ein Profil erstellen {#create-a-profile}

Erstellen Sie zuvor mindestens eine [Authentifizierungsmethode](gatekeeper.md) in Gatekeeper.

1. Gehen Sie zu **VPN Portal > Profile** und fügen Sie ein Profil hinzu.
2. Tragen Sie unter **Profil** einen Namen und eine **Seitenadresse** ein. Mit `staff` öffnen Benutzer `https://vpn.example.com/portal/staff/`.
3. Wählen Sie die Instanz und die Authentifizierungsmethoden aus. Beim lokalen Passwort wählen Sie auch die erlaubten Gruppen aus.
4. Prüfen Sie die übrigen Tabs und speichern Sie.
5. Öffnen Sie die Seite in einem privaten Browserfenster und melden Sie sich zum Testen an.
6. Schicken Sie die Adresse an Ihre Benutzer, zusammen mit der [Anleitung für Benutzer](vpn-portal-user-guide.md).

Es gibt keine öffentliche Liste der Profile, Benutzer brauchen also die vollständige Adresse.

> [!NOTE]
> Wird das Panel vom App Gateway geschützt, fügen Sie eine öffentliche Route für `/portal` hinzu. Siehe [Das Panel selbst schützen](app-gateway.md#protect-the-panel-itself).

## Profileinstellungen {#profile-settings}

### Sitzung {#session}

| Einstellung | Beschreibung |
|---|---|
| **Sitzungsdauer (Stunden)** | Wie lange der Zugang dauert, gerechnet ab der Anmeldung. Der Standard sind 12 Stunden. |
| **Zeitplanprofil** | Erlaubt den Zugang nur an den Tagen und zu den Zeiten, die im [Zeitplaner](../vpn/scheduler.md) festgelegt sind. Offene Sitzungen enden mit dem erlaubten Zeitraum. Siehe [Im VPN Portal verwenden](../vpn/scheduler.md#use-it-in-the-vpn-portal). |
| **Gültig ab**, **Gültig bis** | Der Zeitraum, in dem das Profil funktioniert. |
| **Wenn die Sitzung endet** | **Den Peer sperren** behält die Konfiguration, sodass sich der Benutzer beim nächsten Mal nur neu anmelden muss. **Den Peer löschen** erfordert für jede Sitzung eine neue Konfiguration und löscht auch den Datenverkehrsverlauf. |

Sperren ist für die meisten Teams richtig. Löschen Sie den Peer, wenn eine Konfiguration nie zweimal verwendet werden darf.

### Netzwerk {#network}

| Einstellung | Beschreibung |
|---|---|
| **Reserviertes Netzwerk** | Ein Bereich der Instanz, den nur dieses Profil nutzt, zum Beispiel `10.188.0.128/26`. |
| **Routenvorlage** | Die [Routen](../vpn/routing-templates.md) der Geräte. Leer gilt der Standard der Instanz. |
| **Geschwindigkeitsprofil** | Die [Geschwindigkeitslimits](../vpn/speed-profiles.md) der Geräte. Leer gilt der Standard der Instanz. |
| **Peer-Gruppe** | Fügt die Geräte einer [Peer-Gruppe](../system/users.md#peer-groups) hinzu, damit Panel-Benutzer mit eingeschränktem Zugriff sie sehen können. |

Ein reserviertes Netzwerk ist der einfachste Weg, Firewall-Regeln für ein ganzes Profil zu schreiben: Verwenden Sie den Bereich als Quelle. Änderungen an diesen Einstellungen gelten nur für neue Geräte.

> [!IMPORTANT]
> Routen sagen dem Gerät nur, was es durch das VPN schicken soll. Um wirklich einzuschränken, was Benutzer erreichen, schalten Sie **Routenrichtlinie erzwingen** in der Routenvorlage ein oder schreiben Sie Firewall-Regeln.

### Geräte {#devices}

| Einstellung | Beschreibung |
|---|---|
| **Geräte pro Konto** | Wie viele Geräte jede Person haben darf. Der Standard ist 1, und `0` bedeutet kein Limit. |
| **Genehmigung für das erste Gerät verlangen** | Niemand verbindet sich, bevor Sie es genehmigen. |
| **Anfragen für weitere Geräte zulassen** | Wer das Limit erreicht hat, kann ein weiteres Gerät anfragen, das dann auf Ihre Genehmigung wartet. |
| **Konfiguration nur einmal anzeigen** | Löscht den privaten Schlüssel vom Server, nachdem der Benutzer die Konfiguration geöffnet hat. Geht sie verloren, erzeugt er eine neue. |
| **Benutzer daran hindern, ihre Geräte zu entfernen** | Nur Administratoren können sie entfernen. Nützlich, um den Datenverkehrsverlauf zu behalten. |
| **Unbenutzte Geräte entfernen nach (Tagen)** | Gerechnet ab dem Ende der letzten Sitzung. |

## Geräte genehmigen {#approve-devices}

Geräte, die auf Genehmigung warten, erscheinen unter **Anfragen**, und das Menü zeigt ihre Anzahl. Genehmigen oder lehnen Sie jedes einzeln ab. Die Benutzer werden nicht benachrichtigt, sie sehen das Ergebnis beim nächsten Besuch der Seite.

## Geräte verwalten {#manage-devices}

| Aktion | Ergebnis |
|---|---|
| **Blockieren** | Beendet den Zugang sofort. Das Gerät bleibt in der Liste, und jedes neue Gerät dieser Person muss genehmigt werden. |
| **Freigeben** | Die Person darf das Gerät wieder verwenden. |
| **Entfernen** | Löscht das Gerät, seine Konfiguration und seinen Datenverkehrsverlauf. Die Person kann es erneut hinzufügen. |

Um jemanden von der VPN-Nutzung auszuschließen, deaktivieren Sie das Konto in [Gatekeeper](gatekeeper.md#temporary-access). Nur das Gerät zu entfernen reicht nicht, weil sich die Person anmelden und es wieder hinzufügen könnte.

## Sitzungen verwalten {#manage-sessions}

**Sitzungen** zeigt laufende Sitzungen und die der letzten 90 Tage, jeweils mit dem Grund ihres Endes. Wird eine Sitzung beendet, ist der Zugang nach wenigen Augenblicken weg, und die Person muss sich neu anmelden.

Sitzungen enden auch von selbst, wenn:

- sie ihr Zeitlimit erreichen oder der Zeitplan schließt;
- das Konto deaktiviert wird, abläuft oder aus der erlaubten Liste oder Gruppe entfernt wird;
- sich das Passwort oder das TOTP-Secret des Benutzers ändert;
- sich die Authentifizierungsmethoden des Profils ändern;
- das Profil deaktiviert wird.

Diese Prüfungen laufen jede Minute.
