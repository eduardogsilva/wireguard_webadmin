---
title: Konsole
description: Diagnosebefehle im Panel ausführen.
weight: 40
source_hash: a318eee55a0a
---

# Konsole

Die Konsole führt eine feste Auswahl von Diagnosebefehlen auf dem Server aus, ganz ohne SSH. Sie steht Benutzern mit der [Berechtigung **Konsole**](users.md#additional-permissions) zur Verfügung.

| Schaltfläche | Was er zeigt |
|---|---|
| **iptables** | Die aktiven Firewall- und NAT-Regeln mit Paketzählern |
| **ifconfig** | Netzwerkschnittstellen und ihre Adressen |
| **processes** | Was im Container läuft |
| **wg show** | Den Status von WireGuard mit allen Peers |
| **free -m** | Speicherverbrauch |
| **top** | CPU- und Speicherverbrauch der Prozesse |
| **route -n** | Die Routingtabelle |
| **traceroute**, **ping** | Ob eine Adresse erreichbar ist, und auf welchem Weg |
| **dns test** | Ob der DNS-Dienst antwortet |
| **flush cache** | Leert den Status-Cache, damit die nächste Abfrage frische Werte liefert |

Die Befehle laufen im Container `wireguard-webadmin`. Sie zeigen sein Netzwerk, nicht das des Hosts.
