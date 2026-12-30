---
title: DNS
description: Responda às consultas DNS dos clientes da VPN, dê nomes aos hosts internos e bloqueie domínios indesejados.
weight: 10
source_hash: 06213060a1cb
---

# DNS

O serviço de DNS integrado responde às consultas dos clientes da VPN. Ele pode dar nomes aos seus hosts internos e bloquear domínios indesejados, e encaminha todo o resto aos servidores DNS que você escolher.

## Fazer os clientes usarem o serviço {#make-clients-use-it}

Na [instância](../vpn/instances.md), defina **DNS Primário** como o endereço interno da instância, por exemplo `10.188.0.1`. Instâncias novas já vêm assim. Clientes configurados com outro servidor DNS precisam da configuração de novo.

> [!NOTE]
> Se você também definir um **DNS Secundário** público, os clientes podem consultá-lo a qualquer momento e ignorar seus nomes internos e filtros. Deixe-o vazio se você depende deles.

## Servidores upstream {#upstream-servers}

**DNS Primário** e **DNS Secundário**, nas configurações de DNS, são os servidores que respondem tudo o que não está definido aqui. Os padrões são `1.1.1.1` e `1.0.0.1`. Só administradores podem alterá-los.

## Hosts estáticos {#static-hosts}

Adicione um hostname e o endereço IP que ele deve resolver:

| Hostname | Corresponde a |
|---|---|
| `intranet.example.com` | Só esse nome |
| `*.example.com` | `example.com` e todos os subdomínios |

Os nomes precisam de pelo menos duas partes, então `intranet` sozinho não é aceito. Para que as pessoas digitem só a primeira parte, configure **Domínios de Pesquisa DNS** na instância.

## Listas de filtro {#filter-lists}

As listas de filtro bloqueiam domínios, como os usados para anúncios e malware. Algumas listas conhecidas já vêm incluídas, todas desabilitadas.

1. Atualize a lista para baixá-la.
2. Habilite-a.

Você pode adicionar sua própria lista pela URL. São aceitas listas nos formatos *hosts* e *dnsmasq*. As listas não se atualizam sozinhas: atualize-as de tempos em tempos.

Se um site parar de funcionar depois que você habilitar uma lista, desabilite-a para confirmar a causa.

## Aplicar as alterações {#apply-changes}

As alterações nos hosts estáticos e nas listas são aplicadas quando você salva. Se aparecer um aviso de alterações pendentes, clique em **Aplicar**. Dispositivos e navegadores guardam as respostas DNS por um tempo, então uma alteração pode levar alguns minutos para aparecer em um cliente.
