---
title: Instâncias
description: Crie e gerencie interfaces WireGuard no servidor.
weight: 10
source_hash: fe242092ef06
---

# Instâncias

Uma instância é uma interface WireGuard no servidor: `wg0`, `wg1` e assim por diante. Uma basta na maioria dos casos. Crie mais para manter grupos separados, por exemplo equipe e terceiros.

Você precisa do nível **Gerente do WireGuard** para ver as instâncias e de **Administrador** para alterá-las.

## Criar uma instância {#create-an-instance}

Vá em **WireGuard** e clique em **Criar Instância**. O formulário já vem preenchido com chaves novas e o próximo ID, porta e rede livres.

| Campo | Descrição |
|---|---|
| **Nome de Exibição** | Um nome para sua própria referência. |
| **Instância** | O número da interface. `0` cria `wg0`. |
| **Chave Privada**, **Chave Pública** | As chaves do servidor. |
| **Endereço Público** | O domínio ou endereço IP em que os clientes se conectam. Ele é gravado na configuração deles. |
| **Porta** | A porta UDP. Precisa ser única, estar publicada no arquivo Compose e aberta no seu firewall. |
| **Endereço IP Interno**, **Máscara de Rede** | O endereço do servidor dentro da VPN e o tamanho da rede. As redes não podem se sobrepor. |
| **Intervalo de Atualização Web** | A cada quantos segundos a lista de peers é atualizada. Com o [cache de status](../getting-started/environment-variables.md#status-cache) ligado, segue o intervalo do cache. |
| **DNS Primário**, **DNS Secundário** | Servidores DNS dos clientes. O endereço interno da instância usa o [serviço de DNS integrado](../network/dns.md). |
| **Domínios de Pesquisa DNS** | Domínios que o cliente tenta quando um nome curto é usado. Com `example.com`, abrir `intranet` procura `intranet.example.com`. |
| **Forçar Política de Roteamento** | Bloqueia o tráfego para redes que não estão nas rotas do peer. Veja [Modelos de roteamento](routing-templates.md#enforce-the-routes). |
| **Perfil de Velocidade Padrão** | O [perfil de velocidade](speed-profiles.md) atribuído aos peers novos. |

Em um [cluster](../system/cluster.md) distribuído, o formulário também tem o campo **Servidor**, que seleciona o servidor que roda a instância.

Depois de salvar, use o aviso **Atualização Necessária** para aplicar a alteração. Escolha **Atualizar e reiniciar o serviço** para uma instância nova ou um endereço novo.

## Alterar uma instância em uso {#change-an-instance-in-use}

Alguns valores fazem parte da configuração instalada em cada cliente. Se você alterar a chave pública, o endereço público, a porta, o endereço interno ou o DNS, os clientes precisam de uma configuração nova.

## Excluir uma instância {#delete-an-instance}

Abra a instância, clique em **Excluir** e digite a confirmação exibida, como `delete wg0`. Uma instância que ainda tem peers ou perfis do [VPN Portal](../access/vpn-portal.md) não pode ser excluída.
