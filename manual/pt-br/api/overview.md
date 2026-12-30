---
title: Visão geral da API
description: Crie uma chave, faça sua primeira requisição e trate as respostas.
weight: 10
source_hash: 2b1319ad0f00
---

# Visão geral da API

A API permite que outros sistemas gerenciem peers, convites, registros DNS, contas do Gatekeeper e o cluster. Por exemplo, seu sistema de RH pode criar o acesso à VPN de um novo funcionário e desabilitá-lo quando ele sair.

Esta página trata de chaves, requisições e exemplos. Para ver todos os endpoints com seus métodos, campos e respostas, consulte a [Referência da API](reference.md).

## Criar uma chave {#create-a-key}

Administradores criam as chaves em **Chaves de API**.

| Configuração | Descrição |
|---|---|
| **Instâncias Permitidas** | As instâncias que a chave pode gerenciar. Se você não selecionar nenhuma, ela pode gerenciar todas. |
| **Gerenciar Cluster** | Libera os endpoints do cluster. |
| **Gerenciar Gatekeeper** | Libera os endpoints do Gatekeeper. |
| **Habilitado** | Desligue para suspender a chave. |

Crie uma chave para cada sistema, só com as permissões necessárias. Assim, você pode revogar uma sem afetar as outras.

> [!WARNING]
> Uma chave pode ler as chaves privadas dos peers que gerencia. Guarde-a como guardaria uma senha. Se ela vazar, gere o token de novo, e o antigo para de funcionar imediatamente.

## Fazer uma requisição {#make-a-request}

Envie a chave no cabeçalho `token`. O endereço base é `/api/v2/`, e os caminhos terminam com uma barra.

```bash
curl -X POST https://vpn.example.com/api/v2/peer_list/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0"}'
```

Toda resposta é um JSON com o campo `status`, que é `success` ou `error`. Os erros também trazem `error_message`:

```json
{"status": "error", "error_message": "Invalid or missing WireGuard instance."}
```

| Código | Significado |
|---|---|
| `200` | Concluído |
| `201` | Criado |
| `400` | Algo na requisição está faltando ou é inválido |
| `403` | A chave é inválida, está desabilitada ou não tem permissão para isto |
| `404` | O item não existe |
| `405` | O endpoint não aceita este método |
| `500` | A alteração não pôde ser concluída no servidor |

## Exemplo: criar um peer e enviar um convite {#example-create-a-peer-and-send-an-invite}

Crie o peer:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

A resposta traz o `peer_uuid`. Use-o para criar e enviar o [convite](../access/vpn-invite.md):

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "PEER_UUID", "email": "maria@example.com"}'
```

A resposta da segunda requisição inclui a senha do convite. Envie-a para a pessoa por outro canal.

## Exemplo: acesso temporário ao VPN Portal {#example-temporary-access-to-the-vpn-portal}

Permita que um email entre até uma certa data. Primeiro, obtenha o UUID do método de autenticação:

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Depois, adicione o endereço:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["METHOD_UUID"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Para tudo o mais que é possível fazer, consulte a [Referência da API](reference.md#all-endpoints).

## Muitas alterações de uma vez {#many-changes-at-once}

Por padrão, cada alteração em um peer ou registro DNS é aplicada na hora. Quando fizer muitas, envie `"skip_reload": true` em todas, menos na última, para que a interface seja recarregada só uma vez.

## Se o painel é protegido pelo App Gateway {#if-the-panel-is-protected-by-the-app-gateway}

Adicione uma rota pública para `/api`, para que suas requisições não caiam na página de login. Veja [Proteger o próprio painel](../access/app-gateway.md#protect-the-panel-itself).
