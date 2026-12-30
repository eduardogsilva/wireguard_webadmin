---
title: Perfis de velocidade
description: Limite a velocidade de download e upload dos peers.
weight: 60
source_hash: 06481304e93f
---

# Perfis de velocidade

Um perfil de velocidade limita a rapidez com que um peer baixa e envia dados. Cada peer recebe o limite inteiro só para ele; o limite não é dividido entre os peers que usam o perfil.

## Criar um perfil {#create-a-profile}

Vá em **Perfis de Velocidade** e clique em **Adicionar Perfil**.

| Campo | Descrição |
|---|---|
| **Download (Mbit/s)** | Tráfego que chega ao peer. `0` significa sem limite. |
| **Upload (Mbit/s)** | Tráfego que o peer envia. `0` significa sem limite. |
| **Burst de download (MB)**, **Burst de upload (MB)** | Dados que podem passar em velocidade máxima antes de o limite valer. |

Defina pelo menos um dos dois limites.

As velocidades são em mega*bits* por segundo, enquanto as ferramentas de download costumam mostrar mega*bytes*. Um limite de 10 Mbit/s aparece como cerca de 1,25 MB/s.

Um burst de 5 a 10 MB deixa as páginas web carregarem rápido, enquanto downloads longos ainda se estabilizam no limite.

## Aplicar um perfil {#apply-a-profile}

- **A um peer**: abra o peer e edite o limite de velocidade dele.
- **Aos peers novos de uma instância**: selecione-o como **Perfil de Velocidade Padrão** da [instância](instances.md). Os peers existentes não mudam.
- **Aos usuários do VPN Portal**: selecione-o no [perfil](../access/vpn-portal.md).

Peers sem perfil não têm limite.
