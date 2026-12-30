---
title: Problemas comuns
description: Causas e soluções dos problemas mais frequentes.
weight: 10
source_hash: ad62e41fecb1
---

# Problemas comuns

## Onde olhar primeiro {#where-to-look-first}

```bash
docker compose ps
docker compose logs --tail 100 wireguard-webadmin
```

Os outros serviços que talvez você precise verificar são `wireguard-webadmin-caddy`, para HTTPS e aplicações publicadas, `wireguard-webadmin-auth-gateway`, para logins, `wireguard-webadmin-dns` e `wireguard-webadmin-cron`.

## O painel {#the-panel}

### Erro de CSRF ao entrar {#csrf-error-when-signing-in}

O `SERVER_ADDRESS` não corresponde ao endereço no navegador. Corrija-o no arquivo `.env` ou adicione o endereço em `EXTRA_ALLOWED_HOSTS`, com a porta se não for a 443. Depois, rode `docker compose up -d`.

Se você usa seu próprio proxy reverso, verifique se ele repassa o cabeçalho `Host` original.

### O navegador mostra um aviso sobre o certificado {#the-browser-warns-about-the-certificate}

O certificado confiável não foi emitido. Verifique se:

- o domínio aponta para este servidor;
- a porta 80 ou 443 está aberta para a internet;
- nenhum outro programa no servidor usa essas portas.

O motivo está no log:

```bash
docker compose logs --tail 100 wireguard-webadmin-caddy
```

### "Please upgrade your docker compose file"

Os contêineres são mais novos que o seu arquivo Compose. Baixe-o de novo, como descrito em [Atualizar](../getting-started/upgrade-and-backup.md#upgrade).

### "Não foi possível verificar seu navegador" {#we-could-not-verify-your-browser}

Antes do login, seu navegador resolve um pequeno cálculo que dificulta a adivinhação de senhas. Recarregue a página e tente de novo, com o JavaScript habilitado e sem extensões que bloqueiem scripts neste endereço.

Se continuar falhando, abra os detalhes da verificação abaixo do botão de login e clique em **Copiar detalhes**. Inclua-os quando [relatar o problema](https://github.com/eduardogsilva/wireguard_webadmin/issues). Enquanto isso, você pode [desligar a verificação](recovery.md#browser-verification-does-not-work).

## Conexões WireGuard {#wireguard-connections}

### O cliente não conecta {#the-client-does-not-connect}

Se o peer nunca mostra um handshake:

1. Verifique se a porta UDP da instância está aberta no firewall do servidor e no do seu provedor de nuvem.
2. Verifique se a porta está dentro da faixa publicada no arquivo Compose.
3. Verifique o **Endpoint** na configuração do cliente. Ele precisa ser um endereço público do seu servidor.
4. Verifique se o peer não está suspenso, fora do horário agendado ou aguardando uma sessão do VPN Portal.
5. Procure o aviso **Atualização Necessária**. O peer ou a instância pode ainda não ter sido aplicado.
6. Instale a configuração de novo, caso as chaves tenham mudado.

Algumas redes bloqueiam UDP. Testar em outra rede, como os dados móveis, descarta isso rapidamente.

### O cliente conecta, mas não tem acesso à internet {#the-client-connects-but-has-no-internet-access}

1. Abra um endereço pelo número, como `https://1.1.1.1`. Se abrir, o problema é DNS: verifique os servidores DNS da instância e o [serviço de DNS](../network/dns.md).
2. Se não abrir, verifique o [firewall](../network/firewall.md). A regra de masquerade e a regra que permite à VPN acessar a WAN precisam estar lá, e **Interface WAN** precisa estar correta. **Redefinir firewall para o padrão** as restaura, mas também exclui as suas próprias regras.
3. Verifique se as rotas do cliente incluem a internet. Com rotas personalizadas, só essas redes usam a VPN.

### Alguns sites abrem e outros não carregam {#some-sites-open-and-others-do-not-load}

Normalmente é um problema de MTU. Defina `WIREGUARD_MTU` com um valor menor, como `1380` ou `1280`, e [instale a configuração de novo](../getting-started/environment-variables.md#general) no cliente.

### Dois dispositivos ficam desconectando um ao outro {#two-devices-keep-disconnecting-each-other}

Eles usam a mesma configuração. Crie um peer para cada dispositivo.

### Um peer não alcança uma rede atrás de outro peer {#a-peer-cannot-reach-a-network-behind-another-peer}

Verifique, nesta ordem:

1. O peer que leva à rede tem essa rede nos IPs permitidos dele no servidor.
2. O outro peer tem uma rota para ela e instalou a configuração atual.
3. O dispositivo no destino encaminha o tráfego e sabe como responder à rede da VPN.
4. Nenhuma regra de firewall ou política de roteamento forçada a bloqueia.

## Aplicações publicadas {#published-applications}

### Acesso negado logo após publicar {#access-denied-right-after-publishing}

A aplicação não tem política padrão. [Crie uma e selecione-a](../access/app-gateway.md#access-policies).

### Erro 502 {#502-error}

O servidor não consegue alcançar a aplicação. Verifique o endereço do upstream e use o [console](../system/console.md) para fazer um ping. Se a aplicação usa HTTPS com um certificado próprio, ligue **Permitir certificado inválido/auto assinado**.

### O login recusa todo mundo {#the-login-refuses-everyone}

Com OIDC ou Código por Email, verifique se **E-mails e Domínios Permitidos** tem os cadastros certos para *aquele* método e se eles estão ativos. Com Senha Local, verifique se o usuário pertence a um grupo permitido pela política.

### O provedor informa um endereço de redirecionamento inválido {#the-provider-reports-an-invalid-redirect-address}

Registre o endereço exato no seu provedor, com `https://` e o caminho. Cada hostname publicado precisa do seu. Veja [OpenID Connect](../access/gatekeeper.md#openid-connect).

### Tentativas com falha demais {#too-many-failed-attempts}

O endereço foi bloqueado por um tempo. Um administrador pode liberá-lo em **App Gateway > IPs restritos**.

## Email

### Códigos ou convites não chegam {#codes-or-invites-do-not-arrive}

Veja [As mensagens não são enviadas](../system/email.md#messages-are-not-sent).

## Relatar um problema {#report-a-problem}

Abra uma issue no [GitHub](https://github.com/eduardogsilva/wireguard_webadmin/issues) com a sua versão, que aparece no rodapé do painel, o que você esperava e o que aconteceu. Remova chaves, tokens e endereços de qualquer log que incluir.
