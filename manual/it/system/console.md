---
title: Console
description: Esegui comandi di diagnostica dal pannello.
weight: 40
source_hash: a318eee55a0a
---

# Console

La console esegue un insieme fisso di comandi di diagnostica sul server, senza bisogno di SSH. È disponibile per gli utenti con il [permesso **Console**](users.md#additional-permissions).

| Pulsante | Cosa mostra |
|---|---|
| **iptables** | Le regole attive di firewall e NAT, con i contatori dei pacchetti |
| **ifconfig** | Le interfacce di rete e i loro indirizzi |
| **processes** | Cosa è in esecuzione nel container |
| **wg show** | Lo stato di WireGuard, con tutti i peer |
| **free -m** | Uso della memoria |
| **top** | Uso di CPU e memoria dei processi |
| **route -n** | La tabella di routing |
| **traceroute**, **ping** | Se un indirizzo è raggiungibile, e attraverso quale percorso |
| **dns test** | Se il servizio DNS risponde |
| **flush cache** | Svuota la cache di stato, così la lettura successiva è nuova |

I comandi vengono eseguiti dentro il container `wireguard-webadmin`. Mostrano la sua rete, non quella dell'host.
