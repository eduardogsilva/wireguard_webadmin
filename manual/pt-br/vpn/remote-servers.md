---
title: Servidores remotos como peers
description: Conecte este servidor a outro servidor WireGuard.
weight: 30
source_hash: 98d46fbee96e
---

# Servidores remotos como peers

Normalmente, os peers se conectam ao seu servidor. Quando um peer tem um **Endpoint**, é o seu servidor que faz a conexão. Use isso para se ligar ao roteador de um escritório, a uma rede na nuvem ou a outro servidor WireGuard.

## Configuração inicial {#set-it-up}

1. Crie um peer na instância que vai fazer a conexão.
2. Abra **Chaves** e informe a chave pública do servidor remoto. A chave pré-compartilhada é opcional e precisa ser a mesma nos dois lados.
3. Abra **Endpoint** e informe o endereço do servidor remoto, como `office.example.com:51820`. Coloque endereços IPv6 entre colchetes: `[2001:db8::1]:51820`.
4. Defina o endereço principal do peer como o endereço do servidor remoto dentro do túnel. Ele pode estar fora da rede da sua instância.
5. Adicione as redes que você quer acessar por ele como IPs permitidos no lado do servidor, como `192.168.50.0/24`.

No servidor remoto, adicione sua instância como um peer: use a chave pública da instância e permita as redes da sua VPN.

## O que muda nestes peers {#what-is-different-about-these-peers}

- Eles não têm arquivo de configuração, código QR nem Convite para VPN, porque o servidor remoto tem a sua própria configuração.
- Em um [cluster espelho](../system/cluster.md), só um servidor faz a conexão. Escolha-o em **Servidor conectado** ou deixe vazio para o servidor primário. As redes remotas só podem ser acessadas por peers conectados a esse mesmo servidor.

## Se não conectar {#if-it-does-not-connect}

- Compare as chaves públicas. Cada lado precisa ter a chave pública do outro.
- Verifique se a porta UDP do servidor remoto está aberta para a internet.
- Verifique as rotas no lado remoto. Sem uma rota de volta para a rede da sua VPN, as respostas nunca chegam.
- Verifique o [firewall](../network/firewall.md). O tráfego entre duas instâncias precisa de **Permitir tráfego entre Instâncias** ou de uma regra que o aceite.
