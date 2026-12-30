---
title: VPN Portal
description: Deixe que as pessoas entrem e gerenciem o próprio acesso à VPN, dentro das regras que você define.
weight: 40
source_hash: 8179d594a2f7
---

# VPN Portal

Com o VPN Portal, as pessoas entram em uma página web, adicionam seus dispositivos e ligam o próprio acesso à VPN. O acesso dura o tempo que você decidir e termina sozinho.

Você define as regras em um **perfil**: quem pode usá-lo, por quanto tempo, em quantos dispositivos e o que é possível acessar. Crie um perfil para cada grupo com necessidades diferentes, como *Equipe* e *Terceiros*.

| Nível | O que pode fazer |
|---|---|
| **Somente Visualização** | Ver dispositivos e sessões |
| **Gerente de Peers** | Aprovar, bloquear e remover dispositivos, e encerrar sessões |
| **Administrador** | Gerenciar perfis |

## Criar um perfil {#create-a-profile}

Antes de começar, crie pelo menos um [método de autenticação](gatekeeper.md) no Gatekeeper.

1. Vá em **VPN Portal > Perfis** e adicione um perfil.
2. Em **Perfil**, informe um nome e um **Endereço da página**. Com `staff`, as pessoas abrem `https://vpn.example.com/portal/staff/`.
3. Selecione a instância e os métodos de autenticação. Com Senha Local, selecione também os grupos permitidos.
4. Revise as outras abas e salve.
5. Abra a página em uma janela anônima do navegador e entre para testar.
6. Envie o endereço aos seus usuários, junto com o [guia do usuário](vpn-portal-user-guide.md).

Não existe uma lista pública de perfis, então as pessoas precisam do endereço completo.

> [!NOTE]
> Se o painel é protegido pelo App Gateway, adicione uma rota pública para `/portal`. Veja [Proteger o próprio painel](app-gateway.md#protect-the-panel-itself).

## Configurações do perfil {#profile-settings}

### Sessão {#session}

| Configuração | Descrição |
|---|---|
| **Duração da sessão (horas)** | Quanto tempo o acesso dura, contado do momento em que o usuário entra. O padrão é 12 horas. |
| **Perfil de Agendamento** | Permite o acesso só nos dias e horários definidos no [Agendador](../vpn/scheduler.md). As sessões abertas terminam quando o período permitido acaba. Veja [Usar no VPN Portal](../vpn/scheduler.md#use-it-in-the-vpn-portal). |
| **Válido a partir de**, **Válido até** | Datas entre as quais o perfil funciona. |
| **Quando a sessão terminar** | **Suspender o peer** mantém a configuração, e da próxima vez o usuário só precisa entrar de novo. **Excluir o peer** exige uma configuração nova a cada sessão e também exclui o histórico de tráfego. |

Suspender é a escolha certa para a maioria das equipes. Exclua o peer quando uma configuração nunca puder ser usada duas vezes.

### Rede {#network}

| Configuração | Descrição |
|---|---|
| **Rede reservada** | Uma faixa da instância usada só por este perfil, como `10.188.0.128/26`. |
| **Modelo de Roteamento** | As [rotas](../vpn/routing-templates.md) dos dispositivos. Vazio usa o padrão da instância. |
| **Perfil de Velocidade** | Os [limites de velocidade](../vpn/speed-profiles.md) dos dispositivos. Vazio usa o padrão da instância. |
| **Grupo de Peers** | Adiciona os dispositivos a um [grupo de peers](../system/users.md#peer-groups), para que usuários do painel com acesso limitado possam vê-los. |

Uma rede reservada é a forma mais fácil de escrever regras de firewall para um perfil inteiro: use a faixa como origem. Alterações nestas configurações valem só para dispositivos novos.

> [!IMPORTANT]
> As rotas só dizem ao dispositivo o que enviar pela VPN. Para limitar de fato o que os usuários acessam, ligue **Forçar Política de Roteamento** no modelo de roteamento ou escreva regras de firewall.

### Dispositivos {#devices}

| Configuração | Descrição |
|---|---|
| **Dispositivos por conta** | Quantos dispositivos cada pessoa pode ter. O padrão é 1, e `0` significa sem limite. |
| **Exigir aprovação para o primeiro dispositivo** | Ninguém se conecta até você aprovar. |
| **Permitir solicitações de mais dispositivos** | Quem atinge o limite pode pedir mais um dispositivo, que fica aguardando sua aprovação. |
| **Exibir a configuração somente uma vez** | Apaga a chave privada do servidor depois que o usuário abre a configuração. Se ele a perder, gera uma nova. |
| **Impedir que os usuários removam os próprios dispositivos** | Só administradores podem removê-los. Útil para preservar o histórico de tráfego. |
| **Remover dispositivos sem uso após (dias)** | Contados a partir do fim da última sessão. |

## Aprovar dispositivos {#approve-devices}

Os dispositivos que aguardam aprovação aparecem em **Solicitações**, e o menu mostra quantos são. Aprove ou recuse cada um. Os usuários não são avisados: eles veem o resultado quando voltam à página.

## Gerenciar dispositivos {#manage-devices}

| Ação | Resultado |
|---|---|
| **Bloquear** | Encerra o acesso na hora. O dispositivo continua na lista, e qualquer dispositivo novo dessa pessoa precisa de aprovação. |
| **Desbloquear** | Permite que a pessoa volte a usar o dispositivo. |
| **Remover** | Exclui o dispositivo, a configuração e o histórico de tráfego dele. A pessoa pode adicioná-lo de novo. |

Para impedir que alguém use a VPN, desabilite a conta dessa pessoa no [Gatekeeper](gatekeeper.md#temporary-access). Só remover o dispositivo não basta, porque ela poderia entrar e adicioná-lo de novo.

## Gerenciar sessões {#manage-sessions}

**Sessões** lista as sessões atuais e as dos últimos 90 dias, com o motivo do fim de cada uma. Encerrar uma sessão corta o acesso em instantes, e a pessoa precisa entrar de novo para voltar.

As sessões também terminam sozinhas quando:

- atingem o tempo limite, ou o horário permitido acaba;
- a conta é desabilitada, expira ou sai da lista ou do grupo permitido;
- a senha ou o segredo TOTP do usuário muda;
- os métodos de autenticação do perfil mudam;
- o perfil é desabilitado.

Essas verificações rodam a cada minuto.
