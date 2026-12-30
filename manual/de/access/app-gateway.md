---
title: App Gateway
description: Webanwendungen über HTTPS veröffentlichen und mit einer Anmeldung schützen.
weight: 20
source_hash: 3777b18db705
---

# App Gateway

Das App Gateway veröffentlicht Webanwendungen über Ihren Server. Besucher öffnen `https://wiki.example.com`, und der Server leitet die Anfrage an die Anwendung weiter. Diese kann in Ihrem Netzwerk, hinter einem Peer oder in einem anderen Container laufen. Sie können auch vorher eine Anmeldung verlangen, selbst wenn die Anwendung keine hat.

Es steht zur Verfügung, wenn Sie mit der [Compose-Datei mit Caddy](../getting-started/installation.md) installieren. Administratoren verwalten es, und Benutzer ab der Stufe **Nur Ansicht** können es einsehen.

## Eine Anwendung veröffentlichen {#publish-an-application}

Dieses Beispiel veröffentlicht ein Wiki, das unter `http://10.188.0.20:3000` läuft.

1. **Richten Sie die Domain auf den Server aus.** Legen Sie einen DNS-Eintrag für `wiki.example.com` an.
2. **Erstellen Sie die Anwendung.** Öffnen Sie in **App Gateway** den Bereich **Anwendungen** und fügen Sie eine hinzu. Tragen Sie unter **Upstream** `http://10.188.0.20:3000` ein.
3. **Fügen Sie den Host hinzu.** Klicken Sie auf der Seite der Anwendung auf **Host hinzufügen**, tragen Sie `wiki.example.com` ein und wählen Sie die Art des [Zertifikats](#certificates).
4. **Legen Sie fest, wer sie öffnen darf.** Erstellen Sie eine [Zugriffsrichtlinie](#access-policies). Klicken Sie dann auf der Seite der Anwendung auf **Richtlinie festlegen** und wählen Sie sie als Standard aus.

> [!IMPORTANT]
> Eine Anwendung ohne Standardrichtlinie weist jeden Besucher ab. Wenn Sie direkt nach dem Veröffentlichen eine Seite mit „Zugriff verweigert“ sehen, ist das meist der Grund.

### Upstream-Optionen {#upstream-options}

| Option | Wann verwenden |
|---|---|
| **Ungültiges/selbstsigniertes Zertifikat zulassen** | Die Anwendung nutzt HTTPS mit einem eigenen Zertifikat. Üblich bei Routern und NAS-Geräten. |
| **Upstream-Adresse als Host senden** | Die Anwendung wählt die Website anhand des Namens aus, wie bei Shared Hosting und Cloud-Diensten. Lassen Sie die Option sonst aus, damit die Anwendung ihre öffentliche Adresse kennt. |

Der Upstream besteht nur aus Adresse und Port, ohne Pfad: `http://10.188.0.20:3000`, nicht `http://10.188.0.20:3000/wiki`.

## Zugriffsrichtlinien {#access-policies}

| Typ | Ergebnis |
|---|---|
| **Öffentlich** | Alle können sie öffnen, ohne Anmeldung |
| **Geschützt** | Besucher melden sich mit den [Gatekeeper](gatekeeper.md)-Methoden an, die Sie auswählen |
| **Verweigern** | Niemand kann sie öffnen |

Wählen Sie für eine geschützte Richtlinie die Authentifizierungsmethoden aus und beim lokalen Passwort zusätzlich die erlaubten Gruppen. Eine Richtlinie kann mehrere Anwendungen schützen.

Wie Sie die Sitzungsdauer festlegen, Passwortversuche begrenzen, Scanner sperren oder jemanden abmelden, steht unter [Sicherheit des App Gateway](app-gateway-security.md).

## Routen {#routes}

Mit Routen gilt für einen Teil der Anwendung eine andere Richtlinie. Zum Beispiel kann eine Website öffentlich sein, während der Verwaltungsbereich eine Anmeldung verlangt:

| Route | Pfadpräfix | Richtlinie |
|---|---|---|
| Verwaltung | `/admin` | Geschützt |
| Alles andere | *(Standardrichtlinie)* | Öffentlich |

Es gilt der längste passende Pfad. `/admin/reports` hat also bei den Seiten, die er abdeckt, Vorrang vor `/admin`. **Reihenfolge** ändert nur die Reihenfolge, in der die Routen aufgelistet werden. Der Pfad `/auth-gateway` ist für die Anmeldeseiten reserviert.

## Zertifikate {#certificates}

| Typ | Funktionsweise |
|---|---|
| **Vertrauenswürdiges Zertifikat (HTTP-Validierung)** | Die Domain muss auf diesen Server zeigen, und Port 80 oder 443 muss aus dem Internet erreichbar sein. Die einfachste Wahl für öffentliche Anwendungen. |
| **Vertrauenswürdiges Zertifikat (DNS-Validierung)** | Weist über einen DNS-Eintrag nach, dass die Domain Ihnen gehört. Geeignet für interne Anwendungen, die aus dem Internet nicht erreichbar sind. |
| **Selbstsigniertes Zertifikat** | Funktioniert überall, aber Browser zeigen eine Warnung. Die einzige Möglichkeit bei IP-Adressen. |

Mit **Ein selbstsigniertes Zertifikat verwenden, wenn das vertrauenswürdige Zertifikat nicht ausgestellt werden kann** bleibt die Anwendung mit einer Browserwarnung erreichbar, bis das vertrauenswürdige Zertifikat bereit ist.

Wenn die Validierung fehlschlägt, beheben Sie erst die Ursache, bevor Sie auf **Zertifikat erneut anfordern** klicken. Let's Encrypt akzeptiert pro Hostname nur 5 Fehlversuche pro Stunde.

### DNS-Validierung einrichten {#set-up-dns-validation}

Die DNS-Validierung unterstützt derzeit Cloudflare.

1. Erstellen Sie in Cloudflare ein API-Token mit den Berechtigungen **Zone / Zone / Read** und **Zone / DNS / Edit** für Ihre Domain.
2. Fügen Sie unter **App Gateway > DNS-Zugangsdaten** Zugangsdaten mit diesem Token hinzu.
3. Wählen Sie die Zugangsdaten im Host aus.

Wenn Ihre Domain bei einem anderen DNS-Anbieter liegt, können Sie die Validierung trotzdem an eine bei Cloudflare gehostete Domain delegieren. Füllen Sie in den Zugangsdaten **Delegationsdomäne** aus, zum Beispiel `acme.example.net`. Legen Sie dann bei Ihrem Anbieter einmalig diesen Eintrag für jeden Host an:

```text
_acme-challenge.wiki.example.com  CNAME  wiki.example.com.acme.example.net
```

## Das Panel selbst schützen {#protect-the-panel-itself}

Die Anwendung **wireguard_webadmin** ist das Panel. Sie ist von Anfang an vorhanden, und ihre Hosts stammen aus `SERVER_ADDRESS` und `EXTRA_ALLOWED_HOSTS`. Mit einer geschützten Richtlinie ist eine Gatekeeper-Anmeldung nötig, bevor jemand überhaupt die Anmeldeseite des Panels sieht.

Einige Adressen des Panels werden von Personen oder Systemen genutzt, die diese Anmeldung nicht durchlaufen können. Halten Sie die benötigten offen, indem Sie Routen mit einer öffentlichen Richtlinie hinzufügen:

| Pfadpräfix | Benötigt für |
|---|---|
| `/portal` | Das [VPN Portal](vpn-portal.md) |
| `/invite` | [VPN-Einladungen](vpn-invite.md) |
| `/api` | Die [API](../api/overview.md) und die Worker eines [Clusters](../system/cluster.md) |

Alle haben ihre eigene Authentifizierung. *Öffentlich* heißt hier nur, dass das App Gateway keine weitere Anmeldung verlangt.

> [!TIP]
> Wenn ein Fehler Sie aussperrt, können Sie [die Richtlinie über die Befehlszeile entfernen](../troubleshooting/recovery.md#the-app-gateway-blocks-the-panel).

## Änderungen anwenden {#apply-changes}

Änderungen werden automatisch angewendet. Ist das automatische Anwenden ausgeschaltet, zeigt die Seite einen Hinweis mit der Schaltfläche **Jetzt exportieren**. Bis Sie darauf klicken, nutzt das Gateway weiter die vorherige Konfiguration.
