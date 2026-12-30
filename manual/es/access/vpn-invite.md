---
title: Invitación VPN
description: Envíe a alguien un enlace temporal a su configuración de VPN.
weight: 60
source_hash: 7465ffd7f4bc
---

# Invitación VPN

Una invitación VPN es un enlace temporal a la configuración de un peer. La persona lo abre, escribe una contraseña y obtiene el código QR, el archivo de configuración y los enlaces para descargar WireGuard.

Úsela para entregar una sola configuración. Si las personas necesitan volver con frecuencia, considere el [VPN Portal](vpn-portal.md).

## Configuración inicial {#set-it-up}

Un administrador hace esto una sola vez, en **Invitación VPN**.

| Ajuste | Descripción |
|---|---|
| **URL de invitación** | La dirección pública de las invitaciones. Debe usar HTTPS y terminar en `/invite/`, como `https://vpn.example.com/invite/`. |
| **Nivel de acceso requerido** | El nivel de usuario más bajo que puede crear invitaciones. |
| **Expira en (minutos)** | Cuánto dura una invitación, de 1 minuto a 24 horas. El valor predeterminado es 30 minutos. |
| **Contraseña aleatoria** | Crea una contraseña distinta para cada invitación. Recomendado. Si lo desactiva, todas las invitaciones usan la **Contraseña predeterminada**. |

También puede editar el texto de la página web, los botones de descarga y los mensajes de correo, WhatsApp y SMS. En los mensajes, `{invite_url}` se convierte en el enlace y es obligatorio, y `{expire_minutes}` se convierte en la duración.

Para enviar invitaciones por correo, active **Correo habilitado** aquí y rellene los [ajustes de correo](../system/email.md).

## Enviar una invitación {#send-an-invite}

1. En **Peers**, abra la vista previa del peer y haga clic en **Invitación VPN**.
2. Escriba un correo o un número de teléfono y elija cómo enviarla, o copie el texto.
3. Envíe la contraseña por otro canal, como una llamada telefónica.

La contraseña no forma parte del mensaje. Si alguien intercepta el enlace, no podrá abrir la configuración.

La invitación puede abrirse tantas veces como haga falta hasta que caduque. Antes de eso, puede renovarla o eliminarla. Eliminar una invitación no afecta al peer: si la configuración ya se descargó, sigue funcionando.
