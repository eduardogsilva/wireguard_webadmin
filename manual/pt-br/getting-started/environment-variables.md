---
title: Variáveis de ambiente
description: Todas as configurações disponíveis no arquivo .env.
weight: 40
source_hash: fc9fddfa94e2
---

# Variáveis de ambiente

Estas configurações ficam no arquivo `.env`, ao lado do `docker-compose.yml`. Depois de editá-lo, rode `docker compose up -d` para recriar os contêineres com os novos valores.

## Endereço e acesso {#address-and-access}

| Variável | Padrão | Descrição |
|---|---|---|
| `SERVER_ADDRESS` | Obrigatório | Endereço do painel como digitado no navegador, sem `https://`. Se não corresponder, o login falha com um erro de CSRF. |
| `EXTRA_ALLOWED_HOSTS` | Vazio | Outros endereços do painel, separados por vírgulas. Inclua a porta se não for a padrão: `panel.example.com,10.188.0.1:8000`. |
| `VPN_CLIENTS_CAN_ACCESS_DJANGO` | `False` | Permite que clientes da VPN abram o painel diretamente na porta 8000. |

Deixe `VPN_CLIENTS_CAN_ACCESS_DJANGO` desligado, a menos que você precise de uma entrada que não dependa do Caddy. Ao ligar, adicione também o endereço em `EXTRA_ALLOWED_HOSTS`, por exemplo `10.188.0.1:8000`. Essa conexão não usa HTTPS e passa por fora de qualquer política do App Gateway que proteja o painel.

## Geral {#general}

| Variável | Padrão | Descrição |
|---|---|---|
| `TIMEZONE` | Defina você mesmo | Fuso horário do servidor, como `Europe/Berlin`. Os agendamentos e as datas de expiração seguem este fuso. |
| `DEBUG_MODE` | `False` | Mostra páginas de erro detalhadas. Mantenha desligado em produção: elas revelam informações internas. |
| `WIREGUARD_MTU` | `1420` | MTU das interfaces e das configurações dos clientes, de 1280 a 9000. |

Depois de alterar `WIREGUARD_MTU`, instale a configuração de novo nos clientes. Até lá, eles mantêm o valor antigo.

## Aplicação das alterações {#applying-changes}

| Variável | Padrão | Descrição |
|---|---|---|
| `DISABLE_AUTO_APPLY` | `False` | Defina como `true` para aplicar as alterações você mesmo, pelos avisos do painel. |

Os agendamentos de peers e as sessões do VPN Portal sempre começam e terminam na hora certa, seja qual for esta configuração.

## Cache de status {#status-cache}

O painel lê o estado dos peers em intervalos regulares e guarda as leituras recentes, para que as páginas carreguem rápido e mostrem a taxa de transferência na hora.

| Variável | Padrão | Descrição |
|---|---|---|
| `WIREGUARD_STATUS_CACHE_ENABLED` | `True` | Liga o cache. [Clusters](../system/cluster.md) precisam dele. |
| `WIREGUARD_STATUS_CACHE_REFRESH_INTERVAL` | `60` | Segundos entre as leituras: `30`, `60`, `150` ou `300`. |
| `WIREGUARD_STATUS_CACHE_WEB_LOAD_PREVIOUS_COUNT` | `9` | Quantas leituras anteriores a lista de peers carrega, de 0 a 9. |
