---
title: Seguridad del App Gateway
description: Límites de sesión, protección contra fuerza bruta, bloqueo de escáneres y sesiones activas.
weight: 30
source_hash: cef7a161b081
---

# Seguridad del App Gateway

Estos ajustes se aplican a todas las aplicaciones. Una aplicación también puede tener los suyos, que sustituyen a los globales.

Los valores predeterminados sirven para la mayoría de las instalaciones.

## Sesiones {#sessions}

| Ajuste | Predeterminado | Descripción |
|---|---|---|
| **Duración de la sesión** | 12 horas | Se cuenta desde el inicio de sesión. Después hay que volver a iniciar sesión, aunque la persona esté usando la aplicación. |
| **Tiempo límite de inactividad** | Desactivado | Finaliza la sesión tras un período sin uso: al menos 10 minutos, o `0` para desactivarlo. |
| **Cookie de sesión persistente** |  | Mantiene la sesión iniciada después de cerrar el navegador. |

## Protección contra intentos de adivinar contraseñas {#protection-against-password-guessing}

| Ajuste | Predeterminado | Descripción |
|---|---|---|
| **Límite de inicios de sesión (intentos por minuto)** | 5 | Cuenta todos los intentos, correctos o no. |
| **Intentos fallidos por hora, por IP** | 20 | Cuenta solo las contraseñas y los códigos incorrectos. `0` significa sin límite. |
| **Dificultad del proof of work** | Normal | Hace que el navegador resuelva un pequeño cálculo antes de iniciar sesión. |
| **Duplicar la dificultad después de cada intento fallido** |  | Ralentiza una dirección que sigue fallando. Vuelve a la normalidad tras 15 minutos sin fallos. |

La prueba de trabajo se realiza en segundo plano, normalmente mientras la persona escribe. No hay imágenes que identificar ni se envía nada a terceros, pero probar miles de contraseñas resulta costoso. Los teléfonos y los ordenadores antiguos tardan más, así que evite los niveles más altos en aplicaciones públicas.

## Bloquear escáneres {#block-scanners}

Los escáneres automáticos buscan archivos que nunca deberían ser públicos, como `/.env` o `/wp-admin/`. Cuando **Bloquear las IP que accedan a una ruta honeypot** está activado, pedir una de esas rutas bloquea la dirección durante un tiempo: 60 minutos de forma predeterminada.

- Use solo rutas que no existan en su aplicación. Si publica un sitio WordPress, quite `/wp-admin/*` de la lista.
- Añada sus propias redes a **Redes exentas del bloqueo de escáneres**, para que una prueba de seguridad no le bloquee el acceso.

Esta opción está desactivada de forma predeterminada.

> [!WARNING]
> Detrás de una CDN u otro proxy, muchos visitantes pueden compartir una dirección, y un solo escáner podría bloquearlos a todos. En ese caso, deje desactivado el bloqueo de escáneres y ponga **Intentos fallidos por hora, por IP** en `0`.

## Sesiones activas {#active-sessions}

La pestaña **Sesiones** muestra quién tiene la sesión iniciada. Una sesión aparece en línea si se usó en los últimos 10 minutos. **Finalizar sesión** cierra la sesión de la persona en todos los servidores del cluster.

Con OIDC, la persona puede seguir con la sesión iniciada en el proveedor, así que puede elegir su cuenta y volver a entrar. Para quitarle realmente el acceso, deshabilite o elimine su registro en [Gatekeeper](gatekeeper.md#temporary-access).

## IP restringidas {#restricted-ips}

La pestaña **IP restringidas** muestra las direcciones bloqueadas o ralentizadas, y el motivo. Haga clic en **Liberar IP** para quitar una restricción, por ejemplo cuando un compañero ha escrito mal la contraseña demasiadas veces. La lista se actualiza cada 30 segundos, por lo que la liberación puede tardar un momento.

Las direcciones IPv6 se agrupan por red `/64`, porque una persona suele tener una red entera de ese tamaño.
