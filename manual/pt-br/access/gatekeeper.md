---
title: Gatekeeper
description: Defina quem pode entrar nas suas aplicações e no VPN Portal, e como.
weight: 10
source_hash: d17877532fa8
---

# Gatekeeper

O Gatekeeper guarda as contas e os métodos de login usados pelo [App Gateway](app-gateway.md) e pelo [VPN Portal](vpn-portal.md). Configure tudo uma vez aqui e depois selecione onde precisar.

As contas do Gatekeeper não dão acesso ao painel. Essas são gerenciadas em [Configurar Usuários](../system/users.md).

## Métodos de autenticação {#authentication-methods}

| Método | Como as pessoas entram |
|---|---|
| **Senha Local** | Com um usuário e uma senha criados no Gatekeeper |
| **Senha de Uso Único (TOTP)** | Com um código de um aplicativo autenticador, normalmente como segunda etapa |
| **OpenID Connect (OIDC)** | Com uma conta que já existe, como Google ou Microsoft |
| **Código por Email** | Com um código de 6 dígitos enviado para o email da pessoa |
| **Lista de Endereços IP** | Nada para digitar: o acesso depende do endereço de onde a pessoa se conecta |

### Quais métodos podem ser combinados {#which-methods-can-be-combined}

Tudo o que você selecionar é exigido. Senha Local e TOTP juntos pedem a senha *e* o código.

Escolha uma forma de identificar a pessoa (Senha Local, OIDC ou Código por Email) e, se quiser uma verificação extra, adicione TOTP ou uma Lista de Endereços IP. As Listas de Endereços IP funcionam só no App Gateway.

## Senhas locais {#local-passwords}

1. Em **Métodos de Autenticação**, adicione um método do tipo **Senha Local**. Um só é suficiente.
2. Em **Grupos**, crie um grupo, como *Suporte*.
3. Em **Usuários**, crie os usuários e adicione-os ao grupo.
4. Selecione o método e o grupo em uma política de acesso ou em um perfil do VPN Portal.

Usuários sem grupo não conseguem entrar em lugar nenhum. As senhas precisam de pelo menos 8 caracteres, com uma letra maiúscula, uma minúscula e um número.

O email de um usuário serve só para sua referência. Ele não permite entrar com OIDC ou Código por Email.

## Códigos do autenticador (TOTP) {#authenticator-codes-totp}

Há duas formas de usar TOTP:

- **Um segredo por usuário**, definido no cadastro do usuário. É a melhor escolha, porque você pode trocar o segredo de uma pessoa sem afetar as outras.
- **Um segredo compartilhado**, definido no método de autenticação. Vale para quem não tem um próprio, inclusive para quem entra com OIDC ou Código por Email.

Ao definir um segredo, informe um código do aplicativo autenticador para confirmar que ele funciona.

## OpenID Connect

Você precisa registrar uma aplicação no seu provedor, que fornece um client ID e um client secret.

1. No provedor, crie uma *aplicação web* e adicione os endereços de redirecionamento de que você precisa:

   | Usado por | Endereço de redirecionamento |
   |---|---|
   | App Gateway | `https://app.example.com/auth-gateway/login/oidc/callback`, um para cada hostname publicado |
   | VPN Portal | `https://vpn.example.com/portal/oidc/callback/`, no endereço do painel |

2. No Gatekeeper, adicione um método do tipo **OpenID Connect (OIDC)** com o endereço do issuer, o client ID e o client secret.
3. Em **E-mails e Domínios Permitidos**, adicione quem pode entrar.

O provedor envia o navegador de volta para esses endereços, então basta que o navegador do usuário consiga acessá-los. Eles não precisam estar abertos para a internet.

### Google

- Issuer: `https://accounts.google.com`
- No console do Google Cloud, configure a tela de consentimento e crie um cliente OAuth do tipo *Aplicativo da Web*.
- Enquanto o aplicativo do Google estiver em modo de teste, só os usuários de teste cadastrados lá conseguem entrar.

### Microsoft

- Issuer: `https://login.microsoftonline.com/<tenant-id>/v2.0`
- Use o ID do seu próprio tenant. Os endereços compartilhados `common`, `organizations` e `consumers` não são aceitos, porque permitem contas de qualquer organização.

### Permitir qualquer conta do provedor {#allow-any-account-of-the-provider}

Esta opção ignora a lista de emails permitidos. Use só com um provedor em que todas as contas sejam suas, como um servidor Keycloak da sua empresa. Ela não está disponível para o Google, onde qualquer pessoa pode criar uma conta.

## Códigos por email {#email-codes}

A pessoa informa o email e recebe um código válido por 10 minutos. Não há senha para lembrar, o que torna este método prático para convidados.

Ele precisa das [configurações de email](../system/email.md) funcionando e de pelo menos um cadastro em **E-mails e Domínios Permitidos**. A página de login não revela se um endereço é permitido, então quem nunca recebe o código pode simplesmente não estar na lista.

## Emails e domínios permitidos {#allowed-emails-and-domains}

OIDC e Código por Email só aceitam os endereços cadastrados aqui. Uma lista vazia recusa todo mundo.

- Um **email** permite uma pessoa.
- Um **domínio** permite todos os endereços dele. Subdomínios não estão incluídos: `example.com` não cobre `sales.example.com`.
- Um email tem prioridade sobre o domínio dele. Para bloquear uma pessoa de um domínio permitido, adicione o email dela e desabilite-o.

## Listas de endereços IP {#ip-address-lists}

Cada registro permite ou nega um endereço ou uma rede, como `203.0.113.0/24`. Quando vários combinam, vale o mais específico, então você pode permitir uma rede e negar um endereço dela. Endereços que não combinam com nada são recusados.

Se o servidor está atrás de uma CDN ou de outro proxy, ele pode ver o endereço do proxy em vez do endereço do visitante. Verifique isso antes de confiar em uma lista de IPs.

## Acesso temporário {#temporary-access}

Usuários, emails, domínios e endereços IP têm as mesmas três configurações:

| Configuração | Descrição |
|---|---|
| **Habilitado** | Desligue para suspender o acesso sem excluir o cadastro. |
| **Válido a partir de** | O acesso começa neste momento. Deixe vazio para começar imediatamente. |
| **Válido até** | O acesso termina neste momento. Deixe vazio para nunca expirar. |

A lista mostra se cada cadastro está ativo, agendado, expirado ou desabilitado. Perder o acesso também encerra as sessões abertas: o App Gateway pede um novo login na próxima requisição, e as sessões do VPN Portal terminam em cerca de um minuto.

> [!WARNING]
> Um endereço IP com a ação **Negar** deixa de bloquear quando é desabilitado ou expira.
