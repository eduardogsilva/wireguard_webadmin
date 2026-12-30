---
title: Convite para VPN
description: Envie a alguém um link temporário para a configuração da VPN.
weight: 60
source_hash: 7465ffd7f4bc
---

# Convite para VPN

Um Convite para VPN é um link temporário para a configuração de um peer. A pessoa abre o link, informa uma senha e recebe o código QR, o arquivo de configuração e os links para baixar o WireGuard.

Use-o para entregar uma única configuração. Se as pessoas precisam voltar com frequência, considere o [VPN Portal](vpn-portal.md).

## Configuração inicial {#set-it-up}

Um administrador faz isto uma única vez, em **Convite para VPN**.

| Configuração | Descrição |
|---|---|
| **Endereço do Convite** | O endereço público dos convites. Precisa usar HTTPS e terminar com `/invite/`, como `https://vpn.example.com/invite/`. |
| **Nível de Acesso Requerido** | O nível mais baixo de usuário que pode criar convites. |
| **Expira em (minutos)** | Quanto tempo um convite dura, de 1 minuto a 24 horas. O padrão é 30 minutos. |
| **Senha Aleatória** | Cria uma senha diferente para cada convite. Recomendado. Se você desligar, todos os convites usam a **Senha Padrão**. |

Você também pode editar o texto da página web, os botões de download e as mensagens de email, WhatsApp e SMS. Nas mensagens, `{invite_url}` vira o link e é obrigatório, e `{expire_minutes}` vira a duração.

Para enviar convites por email, ligue **Email Habilitado** aqui e preencha as [configurações de email](../system/email.md).

## Enviar um convite {#send-an-invite}

1. Em **Peers**, abra a visualização do peer e clique em **Convite para VPN**.
2. Informe um email ou telefone e escolha como enviar, ou copie o texto.
3. Envie a senha por outro canal, como uma ligação.

A senha não faz parte da mensagem. Se alguém interceptar o link, ainda assim não consegue abrir a configuração.

O convite pode ser aberto quantas vezes for preciso até expirar. Você pode renová-lo ou excluí-lo antes disso. Excluir um convite não afeta o peer: se a configuração já foi baixada, ela continua funcionando.
