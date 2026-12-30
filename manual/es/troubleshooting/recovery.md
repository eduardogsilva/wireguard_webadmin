---
title: Recuperar el acceso
description: Comandos para volver a entrar cuando el panel no está accesible.
weight: 20
source_hash: a1942d22f3fe
---

# Recuperar el acceso

Ejecute estos comandos en el servidor. Los que cambian ajustes muestran lo que van a hacer y piden confirmación.

## Contraseña de administrador perdida {#lost-administrator-password}

```bash
docker exec -it wireguard-webadmin python manage.py changepassword admin
```

Sustituya `admin` por su usuario. Si no lo recuerda, liste los usuarios:

```bash
docker exec -it wireguard-webadmin python manage.py shell -c "from django.contrib.auth.models import User; print(list(User.objects.values_list('username', flat=True)))"
```

## El App Gateway bloquea el panel {#the-app-gateway-blocks-the-panel}

Si una política le impide abrir el panel, vuelva a ponerlo como público:

```bash
docker exec -it wireguard-webadmin python manage.py disable_webadmin_gateway_auth
```

El inicio de sesión del propio panel sigue protegiéndolo.

## Su dirección está bloqueada {#your-address-is-blocked}

Si el panel está protegido y su dirección se bloqueó por inicios de sesión fallidos o por la protección contra escáneres, restaure los ajustes de seguridad predeterminados y borre los bloqueos:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_security_policy
```

```bash
docker restart wireguard-webadmin-auth-gateway
```

Si el panel usa los ajustes globales, restablecerlos afecta también a las demás aplicaciones que los usan. El comando las muestra antes.

## El certificado del panel no funciona {#the-certificate-of-the-panel-does-not-work}

Elija otro tipo de certificado para el panel, como el autofirmado:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_certificate
```

## La verificación del navegador no funciona {#browser-verification-does-not-work}

Esto desactiva la verificación en las páginas de inicio de sesión del panel, del VPN Portal y de la invitación VPN:

```bash
docker exec -it wireguard-webadmin python manage.py disable_browser_verification
```

Recargue la página de inicio de sesión antes de entrar. Las contraseñas siguen siendo necesarias. La verificación vuelve cuando se reinicia el contenedor o cuando ejecuta el mismo comando con `--enable`.

Normalmente no debería necesitar esto. La verificación se ejecuta por completo en el navegador y en su servidor, y no envía nada a otros servicios. Si le falla, [infórmenos](https://github.com/eduardogsilva/wireguard_webadmin/issues).
