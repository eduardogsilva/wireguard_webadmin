---
title: Recuperar o acesso
description: Comandos para voltar a entrar quando o painel está inacessível.
weight: 20
source_hash: a1942d22f3fe
---

# Recuperar o acesso

Rode estes comandos no servidor. Os que alteram configurações mostram o que vão fazer e pedem confirmação.

## Senha de administrador perdida {#lost-administrator-password}

```bash
docker exec -it wireguard-webadmin python manage.py changepassword admin
```

Troque `admin` pelo seu usuário. Se não lembrar, liste os usuários:

```bash
docker exec -it wireguard-webadmin python manage.py shell -c "from django.contrib.auth.models import User; print(list(User.objects.values_list('username', flat=True)))"
```

## O App Gateway bloqueia o painel {#the-app-gateway-blocks-the-panel}

Se uma política impede que você abra o painel, volte-a para pública:

```bash
docker exec -it wireguard-webadmin python manage.py disable_webadmin_gateway_auth
```

O login do próprio painel continua protegendo o acesso.

## Seu endereço está bloqueado {#your-address-is-blocked}

Se o painel está protegido e o seu endereço foi bloqueado por logins com falha ou pela proteção contra scanners, restaure as configurações de segurança padrão e limpe os bloqueios:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_security_policy
```

```bash
docker restart wireguard-webadmin-auth-gateway
```

Se o painel usa as configurações globais, redefini-las afeta também as outras aplicações que as usam. O comando as lista antes.

## O certificado do painel não funciona {#the-certificate-of-the-panel-does-not-work}

Escolha outro tipo de certificado para o painel, como o autoassinado:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_certificate
```

## A verificação do navegador não funciona {#browser-verification-does-not-work}

Isto desliga a verificação nas páginas de login do painel, do VPN Portal e do Convite para VPN:

```bash
docker exec -it wireguard-webadmin python manage.py disable_browser_verification
```

Recarregue a página de login antes de entrar. As senhas continuam sendo exigidas. A verificação volta quando o contêiner reinicia ou quando você roda o mesmo comando com `--enable`.

Normalmente você não deve precisar disto. A verificação roda inteiramente no navegador e no seu servidor, e não envia nada a outros serviços. Se ela falhar para você, [relate o problema](https://github.com/eduardogsilva/wireguard_webadmin/issues).
