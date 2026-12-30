---
title: Usuarios y permisos
description: Dé a las personas acceso al panel, limitado a lo que necesitan.
weight: 10
source_hash: 054cd61c4da6
---

# Usuarios y permisos

Estas cuentas administran el propio WireGuard WebAdmin. Para las personas que solo usan la VPN o sus aplicaciones, cree cuentas en [Gatekeeper](../access/gatekeeper.md).

Los administradores gestionan los usuarios en **Gestión de usuarios**.

## Niveles de usuario {#user-levels}

Cada nivel incluye los permisos de los anteriores.

| Nivel | Qué añade |
|---|---|
| **Analista de depuración** | Estado y lista de peers |
| **Solo lectura** | Detalles y configuraciones de los peers, y acceso de lectura al App Gateway, a Gatekeeper y al VPN Portal |
| **Gestor de peers** | Crear y cambiar peers, programaciones y perfiles de velocidad, y administrar los dispositivos del VPN Portal |
| **Gestor de WireGuard** | Ver las instancias, y administrar el DNS y el firewall |
| **Administrador** | Todo lo demás, incluidos instancias, usuarios, aplicaciones, el cluster y las claves de API |

> [!WARNING]
> Los usuarios **Solo lectura** pueden descargar las configuraciones de los peers, que contienen claves privadas. Use **Analista de depuración** para quienes solo deban ver el estado.

## Permisos adicionales {#additional-permissions}

| Permiso | Descripción |
|---|---|
| **Consola** | Abre la [consola](console.md), que muestra el estado de todo el servidor. |
| **Recargar WireGuard**, **Reiniciar WireGuard** | Permite usar los botones correspondientes en la página de estado y en el aviso de actualización. |
| **Filtro mejorado** | Para usuarios limitados a grupos de peers: oculta los demás peers también en los datos de estado. |

## Grupos de peers {#peer-groups}

De forma predeterminada, un usuario ve todos los peers. Para limitar lo que ve:

1. Haga clic en **Listar grupos de peers** y después en **Añadir grupo de peers**.
2. Seleccione peers individuales, o instancias completas para incluir todos sus peers.
3. Seleccione el grupo en **Grupos de peers**, en el usuario.

Un usuario sin ningún grupo seleccionado tiene acceso a todos los peers.

## Contraseñas {#passwords}

Las contraseñas necesitan al menos 8 caracteres. Cuando cambia la contraseña de un usuario, se cierran todas sus sesiones.

Si pierde la contraseña del único administrador, [restablézcala desde la línea de comandos](../troubleshooting/recovery.md#lost-administrator-password).
