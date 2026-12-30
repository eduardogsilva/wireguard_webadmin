---
title: Visão geral
description: As partes do WireGuard WebAdmin e como elas funcionam juntas.
weight: 10
source_hash: 1ed26aacdee4
---

# Visão geral

## Conceitos principais {#main-concepts}

- **Instância**: uma interface WireGuard no servidor, como `wg0`. Cada instância tem sua própria porta, suas chaves e sua rede privada.
- **Peer**: um dispositivo ou servidor remoto que pertence a uma instância. Um peer tem suas próprias chaves e um endereço na rede da instância.
- **Gatekeeper**: gerencia os usuários do VPN Portal e do App Gateway, e como eles entram: senhas, códigos de autenticador, provedores OpenID Connect ou códigos por email.
- **App Gateway**: um proxy reverso que publica aplicações web por HTTPS e pode exigir antes um login do Gatekeeper.
- **VPN Portal**: uma página em que as pessoas entram com uma conta do Gatekeeper e gerenciam o próprio acesso à VPN.
- **Usuários do painel**: as contas que gerenciam o WireGuard WebAdmin. Elas são separadas dos usuários do Gatekeeper: um usuário do painel não entra no VPN Portal, e um usuário do Gatekeeper não abre o painel.

## Qual recurso de acesso devo usar? {#which-access-feature-should-i-use}

| Recurso | Ideal para | Quem cria o peer |
|---|---|---|
| Download ou código QR | Seus próprios dispositivos | Você |
| [Convite para VPN](../access/vpn-invite.md) | Enviar uma configuração a uma pessoa | Você |
| [VPN Portal](../access/vpn-portal.md) | Equipes, acesso temporário e acesso que exige login periódico | O usuário, dentro das regras que você define |
| [App Gateway](../access/app-gateway.md) | Aplicações web que as pessoas abrem no navegador, sem VPN | Ninguém: não é preciso um peer |

### Onde entra o Gatekeeper {#where-gatekeeper-fits-in}

O VPN Portal e o App Gateway não têm usuários próprios. Os dois dependem do [Gatekeeper](../access/gatekeeper.md), onde você gerencia contas, grupos e métodos de login em um só lugar:

|  | Gatekeeper | VPN Portal | App Gateway |
|---|---|---|---|
| **Define** | Quem são as pessoas e como elas entram | Quem recebe acesso à VPN, por quanto tempo e em quantos dispositivos | Quem pode abrir cada aplicação |
| **Você cria** | Usuários, grupos, emails e domínios permitidos, métodos de autenticação | Perfis | Aplicações e políticas de acesso |

A mesma conta pode funcionar nos dois. Por exemplo, alguém do grupo *Suporte* pode usar a VPN e abrir a wiki interna com a mesma senha. Quando você desabilita essa conta no Gatekeeper, a pessoa perde o acesso aos dois.

Configure o Gatekeeper antes de criar um perfil do VPN Portal ou de proteger uma aplicação. Aplicações públicas não precisam dele.

## Contêineres {#containers}

| Contêiner | Função |
|---|---|
| `wireguard-webadmin` | O painel, as interfaces WireGuard e o firewall |
| `wireguard-webadmin-cron` | Executa tarefas agendadas, como os agendamentos de peers e o fim das sessões do VPN Portal |
| `wireguard-webadmin-rrdtool` | Registra o histórico de tráfego |
| `wireguard-webadmin-dns` | Responde às consultas DNS dos clientes da VPN |
| `wireguard-webadmin-caddy` | Cuida do HTTPS e do App Gateway |
| `wireguard-webadmin-auth-gateway` | Mostra a página de login das aplicações protegidas e verifica o acesso |

Os dois últimos só fazem parte do arquivo Compose que inclui o Caddy.

## Aplicação das alterações {#applying-changes}

Por padrão, a maioria das alterações vale assim que você salva. Quando algo ainda precisa ser aplicado, o painel mostra um aviso com o botão para isso.

Alterações nas instâncias e no firewall são a exceção. Elas mostram o aviso **Atualização Necessária**, com duas opções:

- **Atualizar e recarregar o serviço** atualiza os peers e mantém as conexões atuais.
- **Atualizar e reiniciar o serviço** para e inicia as interfaces. Use para uma instância nova, um endereço novo ou alterações no firewall. Os clientes conectados são interrompidos por um momento.

Para revisar e aplicar cada alteração você mesmo, defina [`DISABLE_AUTO_APPLY`](environment-variables.md#applying-changes) como `true`.
