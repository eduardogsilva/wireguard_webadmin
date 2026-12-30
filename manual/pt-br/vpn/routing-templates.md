---
title: Modelos de roteamento
description: Reutilize as mesmas rotas de cliente em muitos peers e torne-as obrigatórias.
weight: 40
source_hash: 772971facc7f
---

# Modelos de roteamento

Um modelo de roteamento define qual tráfego os clientes enviam pela VPN. Crie-o uma vez e aplique-o a quantos peers de uma instância quiser.

Você precisa do nível **Administrador** para gerenciar os modelos. **Gerentes de Peers** podem aplicá-los aos peers.

## Tipos de rota {#route-types}

| Tipo | Os clientes enviam pela VPN | Uso típico |
|---|---|---|
| **Rota padrão** | Todo o tráfego (`0.0.0.0/0`) | Proteger dispositivos em Wi-Fi público |
| **Rotas de Peers na mesma Interface** | Tráfego para as redes anunciadas por peers da mesma instância | Acessar outros escritórios |
| **Rotas de Todos os Peers** | Tráfego para as redes anunciadas por peers de todas as instâncias | Várias instâncias que trabalham juntas |
| **Rotas Personalizadas** | Tráfego para as redes que você listar | Dar acesso a sistemas específicos |

Informe as rotas personalizadas uma por linha, como endereços de rede em notação CIDR: `192.168.50.0/24`, e não `192.168.50.10/24`. Para todo o tráfego, use **Rota padrão** em vez de `0.0.0.0/0`.

## Opções {#options}

- **Modelo Padrão**: atribuído aos peers novos da instância. Cada instância pode ter um.
- **Permitir Rotas Personalizadas do Peer**: permite que peers individuais tenham rotas próprias, além das do modelo.
- **Forçar Política de Roteamento**: bloqueia o tráfego para qualquer rede fora das rotas. Veja abaixo.

## Tornar as rotas obrigatórias {#enforce-the-routes}

As rotas na configuração do cliente são só instruções para o cliente. Qualquer pessoa pode editar o arquivo e adicionar outra rede. Se a restrição importa, ligue **Forçar Política de Roteamento**: o firewall do servidor passa a rejeitar tudo o que está fora das rotas do peer.

Você pode habilitar isso em um modelo ou na instância inteira. As consultas DNS para a VPN continuam funcionando, e peers com rota padrão não são restringidos.

## Depois de alterar um modelo {#after-changing-a-template}

As regras obrigatórias mudam no servidor na hora, mas os dispositivos mantêm as rotas da configuração que já têm. Instale a configuração de novo nos clientes que precisam das novas rotas.
