---
title: API-Überblick
description: Einen Schlüssel erstellen, die erste Anfrage senden und Antworten verarbeiten.
weight: 10
source_hash: 2b1319ad0f00
---

# API-Überblick

Über die API können andere Systeme Peers, Einladungen, DNS-Einträge, Gatekeeper-Konten und den Cluster verwalten. Zum Beispiel kann Ihr HR-System den VPN-Zugang für neue Mitarbeitende anlegen und beim Ausscheiden deaktivieren.

Diese Seite behandelt Schlüssel, Anfragen und Beispiele. Alle Endpoints mit Methoden, Feldern und Antworten finden Sie in der [API-Referenz](reference.md).

## Einen Schlüssel erstellen {#create-a-key}

Administratoren erstellen Schlüssel unter **API-Schlüssel**.

| Einstellung | Beschreibung |
|---|---|
| **Zulässige Instanzen** | Die Instanzen, die der Schlüssel verwalten darf. Wählen Sie keine aus, darf er alle verwalten. |
| **Cluster verwalten** | Erlaubt die Endpoints des Clusters. |
| **Gatekeeper verwalten** | Erlaubt die Endpoints von Gatekeeper. |
| **Aktiviert** | Schalten Sie dies aus, um den Schlüssel auszusetzen. |

Erstellen Sie für jedes System einen eigenen Schlüssel mit nur den nötigen Berechtigungen. So können Sie einen widerrufen, ohne die anderen zu beeinträchtigen.

> [!WARNING]
> Ein Schlüssel kann die privaten Schlüssel der Peers lesen, die er verwaltet. Bewahren Sie ihn wie ein Passwort auf. Gerät er in falsche Hände, erzeugen Sie das Token neu: Das alte funktioniert sofort nicht mehr.

## Eine Anfrage senden {#make-a-request}

Senden Sie den Schlüssel im Header `token`. Die Basisadresse ist `/api/v2/`, und Pfade enden mit einem Schrägstrich.

```bash
curl -X POST https://vpn.example.com/api/v2/peer_list/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0"}'
```

Jede Antwort ist JSON und hat ein Feld `status`, das entweder `success` oder `error` ist. Fehler enthalten außerdem eine `error_message`:

```json
{"status": "error", "error_message": "Invalid or missing WireGuard instance."}
```

| Code | Bedeutung |
|---|---|
| `200` | Erledigt |
| `201` | Erstellt |
| `400` | In der Anfrage fehlt etwas oder etwas ist ungültig |
| `403` | Der Schlüssel ist ungültig, deaktiviert oder dazu nicht berechtigt |
| `404` | Das Element existiert nicht |
| `405` | Der Endpoint akzeptiert diese Methode nicht |
| `500` | Die Änderung konnte auf dem Server nicht abgeschlossen werden |

## Beispiel: einen Peer erstellen und eine Einladung verschicken {#example-create-a-peer-and-send-an-invite}

Erstellen Sie den Peer:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

Die Antwort enthält die `peer_uuid`. Damit erstellen und verschicken Sie die [Einladung](../access/vpn-invite.md):

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "PEER_UUID", "email": "maria@example.com"}'
```

Die Antwort auf die zweite Anfrage enthält das Passwort der Einladung. Übermitteln Sie es der Person auf einem anderen Weg.

## Beispiel: befristeter Zugang zum VPN Portal {#example-temporary-access-to-the-vpn-portal}

Erlauben Sie einer E-Mail-Adresse die Anmeldung bis zu einem bestimmten Datum. Rufen Sie zuerst die UUID der Authentifizierungsmethode ab:

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Fügen Sie dann die Adresse hinzu:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["METHOD_UUID"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Alles Weitere finden Sie in der [API-Referenz](reference.md#all-endpoints).

## Viele Änderungen auf einmal {#many-changes-at-once}

Standardmäßig wird jede Änderung an einem Peer oder DNS-Eintrag sofort angewendet. Bei vielen Änderungen senden Sie `"skip_reload": true` in allen außer der letzten, damit die Schnittstelle nur einmal neu geladen wird.

## Wenn das App Gateway das Panel schützt {#if-the-panel-is-protected-by-the-app-gateway}

Fügen Sie eine öffentliche Route für `/api` hinzu, damit Ihre Anfragen nicht auf der Anmeldeseite landen. Siehe [Das Panel selbst schützen](../access/app-gateway.md#protect-the-panel-itself).
