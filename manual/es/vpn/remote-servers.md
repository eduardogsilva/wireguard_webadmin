---
title: Servidores remotos como peers
description: Conecte este servidor a otro servidor WireGuard.
weight: 30
source_hash: 98d46fbee96e
---

# Servidores remotos como peers

Normalmente, los peers se conectan a su servidor. Cuando un peer tiene un **Endpoint**, es su servidor el que establece la conexión. Úselo para enlazar con el router de una oficina, una red en la nube u otro servidor WireGuard.

## Configuración inicial {#set-it-up}

1. Cree un peer en la instancia que establecerá la conexión.
2. Abra **Claves** y escriba la clave pública del servidor remoto. La clave precompartida es opcional y debe ser la misma en ambos lados.
3. Abra **Endpoint** y escriba la dirección del servidor remoto, como `office.example.com:51820`. Ponga las direcciones IPv6 entre corchetes: `[2001:db8::1]:51820`.
4. Ponga como dirección principal del peer la dirección del servidor remoto dentro del túnel. Puede estar fuera de la red de su instancia.
5. Añada las redes a las que quiere acceder a través de él como IP permitidas en el lado del servidor, como `192.168.50.0/24`.

En el servidor remoto, añada su instancia como peer: use la clave pública de la instancia y permita las redes de su VPN.

## Qué tienen de diferente estos peers {#what-is-different-about-these-peers}

- No tienen archivo de configuración, código QR ni invitación VPN, porque el servidor remoto tiene su propia configuración.
- En un [cluster espejo](../system/cluster.md), solo un servidor establece la conexión. Elíjalo en **Servidor conectado**, o déjelo vacío para el servidor primario. A las redes remotas solo pueden acceder los peers conectados a ese mismo servidor.

## Si no se conecta {#if-it-does-not-connect}

- Compare las claves públicas. Cada lado debe tener la clave pública del otro.
- Compruebe que el puerto UDP del servidor remoto está abierto a Internet.
- Compruebe las rutas en el lado remoto. Sin una ruta de vuelta a la red de su VPN, las respuestas nunca llegan.
- Revise el [firewall](../network/firewall.md). El tráfico entre dos instancias necesita **Permitir tráfico entre instancias** o una regla que lo acepte.
