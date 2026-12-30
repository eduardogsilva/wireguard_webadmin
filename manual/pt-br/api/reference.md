---
title: Referência da API
description: Todos os endpoints e métodos, com campos, exemplos e respostas.
weight: 20
source_hash: b72e02b97441
---

# Referência da API

Todos os caminhos começam com `/api/v2/` e terminam com uma barra. Veja a [visão geral](overview.md) para chaves e códigos de erro. O painel também tem uma referência que sempre corresponde à sua versão, em `/manage_api/v2/docs/`.

## Todos os endpoints {#all-endpoints}

| Endpoint | Métodos | O que faz |
|---|---|---|
| [`peer_list`](#peer_list) | `GET` `POST` | Lista os peers de uma instância |
| [`peer_detail`](#peer_detail) | `GET` `POST` | Mostra um peer, com suas chaves e rotas |
| [`manage_peer`](#manage_peer) | `POST` `PUT` `DELETE` | Cria, altera e exclui peers |
| [`peer_invite`](#peer_invite) | `POST` | Cria um Convite para VPN e pode enviá-lo por email |
| [`peer_traffic`](#peer_traffic) | `GET` `POST` | Mostra quanto um peer baixou e enviou |
| [`wireguard_status`](#wireguard_status) | `GET` `POST` | Mostra o estado das interfaces e dos peers em tempo real |
| [`manage_dns_record`](#manage_dns_record) | `POST` `PUT` `DELETE` | Cria, altera e exclui registros DNS |
| [`manage_gatekeeper/options`](#manage_gatekeeperoptions) | `GET` | Lista os métodos de autenticação e os grupos |
| [`manage_gatekeeper/user`](#manage_gatekeeperuser) | `GET` `POST` `PUT` `DELETE` | Gerencia usuários com senha |
| [`manage_gatekeeper/email`](#manage_gatekeeperemail) | `GET` `POST` `PUT` `DELETE` | Gerencia emails permitidos |
| [`manage_gatekeeper/domain`](#manage_gatekeeperdomain) | `GET` `POST` `PUT` `DELETE` | Gerencia domínios permitidos |
| [`manage_gatekeeper/ip`](#manage_gatekeeperip) | `GET` `POST` `PUT` `DELETE` | Gerencia listas de endereços IP |
| [`manage_cluster/status`](#manage_clusterstatus) | `GET` `POST` | Mostra o estado do cluster |
| [`manage_cluster/manage_status`](#manage_clustermanage_status) | `PUT` `POST` | Habilita e desabilita workers |

## Convenções {#conventions}

- Com `GET`, envie os campos como parâmetros na URL. Com os outros métodos, envie-os como JSON.
- Quando um endpoint aceita `GET` e `POST` para ler dados, os dois fazem a mesma coisa.
- As instâncias são escritas como `wg0`, `wg1` e assim por diante.
- As datas usam o formato ISO 8601, como `2026-01-31T18:00:00-03:00`. Sem o deslocamento, seguem o fuso horário do servidor.
- Quando um peer é selecionado por `peer_uuid` ou `peer_public_key`, envie só um deles.

## Peers

### peer_list

`GET` ou `POST`. Lista os peers de uma instância.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `instance` | string | Sim | Instância, como `wg0`. |

```bash
curl "https://vpn.example.com/api/v2/peer_list/?instance=wg0" \
  -H "token: YOUR_API_KEY"
```

Resposta (`200`):

```json
{
  "status": "success",
  "instance": "wg0",
  "peers": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "name": "Maria laptop",
      "public_key": "...",
      "suspended": false,
      "suspend_reason": "",
      "disabled_by_schedule": false,
      "disabled_by_session": false,
      "main_addresses": ["10.188.0.15"],
      "endpoint": "",
      "speed_profile_uuid": ""
    }
  ]
}
```

Um peer só consegue se conectar quando `suspended`, `disabled_by_schedule` e `disabled_by_session` são todos `false`.

### peer_detail

`GET` ou `POST`. Retorna tudo sobre um peer.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `instance` | string | Sim | Instância, como `wg0`. |
| `peer_uuid` ou `peer_public_key` | string | Sim | Seleciona o peer. |

```bash
curl "https://vpn.example.com/api/v2/peer_detail/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx" \
  -H "token: YOUR_API_KEY"
```

Resposta (`200`):

```json
{
  "status": "success",
  "peer": {
    "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
    "name": "Maria laptop",
    "public_key": "...",
    "pre_shared_key": "...",
    "private_key": "...",
    "persistent_keepalive": 25,
    "routing_template_uuid": "...",
    "suspended": false,
    "suspend_reason": "",
    "disabled_by_schedule": false,
    "disabled_by_session": false,
    "enabled": true,
    "main_addresses": ["10.188.0.15"],
    "announced_networks": [],
    "client_routes": ["192.168.50.0/24"],
    "endpoint": "",
    "active_worker_uuid": "",
    "speed_profile_uuid": "",
    "instance": "wg0",
    "instance_uuid": "..."
  }
}
```

> [!WARNING]
> A resposta inclui a chave privada do peer. Não a grave em logs.

### manage_peer

Cria (`POST`), altera (`PUT`) e exclui (`DELETE`) peers.

**POST: criar um peer**

Só `instance` é obrigatório. As chaves, o endereço e os padrões da instância são preenchidos para você.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `instance` | string | Sim | Instância, como `wg0`. |
| `name` | string | Não | Até 100 caracteres. |
| `allowed_ip` | string | Não | Endereço principal. Se omitido, o peer recebe o próximo livre. |
| `announced_networks` | list | Não | Redes atrás do peer, como `["192.168.50.0/24"]`. Substitui a lista atual. |
| `client_routes` | list | Não | Rotas do cliente. Substitui a lista atual. Recusado se o modelo de roteamento estiver com **Permitir Rotas Personalizadas do Peer** ligado. |
| `routing_template_uuid` | string | Não | [Modelo de roteamento](../vpn/routing-templates.md) da mesma instância. |
| `speed_profile_uuid` | string | Não | [Perfil de velocidade](../vpn/speed-profiles.md). `null` significa sem limite. |
| `public_key`, `private_key`, `pre_shared_key` | string | Não | Chaves do peer. |
| `persistent_keepalive` | integer | Não | Em segundos. |
| `endpoint` | string | Não | Endereço de um [servidor remoto](../vpn/remote-servers.md), como `host:port`. |
| `active_worker_uuid` | string | Não | Worker que se conecta ao endpoint, no modo espelho. `null` significa o servidor primário. |
| `skip_reload` | boolean | Não | Salva sem aplicar. Veja [Muitas alterações de uma vez](overview.md#many-changes-at-once). |

Se você enviar sua própria `public_key`, envie também a `private_key` correspondente. Caso contrário, a configuração do peer é criada com uma chave privada que não corresponde.

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

Resposta (`201`):

```json
{
  "status": "success",
  "message": "Peer created successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "public_key": "...",
  "main_addresses": ["10.188.0.15"],
  "reload": {"success": true, "message": "..."}
}
```

**PUT: alterar um peer**

Só os campos enviados são alterados. O endereço principal não pode ser alterado aqui.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `instance` | string | Sim | Instância, como `wg0`. |
| `peer_uuid` ou `peer_public_key` | string | Sim | Seleciona o peer. |
| `name` | string | Não | Uma string vazia limpa o campo. |
| `suspended` | boolean | Não | `true` suspende o peer, e `false` o reativa. |
| `suspend_reason` | string | Não | Exibido na página do peer. |
| `announced_networks` | list | Não | Redes atrás do peer, como `["192.168.50.0/24"]`. Substitui a lista atual. |
| `client_routes` | list | Não | Rotas do cliente. Substitui a lista atual. Recusado se o modelo de roteamento estiver com **Permitir Rotas Personalizadas do Peer** ligado. |
| `routing_template_uuid` | string | Não | [Modelo de roteamento](../vpn/routing-templates.md) da mesma instância. |
| `speed_profile_uuid` | string | Não | [Perfil de velocidade](../vpn/speed-profiles.md). `null` significa sem limite. |
| `public_key`, `private_key`, `pre_shared_key` | string | Não | Chaves do peer. |
| `persistent_keepalive` | integer | Não | Em segundos. |
| `endpoint` | string | Não | Endereço de um [servidor remoto](../vpn/remote-servers.md), como `host:port`. |
| `active_worker_uuid` | string | Não | Worker que se conecta ao endpoint, no modo espelho. `null` significa o servidor primário. |
| `skip_reload` | boolean | Não | Salva sem aplicar. Veja [Muitas alterações de uma vez](overview.md#many-changes-at-once). |

Um `endpoint` vazio transforma o peer de volta em um peer comum.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "suspended": true, "suspend_reason": "On leave"}'
```

Resposta (`200`):

```json
{
  "status": "success",
  "message": "Peer updated successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "public_key": "...",
  "main_addresses": ["10.188.0.15"],
  "reload": {"success": true, "message": "..."}
}
```

**DELETE: excluir um peer**

Também exclui o histórico de tráfego dele. Suspenda o peer se quiser mantê-lo.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `instance` | string | Sim | Instância, como `wg0`. |
| `peer_uuid` ou `peer_public_key` | string | Sim | Seleciona o peer. |
| `skip_reload` | boolean | Não | Salva sem aplicar. Veja [Muitas alterações de uma vez](overview.md#many-changes-at-once). |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Resposta (`200`):

```json
{
  "status": "success",
  "message": "Peer deleted successfully.",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "reload": {"success": true, "message": "..."}
}
```

> [!NOTE]
> A alteração é salva mesmo que a interface não possa ser atualizada. Verifique `reload.success` na resposta: quando é `false`, `reload.message` diz o motivo.

### peer_invite

`POST`. Cria um [Convite para VPN](../access/vpn-invite.md) para um peer. Se o peer já tiver um, ele é renovado.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `instance` | string | Sim | Instância, como `wg0`. |
| `peer_uuid` ou `peer_public_key` | string | Sim | Seleciona o peer. |
| `email` | string | Não | Envia o convite para este endereço. **Email Habilitado** precisa estar ligado nas configurações do Convite para VPN. |

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "email": "maria@example.com"}'
```

Resposta (`200`):

```json
{
  "status": "success",
  "message": "Invite created. Email sent to maria@example.com.",
  "invite_data": {
    "url": "https://vpn.example.com/invite/?token=...",
    "password": "...",
    "expiration": "...",
    "email_subject": "...",
    "email_body": "...",
    "whatsapp_body": "...",
    "text_body": "...",
    "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
  }
}
```

A mensagem enviada por email não contém a senha. Envie-a por outro canal. Peers com endpoint não têm convites.

### peer_traffic

`GET` ou `POST`. Retorna o tráfego de um peer em um período, em bytes.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `instance` | string | Sim | Instância, como `wg0`. |
| `peer_uuid` ou `peer_public_key` | string | Sim | Seleciona o peer. |
| `start` | string | Sim | Uma data, ou data e hora. |
| `end` | string | Não | Se omitido, o período termina agora. |

```bash
curl "https://vpn.example.com/api/v2/peer_traffic/?instance=wg0&peer_uuid=xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx&start=2026-11-01&end=2026-11-15" \
  -H "token: YOUR_API_KEY"
```

Resposta (`200`):

```json
{
  "status": "success",
  "peer_uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
  "instance": "wg0",
  "start": "2026-11-01T00:00:00-03:00",
  "end": "2026-11-15T00:00:00-03:00",
  "download_bytes": 123456789,
  "upload_bytes": 9876543,
  "resolution_seconds": 300
}
```

`start` e `end` na resposta são os limites realmente usados. Eles podem diferir um pouco do que você pediu, porque o [histórico mais antigo](../vpn/traffic-history.md#how-long-it-is-kept) tem menos detalhe. A resposta inclui um `warning` quando a resolução é maior que 5 minutos ou quando parte do período não tem dados.

Na URL, escreva o `+` do deslocamento de fuso horário como `%2B`.

### wireguard_status

`GET` ou `POST`, sem campos. Retorna o estado de todas as interfaces em tempo real, com os peers identificados pela chave pública.

```bash
curl https://vpn.example.com/api/v2/wireguard_status/ \
  -H "token: YOUR_API_KEY"
```

Resposta (`200`):

```json
{
  "status": "success",
  "message": "WireGuard status retrieved from cache",
  "wg0": {
    "PEER_PUBLIC_KEY": {
      "allowed-ips": ["10.188.0.15/32"],
      "latest-handshakes": "1767112200",
      "transfer": {"tx": 123456789, "rx": 9876543},
      "endpoints": "203.0.113.10:51820"
    }
  },
  "cache_information": {
    "cache_enabled": true,
    "cache_hit": true,
    "created": "2026-12-30T12:00:00+00:00"
  }
}
```

- `latest-handshakes` é um timestamp Unix, e `0` significa que o peer nunca se conectou.
- `transfer` é em bytes, do ponto de vista do servidor: `tx` é o que o peer baixou, e `rx`, o que ele enviou. Os contadores voltam a zero quando a interface reinicia, então use [`peer_traffic`](#peer_traffic) para totais.
- Em um cluster, `source_name`, `source_label` e `source_uuid` identificam o servidor em que o peer se conectou por último.
- Com o cache de status ligado, os dados podem ter a idade do [intervalo de atualização](../getting-started/environment-variables.md#status-cache).

## DNS

### manage_dns_record

Cria (`POST`), altera (`PUT`) e exclui (`DELETE`) [hosts estáticos](../network/dns.md#static-hosts), identificados pelo hostname.

**POST: criar um registro**

Recusado se o hostname já existir.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `hostname` | string | Sim | Aceita curingas, como `*.example.com`. |
| `ip_address` | string | Sim | Endereço IPv4. |
| `skip_reload` | boolean | Não | Salva sem aplicar. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.20"}'
```

Resposta (`201`):

```json
{
  "status": "success",
  "message": "DNS record created successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.20",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**PUT: alterar um registro**

Retorna `404` se o hostname não existir, a menos que você envie `create_if_missing`.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `hostname` | string | Sim | Aceita curingas, como `*.example.com`. |
| `ip_address` | string | Sim | Endereço IPv4. |
| `create_if_missing` | boolean | Não | Cria o registro se ele não existir. |
| `skip_reload` | boolean | Não | Salva sem aplicar. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com", "ip_address": "10.188.0.21", "create_if_missing": true}'
```

Resposta (`200`):

```json
{
  "status": "success",
  "message": "DNS record updated successfully.",
  "hostname": "intranet.example.com",
  "ip_address": "10.188.0.21",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

**DELETE: excluir um registro**

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `hostname` | string | Sim | Aceita curingas, como `*.example.com`. |
| `skip_reload` | boolean | Não | Salva sem aplicar. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_dns_record/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"hostname": "intranet.example.com"}'
```

Resposta (`200`):

```json
{
  "status": "success",
  "message": "DNS record deleted successfully.",
  "hostname": "intranet.example.com",
  "apply": {"success": true, "message": "DNS configuration applied successfully."}
}
```

## Gatekeeper

Estes endpoints exigem uma chave com **Gerenciar Gatekeeper**. Eles gerenciam as pessoas e os endereços que podem [entrar](../access/gatekeeper.md) no VPN Portal e no App Gateway. Os métodos de autenticação e os grupos são criados no painel.

Todos funcionam da mesma forma:

- `GET` lista tudo, ou só o que combina com os filtros enviados.
- `PUT` altera só os campos enviados.
- `DELETE` retorna os registros que foram excluídos.

Usuários, emails, domínios e endereços IP compartilham estes campos opcionais, em `POST` e `PUT`:

| Campo | Tipo | Descrição |
|---|---|---|
| `enabled` | boolean | Novos registros são habilitados por padrão. |
| `valid_from` | string | Data em que o acesso começa. `null` começa imediatamente. |
| `valid_to` | string | Data em que o acesso termina. `null` nunca expira. |

`POST`, `PUT` e `DELETE` também aceitam `apply` (boolean). Ele só é necessário quando a [aplicação automática](../getting-started/environment-variables.md#applying-changes) está desligada: `true` envia a alteração ao App Gateway agora, junto com qualquer outra alteração pendente dele. O VPN Portal sempre usa as alterações imediatamente.

Nas respostas, `access_status` é `active`, `scheduled`, `expired` ou `disabled`, e `gateway` diz se a alteração foi aplicada ao App Gateway.

### manage_gatekeeper/options

`GET`, sem campos. Lista os métodos de autenticação e os grupos, com os UUIDs usados pelos outros endpoints.

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Resposta (`200`):

```json
{
  "status": "success",
  "auth_methods": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "name": "google",
      "display_name": "Google",
      "auth_type": "oidc"
    }
  ],
  "groups": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "name": "support",
      "display_name": "Support"
    }
  ]
}
```

`auth_type` é `local_password`, `totp`, `oidc`, `email_code` ou `ip_address`.

### manage_gatekeeper/user

Usuários que entram com uma [senha local](../access/gatekeeper.md#local-passwords). Senhas e segredos TOTP nunca são retornados.

**GET: listar usuários**

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `uuid` | string | Não | Só este usuário. |
| `username` | string | Não | Só este usuário. |
| `group` | string | Não | UUID de um grupo. Só os membros dele. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/user/?username=maria" \
  -H "token: YOUR_API_KEY"
```

Resposta (`200`):

```json
{
  "status": "success",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST: criar um usuário**

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `username` | string | Sim | Não pode ser alterado depois. |
| `password` | string | Sim | Pelo menos 8 caracteres, com uma letra maiúscula, uma minúscula e um número. |
| `groups` | list | Sim | UUIDs dos grupos. Com uma lista vazia, o usuário não consegue entrar em lugar nenhum. |
| `email` | string | Não | Só para referência. Não permite que o usuário entre com OIDC ou Código por Email. |
| `totp_secret` | string | Não | Base32, com pelo menos 26 caracteres. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "password": "<PASSWORD>", "groups": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Resposta (`201`):

```json
{
  "status": "success",
  "message": "User created successfully.",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT: alterar um usuário**

Alterar a senha ou o segredo TOTP encerra as sessões abertas do usuário.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `uuid` ou `username` | string | Sim | Seleciona o usuário. |
| `password` | string | Não | Nova senha. |
| `groups` | list | Não | Substitui a lista atual. |
| `email` | string | Não | Só para referência. Não permite que o usuário entre com OIDC ou Código por Email. |
| `totp_secret` | string | Não | Uma string vazia o remove. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria", "enabled": false}'
```

Resposta (`200`):

```json
{
  "status": "success",
  "message": "User updated successfully.",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": false,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE: excluir um usuário**

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `uuid` ou `username` | string | Sim | Seleciona o usuário. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/user/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"username": "maria"}'
```

Resposta (`200`):

```json
{
  "status": "success",
  "message": "User deleted successfully.",
  "users": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "username": "maria",
      "email": "maria@example.com",
      "has_password": true,
      "has_totp": false,
      "groups": [
        {
          "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
          "name": "support",
          "display_name": "Support"
        }
      ],
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

### manage_gatekeeper/email

Emails que podem entrar com OIDC ou Código por Email.

Cada método de autenticação tem o seu próprio registro. Se você enviar dois métodos, `POST` cria dois registros, e `PUT` e `DELETE` agem nos dois. Se um dos métodos não tiver o email, nada é alterado e a resposta é `404`.

**GET: listar emails**

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `uuid` | string | Não | Só este registro. |
| `email` | string | Não | Só os registros deste email. |
| `auth_method` | string | Não | UUID de um método. Só os registros dele. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/email/?email=maria@example.com" \
  -H "token: YOUR_API_KEY"
```

Resposta (`200`):

```json
{
  "status": "success",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST: permitir um email**

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `email` | string | Sim | Não pode ser alterado depois. |
| `auth_methods` | list | Sim | UUIDs de métodos OIDC ou Código por Email. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Resposta (`201`):

```json
{
  "status": "success",
  "message": "Email created successfully.",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT: alterar um email**

Altera só `enabled`, `valid_from` e `valid_to`.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `email` e `auth_methods` | string, list | Sim | Selecionam os registros. |
| `uuid` | string | Não | Seleciona um único registro. Use no lugar de `email` e `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Resposta (`200`):

```json
{
  "status": "success",
  "message": "Email updated successfully.",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": false,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE: remover um email**

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `email` e `auth_methods` | string, list | Sim | Selecionam os registros. |
| `uuid` | string | Não | Seleciona um único registro. Use no lugar de `email` e `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Resposta (`200`):

```json
{
  "status": "success",
  "message": "Email deleted successfully.",
  "emails": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "email": "maria@example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

A resposta inclui um `warning` se o método permite qualquer conta do provedor, porque nesse caso a lista não é usada.

### manage_gatekeeper/domain

Domínios em que todos os endereços podem entrar com OIDC ou Código por Email. Subdomínios não estão incluídos.

Cada método de autenticação tem o seu próprio registro. Se você enviar dois métodos, `POST` cria dois registros, e `PUT` e `DELETE` agem nos dois. Se um dos métodos não tiver o domínio, nada é alterado e a resposta é `404`.

**GET: listar domínios**

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `uuid` | string | Não | Só este registro. |
| `domain` | string | Não | Só os registros deste domínio. |
| `auth_method` | string | Não | UUID de um método. Só os registros dele. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/domain/?domain=example.com" \
  -H "token: YOUR_API_KEY"
```

Resposta (`200`):

```json
{
  "status": "success",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST: permitir um domínio**

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `domain` | string | Sim | Não pode ser alterado depois. |
| `auth_methods` | list | Sim | UUIDs de métodos OIDC ou Código por Email. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Resposta (`201`):

```json
{
  "status": "success",
  "message": "Domain created successfully.",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT: alterar um domínio**

Altera só `enabled`, `valid_from` e `valid_to`.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `domain` e `auth_methods` | string, list | Sim | Selecionam os registros. |
| `uuid` | string | Não | Seleciona um único registro. Use no lugar de `domain` e `auth_methods`. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"domain": "example.com", "auth_methods": ["xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"], "enabled": false}'
```

Resposta (`200`):

```json
{
  "status": "success",
  "message": "Domain updated successfully.",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": false,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE: remover um domínio**

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `domain` e `auth_methods` | string, list | Sim | Selecionam os registros. |
| `uuid` | string | Não | Seleciona um único registro. Use no lugar de `domain` e `auth_methods`. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/domain/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Resposta (`200`):

```json
{
  "status": "success",
  "message": "Domain deleted successfully.",
  "domains": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "domain": "example.com",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "google",
        "display_name": "Google",
        "auth_type": "oidc"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": "2026-12-31T18:00:00-03:00",
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

A resposta inclui um `warning` se o método permite qualquer conta do provedor, porque nesse caso a lista não é usada.

### manage_gatekeeper/ip

Registros de uma [Lista de Endereços IP](../access/gatekeeper.md#ip-address-lists).

**GET: listar endereços**

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `uuid` | string | Não | Só este registro. |
| `address` | string | Não | Só os registros deste endereço. |
| `auth_method` | string | Não | UUID de uma lista. Só os registros dela. |

```bash
curl "https://vpn.example.com/api/v2/manage_gatekeeper/ip/?address=203.0.113.0" \
  -H "token: YOUR_API_KEY"
```

Resposta (`200`):

```json
{
  "status": "success",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": null,
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ]
}
```

**POST: adicionar um endereço**

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `address` | string | Sim | IPv4 ou IPv6. Não pode ser alterado depois. |
| `auth_method` | string | Sim | UUID da Lista de Endereços IP. |
| `action` | string | Sim | `allow` ou `deny`. |
| `prefix_length` | integer | Não | Tamanho da rede, como `24`. Omita para um único endereço. |
| `description` | string | Não | Só para referência. |

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"address": "203.0.113.0", "prefix_length": 24, "auth_method": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "action": "allow", "description": "Main office"}'
```

Resposta (`201`):

```json
{
  "status": "success",
  "message": "IP address created successfully.",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": null,
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**PUT: alterar um endereço**

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `address` e `auth_method` | string | Sim | Selecionam o registro. |
| `prefix_length` | integer | Para redes | Precisa ser igual ao do registro. |
| `uuid` | string | Não | Seleciona o registro. Use no lugar dos campos acima. |
| `action` | string | Não | `allow` ou `deny`. |
| `description` | string | Não | Só para referência. |

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx", "enabled": false}'
```

Resposta (`200`):

```json
{
  "status": "success",
  "message": "IP address updated successfully.",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": false,
      "valid_from": null,
      "valid_to": null,
      "access_status": "disabled",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

**DELETE: remover um endereço**

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `address` e `auth_method` | string | Sim | Selecionam o registro. |
| `prefix_length` | integer | Para redes | Precisa ser igual ao do registro. |
| `uuid` | string | Não | Seleciona o registro. Use no lugar dos campos acima. |

```bash
curl -X DELETE https://vpn.example.com/api/v2/manage_gatekeeper/ip/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"}'
```

Resposta (`200`):

```json
{
  "status": "success",
  "message": "IP address deleted successfully.",
  "ip_addresses": [
    {
      "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
      "address": "203.0.113.0",
      "prefix_length": 24,
      "action": "allow",
      "description": "Main office",
      "auth_method": {
        "uuid": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx",
        "name": "offices",
        "display_name": "Offices",
        "auth_type": "ip_address"
      },
      "enabled": true,
      "valid_from": null,
      "valid_to": null,
      "access_status": "active",
      "created": "...",
      "updated": "..."
    }
  ],
  "gateway": {"applied": true, "pending": false}
}
```

## Cluster

Estes endpoints exigem uma chave com **Gerenciar Cluster**.

### manage_cluster/status

`GET` ou `POST`, sem campos. Retorna o estado do cluster e de cada worker.

```bash
curl https://vpn.example.com/api/v2/manage_cluster/status/ \
  -H "token: YOUR_API_KEY"
```

Resposta (`200`):

```json
{
  "status": "success",
  "cluster": {
    "enabled": true,
    "mode": "mirror",
    "primary_wireguard": true,
    "primary_running_interfaces": ["wg0"]
  },
  "workers": {
    "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": {
      "name": "node-a",
      "enabled": true,
      "online": true,
      "last_seen": "2026-12-30T12:00:00+00:00",
      "worker_version": 20,
      "error_status": "",
      "sync_state": "synced"
    }
  }
}
```

### manage_cluster/manage_status

`PUT` ou `POST`. Habilita ou desabilita workers e o WireGuard no servidor primário, em uma única requisição. Tudo é verificado antes de qualquer alteração.

| Campo | Tipo | Obrigatório | Descrição |
|---|---|---|---|
| `workers` | object | Não | UUID de cada worker, com `true` ou `false`. |
| `primary_wireguard` | boolean | Não | Liga ou desliga o WireGuard no servidor primário. Só pode ser desligado no modo espelho. |
| `skip_reload` | boolean | Não | Salva sem iniciar nem parar as interfaces do servidor primário. |

Envie pelo menos um entre `workers` e `primary_wireguard`.

```bash
curl -X PUT https://vpn.example.com/api/v2/manage_cluster/manage_status/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"workers": {"xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": false}}'
```

Resposta (`200`):

```json
{
  "status": "success",
  "message": "Cluster updated successfully.",
  "apply": {
    "success": true,
    "message": "Workers apply the changes on their next synchronization."
  },
  "workers": {
    "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx": {"name": "node-a", "enabled": false, "changed": true}
  }
}
```

Os workers sincronizam cerca de uma vez por minuto. Se for desligar o servidor primário, confira antes se há um worker online.

## API antiga {#legacy-api}

Uma API mais antiga, só de leitura, ainda existe para as integrações que já a usam. Para qualquer coisa nova, prefira os endpoints acima.

Ela vem desligada. Para ligá-la, crie o arquivo `api_key` com um UUID aleatório no volume `wireguard`:

```bash
docker exec wireguard-webadmin sh -c 'python -c "import uuid; print(uuid.uuid4())" > /etc/wireguard/api_key && cat /etc/wireguard/api_key'
```

A chave vai no endereço e dá acesso a todas as instâncias. Todos estes usam `GET`:

| Endereço | O que retorna |
|---|---|
| `/api/instance_info/?key=KEY` | Configurações das instâncias, como porta, endereço e DNS |
| `/api/peer_list/?key=KEY` | Peers de cada instância, com seus endereços e o último handshake |
| `/api/wireguard_status/?key=KEY` | Estado em tempo real, como em [`wireguard_status`](#wireguard_status) |

Os dois primeiros aceitam `instance=wg0` para retornar uma única instância.

> [!WARNING]
> Chaves em endereços acabam nos logs de servidores e proxies. Exclua o arquivo para desligar esta API.
