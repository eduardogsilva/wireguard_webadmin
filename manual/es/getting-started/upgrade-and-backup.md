---
title: Actualización y copia de seguridad
description: Mantenga WireGuard WebAdmin al día y sus datos a salvo.
weight: 50
source_hash: ef12055300de
---

# Actualización y copia de seguridad

## Hacer una copia de seguridad {#back-up}

Ejecute estos comandos en el directorio de la instalación. Detenga antes los contenedores, para que la base de datos no se copie en mitad de una escritura:

```bash
docker compose down
mkdir -p backup
tar czf backup/wireguard-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data .
tar czf backup/rrd-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data .
cp .env docker-compose.yml backup/
docker compose up -d
```

El primer archivo contiene la base de datos y la configuración de WireGuard. El segundo contiene el historial de tráfico.

Los nombres de los volúmenes empiezan por el nombre del directorio de instalación. Si el suyo no es `wireguard_webadmin`, busque los nombres correctos con `docker volume ls`.

> [!IMPORTANT]
> La copia de seguridad contiene claves privadas y contraseñas. Guárdela en un lugar seguro y conserve una copia fuera del servidor.

> [!CAUTION]
> Nunca ejecute `docker compose down -v`. La opción `-v` elimina los volúmenes y, con ellos, todos sus datos.

## Actualizar {#upgrade}

El panel comprueba si hay versiones nuevas y muestra un aviso en el pie de página, con las notas de la versión.

1. [Haga una copia de seguridad](#back-up) de sus datos.
2. Vuelva a descargar el archivo Compose, porque las versiones nuevas pueden cambiarlo:

   ```bash
   mv docker-compose.yml docker-compose.yml.old
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

   Use `docker-compose-no-caddy.yml` si es el que instaló. Si había cambiado algo en el archivo anterior, como los puertos, haga los mismos cambios en el nuevo.

3. Descargue las imágenes nuevas e inícielas:

   ```bash
   docker compose pull
   docker compose up -d
   ```

4. Consulte el registro hasta que el panel arranque:

   ```bash
   docker compose logs -f wireguard-webadmin
   ```

Si tiene un [cluster](../system/cluster.md#update-the-workers), actualice primero el servidor primario y justo después los workers. Los workers desactualizados dejan de atender a los clientes hasta que se actualizan.

> [!WARNING]
> No se admite volver a una versión anterior. Para deshacer una actualización, restaure la copia de seguridad hecha antes de ella.

## Restaurar {#restore}

1. Detenga los contenedores con `docker compose down`.
2. Vacíe los directorios de los volúmenes y extraiga cada archivo en el suyo:

   ```bash
   tar xzf backup/wireguard-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data
   tar xzf backup/rrd-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data
   ```

3. Inicie los contenedores con `docker compose up -d`.

En un servidor nuevo, instale la misma versión e iníciela una vez para que existan los volúmenes. Después, siga los pasos anteriores.
