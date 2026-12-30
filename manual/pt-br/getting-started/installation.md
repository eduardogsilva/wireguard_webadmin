---
title: Instalação
description: Instale o WireGuard WebAdmin com o Docker Compose.
weight: 20
source_hash: d157f6bf3d1d
---

# Instalação

O WireGuard WebAdmin roda no Docker. Há dois arquivos Compose para escolher:

| Arquivo Compose | Use quando |
|---|---|
| `docker-compose-caddy.yml` (recomendado) | Você quer o HTTPS já configurado e recursos como o App Gateway |
| `docker-compose-no-caddy.yml` | Você já tem um proxy reverso que cuida do HTTPS |

## Requisitos {#requirements}

- Um servidor Linux com Docker e Docker Compose. O kernel precisa ter suporte ao WireGuard, como nas distribuições atuais.
- Um domínio que aponte para o servidor, como `vpn.example.com`.
- Estas portas, abertas no firewall do servidor e no do seu provedor de nuvem:

| Porta | Usada para |
|---|---|
| 80 e 443 TCP | O painel e as aplicações publicadas (com Caddy) |
| 51820-51839 UDP | Instâncias WireGuard |
| 8080-8089 TCP | [Encaminhamento de portas](../network/firewall.md#port-forwarding), só se você usar |

As faixas do WireGuard e do encaminhamento de portas vêm do arquivo Compose. Edite a seção `ports` se precisar de outras.

## Instalar com o Caddy {#install-with-caddy}

1. Crie um diretório e baixe o arquivo Compose:

   ```bash
   mkdir wireguard_webadmin && cd wireguard_webadmin
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

2. Crie um arquivo chamado `.env` no mesmo diretório:

   ```env
   SERVER_ADDRESS=vpn.example.com
   DEBUG_MODE=False
   TIMEZONE=America/New_York
   ```

   `SERVER_ADDRESS` precisa ser exatamente o endereço que você vai digitar no navegador, sem `https://`. Veja [Variáveis de ambiente](environment-variables.md) para as outras configurações.

3. Inicie os contêineres:

   ```bash
   docker compose up -d
   ```

4. Abra `https://vpn.example.com` e crie o primeiro administrador.

> [!WARNING]
> Até existir a primeira conta, qualquer pessoa que abrir o painel pode criá-la. Faça isso logo depois de iniciar os contêineres.

O Caddy solicita o certificado sozinho. Para isso, o domínio precisa apontar para o servidor, e a porta 80 ou 443 precisa ser acessível pela internet. Se o certificado ainda não estiver pronto, espere um minuto e recarregue a página.

## Instalar sem o Caddy {#install-without-caddy}

Siga os mesmos passos com o outro arquivo:

```bash
wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-no-caddy.yml
```

O painel passa a escutar em `127.0.0.1:8000`, então só o próprio servidor o alcança. Aponte seu proxy reverso para esse endereço e faça com que ele:

- sirva o painel por HTTPS;
- repasse o cabeçalho `Host` original;
- envie o endereço do visitante em `X-Forwarded-For`.

O App Gateway não está disponível nesta instalação. O VPN Portal e o Convite para VPN continuam funcionando pelo seu próprio proxy.

## Próximo passo {#next-step}

Continue com os [Primeiros passos](first-steps.md) para conectar seu primeiro dispositivo.
