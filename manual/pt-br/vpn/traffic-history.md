---
title: Histórico de tráfego
description: Veja quanto tráfego os peers e as instâncias usaram ao longo do tempo.
weight: 70
source_hash: 5880b86ab9c9
---

# Histórico de tráfego

O tráfego de cada peer e de cada instância é registrado a cada 5 minutos. Abra um peer ou uma instância para ver o gráfico. O gráfico de um peer também mostra quando ele esteve online, com base nos handshakes.

## Por quanto tempo é guardado {#how-long-it-is-kept}

Os dados mais antigos são resumidos em intervalos maiores, para que o histórico não cresça sem parar:

| Detalhe | Guardado por cerca de |
|---|---|
| 5 minutos | 5 dias |
| 30 minutos | 14 dias |
| 2 horas | 64 dias |
| 1 dia | 2 anos |

Um peer novo leva alguns minutos para mostrar os primeiros dados.

## O que acontece com o histórico quando... {#what-happens-to-the-history-when}

- **você troca as chaves de um peer**: ele é mantido.
- **você suspende um peer**: ele é mantido.
- **você exclui um peer**: ele também é excluído.

## Totais para cobrança ou relatórios {#totals-for-billing-or-reports}

O endpoint [`peer_traffic`](../api/reference.md#peer_traffic) retorna os totais de download e upload de um peer entre duas datas. Consulte-os enquanto os dados detalhados ainda existem: períodos mais antigos são menos exatos nas bordas.
