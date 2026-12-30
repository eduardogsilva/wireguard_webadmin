---
title: Como usar o VPN Portal
description: Como conectar seu celular ou computador. Compartilhe esta página com seus usuários.
weight: 50
source_hash: d3b80a10f89a
---

# Como usar o VPN Portal

Este guia é para quem usa a VPN. Você precisa do endereço do seu portal, que é fornecido pelo administrador. Ele se parece com `https://vpn.example.com/portal/staff/`.

## A primeira vez {#the-first-time}

1. Instale o [aplicativo WireGuard](https://www.wireguard.com/install/) no dispositivo que você quer conectar.
2. Abra o endereço do portal e entre.
3. Clique em **Adicionar dispositivo** e dê um nome a ele, como *Notebook do trabalho*. Se aparecer **Aguardando aprovação**, volte quando um administrador tiver aprovado.
4. Abra **Código QR e arquivo de configuração**:
   - No **celular**, abra o portal em outra tela e leia o código QR pelo aplicativo WireGuard.
   - No **computador**, baixe o arquivo e importe-o no aplicativo WireGuard.
5. Ligue o túnel no aplicativo WireGuard.

> [!IMPORTANT]
> A configuração é pessoal. Não a envie para ninguém nem a use em um segundo dispositivo. Adicione cada dispositivo separadamente.

## Das próximas vezes {#the-next-times}

Seu acesso expira depois de um tempo. O portal mostra quando. Para recuperá-lo:

1. Abra o portal e entre.
2. Clique em **Ativar acesso** no seu dispositivo.
3. Ligue o túnel no aplicativo WireGuard. Se ele já estava ligado, desligue e ligue de novo.

Você continua com a mesma configuração, a menos que o portal avise que uma nova é gerada a cada vez.

## O que os botões fazem {#what-the-buttons-do}

| Botão | O que faz |
|---|---|
| **Ativar acesso** | Permite que seu dispositivo se conecte. Você ainda precisa ligar o túnel no aplicativo WireGuard. |
| **Renovar** | Prolonga seu acesso sem interromper a conexão. |
| **Encerrar acesso** | Impede que seu dispositivo se conecte até você ativar de novo. |
| **Gerar nova configuração** | Substitui a configuração. A antiga para de funcionar, então instale a nova. Use se você perdeu o arquivo ou se outra pessoa o viu. |
| **Remover** | Exclui o dispositivo da sua conta. |

Talvez você não veja todos, dependendo de como o administrador configurou o portal.

## Algo não está funcionando {#something-is-not-working}

**O túnel está ligado, mas nada carrega.**
Seu acesso provavelmente expirou. Entre no portal, ative-o e desligue e ligue o túnel.

**Não recebo o código por email.**
Verifique a pasta de spam e se o endereço está escrito corretamente. Se ainda assim ele não chegar, pergunte ao administrador se o seu endereço é permitido.

**Não consigo adicionar outro dispositivo.**
Você atingiu o limite. Remova um dispositivo que não usa mais ou fale com o administrador.

**O portal diz que o acesso está indisponível.**
O acesso pode ser permitido só em certos horários. Quando há um horário definido, a página mostra quando ele volta a abrir.
