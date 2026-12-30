---
title: Gatekeeper
description: Defina quién puede iniciar sesión en sus aplicaciones y en el VPN Portal, y cómo.
weight: 10
source_hash: d17877532fa8
---

# Gatekeeper

Gatekeeper guarda las cuentas y los métodos de inicio de sesión que usan el [App Gateway](app-gateway.md) y el [VPN Portal](vpn-portal.md). Configúrelos aquí una vez y selecciónelos donde los necesite.

Las cuentas de Gatekeeper no dan acceso al panel. Esas se administran en el [Administrador de usuarios](../system/users.md).

## Métodos de autenticación {#authentication-methods}

| Método | Cómo inician sesión las personas |
|---|---|
| **Contraseña local** | Con un usuario y una contraseña creados en Gatekeeper |
| **Contraseña de un solo uso (TOTP)** | Con un código de una aplicación de autenticación, normalmente como segundo paso |
| **OpenID Connect (OIDC)** | Con una cuenta que ya tienen, como la de Google o Microsoft |
| **Código por email** | Con un código de 6 dígitos enviado a su correo |
| **Lista de direcciones IP** | Sin escribir nada: el acceso depende de la dirección desde la que se conectan |

### Qué métodos se pueden combinar {#which-methods-can-be-combined}

Todo lo que seleccione es obligatorio. La contraseña local y TOTP juntos piden la contraseña *y* el código.

Elija una forma de identificar a la persona (contraseña local, OIDC o código por correo) y añada TOTP o una lista de direcciones IP si quiere una comprobación adicional. Las listas de direcciones IP solo funcionan en el App Gateway.

## Contraseñas locales {#local-passwords}

1. En **Métodos de autenticación**, añada un método de tipo **Contraseña local**. Con uno basta.
2. En **Grupos**, cree un grupo, como *Soporte*.
3. En **Usuarios**, cree los usuarios y añádalos al grupo.
4. Seleccione el método y el grupo en una política de acceso o en un perfil del VPN Portal.

Los usuarios sin grupo no pueden iniciar sesión en ningún sitio. Las contraseñas necesitan al menos 8 caracteres, con una letra mayúscula, una minúscula y un número.

El correo de un usuario es solo para su referencia. No le permite iniciar sesión con OIDC ni con código por correo.

## Códigos de autenticación (TOTP) {#authenticator-codes-totp}

Hay dos formas de usar TOTP:

- **Un secreto por usuario**, definido en el registro del usuario. Es la mejor opción, porque puede cambiar el secreto de una persona sin afectar a las demás.
- **Un secreto compartido**, definido en el método de autenticación. Se usa para quienes no tienen uno propio, incluidos los que inician sesión con OIDC o código por correo.

Al definir un secreto, escriba un código de la aplicación de autenticación para confirmar que funciona.

## OpenID Connect

Debe registrar una aplicación en su proveedor, que le dará un client ID y un client secret.

1. En su proveedor, cree una *aplicación web* y añada las direcciones de redirección que necesite:

   | Usado por | Dirección de redirección |
   |---|---|
   | App Gateway | `https://app.example.com/auth-gateway/login/oidc/callback`, una por cada hostname publicado |
   | VPN Portal | `https://vpn.example.com/portal/oidc/callback/`, en la dirección del panel |

2. En Gatekeeper, añada un método de tipo **OpenID Connect (OIDC)** con la dirección del issuer, el client ID y el client secret.
3. En **Correos electrónicos y dominios permitidos**, añada quién puede iniciar sesión.

Su proveedor devuelve el navegador a estas direcciones, así que basta con que el navegador del usuario pueda acceder a ellas. No es necesario que estén abiertas a Internet.

### Google

- Issuer: `https://accounts.google.com`
- En la consola de Google Cloud, configure la pantalla de consentimiento y cree un cliente OAuth de tipo *Aplicación web*.
- Mientras la aplicación de Google esté en modo de prueba, solo podrán iniciar sesión los usuarios de prueba que indique allí.

### Microsoft

- Issuer: `https://login.microsoftonline.com/<tenant-id>/v2.0`
- Use el ID de su propio tenant. Las direcciones compartidas `common`, `organizations` y `consumers` no se aceptan, porque permiten cuentas de cualquier organización.

### Permitir cualquier cuenta del proveedor {#allow-any-account-of-the-provider}

Esta opción omite la lista de correos permitidos. Úsela solo con un proveedor cuyas cuentas sean todas suyas, como un servidor Keycloak de su empresa. No está disponible para Google, donde cualquiera puede crear una cuenta.

## Códigos por correo {#email-codes}

La persona escribe su correo y recibe un código válido durante 10 minutos. No hay contraseña que recordar, lo que hace que este método sea cómodo para invitados.

Requiere que los [ajustes de correo](../system/email.md) funcionen y al menos un registro en **Correos electrónicos y dominios permitidos**. La página de inicio de sesión no revela si una dirección está permitida, así que quien nunca recibe el código puede que simplemente no esté en la lista.

## Correos y dominios permitidos {#allowed-emails-and-domains}

OIDC y el código por correo solo aceptan las direcciones que figuran aquí. Una lista vacía rechaza a todos.

- Un **correo** permite a una persona.
- Un **dominio** permite todas sus direcciones. Los subdominios no están incluidos: `example.com` no abarca `sales.example.com`.
- Un correo tiene prioridad sobre su dominio. Para bloquear a una persona de un dominio permitido, añada su correo y deshabilítelo.

## Listas de direcciones IP {#ip-address-lists}

Cada registro permite o deniega una dirección o una red, como `203.0.113.0/24`. Cuando coinciden varios, se aplica el más específico, así que puede permitir una red y denegar una de sus direcciones. Las direcciones que no coinciden con nada se rechazan.

Si el servidor está detrás de una CDN u otro proxy, puede que vea la dirección del proxy en lugar de la del visitante. Compruébelo antes de confiar en una lista de IP.

## Acceso temporal {#temporary-access}

Los usuarios, correos, dominios y direcciones IP tienen los mismos tres ajustes:

| Ajuste | Descripción |
|---|---|
| **Habilitado** | Desactívelo para suspender el acceso sin eliminar el registro. |
| **Válido desde** | El acceso empieza en este momento. Déjelo vacío para que empiece de inmediato. |
| **Válido hasta** | El acceso termina en este momento. Déjelo vacío para que no caduque nunca. |

La lista muestra si cada registro está activo, programado, caducado o deshabilitado. Perder el acceso también finaliza las sesiones abiertas: el App Gateway pide un nuevo inicio de sesión en la siguiente solicitud, y las sesiones del VPN Portal terminan en alrededor de un minuto.

> [!WARNING]
> Una dirección IP con la acción **Denegar** deja de bloquear cuando se deshabilita o caduca.
