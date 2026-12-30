---
title: Peers
description: Adicione dispositivos, compartilhe a configuração deles e controle o acesso.
weight: 20
source_hash: 0a390d87d9f1
---

# Peers

Um peer é um dispositivo que se conecta a uma instância. Crie um peer por dispositivo: se dois dispositivos compartilham uma configuração, eles ficam desconectando um ao outro.

Você precisa do nível **Gerente de Peers** para criar ou alterar peers. Usuários **Somente Visualização** podem ver os peers e baixar a configuração deles, que inclui chaves privadas.

## A lista de peers {#the-peer-list}

**Peers** mostra os peers de uma instância por vez. Cada um exibe o último handshake, a taxa de transferência, os totais transferidos e os endereços. Você pode pesquisar, filtrar por status, alternar entre grade e lista, e arrastar os peers para a ordem que preferir.

Um peer aparece como ativo enquanto o último handshake é recente. O WireGuard só se comunica quando há tráfego, então um dispositivo conectado mas ocioso pode parecer inativo.

## Criar um peer {#create-a-peer}

Clique em **Criar Peer**. O peer recebe suas chaves, uma chave pré-compartilhada e o próximo endereço livre, junto com o modelo de roteamento e o perfil de velocidade padrão da instância. Depois, você pode ajustá-lo na página dele.

## Enviar a configuração ao dispositivo {#send-the-configuration-to-the-device}

- Mostre o **Código QR** e leia-o pelo aplicativo WireGuard.
- Baixe o **arquivo de configuração** e importe-o.
- Crie um [Convite para VPN](../access/vpn-invite.md) para enviar um link temporário.

> [!NOTE]
> Alterações em rotas, DNS, chaves ou no endereço do servidor não chegam aos dispositivos já configurados. Instale a configuração de novo neles.

## Suspender um peer {#suspend-a-peer}

Suspender impede que um peer se conecte e mantém todo o resto: chaves, endereço e histórico de tráfego. Em **Estado do Peer** você pode:

- suspender ou reativar o peer agora;
- agendar qualquer um dos dois para mais tarde, com pelo menos 10 minutos de antecedência;
- registrar um motivo.

Para um acesso que se repete toda semana, use o agendador.

## Agendar o acesso {#schedule-access}

Para que um peer só se conecte em certos dias e horários, crie um agendamento no [Agendador](scheduler.md) e selecione-o em **Agendamento do Peer**. A página do peer passa a mostrar quando ele será habilitado e desabilitado.

O agendamento começa a agir na próxima mudança de estado, então ele não bloqueia o peer imediatamente. Veja [Usar em um peer](scheduler.md#use-it-on-a-peer).

## Endereços e rotas {#addresses-and-routes}

Um peer tem duas listas de redes, e elas fazem coisas diferentes.

### IPs permitidos no servidor {#allowed-ips-on-the-server}

Dizem ao servidor quais endereços pertencem ao peer.

- **Prioridade 0** é o endereço do próprio peer, dentro da rede da instância.
- **Prioridade 1 ou maior** são redes *atrás* do peer. Adicione `192.168.50.0/24` aqui se o peer é o roteador de um escritório e outros peers precisam acessar esse escritório.

Uma rede só pode ser roteada para um peer de uma instância, e para uma única instância.

### Rotas no cliente {#routes-on-the-client}

Dizem ao dispositivo qual tráfego enviar pela VPN e são gravadas no arquivo de configuração dele. Sem rotas, o cliente envia tudo (`0.0.0.0/0`).

Se muitos peers precisam das mesmas rotas, use um [modelo de roteamento](routing-templates.md). Um modelo também pode impedir que os peers tenham rotas próprias.

> [!TIP]
> Para que os peers acessem a rede de um escritório, o peer do escritório a anuncia no lado do servidor, e os outros peers precisam de uma rota para ela no lado do cliente.

## Outras configurações {#other-settings}

| Configuração | Descrição |
|---|---|
| **Conexão Persistente** | Segundos entre os pacotes que mantêm a conexão aberta através do NAT. O padrão de 25 atende à maioria das redes. |
| **Perfil de velocidade** | [Limites](speed-profiles.md) de download e upload. |
| **Chaves** | Substitui as chaves. O dispositivo precisa da nova configuração, e o histórico de tráfego é mantido. |
| **Endpoint** | Faz este servidor se conectar a um [servidor WireGuard remoto](remote-servers.md). |

Se você remover a chave privada de um peer, o painel não consegue mais gerar uma configuração completa para ele. O cliente precisa adicionar a chave manualmente.

## Excluir um peer {#delete-a-peer}

Excluir um peer também exclui o histórico de tráfego dele. Se você puder precisar do histórico, suspenda o peer.
