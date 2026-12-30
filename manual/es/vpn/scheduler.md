---
title: Programador
description: Permita el acceso a la VPN solo ciertos días y a ciertas horas.
weight: 50
source_hash: 0f835d3093bb
---

# Programador

El programador controla *cuándo* pueden usar la VPN las personas. Usted crea un perfil de programación con los días y las horas en que se permite el acceso, como el horario de oficina, y lo usa en dos lugares:

| Se usa en | Qué controla |
|---|---|
| Un [peer](peers.md#schedule-access) | Cuándo puede conectarse ese dispositivo |
| Un [perfil del VPN Portal](../access/vpn-portal.md#session) | Cuándo pueden iniciar una sesión las personas, y cuándo terminan las sesiones abiertas |

La misma programación puede servir a cualquier número de peers y perfiles del portal. Necesita el nivel **Gestor de peers** para administrar las programaciones.

## Crear una programación {#create-a-schedule}

1. Vaya a **Programador** y haga clic en **Añadir Perfil**.
2. Póngale un nombre, como *Horario de oficina*, y guarde.
3. Vuelva a abrir el perfil y haga clic en **Añadir Intervalo** para cada período en que se permite el acceso.

Un intervalo tiene un día y una hora de inicio, y un día y una hora de fin. El gráfico de la página muestra la semana resultante.

### Reglas de los intervalos {#rules-for-intervals}

- Cada intervalo dura al menos 10 minutos.
- Los intervalos no pueden solaparse y necesitan al menos 10 minutos entre ellos.
- Las horas siguen la zona horaria del servidor, definida en [`TIMEZONE`](../getting-started/environment-variables.md#general), y no la del usuario.

> [!NOTE]
> Una programación sin intervalos no restringe el acceso.

## Ejemplos {#examples}

**Horario de oficina, de lunes a viernes**

| Inicio | Fin |
|---|---|
| Lunes 08:00 | Lunes 18:00 |
| Martes 08:00 | Martes 18:00 |
| Miércoles 08:00 | Miércoles 18:00 |
| Jueves 08:00 | Jueves 18:00 |
| Viernes 08:00 | Viernes 18:00 |

**Ventana de mantenimiento nocturna que pasa de la medianoche**

| Inicio | Fin |
|---|---|
| Lunes 22:00 | Martes 04:00 |
| Miércoles 22:00 | Jueves 04:00 |

**Todo el fin de semana**

| Inicio | Fin |
|---|---|
| Viernes 18:00 | Lunes 08:00 |

## Usarlo en un peer {#use-it-on-a-peer}

Abra el peer y seleccione el perfil en **Agenda del peer**. A partir de entonces, el peer se deshabilita al final de cada intervalo y se habilita al principio del siguiente, normalmente en menos de un minuto. Su página muestra ambas horas en **Próxima activación** y **Próxima desactivación**.

> [!IMPORTANT]
> Una programación actúa sobre un peer cuando empieza o termina un intervalo, no cuando usted la selecciona. Si aplica *Horario de oficina* a un peer habilitado un sábado, todavía podrá conectarse hasta el lunes a las 18:00. Para bloquearlo de inmediato, [suspenda el peer](peers.md#suspend-a-peer) y programe su reactivación para el inicio del siguiente intervalo.

Un peer suspendido permanece desactivado durante su horario, hasta que lo reactive.

## Usarlo en el VPN Portal {#use-it-in-the-vpn-portal}

Seleccione la programación en **Perfil de Programación**, en la pestaña **Sesión** del [perfil del portal](../access/vpn-portal.md#session). Surte efecto en menos de un minuto:

- Fuera del horario permitido, las personas pueden iniciar sesión pero no activar el acceso. La página les indica cuándo volverá a estar disponible.
- Las sesiones abiertas terminan cuando termina el intervalo, aunque no se haya cumplido su duración. Por ejemplo, con sesiones de 12 horas y *Horario de oficina*, quien inicia sesión a las 14:00 se desconecta a las 18:00.

Las personas pueden volver a activar el acceso en el siguiente intervalo.

## Cambiar o quitar una programación {#change-or-remove-a-schedule}

Los cambios en los intervalos afectan a todo lo que usa la programación. El VPN Portal los sigue en menos de un minuto, y los peers, desde el siguiente inicio o fin de un intervalo.

Para dejar de restringir un peer, ábralo y vacíe el perfil en **Agenda del peer**. Si el peer estaba deshabilitado por la programación, se habilita de inmediato.

> [!WARNING]
> Quite la programación de sus peers *antes* de eliminarla o de quitar su último intervalo. De lo contrario, un peer que esté deshabilitado en ese momento puede quedarse así. **Mostrar peers**, en la página de la programación, muestra los peers que la usan.

Una programación usada por un perfil del VPN Portal no se puede eliminar. Quítela antes del perfil.

## ¿Programación o suspensión? {#schedule-or-suspension}

| Quiere... | Use |
|---|---|
| Permitir el acceso a las mismas horas cada semana | Una programación |
| Bloquear un dispositivo ahora o en una fecha concreta | [Suspender el peer](peers.md#suspend-a-peer) |
| Dar acceso hasta una fecha determinada | **Válido hasta** en [Gatekeeper](../access/gatekeeper.md#temporary-access), o una suspensión programada del peer |

## Un peer está desactivado cuando debería estar activado {#a-peer-is-off-when-it-should-be-on}

1. Compruebe que el peer no está suspendido.
2. Compare la hora del servidor con la programación. Un `TIMEZONE` incorrecto desplaza todos los intervalos.
3. Compruebe que el contenedor `wireguard-webadmin-cron` está en ejecución. Es el que aplica las programaciones.
