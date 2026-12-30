---
title: Firewall
description: Controle o tráfego entre peers, instâncias, sua rede e a internet.
weight: 20
source_hash: a49c49934916
---

# Firewall

O firewall controla o tráfego que passa pelo servidor: entre peers, entre instâncias e da VPN para a sua rede e a internet. Ele não protege o servidor em si. Para isso, use o firewall do host ou do seu provedor de nuvem.

Você precisa do nível **Gerente do WireGuard**.

## O que é permitido por padrão {#what-is-allowed-by-default}

- Os peers podem acessar a internet pelo servidor.
- Os peers não podem acessar redes privadas (`10.0.0.0/8`, `172.16.0.0/12` e `192.168.0.0/16`) pela interface externa do servidor.
- Todo o resto segue as configurações em **Política Padrão**.

Para que os peers acessem a rede local do próprio servidor, adicione uma regra **accept** para ela com a ordem de classificação `0`, para que venha antes das regras que rejeitam redes privadas.

## Política padrão {#default-policy}

| Configuração | Descrição |
|---|---|
| **Política Padrão (Forward)** | O que acontece com o tráfego que não combina com nenhuma regra. |
| **Permitir tráfego entre Peers** | Permite que peers da mesma instância se comuniquem. |
| **Permitir tráfego entre Instâncias** | Permite que peers de instâncias diferentes se comuniquem. |
| **Interface WAN** | A interface que leva à internet. Dentro do contêiner, normalmente é `eth0`. |

**Redefinir firewall para o padrão**, na mesma página, substitui suas regras pelas originais.

## Regras {#rules}

Há dois grupos de regras:

- **FORWARD** decide se o tráfego passa. Ações: accept, reject ou drop.
- **POSTROUTING** cuida da tradução de endereços (NAT) quando o tráfego sai. Masquerade faz o tráfego parecer vir do servidor.

*Reject* avisa ao remetente que a conexão foi recusada, enquanto *drop* a descarta em silêncio. Reject é mais fácil de diagnosticar, porque os clientes falham na hora em vez de esperar.

### Criar uma regra {#create-a-rule}

| Campo | Descrição |
|---|---|
| **Interface de Entrada**, **Interface de Saída** | De onde o tráfego vem e para onde vai. `wg+` significa qualquer interface WireGuard. |
| **IP de Origem**, **IP de Destino** | Um endereço ou uma rede. |
| **Peer de Origem**, **Peer de Destino** | Um ou mais peers. A regra acompanha o endereço deles se ele mudar. |
| **Incluir Redes do Peer de Origem**, **Incluir Redes do Peer de Destino** | Inclui as redes anunciadas por esses peers. |
| **Não Origem**, **Não Destino** | Combina com tudo, exceto o que você selecionou. |
| **Protocolo**, **Porta de Destino** | Uma porta, como `443`, ou uma faixa, como `8000:8080`. |
| **Ação da Regra** | O que fazer com o tráfego. |
| **Ordem de Classificação** | As regras rodam do menor para o maior número. A primeira que combinar decide. |

Você pode deixar os estados da conexão vazios. As respostas a conexões já aceitas são sempre permitidas.

### Exemplo: dar a terceiros acesso a um servidor {#example-give-contractors-access-to-one-server}

Suponha que os terceiros usem a rede `10.188.1.0/24` e só devam acessar um servidor web em `192.168.50.10`, atrás do peer de um escritório:

1. Aceitar: origem `10.188.1.0/24`, destino `192.168.50.10/32`, TCP, porta `443`, ordem de classificação `5`.
2. Rejeitar: origem `10.188.1.0/24`, ordem de classificação `6`.

As duas precisam vir antes da regra original que permite à VPN acessar a internet, que tem ordem de classificação 10.

Um [perfil do VPN Portal](../access/vpn-portal.md) com uma rede reservada facilita isso, porque todos os dispositivos dele compartilham uma faixa.

### Ordem de avaliação {#order-of-evaluation}

1. Conexões estabelecidas
2. Consultas DNS para a VPN
3. [Políticas de roteamento forçadas](../vpn/routing-templates.md#enforce-the-routes)
4. Encaminhamento de portas e suas regras
5. Configurações entre peers e entre instâncias
6. Política padrão de forward

Portanto, uma regra accept não consegue abrir uma rede bloqueada por uma política de roteamento forçada. Para ver as regras que o painel gera, ligue a exibição das regras automáticas na lista.

## Aplicar as alterações {#apply-changes}

As alterações no firewall não são aplicadas quando você salva. Quando terminar de editar, clique em **Atualizar e reiniciar o serviço** no aviso **Atualização Necessária**. A opção de *recarregar* não basta aqui: as regras são carregadas quando as interfaces iniciam. Os clientes conectados são interrompidos por um momento.

## Encaminhamento de portas {#port-forwarding}

O encaminhamento de portas torna um serviço atrás da VPN acessível pela internet, por uma porta do seu servidor.

| Campo | Descrição |
|---|---|
| **Protocolo**, **Porta** | A porta no seu servidor. |
| **Peer** | O peer que roda o serviço. |
| **Endereço IP**, **Instância do WireGuard** | Use no lugar de um peer, para um dispositivo atrás de um deles. |
| **Encaminhamento de Porta** | A porta no destino, se for diferente. |
| **Adicionar Regra na Forward (permitir)** | Aceita o tráfego no firewall. Mantenha ligado, a menos que você escreva sua própria regra. |
| **Mascarar Origem** | Faz as conexões parecerem vir do servidor. Use só se o destino não conseguir responder pela VPN, porque isso esconde o endereço real dos visitantes. |

A porta também precisa estar publicada no arquivo Compose. As portas TCP de 8080 a 8089 já estão. A porta TCP 8000 e as portas UDP das suas instâncias não podem ser usadas.

> [!TIP]
> Para aplicações web, use o [App Gateway](../access/app-gateway.md). Ele adiciona HTTPS e pode exigir um login.
