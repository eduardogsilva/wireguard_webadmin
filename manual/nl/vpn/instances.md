---
title: Instanties
description: Maak en beheer de WireGuard-interfaces op de server.
weight: 10
source_hash: fe242092ef06
---

# Instanties

Een instantie is een WireGuard-interface op de server: `wg0`, `wg1` enzovoort. Voor de meeste installaties is één genoeg. Maak er meer om groepen gescheiden te houden, bijvoorbeeld medewerkers en externen.

Je hebt het niveau **WireGuard-beheerder** nodig om instanties te bekijken en **Beheerder** om ze te wijzigen.

## Een instantie maken {#create-an-instance}

Ga naar **WireGuard** en klik op **Instantie aanmaken**. Het formulier is al ingevuld met nieuwe sleutels en de volgende vrije ID, poort en netwerk.

| Veld | Beschrijving |
|---|---|
| **Weergavenaam** | Een naam ter herkenning voor jezelf. |
| **Instantie-ID** | Het nummer van de interface. `0` maakt `wg0`. |
| **Privésleutel**, **Publieke sleutel** | De sleutels van de server. |
| **Openbaar adres** | Het domein of IP-adres waarmee clients verbinden. Het komt in hun configuratie te staan. |
| **Luisterpoort** | De UDP-poort. Die moet uniek zijn, in het Compose-bestand gepubliceerd en open in je firewall. |
| **Intern IP-adres**, **Netmasker** | Het adres van de server binnen de VPN en de grootte van het netwerk. Netwerken mogen elkaar niet overlappen. |
| **Vernieuwingsinterval van web** | Hoe vaak de peerlijst wordt ververst, in seconden. Staat de [statuscache](../getting-started/environment-variables.md#status-cache) aan, dan volgt dit het interval van de cache. |
| **Primaire DNS**, **Secundaire DNS** | DNS-servers voor clients. Het interne adres van de instantie gebruikt de [ingebouwde DNS-dienst](../network/dns.md). |
| **DNS-zoekdomeinen** | Domeinen die de client probeert bij een korte naam. Met `example.com` zoekt het openen van `intranet` naar `intranet.example.com`. |
| **Routebeleid afdwingen** | Blokkeert verkeer naar netwerken die niet in de routes van een peer staan. Zie [Routeringssjablonen](routing-templates.md#enforce-the-routes). |
| **Standaard Snelheidsprofiel** | Het [snelheidsprofiel](speed-profiles.md) dat nieuwe peers krijgen. |

In een gedistribueerd [cluster](../system/cluster.md) heeft het formulier ook het veld **Server**, waarmee je de server kiest waarop de instantie draait.

Gebruik na het opslaan de melding **Update vereist** om de wijziging toe te passen. Kies **Bijwerken en service herstarten** bij een nieuwe instantie of een nieuw adres.

## Een draaiende instantie wijzigen {#change-an-instance-in-use}

Sommige waarden staan in de configuratie die op elke client is geïnstalleerd. Wijzig je de publieke sleutel, het openbare adres, de poort, het interne adres of de DNS, dan hebben clients een nieuwe configuratie nodig.

## Een instantie verwijderen {#delete-an-instance}

Open de instantie, klik op **Verwijderen** en typ de getoonde bevestiging, zoals `delete wg0`. Een instantie die nog peers of profielen van het [VPN Portal](../access/vpn-portal.md) heeft, kan niet worden verwijderd.
