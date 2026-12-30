---
title: DNS
description: DNS-Anfragen der VPN-Clients beantworten, interne Hosts benennen und unerwünschte Domains sperren.
weight: 10
source_hash: 06213060a1cb
---

# DNS

Der integrierte DNS-Dienst beantwortet die Anfragen der VPN-Clients. Er kann Ihren internen Hosts Namen geben, unerwünschte Domains sperren und leitet alles andere an die DNS-Server weiter, die Sie auswählen.

## Clients den Dienst nutzen lassen {#make-clients-use-it}

Setzen Sie in der [Instanz](../vpn/instances.md) **Primärer DNS** auf die interne Adresse der Instanz, zum Beispiel `10.188.0.1`. Bei neuen Instanzen ist das bereits so. Clients, die mit einem anderen DNS-Server eingerichtet wurden, brauchen die Konfiguration neu.

> [!NOTE]
> Wenn Sie zusätzlich einen öffentlichen **Sekundärer DNS** eintragen, können Clients ihn jederzeit fragen und Ihre internen Namen und Filter umgehen. Lassen Sie ihn leer, wenn Sie darauf angewiesen sind.

## Upstream-Server {#upstream-servers}

**Primärer DNS** und **Sekundärer DNS** in den DNS-Einstellungen sind die Server, die alles beantworten, was hier nicht definiert ist. Die Standardwerte sind `1.1.1.1` und `1.0.0.1`. Nur Administratoren können sie ändern.

## Statische Hosts {#static-hosts}

Fügen Sie einen Hostnamen und die IP-Adresse hinzu, auf die er zeigen soll:

| Hostname | Trifft zu auf |
|---|---|
| `intranet.example.com` | Nur diesen Namen |
| `*.example.com` | `example.com` und alle Subdomains |

Namen brauchen mindestens zwei Teile, `intranet` allein wird also nicht akzeptiert. Damit Benutzer nur den ersten Teil eingeben müssen, legen Sie in der Instanz **DNS-Suchdomänen** fest.

## Filterlisten {#filter-lists}

Filterlisten sperren Domains, etwa solche für Werbung und Malware. Einige bekannte Listen sind enthalten, alle deaktiviert.

1. Aktualisieren Sie die Liste, um sie herunterzuladen.
2. Aktivieren Sie sie.

Sie können eine eigene Liste über ihre URL hinzufügen. Unterstützt werden Listen in den Formaten *hosts* und *dnsmasq*. Listen aktualisieren sich nicht von selbst, aktualisieren Sie sie daher ab und zu.

Funktioniert eine Website nach dem Aktivieren einer Liste nicht mehr, deaktivieren Sie die Liste, um die Ursache zu bestätigen.

## Änderungen anwenden {#apply-changes}

Änderungen an statischen Hosts und Listen werden beim Speichern angewendet. Sehen Sie einen Hinweis auf ausstehende Änderungen, klicken Sie auf **Anwenden**. Geräte und Browser merken sich DNS-Antworten eine Weile, deshalb kann es einige Minuten dauern, bis eine Änderung auf einem Client sichtbar ist.
