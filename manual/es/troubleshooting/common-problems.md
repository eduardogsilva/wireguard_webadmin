---
title: Problemas comunes
description: Causas y soluciones de los problemas más frecuentes.
weight: 10
source_hash: ad62e41fecb1
---

# Problemas comunes

## Dónde mirar primero {#where-to-look-first}

```bash
docker compose ps
docker compose logs --tail 100 wireguard-webadmin
```

Los otros servicios que quizá deba comprobar son `wireguard-webadmin-caddy` para HTTPS y las aplicaciones publicadas, `wireguard-webadmin-auth-gateway` para los inicios de sesión, `wireguard-webadmin-dns` y `wireguard-webadmin-cron`.

## El panel {#the-panel}

### Error de CSRF al iniciar sesión {#csrf-error-when-signing-in}

`SERVER_ADDRESS` no coincide con la dirección del navegador. Corríjalo en el archivo `.env` o añada la dirección a `EXTRA_ALLOWED_HOSTS`, con el puerto si no es el 443. Después ejecute `docker compose up -d`.

Si usa su propio proxy inverso, compruebe que transmite el encabezado `Host` original.

### El navegador advierte sobre el certificado {#the-browser-warns-about-the-certificate}

El certificado de confianza no se ha emitido. Compruebe que:

- el dominio apunta a este servidor;
- el puerto 80 o 443 está abierto a Internet;
- ningún otro programa del servidor usa esos puertos.

El motivo está en el registro:

```bash
docker compose logs --tail 100 wireguard-webadmin-caddy
```

### "Please upgrade your docker compose file"

Los contenedores son más nuevos que su archivo Compose. Descárguelo de nuevo, como se describe en [Actualizar](../getting-started/upgrade-and-backup.md#upgrade).

### "No pudimos verificar su navegador" {#we-could-not-verify-your-browser}

Antes de iniciar sesión, su navegador resuelve un pequeño cálculo que dificulta adivinar contraseñas. Recargue la página e inténtelo de nuevo, con JavaScript habilitado y sin extensiones que bloqueen scripts en esta dirección.

Si sigue fallando, abra los detalles de la verificación debajo del botón de inicio de sesión y haga clic en **Copiar detalles**. Inclúyalos cuando [informe del problema](https://github.com/eduardogsilva/wireguard_webadmin/issues). Mientras tanto, puede [desactivar la verificación](recovery.md#browser-verification-does-not-work).

## Conexiones de WireGuard {#wireguard-connections}

### El cliente no se conecta {#the-client-does-not-connect}

Si el peer nunca muestra un handshake:

1. Compruebe que el puerto UDP de la instancia está abierto en el firewall del servidor y en el de su proveedor de nube.
2. Compruebe que el puerto está dentro del rango publicado en el archivo Compose.
3. Compruebe el **Endpoint** en la configuración del cliente. Debe ser una dirección pública de su servidor.
4. Compruebe que el peer no está suspendido, fuera de su horario ni a la espera de una sesión del VPN Portal.
5. Busque el aviso **Actualización requerida**. Puede que el peer o la instancia aún no se haya aplicado.
6. Vuelva a instalar la configuración, por si las claves han cambiado.

Algunas redes bloquean UDP. Probar con otra red, como los datos móviles, lo descarta rápidamente.

### El cliente se conecta pero no tiene acceso a Internet {#the-client-connects-but-has-no-internet-access}

1. Abra una dirección por número, como `https://1.1.1.1`. Si se abre, el problema es el DNS: compruebe los servidores DNS de la instancia y el [servicio DNS](../network/dns.md).
2. Si no se abre, revise el [firewall](../network/firewall.md). La regla de masquerade y la que permite a la VPN llegar a la WAN deben estar ahí, y **Interfaz WAN** debe ser correcta. **Restablecer firewall a valores predeterminados** las restaura, pero también elimina sus propias reglas.
3. Compruebe que las rutas del cliente incluyen Internet. Con rutas personalizadas, solo esas redes usan la VPN.

### Algunos sitios se abren y otros no cargan {#some-sites-open-and-others-do-not-load}

Suele ser un problema de MTU. Ponga `WIREGUARD_MTU` en un valor menor, como `1380` o `1280`, y [vuelva a instalar la configuración](../getting-started/environment-variables.md#general) en el cliente.

### Dos dispositivos se desconectan continuamente entre sí {#two-devices-keep-disconnecting-each-other}

Usan la misma configuración. Cree un peer para cada dispositivo.

### Un peer no llega a una red detrás de otro peer {#a-peer-cannot-reach-a-network-behind-another-peer}

Compruebe, en este orden:

1. El peer que lleva a la red la tiene en sus IP permitidas en el servidor.
2. El otro peer tiene una ruta hacia ella y ha instalado la configuración actual.
3. El dispositivo en el destino reenvía el tráfico y sabe cómo responder a la red de la VPN.
4. Ninguna regla de firewall ni política de rutas forzada la bloquea.

## Aplicaciones publicadas {#published-applications}

### Acceso denegado justo después de publicar {#access-denied-right-after-publishing}

La aplicación no tiene política predeterminada. [Cree una y selecciónela](../access/app-gateway.md#access-policies).

### Error 502 {#502-error}

El servidor no puede llegar a la aplicación. Compruebe la dirección del upstream y use la [consola](../system/console.md) para hacerle ping. Si la aplicación usa HTTPS con su propio certificado, active **Permitir certificado no válido/autofirmado**.

### El inicio de sesión rechaza a todos {#the-login-refuses-everyone}

Con OIDC o código por correo, compruebe que **Correos electrónicos y dominios permitidos** tiene los registros correctos para *ese* método y que están activos. Con contraseña local, compruebe que el usuario pertenece a un grupo permitido por la política.

### El proveedor informa de una dirección de redirección no válida {#the-provider-reports-an-invalid-redirect-address}

Registre la dirección exacta en su proveedor, con `https://` y la ruta. Cada hostname publicado necesita la suya. Consulte [OpenID Connect](../access/gatekeeper.md#openid-connect).

### Demasiados intentos fallidos {#too-many-failed-attempts}

La dirección se bloqueó durante un tiempo. Un administrador puede liberarla en **App Gateway > IP restringidas**.

## Correo {#email}

### Los códigos o las invitaciones no llegan {#codes-or-invites-do-not-arrive}

Consulte [Los mensajes no se envían](../system/email.md#messages-are-not-sent).

## Informar de un problema {#report-a-problem}

Abra una incidencia en [GitHub](https://github.com/eduardogsilva/wireguard_webadmin/issues) con su versión, que aparece en el pie del panel, qué esperaba y qué ocurrió. Quite las claves, los tokens y las direcciones de cualquier registro que incluya.
