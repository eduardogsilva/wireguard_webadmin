---
title: VPN Portal
description: Permita que las personas inicien sesión y administren su propio acceso a la VPN, dentro de las reglas que usted defina.
weight: 40
source_hash: 8179d594a2f7
---

# VPN Portal

Con el VPN Portal, las personas inician sesión en una página web, añaden sus dispositivos y activan su propio acceso a la VPN. El acceso dura lo que usted decida y termina por sí solo.

Las reglas se definen en un **perfil**: quién puede usarlo, durante cuánto tiempo, en cuántos dispositivos y a qué puede acceder. Cree un perfil para cada grupo con necesidades distintas, como *Personal* y *Contratistas*.

| Nivel | Qué puede hacer |
|---|---|
| **Solo lectura** | Ver dispositivos y sesiones |
| **Gestor de peers** | Aprobar, bloquear y quitar dispositivos, y finalizar sesiones |
| **Administrador** | Administrar perfiles |

## Crear un perfil {#create-a-profile}

Antes de empezar, cree al menos un [método de autenticación](gatekeeper.md) en Gatekeeper.

1. Vaya a **VPN Portal > Perfiles** y añada un perfil.
2. En **Perfil**, escriba un nombre y una **Dirección de la página**. Con `staff`, las personas abren `https://vpn.example.com/portal/staff/`.
3. Seleccione la instancia y los métodos de autenticación. Con contraseña local, seleccione también los grupos permitidos.
4. Revise las demás pestañas y guarde.
5. Abra la página en una ventana privada del navegador e inicie sesión para probarla.
6. Envíe la dirección a sus usuarios, junto con la [guía del usuario](vpn-portal-user-guide.md).

No hay una lista pública de perfiles, así que las personas necesitan la dirección completa.

> [!NOTE]
> Si el panel está protegido por el App Gateway, añada una ruta pública para `/portal`. Consulte [Proteger el propio panel](app-gateway.md#protect-the-panel-itself).

## Ajustes del perfil {#profile-settings}

### Sesión {#session}

| Ajuste | Descripción |
|---|---|
| **Duración de la sesión (horas)** | Cuánto dura el acceso, contado desde que el usuario inicia sesión. El valor predeterminado es 12 horas. |
| **Perfil de Programación** | Permite el acceso solo en los días y horas que defina en el [Programador](../vpn/scheduler.md). Las sesiones abiertas terminan cuando acaba el período permitido. Consulte [Usarlo en el VPN Portal](../vpn/scheduler.md#use-it-in-the-vpn-portal). |
| **Válido desde**, **Válido hasta** | Fechas entre las que funciona el perfil. |
| **Cuando finaliza la sesión** | **Suspender el peer** conserva la configuración, así que la próxima vez el usuario solo tiene que iniciar sesión. **Eliminar el peer** exige una configuración nueva en cada sesión y también elimina el historial de tráfico. |

Suspender es la opción adecuada para la mayoría de los equipos. Elimine el peer cuando una configuración no deba usarse nunca dos veces.

### Red {#network}

| Ajuste | Descripción |
|---|---|
| **Red reservada** | Un rango de la instancia que solo usa este perfil, como `10.188.0.128/26`. |
| **Plantilla de Enrutamiento** | Las [rutas](../vpn/routing-templates.md) de los dispositivos. Vacío usa el valor predeterminado de la instancia. |
| **Perfil de Velocidad** | Los [límites de velocidad](../vpn/speed-profiles.md) de los dispositivos. Vacío usa el valor predeterminado de la instancia. |
| **Grupo de peers** | Añade los dispositivos a un [grupo de peers](../system/users.md#peer-groups), para que los usuarios del panel con acceso limitado puedan verlos. |

Una red reservada es la forma más fácil de escribir reglas de firewall para todo un perfil: use el rango como origen. Los cambios en estos ajustes solo se aplican a los dispositivos nuevos.

> [!IMPORTANT]
> Las rutas solo indican al dispositivo qué enviar por la VPN. Para limitar de verdad a qué pueden acceder los usuarios, active **Forzar Política de Enrutamiento** en la plantilla de enrutamiento o escriba reglas de firewall.

### Dispositivos {#devices}

| Ajuste | Descripción |
|---|---|
| **Dispositivos por cuenta** | Cuántos dispositivos puede tener cada persona. El valor predeterminado es 1, y `0` significa sin límite. |
| **Exigir aprobación para el primer dispositivo** | Nadie se conecta hasta que usted lo aprueba. |
| **Permitir solicitudes de más dispositivos** | Quien alcanza el límite puede pedir otro dispositivo, que queda a la espera de su aprobación. |
| **Mostrar la configuración una sola vez** | Borra la clave privada del servidor después de que el usuario abre la configuración. Si la pierde, genera una nueva. |
| **Impedir que los usuarios quiten sus dispositivos** | Solo los administradores pueden quitarlos. Útil para conservar el historial de tráfico. |
| **Quitar dispositivos sin uso después de (días)** | Se cuenta desde el final de la última sesión. |

## Aprobar dispositivos {#approve-devices}

Los dispositivos pendientes de aprobación aparecen en **Solicitudes**, y el menú muestra cuántos hay. Apruebe o rechace cada uno. No se avisa a los usuarios: ven el resultado cuando vuelven a la página.

## Administrar dispositivos {#manage-devices}

| Acción | Resultado |
|---|---|
| **Bloquear** | Finaliza el acceso ahora. El dispositivo permanece en la lista, y cualquier dispositivo nuevo de esa persona necesita aprobación. |
| **Desbloquear** | Permite que la persona vuelva a usar el dispositivo. |
| **Quitar** | Elimina el dispositivo, su configuración y su historial de tráfico. La persona puede volver a añadirlo. |

Para impedir que alguien use la VPN, deshabilite su cuenta en [Gatekeeper](gatekeeper.md#temporary-access). Quitar el dispositivo no basta, porque la persona podría iniciar sesión y añadirlo de nuevo.

## Administrar sesiones {#manage-sessions}

**Sesiones** muestra las sesiones actuales y las de los últimos 90 días, con el motivo por el que terminó cada una. Finalizar una sesión corta el acceso en unos instantes, y la persona debe volver a iniciar sesión para regresar.

Las sesiones también terminan por sí solas cuando:

- alcanzan su límite de tiempo o se cierra el horario;
- la cuenta se deshabilita, caduca o sale de la lista o del grupo permitido;
- cambia la contraseña o el secreto TOTP del usuario;
- cambian los métodos de autenticación del perfil;
- se deshabilita el perfil.

Estas comprobaciones se ejecutan cada minuto.
