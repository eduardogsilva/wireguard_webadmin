---
title: Instanzen
description: Die WireGuard-Schnittstellen des Servers erstellen und verwalten.
weight: 10
source_hash: fe242092ef06
---

# Instanzen

Eine Instanz ist eine WireGuard-Schnittstelle auf dem Server: `wg0`, `wg1` und so weiter. Für die meisten Installationen genügt eine. Erstellen Sie weitere, um Gruppen zu trennen, zum Beispiel Mitarbeiter und Externe.

Sie benötigen die Stufe **WireGuard‑Manager**, um Instanzen zu sehen, und **Administrator**, um sie zu ändern.

## Eine Instanz erstellen {#create-an-instance}

Gehen Sie zu **WireGuard** und klicken Sie auf **Instanz erstellen**. Das Formular ist bereits mit neuen Schlüsseln und den nächsten freien Werten für ID, Port und Netzwerk ausgefüllt.

| Feld | Beschreibung |
|---|---|
| **Anzeigename** | Ein Name zu Ihrer Orientierung. |
| **Instanz‑ID** | Die Nummer der Schnittstelle. `0` erstellt `wg0`. |
| **Private Key**, **Public Key** | Die Schlüssel des Servers. |
| **Öffentliche Adresse** | Die Domain oder IP-Adresse, mit der sich Clients verbinden. Sie steht in ihrer Konfiguration. |
| **Listen‑Port** | Der UDP-Port. Er muss eindeutig, in der Compose-Datei veröffentlicht und in Ihrer Firewall geöffnet sein. |
| **Interne IP‑Adresse**, **Netzmaske** | Die Adresse des Servers im VPN und die Größe des Netzwerks. Netzwerke dürfen sich nicht überschneiden. |
| **Web‑Aktualisierungsintervall** | Wie oft sich die Peer-Liste aktualisiert, in Sekunden. Bei eingeschaltetem [Status-Cache](../getting-started/environment-variables.md#status-cache) gilt das Intervall des Caches. |
| **Primärer DNS**, **Sekundärer DNS** | DNS-Server für die Clients. Die interne Adresse der Instanz verwendet den [integrierten DNS-Dienst](../network/dns.md). |
| **DNS-Suchdomänen** | Domains, die der Client bei einem kurzen Namen ausprobiert. Mit `example.com` sucht das Öffnen von `intranet` nach `intranet.example.com`. |
| **Routenrichtlinie erzwingen** | Sperrt Datenverkehr zu Netzwerken, die nicht in den Routen eines Peers stehen. Siehe [Routenvorlagen](routing-templates.md#enforce-the-routes). |
| **Standard-Geschwindigkeitsprofil** | Das [Geschwindigkeitsprofil](speed-profiles.md) für neue Peers. |

In einem verteilten [Cluster](../system/cluster.md) enthält das Formular auch das Feld **Server**, das den Server auswählt, auf dem die Instanz läuft.

Wenden Sie die Änderung nach dem Speichern über den Hinweis **Aktualisierung erforderlich** an. Wählen Sie **Aktualisieren und Dienst neu starten** bei einer neuen Instanz oder einer neuen Adresse.

## Eine laufende Instanz ändern {#change-an-instance-in-use}

Einige Werte stehen in der Konfiguration, die auf jedem Client installiert ist. Wenn Sie den öffentlichen Schlüssel, die öffentliche Adresse, den Port, die interne Adresse oder den DNS ändern, brauchen die Clients eine neue Konfiguration.

## Eine Instanz löschen {#delete-an-instance}

Öffnen Sie die Instanz, klicken Sie auf **Löschen** und tippen Sie die angezeigte Bestätigung ein, zum Beispiel `delete wg0`. Eine Instanz, die noch Peers oder Profile des [VPN Portal](../access/vpn-portal.md) hat, kann nicht gelöscht werden.
