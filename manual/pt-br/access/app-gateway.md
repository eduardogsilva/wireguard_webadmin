---
title: App Gateway
description: Publique aplicações web por HTTPS e proteja-as com um login.
weight: 20
source_hash: 3777b18db705
---

# App Gateway

O App Gateway publica aplicações web pelo seu servidor. Os visitantes abrem `https://wiki.example.com`, e o servidor encaminha a requisição para a aplicação, que pode estar na sua rede, atrás de um peer ou em outro contêiner. Você também pode exigir um login antes, mesmo que a aplicação não tenha nenhum.

Ele está disponível quando você instala com o [arquivo Compose que inclui o Caddy](../getting-started/installation.md). Administradores o gerenciam, e usuários a partir do nível **Somente Visualização** podem vê-lo.

## Publicar uma aplicação {#publish-an-application}

Este exemplo publica uma wiki que roda em `http://10.188.0.20:3000`.

1. **Aponte o domínio para o servidor.** Crie um registro DNS para `wiki.example.com`.
2. **Crie a aplicação.** Em **App Gateway**, abra **Aplicações** e adicione uma. Em **Upstream**, informe `http://10.188.0.20:3000`.
3. **Adicione o host.** Na página da aplicação, clique em **Adicionar Host**, informe `wiki.example.com` e escolha o tipo de [certificado](#certificates).
4. **Escolha quem pode abri-la.** Crie uma [política de acesso](#access-policies). Depois, na página da aplicação, clique em **Configurar Política** e selecione-a como padrão.

> [!IMPORTANT]
> Uma aplicação sem política padrão recusa todos os visitantes. Se você vir uma página de acesso negado logo após publicar, quase sempre é esse o motivo.

### Opções do upstream {#upstream-options}

| Opção | Quando usar |
|---|---|
| **Permitir certificado inválido/auto assinado** | A aplicação usa HTTPS com um certificado próprio. Comum em roteadores e NAS. |
| **Enviar o endereço do upstream como Host** | A aplicação escolhe o site pelo nome, como fazem hospedagens compartilhadas e serviços de nuvem. Nos outros casos, deixe desligado, para que a aplicação saiba qual é o seu endereço público. |

O upstream é só um endereço e uma porta, sem caminho: `http://10.188.0.20:3000`, e não `http://10.188.0.20:3000/wiki`.

## Políticas de acesso {#access-policies}

| Tipo | Resultado |
|---|---|
| **Público** | Qualquer pessoa pode abrir, sem login |
| **Protegido** | Os visitantes entram com os métodos do [Gatekeeper](gatekeeper.md) que você selecionar |
| **Negar** | Ninguém pode abrir |

Em uma política protegida, selecione os métodos de autenticação e, com Senha Local, os grupos permitidos. A mesma política pode proteger várias aplicações.

Para definir quanto duram as sessões, limitar tentativas de senha, bloquear scanners ou desconectar alguém, veja [Segurança do App Gateway](app-gateway-security.md).

## Rotas {#routes}

Use rotas para aplicar outra política a uma parte da aplicação. Por exemplo, um site pode ser público e a área administrativa exigir login:

| Rota | Prefixo do caminho | Política |
|---|---|---|
| Administração | `/admin` | Protegido |
| Todo o resto | *(política padrão)* | Público |

Vale o caminho mais longo que combinar, então `/admin/reports` tem prioridade sobre `/admin` nas páginas que cobre. **Ordem** só muda a ordem em que as rotas são listadas. O caminho `/auth-gateway` é reservado para as páginas de login.

## Certificados {#certificates}

| Tipo | Como funciona |
|---|---|
| **Certificado confiável (validação HTTP)** | O domínio precisa apontar para este servidor, com a porta 80 ou 443 aberta para a internet. A opção mais simples para aplicações públicas. |
| **Certificado confiável (validação DNS)** | Comprova que o domínio é seu por meio de um registro DNS. Funciona para aplicações internas que não são acessíveis pela internet. |
| **Certificado autoassinado** | Funciona em qualquer lugar, mas os navegadores mostram um aviso. A única opção para endereços IP. |

Com **Usar um certificado autoassinado se o certificado confiável não puder ser emitido**, a aplicação continua acessível, com um aviso no navegador, até o certificado confiável ficar pronto.

Se a validação falhar, corrija a causa antes de clicar em **Tentar emitir o certificado novamente**. O Let's Encrypt aceita só 5 tentativas com falha por hora para cada hostname.

### Configurar a validação DNS {#set-up-dns-validation}

No momento, a validação DNS funciona com a Cloudflare.

1. Na Cloudflare, crie um token de API com as permissões **Zone / Zone / Read** e **Zone / DNS / Edit** para o seu domínio.
2. Em **App Gateway > Credenciais DNS**, adicione uma credencial com esse token.
3. Selecione a credencial no host.

Se o seu domínio usa outro provedor de DNS, ainda é possível delegar a validação a um domínio hospedado na Cloudflare. Preencha **Domínio de delegação** na credencial, por exemplo `acme.example.net`. Depois, crie este registro uma única vez no seu provedor, para cada host:

```text
_acme-challenge.wiki.example.com  CNAME  wiki.example.com.acme.example.net
```

## Proteger o próprio painel {#protect-the-panel-itself}

A aplicação **wireguard_webadmin** é o painel. Ela já existe por padrão, e os hosts dela vêm de `SERVER_ADDRESS` e `EXTRA_ALLOWED_HOSTS`. Aplique uma política protegida para exigir um login do Gatekeeper antes mesmo de alguém ver a página de login do painel.

Alguns endereços do painel são usados por pessoas ou sistemas que não conseguem passar por esse login. Mantenha abertos os que você usa, adicionando rotas com uma política pública:

| Prefixo do caminho | Necessário para |
|---|---|
| `/portal` | O [VPN Portal](vpn-portal.md) |
| `/invite` | [Convites para VPN](vpn-invite.md) |
| `/api` | A [API](../api/overview.md) e os workers de um [cluster](../system/cluster.md) |

Todos eles têm autenticação própria. *Público*, aqui, só significa que o App Gateway não pede mais um login.

> [!TIP]
> Se um erro deixar você do lado de fora, é possível [remover a política pela linha de comando](../troubleshooting/recovery.md#the-app-gateway-blocks-the-panel).

## Aplicar as alterações {#apply-changes}

As alterações são aplicadas automaticamente. Se a aplicação automática estiver desligada, a página mostra um aviso com o botão **Exportar agora**. Enquanto você não clicar nele, o gateway continua usando a configuração anterior.
