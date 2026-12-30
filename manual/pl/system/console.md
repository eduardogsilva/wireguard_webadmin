---
title: Konsola
description: Uruchamiaj polecenia diagnostyczne z panelu.
weight: 40
source_hash: a318eee55a0a
---

# Konsola

Konsola uruchamia na serwerze stały zestaw poleceń diagnostycznych, bez potrzeby używania SSH. Jest dostępna dla użytkowników z [uprawnieniem **Konsola**](users.md#additional-permissions).

| Przycisk | Co pokazuje |
|---|---|
| **iptables** | Aktywne reguły zapory i NAT, z licznikami pakietów |
| **ifconfig** | Interfejsy sieciowe i ich adresy |
| **processes** | Co działa w kontenerze |
| **wg show** | Stan WireGuard, ze wszystkimi peerami |
| **free -m** | Użycie pamięci |
| **top** | Użycie procesora i pamięci przez procesy |
| **route -n** | Tablica routingu |
| **traceroute**, **ping** | Czy adres jest osiągalny i jaką drogą |
| **dns test** | Czy usługa DNS odpowiada |
| **flush cache** | Czyści pamięć podręczną stanu, aby następny odczyt był świeży |

Polecenia działają w kontenerze `wireguard-webadmin`. Pokazują jego sieć, a nie sieć hosta.
