---
title: Documentazione
description: Installa, configura e usa WireGuard WebAdmin.
weight: 1
source_hash: 5474fea380d8
---

# Documentazione di WireGuard WebAdmin

WireGuard WebAdmin è un'interfaccia web self-hosted per WireGuard. Gestisce i tuoi server VPN e i relativi peer, e aggiunge ciò che di solito accompagna una VPN: firewall, DNS, storico del traffico, accesso self-service per gli utenti e un gateway che pubblica applicazioni interne dietro un login.

## Inizia da qui {#start-here}

1. [Panoramica](getting-started/overview.md): cosa fa ogni parte e come si combinano.
2. [Installazione](getting-started/installation.md): avvia i container.
3. [Primi passi](getting-started/first-steps.md): da un pannello vuoto a un dispositivo connesso.

## Trova quello che ti serve {#find-what-you-need}

| Voglio... | Leggi |
|---|---|
| Aggiungere un telefono o un portatile alla VPN | [Peer](vpn/peers.md) |
| Inviare a qualcuno la sua configurazione VPN | [Invito VPN](access/vpn-invite.md) |
| Permettere alle persone di accedere e ottenere da sole l'accesso alla VPN | [VPN Portal](access/vpn-portal.md) |
| Consentire l'accesso alla VPN solo in certi orari | [Pianificazione](vpn/scheduler.md) |
| Pubblicare un'applicazione web interna dietro un login | [App Gateway](access/app-gateway.md) |
| Gestire gli utenti di VPN Portal e App Gateway | [Gatekeeper](access/gatekeeper.md) |
| Accedere con Google, Microsoft o un altro provider | [Gatekeeper: OpenID Connect](access/gatekeeper.md#openid-connect) |
| Controllare cosa possono raggiungere i peer | [Firewall](network/firewall.md) e [Template di routing](vpn/routing-templates.md) |
| Eseguire WireGuard su più server | [Cluster](system/cluster.md) |
| Automatizzare | [Panoramica dell'API](api/overview.md) e [Riferimento dell'API](api/reference.md) |
| Risolvere un problema | [Risoluzione dei problemi](troubleshooting/common-problems.md) |

## Tutte le pagine {#all-pages}

### Per iniziare {#getting-started}

- [Panoramica](getting-started/overview.md)
- [Installazione](getting-started/installation.md)
- [Primi passi](getting-started/first-steps.md)
- [Variabili d'ambiente](getting-started/environment-variables.md)
- [Aggiornamento e backup](getting-started/upgrade-and-backup.md)

### WireGuard

- [Istanze](vpn/instances.md)
- [Peer](vpn/peers.md)
- [Server remoti come peer](vpn/remote-servers.md)
- [Template di routing](vpn/routing-templates.md)
- [Pianificazione](vpn/scheduler.md)
- [Profili di velocità](vpn/speed-profiles.md)
- [Storico del traffico](vpn/traffic-history.md)

### Accesso {#access}

- [Gatekeeper](access/gatekeeper.md)
- [App Gateway](access/app-gateway.md)
- [Sicurezza dell'App Gateway](access/app-gateway-security.md)
- [VPN Portal](access/vpn-portal.md)
- [Usare il VPN Portal](access/vpn-portal-user-guide.md)
- [Invito VPN](access/vpn-invite.md)

### Rete {#network}

- [DNS](network/dns.md)
- [Firewall](network/firewall.md)

### Sistema {#system}

- [Utenti e permessi](system/users.md)
- [Email](system/email.md)
- [Cluster](system/cluster.md)
- [Console](system/console.md)

### API

- [Panoramica dell'API](api/overview.md)
- [Riferimento dell'API](api/reference.md)

### Risoluzione dei problemi {#troubleshooting}

- [Problemi comuni](troubleshooting/common-problems.md)
- [Recuperare l'accesso](troubleshooting/recovery.md)
