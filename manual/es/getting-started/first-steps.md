---
title: Primeros pasos
description: Cree una instancia, añada un peer y conecte un dispositivo.
weight: 30
source_hash: 2c185d1f8b91
---

# Primeros pasos

Esta guía le lleva de un panel vacío a un teléfono o portátil conectado.

## 1. Cree una instancia {#1-create-an-instance}

1. Vaya a **WireGuard** y haga clic en **Crear instancia**.
2. Compruebe **Dirección pública**. Es la dirección a la que se conectan los clientes, así que debe ser un dominio o una dirección IP accesible desde Internet, como `vpn.example.com`.
3. Conserve los valores sugeridos en lo demás. Tendrá el puerto `51820` y la red `10.188.0.0/24`, con el servidor en `10.188.0.1`.
4. Guarde y haga clic en **Actualizar y reiniciar servicio** en el aviso de la parte superior.

La instancia aparece ahora en la página **Estado**.

## 2. Añada un peer {#2-add-a-peer}

1. Vaya a **Peers** y haga clic en **Crear peer**.
2. El peer se crea al instante, con claves y la siguiente dirección libre. Póngale un nombre que reconozca, como *Teléfono de María*.

## 3. Conecte el dispositivo {#3-connect-the-device}

Instale la [aplicación WireGuard](https://www.wireguard.com/install/) en el dispositivo y abra el peer en el panel:

- **En un teléfono**, muestre el código QR y escanéelo desde la aplicación WireGuard.
- **En un ordenador**, descargue el archivo de configuración e impórtelo en la aplicación.

Active el túnel. Al cabo de unos segundos, la lista de peers muestra un **Último handshake** reciente.

> [!NOTE]
> El archivo de configuración contiene la clave privada del dispositivo. Quien lo tenga puede conectarse como ese dispositivo, así que compártalo por un canal seguro o use una [invitación VPN](../access/vpn-invite.md).

## 4. Compruebe la conexión {#4-check-the-connection}

Con el túnel activado, abra cualquier sitio web. De forma predeterminada, todo el tráfico del dispositivo pasa por la VPN y sale a Internet desde su servidor, y el servicio DNS integrado responde a las consultas DNS.

Si se conecta pero las páginas no se abren, consulte [Solución de problemas](../troubleshooting/common-problems.md#the-client-connects-but-has-no-internet-access).

## ¿Y ahora? {#what-next}

- Envíe solo parte del tráfico por la VPN con las [plantillas de enrutamiento](../vpn/routing-templates.md).
- Bloquee anuncios y malware con las [listas de filtros DNS](../network/dns.md#filter-lists).
- Deje que las personas administren su propio acceso con el [VPN Portal](../access/vpn-portal.md).
- Configure las [copias de seguridad](upgrade-and-backup.md#back-up).
