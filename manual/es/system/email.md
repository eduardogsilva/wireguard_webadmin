---
title: Correo
description: Conecte un servidor SMTP para enviar invitaciones y códigos de inicio de sesión.
weight: 20
source_hash: 112a5c2588b3
---

# Correo

WireGuard WebAdmin envía correos a través de su propio servidor SMTP. Se usa para:

- [Invitaciones VPN](../access/vpn-invite.md) enviadas por correo;
- inicios de sesión con **Código por email**, en el App Gateway y el VPN Portal.

## Configuración inicial {#set-it-up}

Los administradores encuentran estos ajustes en **Email**.

| Campo | Descripción |
|---|---|
| **Host**, **Puerto** | La dirección del servidor SMTP. El puerto 587 es habitual con TLS, y el 465, con SSL. |
| **Cifrado** | TLS, SSL o ninguno. |
| **Usuario**, **Contraseña** | La cuenta que envía los mensajes. |
| **Dirección de origen** | El remitente que ven las personas. Muchos proveedores exigen que coincida con la cuenta. |
| **Habilitado** | Activa el envío de correos. |

Para probar los ajustes, envíese una [invitación VPN](../access/vpn-invite.md).

> [!IMPORTANT]
> Use una cuenta solo para esto, con una contraseña de aplicación si su proveedor las ofrece. Para el código por correo, el App Gateway guarda una copia de la contraseña, también en los workers del cluster que publican aplicaciones.

## Los mensajes no se envían {#messages-are-not-sent}

- Muchos proveedores de nube bloquean los puertos SMTP de salida, a menudo el 25 y a veces el 465 y el 587. Pídales que abran el puerto o use una alternativa que ofrezca su servicio de correo, como el 2525.
- Si la conexión funciona pero los mensajes no llegan, revise la carpeta de spam y los registros SPF y DKIM de su dominio.
