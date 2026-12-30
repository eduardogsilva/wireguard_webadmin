---
title: Documentação
description: Instale, configure e use o WireGuard WebAdmin.
weight: 1
source_hash: 5474fea380d8
---

# Documentação do WireGuard WebAdmin

O WireGuard WebAdmin é uma interface web self-hosted para o WireGuard. Ele gerencia seus servidores VPN e os peers deles, e reúne o que costuma acompanhar uma VPN: firewall, DNS, histórico de tráfego, acesso self-service para os usuários e um gateway que publica aplicações internas protegidas por login.

## Comece aqui {#start-here}

1. [Visão geral](getting-started/overview.md): o que cada parte faz e como elas se encaixam.
2. [Instalação](getting-started/installation.md): coloque os contêineres para rodar.
3. [Primeiros passos](getting-started/first-steps.md): do painel vazio a um dispositivo conectado.

## Encontre o que você precisa {#find-what-you-need}

| Quero... | Leia |
|---|---|
| Adicionar um celular ou notebook à VPN | [Peers](vpn/peers.md) |
| Enviar a alguém a configuração da VPN | [Convite para VPN](access/vpn-invite.md) |
| Deixar que as pessoas entrem e obtenham o próprio acesso à VPN | [VPN Portal](access/vpn-portal.md) |
| Permitir o acesso à VPN só em certos horários | [Agendador](vpn/scheduler.md) |
| Publicar uma aplicação web interna protegida por login | [App Gateway](access/app-gateway.md) |
| Gerenciar os usuários do VPN Portal e do App Gateway | [Gatekeeper](access/gatekeeper.md) |
| Entrar com Google, Microsoft ou outro provedor | [Gatekeeper: OpenID Connect](access/gatekeeper.md#openid-connect) |
| Controlar o que os peers podem acessar | [Firewall](network/firewall.md) e [Modelos de roteamento](vpn/routing-templates.md) |
| Rodar o WireGuard em mais de um servidor | [Cluster](system/cluster.md) |
| Automatizar tarefas | [Visão geral da API](api/overview.md) e [Referência da API](api/reference.md) |
| Resolver um problema | [Solução de problemas](troubleshooting/common-problems.md) |

## Todas as páginas {#all-pages}

### Introdução {#getting-started}

- [Visão geral](getting-started/overview.md)
- [Instalação](getting-started/installation.md)
- [Primeiros passos](getting-started/first-steps.md)
- [Variáveis de ambiente](getting-started/environment-variables.md)
- [Atualização e backup](getting-started/upgrade-and-backup.md)

### WireGuard

- [Instâncias](vpn/instances.md)
- [Peers](vpn/peers.md)
- [Servidores remotos como peers](vpn/remote-servers.md)
- [Modelos de roteamento](vpn/routing-templates.md)
- [Agendador](vpn/scheduler.md)
- [Perfis de velocidade](vpn/speed-profiles.md)
- [Histórico de tráfego](vpn/traffic-history.md)

### Acesso {#access}

- [Gatekeeper](access/gatekeeper.md)
- [App Gateway](access/app-gateway.md)
- [Segurança do App Gateway](access/app-gateway-security.md)
- [VPN Portal](access/vpn-portal.md)
- [Como usar o VPN Portal](access/vpn-portal-user-guide.md)
- [Convite para VPN](access/vpn-invite.md)

### Rede {#network}

- [DNS](network/dns.md)
- [Firewall](network/firewall.md)

### Sistema {#system}

- [Usuários e permissões](system/users.md)
- [Email](system/email.md)
- [Cluster](system/cluster.md)
- [Console](system/console.md)

### API

- [Visão geral da API](api/overview.md)
- [Referência da API](api/reference.md)

### Solução de problemas {#troubleshooting}

- [Problemas comuns](troubleshooting/common-problems.md)
- [Recuperar o acesso](troubleshooting/recovery.md)
