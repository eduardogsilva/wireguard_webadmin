---
title: Segurança do App Gateway
description: Limites de sessão, proteção contra força bruta, bloqueio de scanners e sessões ativas.
weight: 30
source_hash: cef7a161b081
---

# Segurança do App Gateway

Estas configurações valem para todas as aplicações. Uma aplicação também pode ter as suas próprias, que substituem as globais.

Os valores padrão atendem à maioria das instalações.

## Sessões {#sessions}

| Configuração | Padrão | Descrição |
|---|---|---|
| **Duração da sessão** | 12 horas | Contada a partir do login. Depois disso, é preciso entrar de novo, mesmo que a pessoa esteja usando a aplicação. |
| **Tempo limite de inatividade** | Desligado | Encerra a sessão após um período sem uso: no mínimo 10 minutos, ou `0` para desligar. |
| **Cookie de sessão persistente** |  | Mantém a pessoa conectada depois que ela fecha o navegador. |

## Proteção contra tentativas de adivinhar senhas {#protection-against-password-guessing}

| Configuração | Padrão | Descrição |
|---|---|---|
| **Limite de logins (tentativas por minuto)** | 5 | Conta todas as tentativas, certas ou erradas. |
| **Tentativas com falha por hora, por IP** | 20 | Conta só senhas e códigos errados. `0` significa sem limite. |
| **Dificuldade do proof of work** | Normal | Faz o navegador resolver um pequeno cálculo antes do login. |
| **Dobrar a dificuldade após cada tentativa com falha** |  | Atrasa um endereço que continua errando. Volta ao normal após 15 minutos sem falhas. |

O proof of work roda em segundo plano, geralmente enquanto a pessoa digita. Não há imagens para identificar e nada é enviado a terceiros, mas testar milhares de senhas passa a custar caro. Celulares e computadores antigos demoram mais, então evite os níveis mais altos em aplicações públicas.

## Bloquear scanners {#block-scanners}

Scanners automáticos procuram arquivos que nunca deveriam ser públicos, como `/.env` ou `/wp-admin/`. Com **Bloquear IPs que acessarem um caminho honeypot** ligado, pedir um desses caminhos bloqueia o endereço por um tempo: 60 minutos, por padrão.

- Use apenas caminhos que não existem na sua aplicação. Se você publica um site WordPress, tire `/wp-admin/*` da lista.
- Adicione suas próprias redes em **Redes isentas do bloqueio de scanners**, para que um teste de segurança não bloqueie você.

Esta opção vem desligada.

> [!WARNING]
> Atrás de uma CDN ou de outro proxy, muitos visitantes podem compartilhar um endereço, e um único scanner poderia bloquear todos. Nesse caso, deixe o bloqueio de scanners desligado e defina **Tentativas com falha por hora, por IP** como `0`.

## Sessões ativas {#active-sessions}

A aba **Sessões** lista quem está conectado. Uma sessão aparece como online se foi usada nos últimos 10 minutos. **Encerrar sessão** desconecta a pessoa em todos os servidores do cluster.

Com OIDC, a pessoa pode continuar conectada no provedor e, assim, escolher a conta e voltar. Para remover o acesso de fato, desabilite ou exclua o cadastro dela no [Gatekeeper](gatekeeper.md#temporary-access).

## IPs restritos {#restricted-ips}

A aba **IPs restritos** lista os endereços bloqueados ou atrasados, e o motivo. Clique em **Liberar IP** para remover uma restrição, por exemplo quando um colega errou a senha muitas vezes. A lista é atualizada a cada 30 segundos, então a liberação pode demorar um pouco.

Endereços IPv6 são agrupados por rede `/64`, porque normalmente uma pessoa tem uma rede inteira desse tamanho.
