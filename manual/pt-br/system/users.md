---
title: Usuários e permissões
description: Dê às pessoas acesso ao painel, limitado ao que elas precisam.
weight: 10
source_hash: 054cd61c4da6
---

# Usuários e permissões

Estas contas gerenciam o próprio WireGuard WebAdmin. Para quem só usa a VPN ou as suas aplicações, crie contas no [Gatekeeper](../access/gatekeeper.md).

Administradores gerenciam os usuários em **Configurar Usuários**.

## Níveis de usuário {#user-levels}

Cada nível inclui as permissões dos anteriores.

| Nível | O que acrescenta |
|---|---|
| **Analista de Debug** | Status e lista de peers |
| **Somente Visualização** | Detalhes e configurações dos peers, e acesso de leitura ao App Gateway, ao Gatekeeper e ao VPN Portal |
| **Gerente de Peers** | Criar e alterar peers, agendamentos e perfis de velocidade, e gerenciar os dispositivos do VPN Portal |
| **Gerente do WireGuard** | Ver instâncias e gerenciar o DNS e o firewall |
| **Administrador** | Todo o resto, incluindo instâncias, usuários, aplicações, o cluster e as chaves de API |

> [!WARNING]
> Usuários **Somente Visualização** podem baixar as configurações dos peers, que contêm chaves privadas. Use **Analista de Debug** para quem só deve ver o status.

## Permissões adicionais {#additional-permissions}

| Permissão | Descrição |
|---|---|
| **Console** | Abre o [console](console.md), que mostra o estado do servidor inteiro. |
| **Recarregar o WireGuard**, **Reiniciar o WireGuard** | Libera os botões correspondentes na página Status e no aviso de atualização. |
| **Filtro Aprimorado** | Para usuários limitados a grupos de peers: esconde os outros peers também dos dados de status. |

## Grupos de peers {#peer-groups}

Por padrão, um usuário vê todos os peers. Para limitar o que ele vê:

1. Clique em **Lista de Grupos de Peers** e depois em **Adicionar Grupo de Peers**.
2. Selecione peers individuais ou instâncias inteiras, para incluir todos os peers delas.
3. Selecione o grupo em **Grupos de Peers**, no cadastro do usuário.

Um usuário sem nenhum grupo selecionado tem acesso a todos os peers.

## Senhas {#passwords}

As senhas precisam de pelo menos 8 caracteres. Quando você altera a senha de um usuário, ele é desconectado de todos os lugares.

Se você perder a senha do único administrador, [redefina-a pela linha de comando](../troubleshooting/recovery.md#lost-administrator-password).
