---
title: Agendador
description: Permita o acesso à VPN só em certos dias e horários.
weight: 50
source_hash: 0f835d3093bb
---

# Agendador

O agendador controla *quando* as pessoas podem usar a VPN. Você cria um perfil de agendamento com os dias e horários em que o acesso é permitido, como o horário comercial, e o usa em dois lugares:

| Usado em | O que controla |
|---|---|
| Um [peer](peers.md#schedule-access) | Quando aquele dispositivo pode se conectar |
| Um [perfil do VPN Portal](../access/vpn-portal.md#session) | Quando as pessoas podem iniciar uma sessão, e quando as sessões abertas terminam |

O mesmo agendamento pode atender qualquer quantidade de peers e perfis do portal. Você precisa do nível **Gerente de Peers** para gerenciar agendamentos.

## Criar um agendamento {#create-a-schedule}

1. Vá em **Agendador** e clique em **Adicionar Perfil**.
2. Dê um nome a ele, como *Horário comercial*, e salve.
3. Abra o perfil de novo e clique em **Adicionar Intervalo** para cada período em que o acesso é permitido.

Um intervalo tem um dia e horário de início, e um dia e horário de fim. O gráfico na página mostra a semana resultante.

### Regras dos intervalos {#rules-for-intervals}

- Cada intervalo dura pelo menos 10 minutos.
- Os intervalos não podem se sobrepor e precisam de pelo menos 10 minutos entre eles.
- Os horários seguem o fuso do servidor, definido em [`TIMEZONE`](../getting-started/environment-variables.md#general), e não o fuso do usuário.

> [!NOTE]
> Um agendamento sem intervalos não restringe o acesso.

## Exemplos {#examples}

**Horário comercial, de segunda a sexta**

| Início | Fim |
|---|---|
| Segunda-feira 08:00 | Segunda-feira 18:00 |
| Terça-feira 08:00 | Terça-feira 18:00 |
| Quarta-feira 08:00 | Quarta-feira 18:00 |
| Quinta-feira 08:00 | Quinta-feira 18:00 |
| Sexta-feira 08:00 | Sexta-feira 18:00 |

**Janela de manutenção noturna que passa da meia-noite**

| Início | Fim |
|---|---|
| Segunda-feira 22:00 | Terça-feira 04:00 |
| Quarta-feira 22:00 | Quinta-feira 04:00 |

**Fim de semana inteiro**

| Início | Fim |
|---|---|
| Sexta-feira 18:00 | Segunda-feira 08:00 |

## Usar em um peer {#use-it-on-a-peer}

Abra o peer e selecione o perfil em **Agendamento do Peer**. A partir daí, o peer é desabilitado no fim de cada intervalo e habilitado no início do próximo, normalmente em até um minuto. A página dele mostra os dois horários em **Próxima ativação** e **Próxima desativação**.

> [!IMPORTANT]
> Um agendamento age sobre um peer quando um intervalo começa ou termina, e não quando você o seleciona. Se você aplicar *Horário comercial* a um peer habilitado em um sábado, ele ainda poderá se conectar até segunda-feira às 18:00. Para bloqueá-lo na hora, [suspenda o peer](peers.md#suspend-a-peer) e agende a reativação para o início do próximo intervalo.

Um peer suspenso continua desligado durante o horário agendado, até você reativá-lo.

## Usar no VPN Portal {#use-it-in-the-vpn-portal}

Selecione o agendamento em **Perfil de Agendamento**, na aba **Sessão** do [perfil do portal](../access/vpn-portal.md#session). Ele passa a valer em até um minuto:

- Fora dos horários permitidos, as pessoas podem entrar, mas não podem ativar o acesso. A página informa quando ele estará disponível de novo.
- As sessões abertas terminam quando o intervalo acaba, mesmo que a duração delas não tenha sido atingida. Por exemplo, com sessões de 12 horas e *Horário comercial*, quem entra às 14:00 é desconectado às 18:00.

As pessoas podem ativar o acesso de novo no próximo intervalo.

## Alterar ou remover um agendamento {#change-or-remove-a-schedule}

Alterações nos intervalos afetam tudo o que usa o agendamento. O VPN Portal as segue em até um minuto, e os peers, a partir do próximo início ou fim de um intervalo.

Para deixar de restringir um peer, abra-o e limpe o perfil em **Agendamento do Peer**. Se o peer estava desabilitado pelo agendamento, ele é habilitado imediatamente.

> [!WARNING]
> Remova o agendamento dos peers *antes* de excluí-lo ou de remover o último intervalo. Caso contrário, um peer que esteja desabilitado naquele momento pode continuar desabilitado. **Mostrar Peers**, na página do agendamento, lista os peers que o usam.

Um agendamento usado por um perfil do VPN Portal não pode ser excluído. Remova-o antes do perfil.

## Agendamento ou suspensão? {#schedule-or-suspension}

| Você quer... | Use |
|---|---|
| Permitir o acesso nos mesmos horários toda semana | Um agendamento |
| Bloquear um dispositivo agora ou em uma data específica | [Suspender o peer](peers.md#suspend-a-peer) |
| Dar acesso até uma certa data | **Válido até** no [Gatekeeper](../access/gatekeeper.md#temporary-access), ou uma suspensão agendada do peer |

## Um peer está desligado quando deveria estar ligado {#a-peer-is-off-when-it-should-be-on}

1. Verifique se o peer não está suspenso.
2. Compare a hora do servidor com o agendamento. Um `TIMEZONE` errado desloca todos os intervalos.
3. Verifique se o contêiner `wireguard-webadmin-cron` está rodando. É ele que aplica os agendamentos.
