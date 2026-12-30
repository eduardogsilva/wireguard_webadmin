---
title: Primeiros passos
description: Crie uma instância, adicione um peer e conecte um dispositivo.
weight: 30
source_hash: 2c185d1f8b91
---

# Primeiros passos

Este guia leva você de um painel vazio a um celular ou notebook conectado.

## 1. Crie uma instância {#1-create-an-instance}

1. Vá em **WireGuard** e clique em **Criar Instância**.
2. Confira o **Endereço Público**. É o endereço em que os clientes se conectam, então precisa ser um domínio ou IP que eles alcancem pela internet, como `vpn.example.com`.
3. Mantenha os valores sugeridos no restante. Você terá a porta `51820` e a rede `10.188.0.0/24`, com o servidor em `10.188.0.1`.
4. Salve e clique em **Atualizar e reiniciar o serviço** no aviso do topo.

A instância agora aparece na página **Estado**.

## 2. Adicione um peer {#2-add-a-peer}

1. Vá em **Peers** e clique em **Criar Peer**.
2. O peer é criado na hora, com chaves e o próximo endereço livre. Dê a ele um nome fácil de reconhecer, como *Celular da Maria*.

## 3. Conecte o dispositivo {#3-connect-the-device}

Instale o [aplicativo WireGuard](https://www.wireguard.com/install/) no dispositivo e abra o peer no painel:

- **No celular**, mostre o código QR e leia-o pelo aplicativo WireGuard.
- **No computador**, baixe o arquivo de configuração e importe-o no aplicativo.

Ligue o túnel. Depois de alguns segundos, a lista de peers mostra um **Último Handshake** recente.

> [!NOTE]
> O arquivo de configuração contém a chave privada do dispositivo. Quem o tiver pode se conectar como esse dispositivo, então compartilhe-o por um canal seguro ou use um [Convite para VPN](../access/vpn-invite.md).

## 4. Verifique a conexão {#4-check-the-connection}

Com o túnel ligado, abra qualquer site. Por padrão, todo o tráfego do dispositivo passa pela VPN e sai para a internet pelo seu servidor, e as consultas DNS são respondidas pelo serviço de DNS integrado.

Se conectar mas as páginas não abrirem, veja [Solução de problemas](../troubleshooting/common-problems.md#the-client-connects-but-has-no-internet-access).

## E agora? {#what-next}

- Envie só parte do tráfego pela VPN com [Modelos de roteamento](../vpn/routing-templates.md).
- Bloqueie anúncios e malware com [listas de filtro DNS](../network/dns.md#filter-lists).
- Deixe que as pessoas gerenciem o próprio acesso com o [VPN Portal](../access/vpn-portal.md).
- Configure os [backups](upgrade-and-backup.md#back-up).
