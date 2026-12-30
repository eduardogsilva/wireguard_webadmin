---
title: Email
description: Conecte um servidor SMTP para enviar convites e códigos de login.
weight: 20
source_hash: 112a5c2588b3
---

# Email

O WireGuard WebAdmin envia emails pelo seu próprio servidor SMTP. Ele é usado para:

- [Convites para VPN](../access/vpn-invite.md) enviados por email;
- logins com **Código por Email**, no App Gateway e no VPN Portal.

## Configuração inicial {#set-it-up}

Administradores encontram estas configurações em **Email**.

| Campo | Descrição |
|---|---|
| **Endereço**, **Porta** | O endereço do servidor SMTP. A porta 587 é comum com TLS, e a 465, com SSL. |
| **Criptografia** | TLS, SSL ou nenhuma. |
| **Usuário**, **Senha** | A conta que envia as mensagens. |
| **Endereço de Origem** | O remetente que as pessoas veem. Muitos provedores exigem que ele corresponda à conta. |
| **Habilitado** | Liga o envio de emails. |

Para testar as configurações, envie um [Convite para VPN](../access/vpn-invite.md) para você mesmo.

> [!IMPORTANT]
> Use uma conta só para isso, com uma senha de aplicativo se o seu provedor oferecer. Para o Código por Email, o App Gateway guarda uma cópia da senha, inclusive nos workers do cluster que publicam aplicações.

## As mensagens não são enviadas {#messages-are-not-sent}

- Muitos provedores de nuvem bloqueiam as portas SMTP de saída, geralmente a 25 e às vezes a 465 e a 587. Peça que liberem a porta ou use uma alternativa que o seu serviço de email ofereça, como a 2525.
- Se a conexão funciona mas as mensagens não chegam, verifique a pasta de spam e os registros SPF e DKIM do seu domínio.
