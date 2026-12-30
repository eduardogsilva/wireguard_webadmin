---
title: Instalación
description: Instale WireGuard WebAdmin con Docker Compose.
weight: 20
source_hash: d157f6bf3d1d
---

# Instalación

WireGuard WebAdmin se ejecuta en Docker. Hay dos archivos Compose entre los que elegir:

| Archivo Compose | Úselo cuando |
|---|---|
| `docker-compose-caddy.yml` (recomendado) | Quiere HTTPS ya configurado y funciones como el App Gateway |
| `docker-compose-no-caddy.yml` | Ya tiene un proxy inverso que se encarga de HTTPS |

## Requisitos {#requirements}

- Un servidor Linux con Docker y Docker Compose. El kernel debe ser compatible con WireGuard, como en las distribuciones actuales.
- Un nombre de dominio que apunte al servidor, como `vpn.example.com`.
- Estos puertos, abiertos en el firewall del servidor y en el de su proveedor de nube:

| Puerto | Se usa para |
|---|---|
| 80 y 443 TCP | El panel y las aplicaciones publicadas (con Caddy) |
| 51820-51839 UDP | Instancias de WireGuard |
| 8080-8089 TCP | [Redirección de puertos](../network/firewall.md#port-forwarding), solo si la usa |

Los rangos de WireGuard y de la redirección de puertos provienen del archivo Compose. Edite su sección `ports` si necesita otros.

## Instalar con Caddy {#install-with-caddy}

1. Cree un directorio y descargue el archivo Compose:

   ```bash
   mkdir wireguard_webadmin && cd wireguard_webadmin
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

2. Cree un archivo llamado `.env` en el mismo directorio:

   ```env
   SERVER_ADDRESS=vpn.example.com
   DEBUG_MODE=False
   TIMEZONE=America/New_York
   ```

   `SERVER_ADDRESS` debe ser exactamente la dirección que escribirá en el navegador, sin `https://`. Consulte [Variables de entorno](environment-variables.md) para los demás ajustes.

3. Inicie los contenedores:

   ```bash
   docker compose up -d
   ```

4. Abra `https://vpn.example.com` y cree el primer administrador.

> [!WARNING]
> Hasta que exista la primera cuenta, cualquiera que abra el panel puede crearla. Haga este paso justo después de iniciar los contenedores.

Caddy solicita el certificado por su cuenta. Para ello, el dominio debe apuntar al servidor y el puerto 80 o 443 debe ser accesible desde Internet. Si el certificado aún no está listo, espere un minuto y recargue la página.

## Instalar sin Caddy {#install-without-caddy}

Siga los mismos pasos con el otro archivo:

```bash
wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-no-caddy.yml
```

El panel escucha entonces en `127.0.0.1:8000`, así que solo el propio servidor puede acceder a él. Apunte su proxy inverso a esa dirección y haga que:

- sirva el panel por HTTPS;
- transmita el encabezado `Host` original;
- envíe la dirección del visitante en `X-Forwarded-For`.

El App Gateway no está disponible en esta instalación. El VPN Portal y las invitaciones VPN siguen funcionando a través de su propio proxy.

## Siguiente paso {#next-step}

Continúe con los [Primeros pasos](first-steps.md) para conectar su primer dispositivo.
