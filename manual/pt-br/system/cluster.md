---
title: Cluster
description: Rode o WireGuard em vários servidores, gerenciados por um único painel.
weight: 30
source_hash: 740e3b41dc55
---

# Cluster

Um cluster tem um **servidor primário**, que roda o painel, e um ou mais **workers**. Você gerencia tudo no primário, e os workers recebem dele a configuração.

## Escolher um modo {#choose-a-mode}

|  | Espelho | Distribuído |
|---|---|---|
| **Instâncias** | Todos os servidores rodam todas elas | Cada instância roda em um servidor |
| **Os peers se conectam a** | Qualquer servidor | O servidor da instância deles |
| **Ideal para** | Disponibilidade e servidores em várias regiões | Locais separados ou divisão da carga |

No modo espelho, cada servidor só roteia para os peers conectados a ele. Dois peers em servidores diferentes não se comunicam pela VPN, então o modo distribuído é mais adequado se você precisa de caminhos fixos entre locais.

No modo distribuído, as regras de firewall não podem ser vinculadas a uma interface específica, como `wg0`. Use endereços ou `wg+`.

## Configurar o cluster {#set-up-the-cluster}

### 1. Habilite-o no servidor primário {#1-enable-it-on-the-primary-server}

Abra **Cluster**, vá às configurações, escolha o modo e ligue **Cluster Habilitado**. O [cache de status](../getting-started/environment-variables.md#status-cache) precisa estar ligado, como já vem por padrão.

### 2. Adicione um worker {#2-add-a-worker}

Adicione um worker e preencha o formulário:

| Campo | Descrição |
|---|---|
| **Nome** | Identifica o worker. |
| **Endereço do Host** | O endereço que os clientes usam para se conectar a este worker. Ele é gravado na configuração deles. |
| **País**, **Cidade** | Exibidos para as pessoas quando elas escolhem um servidor. |
| **Token** | O segredo que o worker usa para se identificar. Trate-o como uma senha. |
| **Bloqueio de IP**, **Endereço IP** | Aceita o worker só a partir desse endereço. |

### 3. Inicie o worker {#3-start-the-worker}

No outro servidor, com o Docker instalado:

1. Crie um diretório e baixe um dos arquivos Compose:

   | Arquivo | O que o worker roda |
   |---|---|
   | `cluster_node.yml` | WireGuard, firewall e DNS |
   | `cluster_node-gateway.yml` | O mesmo, mais o App Gateway. Precisa das portas 80 e 443. |

   ```bash
   mkdir wireguard_worker && cd wireguard_worker
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/cluster_node.yml
   ```

2. Crie o arquivo `.env`:

   ```env
   MASTER_SERVER_ADDRESS=https://vpn.example.com
   TOKEN=the-token-shown-in-the-panel
   TIMEZONE=America/New_York
   ```

3. Inicie:

   ```bash
   docker compose up -d
   ```

Abra as portas UDP das suas instâncias também neste servidor. Em um ou dois minutos, o worker aparece no painel como online e sincronizado.

> [!NOTE]
> Se o painel é protegido pelo App Gateway, adicione uma rota pública para `/api`. Os workers não conseguem passar por uma página de login.

### 4. Dê aos clientes o servidor certo {#4-give-clients-the-right-server}

Ao baixar uma configuração ou enviar um convite no modo espelho, escolha o servidor em que o cliente deve se conectar. No modo distribuído, escolha o **Servidor** de cada instância no formulário dela, e as configurações o usam automaticamente.

## Publicar aplicações nos workers {#publish-applications-on-workers}

Workers que usam `cluster_node-gateway.yml` podem publicar aplicações do [App Gateway](../access/app-gateway.md). Selecione-os na aplicação.

- Aponte o domínio da aplicação para o worker.
- Use a validação DNS ou um certificado autoassinado. A validação HTTP não está disponível nos workers. O servidor primário obtém os certificados e os envia aos workers.

## Usar o primário só como painel {#use-the-primary-only-as-a-panel}

No modo espelho, desligue **Habilitar WireGuard Principal** para deixar a VPN com os workers. O primário então para suas interfaces e deixa de ser oferecido aos clientes.

## Verificar os workers {#check-the-workers}

A lista mostra se cada worker está online e sincronizado. Um worker é considerado offline depois de 10 minutos sem contato. Abra um deles para ver o estado de cada parte da configuração e dos serviços.

| Mensagem | O que fazer |
|---|---|
| **Worker não está habilitado** | Habilite-o no painel. |
| **Cluster não está habilitado** | Ligue **Cluster Habilitado**. |
| O bloqueio de IP está habilitado, mas o endereço é diferente | Corrija o **Endereço IP** ou desligue **Bloqueio de IP**. |
| **A atualização do worker é necessária** | [Atualize o worker](#update-the-workers). |

Se o primário ficar offline, os workers continuam rodando com a última configuração que receberam. Um worker que você desabilita desliga as interfaces dele.

## Atualizar os workers {#update-the-workers}

Atualize primeiro o [servidor primário](../getting-started/upgrade-and-backup.md). Depois, em cada worker:

```bash
docker compose pull
docker compose up -d
```

> [!WARNING]
> Um worker antigo demais para o servidor primário para suas interfaces e aplicações publicadas até você atualizá-lo. Planeje atualizar os workers logo depois do primário.

## Trocar entre os dois arquivos Compose {#switch-between-the-two-compose-files}

Baixe o outro arquivo por cima do `docker-compose.yml` e rode:

```bash
docker compose up -d --remove-orphans
```

## Remover um worker {#remove-a-worker}

No modo distribuído, mova antes as instâncias dele para outro servidor. Depois, pare os contêineres no worker e exclua-o do painel.
