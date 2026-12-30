---
title: Console
description: Rode comandos de diagnóstico pelo painel.
weight: 40
source_hash: a318eee55a0a
---

# Console

O console roda um conjunto fixo de comandos de diagnóstico no servidor, sem precisar de SSH. Ele está disponível para usuários com a [permissão **Console**](users.md#additional-permissions).

| Botão | O que mostra |
|---|---|
| **iptables** | As regras ativas de firewall e NAT, com contadores de pacotes |
| **ifconfig** | As interfaces de rede e seus endereços |
| **processes** | O que está rodando no contêiner |
| **wg show** | O estado do WireGuard, com todos os peers |
| **free -m** | Uso de memória |
| **top** | Uso de CPU e memória dos processos |
| **route -n** | A tabela de rotas |
| **traceroute**, **ping** | Se um endereço pode ser alcançado, e por qual caminho |
| **dns test** | Se o serviço de DNS responde |
| **flush cache** | Limpa o cache de status, para que a próxima leitura seja nova |

Os comandos rodam dentro do contêiner `wireguard-webadmin`. Eles mostram a rede dele, e não a rede do host.
