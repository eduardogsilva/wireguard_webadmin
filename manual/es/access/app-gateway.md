---
title: App Gateway
description: Publique aplicaciones web por HTTPS y protéjalas con un inicio de sesión.
weight: 20
source_hash: 3777b18db705
---

# App Gateway

El App Gateway publica aplicaciones web a través de su servidor. Los visitantes abren `https://wiki.example.com` y el servidor reenvía la solicitud a la aplicación, que puede estar en su red, detrás de un peer o en otro contenedor. También puede exigir un inicio de sesión previo, aunque la aplicación no tenga ninguno.

Está disponible cuando se instala con el [archivo Compose que incluye Caddy](../getting-started/installation.md). Lo administran los administradores, y los usuarios de nivel **Solo lectura** o superior pueden verlo.

## Publicar una aplicación {#publish-an-application}

Este ejemplo publica una wiki que se ejecuta en `http://10.188.0.20:3000`.

1. **Apunte el dominio al servidor.** Cree un registro DNS para `wiki.example.com`.
2. **Cree la aplicación.** En **App Gateway**, abra **Aplicaciones** y añada una. En **Upstream**, escriba `http://10.188.0.20:3000`.
3. **Añada el host.** En la página de la aplicación, haga clic en **Añadir host**, escriba `wiki.example.com` y elija el tipo de [certificado](#certificates).
4. **Elija quién puede abrirla.** Cree una [política de acceso](#access-policies). Después, en la página de la aplicación, haga clic en **Establecer política** y selecciónela como predeterminada.

> [!IMPORTANT]
> Una aplicación sin política predeterminada rechaza a todos los visitantes. Si ve una página de acceso denegado justo después de publicar, suele ser por esto.

### Opciones del upstream {#upstream-options}

| Opción | Cuándo usarla |
|---|---|
| **Permitir certificado no válido/autofirmado** | La aplicación usa HTTPS con un certificado propio. Es habitual en routers y dispositivos NAS. |
| **Enviar la dirección del upstream como Host** | La aplicación elige el sitio por su nombre, como hacen los alojamientos compartidos y los servicios en la nube. En los demás casos, déjela desactivada para que la aplicación conozca su dirección pública. |

El upstream es solo una dirección y un puerto, sin ruta: `http://10.188.0.20:3000`, no `http://10.188.0.20:3000/wiki`.

## Políticas de acceso {#access-policies}

| Tipo | Resultado |
|---|---|
| **Público** | Cualquiera puede abrirla, sin iniciar sesión |
| **Protegido** | Los visitantes inician sesión con los métodos de [Gatekeeper](gatekeeper.md) que usted seleccione |
| **Denegar** | Nadie puede abrirla |

En una política protegida, seleccione los métodos de autenticación y, con contraseña local, los grupos permitidos. La misma política puede proteger varias aplicaciones.

Para definir cuánto duran las sesiones, limitar los intentos de contraseña, bloquear escáneres o cerrar la sesión de alguien, consulte [Seguridad del App Gateway](app-gateway-security.md).

## Rutas {#routes}

Use las rutas para aplicar otra política a una parte de la aplicación. Por ejemplo, un sitio puede ser público y su área de administración exigir un inicio de sesión:

| Ruta | Prefijo de la ruta | Política |
|---|---|---|
| Administración | `/admin` | Protegido |
| Todo lo demás | *(política predeterminada)* | Público |

Se aplica la ruta coincidente más larga, así que `/admin/reports` tiene prioridad sobre `/admin` en las páginas que abarca. **Orden** solo cambia el orden en que se muestran las rutas. La ruta `/auth-gateway` está reservada para las páginas de inicio de sesión.

## Certificados {#certificates}

| Tipo | Cómo funciona |
|---|---|
| **Certificado de confianza (validación HTTP)** | El dominio debe apuntar a este servidor y el puerto 80 o 443 debe estar abierto a Internet. Es la opción más sencilla para aplicaciones públicas. |
| **Certificado de confianza (validación DNS)** | Demuestra que el dominio es suyo mediante un registro DNS. Sirve para aplicaciones internas a las que no se puede acceder desde Internet. |
| **Certificado autofirmado** | Funciona en cualquier lugar, pero los navegadores muestran una advertencia. Es la única opción para direcciones IP. |

Con **Usar un certificado autofirmado si no se puede emitir el certificado de confianza**, la aplicación sigue accesible, con una advertencia del navegador, hasta que el certificado de confianza esté listo.

Si la validación falla, corrija la causa antes de hacer clic en **Reintentar certificado**. Let's Encrypt solo acepta 5 intentos fallidos por hora para cada hostname.

### Configurar la validación DNS {#set-up-dns-validation}

Por ahora, la validación DNS es compatible con Cloudflare.

1. En Cloudflare, cree un token de API con los permisos **Zone / Zone / Read** y **Zone / DNS / Edit** para su dominio.
2. En **App Gateway > Credenciales DNS**, añada una credencial con ese token.
3. Seleccione la credencial en el host.

Si su dominio usa otro proveedor de DNS, puede delegar la validación en un dominio alojado en Cloudflare. Rellene **Dominio de delegación** en la credencial, por ejemplo `acme.example.net`. Después, cree este registro una sola vez en su proveedor, para cada host:

```text
_acme-challenge.wiki.example.com  CNAME  wiki.example.com.acme.example.net
```

## Proteger el propio panel {#protect-the-panel-itself}

La aplicación **wireguard_webadmin** es el panel. Existe de forma predeterminada, y sus hosts provienen de `SERVER_ADDRESS` y `EXTRA_ALLOWED_HOSTS`. Aplique una política protegida para exigir un inicio de sesión de Gatekeeper antes de que nadie vea siquiera la página de inicio de sesión del panel.

Algunas direcciones del panel las usan personas o sistemas que no pueden pasar por ese inicio de sesión. Mantenga abiertas las que utilice añadiendo rutas con una política pública:

| Prefijo de la ruta | Necesaria para |
|---|---|
| `/portal` | El [VPN Portal](vpn-portal.md) |
| `/invite` | [Invitaciones VPN](vpn-invite.md) |
| `/api` | La [API](../api/overview.md) y los workers de un [cluster](../system/cluster.md) |

Todos ellos tienen su propia autenticación. Aquí, *público* solo significa que el App Gateway no pide otro inicio de sesión.

> [!TIP]
> Si un error le deja sin acceso, puede [quitar la política desde la línea de comandos](../troubleshooting/recovery.md#the-app-gateway-blocks-the-panel).

## Aplicar los cambios {#apply-changes}

Los cambios se aplican automáticamente. Si la aplicación automática está desactivada, la página muestra un aviso con el botón **Exportar ahora**. Hasta que haga clic en él, el gateway sigue usando la configuración anterior.
