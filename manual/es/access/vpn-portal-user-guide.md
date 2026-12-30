---
title: Cómo usar el VPN Portal
description: Cómo conectar su teléfono u ordenador. Comparta esta página con sus usuarios.
weight: 50
source_hash: d3b80a10f89a
---

# Cómo usar el VPN Portal

Esta guía es para las personas que usan la VPN. Necesita la dirección de su portal, que le facilita su administrador. Es parecida a `https://vpn.example.com/portal/staff/`.

## La primera vez {#the-first-time}

1. Instale la [aplicación WireGuard](https://www.wireguard.com/install/) en el dispositivo que quiere conectar.
2. Abra la dirección del portal e inicie sesión.
3. Haga clic en **Añadir dispositivo** y póngale un nombre, como *Portátil del trabajo*. Si ve **Pendiente de aprobación**, vuelva cuando un administrador lo haya aprobado.
4. Abra **Código QR y archivo de configuración**:
   - En un **teléfono**, abra el portal en otra pantalla y escanee el código QR desde la aplicación WireGuard.
   - En un **ordenador**, descargue el archivo e impórtelo en la aplicación WireGuard.
5. Active el túnel en la aplicación WireGuard.

> [!IMPORTANT]
> La configuración es personal. No se la envíe a nadie ni la use en un segundo dispositivo. Añada cada dispositivo por separado.

## Las próximas veces {#the-next-times}

Su acceso caduca al cabo de un tiempo. El portal muestra cuándo. Para recuperarlo:

1. Abra el portal e inicie sesión.
2. Haga clic en **Activar acceso** en su dispositivo.
3. Active el túnel en la aplicación WireGuard. Si ya estaba activado, desactívelo y vuelva a activarlo.

Conserva la misma configuración, a menos que el portal le indique que se genera una nueva cada vez.

## Qué hacen los botones {#what-the-buttons-do}

| Botón | Qué hace |
|---|---|
| **Activar acceso** | Permite que su dispositivo se conecte. Usted sigue teniendo que activar el túnel en la aplicación WireGuard. |
| **Renovar** | Prolonga su acceso sin interrumpir la conexión. |
| **Finalizar acceso** | Impide que su dispositivo se conecte hasta que vuelva a activarlo. |
| **Generar nueva configuración** | Sustituye la configuración. La antigua deja de funcionar, así que instale la nueva. Úselo si perdió el archivo o si otra persona lo vio. |
| **Quitar** | Elimina el dispositivo de su cuenta. |

Es posible que no los vea todos, según cómo haya configurado el portal su administrador.

## Algo no funciona {#something-is-not-working}

**El túnel está activado, pero no carga nada.**
Probablemente su acceso ha caducado. Inicie sesión en el portal, actívelo, y desactive y vuelva a activar el túnel.

**No recibo el código por correo.**
Revise la carpeta de spam y que la dirección esté bien escrita. Si sigue sin llegar, pregunte a su administrador si su dirección está permitida.

**No puedo añadir otro dispositivo.**
Ha alcanzado el límite. Quite un dispositivo que ya no use o hable con su administrador.

**El portal dice que el acceso no está disponible.**
Puede que el acceso solo esté permitido a ciertas horas. Si hay una hora definida, la página muestra cuándo vuelve a abrirse.
