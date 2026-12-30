---
title: Firewall
description: Den Datenverkehr zwischen Peers, Instanzen, Ihrem Netzwerk und dem Internet steuern.
weight: 20
source_hash: a49c49934916
---

# Firewall

Die Firewall steuert den Datenverkehr, der durch den Server läuft: zwischen Peers, zwischen Instanzen und vom VPN in Ihr Netzwerk und ins Internet. Den Server selbst schützt sie nicht. Verwenden Sie dafür die Firewall des Hosts oder Ihres Cloud-Anbieters.

Sie benötigen die Stufe **WireGuard‑Manager**.

## Was standardmäßig erlaubt ist {#what-is-allowed-by-default}

- Peers erreichen das Internet über den Server.
- Peers erreichen keine privaten Netzwerke (`10.0.0.0/8`, `172.16.0.0/12` und `192.168.0.0/16`) über die externe Schnittstelle des Servers.
- Alles andere richtet sich nach den Einstellungen unter **Standard‑Richtlinie**.

Damit Peers das lokale Netzwerk des Servers erreichen, fügen Sie dafür eine **accept**-Regel mit der Reihenfolge `0` hinzu, damit sie vor den Regeln steht, die private Netzwerke ablehnen.

## Standardrichtlinie {#default-policy}

| Einstellung | Beschreibung |
|---|---|
| **Standard‑Forward‑Richtlinie** | Was mit Datenverkehr geschieht, auf den keine Regel zutrifft. |
| **Peer‑zu‑Peer zulassen** | Peers derselben Instanz erreichen einander. |
| **Instanz‑zu‑Instanz zulassen** | Peers verschiedener Instanzen erreichen einander. |
| **WAN‑Interface** | Die Schnittstelle, die ins Internet führt. Im Container ist das meist `eth0`. |

**Firewall auf Standard zurücksetzen** auf derselben Seite ersetzt Ihre Regeln durch die ursprünglichen.

## Regeln {#rules}

Es gibt zwei Gruppen von Regeln:

- **FORWARD** entscheidet, ob Datenverkehr durchgelassen wird. Aktionen: accept, reject oder drop.
- **POSTROUTING** regelt die Adressübersetzung (NAT) beim Verlassen des Servers. Masquerade lässt den Datenverkehr so aussehen, als käme er vom Server.

*Reject* teilt dem Absender mit, dass die Verbindung abgelehnt wurde, *drop* verwirft sie stillschweigend. Reject erleichtert die Fehlersuche, weil Clients sofort scheitern, statt zu warten.

### Eine Regel erstellen {#create-a-rule}

| Feld | Beschreibung |
|---|---|
| **Eingangs‑Interface**, **Ausgangs‑Interface** | Woher der Datenverkehr kommt und wohin er geht. `wg+` steht für jede WireGuard-Schnittstelle. |
| **Quell‑IP**, **Ziel‑IP** | Eine Adresse oder ein Netzwerk. |
| **Quell‑Peer**, **Ziel‑Peer** | Ein oder mehrere Peers. Ändert sich ihre Adresse, passt sich die Regel an. |
| **Quell‑Peer‑Netze einbeziehen**, **Ziel‑Peer‑Netze einbeziehen** | Schließt die Netzwerke ein, die diese Peers ankündigen. |
| **Nicht Quelle**, **Nicht Ziel** | Trifft auf alles zu außer auf das, was Sie ausgewählt haben. |
| **Protokoll**, **Ziel‑Port** | Ein Port wie `443` oder ein Bereich wie `8000:8080`. |
| **Regel‑Aktion** | Was mit dem Datenverkehr geschehen soll. |
| **Sortierreihenfolge** | Regeln laufen von der niedrigsten zur höchsten Nummer. Der erste Treffer entscheidet. |

Die Verbindungszustände können Sie leer lassen. Antworten auf bereits akzeptierte Verbindungen sind immer erlaubt.

### Beispiel: Externen Zugriff auf einen einzigen Server geben {#example-give-contractors-access-to-one-server}

Angenommen, Externe nutzen das Netzwerk `10.188.1.0/24` und sollen nur einen Webserver unter `192.168.50.10` erreichen, der hinter dem Peer eines Büros steht:

1. Annehmen: Quelle `10.188.1.0/24`, Ziel `192.168.50.10/32`, TCP, Port `443`, Reihenfolge `5`.
2. Ablehnen: Quelle `10.188.1.0/24`, Reihenfolge `6`.

Beide müssen vor der ursprünglichen Regel stehen, die dem VPN den Zugang zum Internet erlaubt. Diese hat die Reihenfolge 10.

Ein [Profil des VPN Portal](../access/vpn-portal.md) mit einem reservierten Netzwerk macht es einfacher, weil alle seine Geräte einen gemeinsamen Bereich haben.

### Reihenfolge der Auswertung {#order-of-evaluation}

1. Bestehende Verbindungen
2. DNS-Anfragen an das VPN
3. [Durchgesetzte Routenrichtlinien](../vpn/routing-templates.md#enforce-the-routes)
4. Portweiterleitung und Ihre Regeln
5. Einstellungen zwischen Peers und zwischen Instanzen
6. Standardrichtlinie für Weiterleitungen

Eine accept-Regel kann daher kein Netzwerk öffnen, das eine durchgesetzte Routenrichtlinie sperrt. Um die vom Panel erzeugten Regeln zu sehen, schalten Sie in der Regelliste die Anzeige der automatischen Regeln ein.

## Änderungen anwenden {#apply-changes}

Änderungen an der Firewall werden nicht beim Speichern angewendet. Wenn Sie fertig sind, klicken Sie im Hinweis **Aktualisierung erforderlich** auf **Aktualisieren und Dienst neu starten**. Das *Neuladen* reicht hier nicht: Die Regeln werden beim Start der Schnittstellen geladen. Verbundene Clients werden kurz unterbrochen.

## Portweiterleitung {#port-forwarding}

Die Portweiterleitung macht einen Dienst hinter dem VPN über einen Port Ihres Servers aus dem Internet erreichbar.

| Feld | Beschreibung |
|---|---|
| **Protokoll**, **Port** | Der Port auf Ihrem Server. |
| **Peer** | Der Peer, auf dem der Dienst läuft. |
| **IP‑Adresse**, **WireGuard-Instanz** | Statt eines Peers verwenden, für ein Gerät, das sich hinter einem befindet. |
| **Port‑Forward** | Der Port am Ziel, falls er abweicht. |
| **Forward‑Regel hinzufügen (zulassen)** | Akzeptiert den Datenverkehr in der Firewall. Lassen Sie dies eingeschaltet, außer Sie schreiben eine eigene Regel. |
| **Quelle maskieren** | Lässt Verbindungen so aussehen, als kämen sie vom Server. Verwenden Sie dies nur, wenn das Ziel nicht über das VPN antworten kann, denn die echte Adresse der Besucher wird dadurch verborgen. |

Der Port muss auch in der Compose-Datei veröffentlicht sein. Die TCP-Ports 8080 bis 8089 sind es bereits. Der TCP-Port 8000 und die UDP-Ports Ihrer Instanzen können nicht verwendet werden.

> [!TIP]
> Verwenden Sie für Webanwendungen besser das [App Gateway](../access/app-gateway.md). Es bringt HTTPS mit und kann eine Anmeldung verlangen.
