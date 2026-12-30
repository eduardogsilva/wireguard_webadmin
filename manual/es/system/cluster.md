---
title: Cluster
description: Ejecute WireGuard en varios servidores, administrados desde un solo panel.
weight: 30
source_hash: 740e3b41dc55
---

# Cluster

Un cluster tiene un **servidor primario**, que ejecuta el panel, y uno o más **workers**. Todo se administra en el primario, y los workers reciben de él su configuración.

## Elegir un modo {#choose-a-mode}

|  | Espejo | Distribuido |
|---|---|---|
| **Instancias** | Todos los servidores las ejecutan todas | Cada instancia se ejecuta en un servidor |
| **Los peers se conectan a** | Cualquier servidor | El servidor de su instancia |
| **Ideal para** | Disponibilidad y servidores en varias regiones | Sedes separadas o reparto de la carga |

En modo espejo, cada servidor solo enruta hacia los peers conectados a él. Dos peers en servidores distintos no se comunican por la VPN, así que el modo distribuido es más adecuado si necesita rutas fijas entre sedes.

En modo distribuido, las reglas de firewall no se pueden vincular a una interfaz concreta como `wg0`. Use direcciones o `wg+` en su lugar.

## Configurar el cluster {#set-up-the-cluster}

### 1. Habilítelo en el servidor primario {#1-enable-it-on-the-primary-server}

Abra **Cluster**, vaya a los ajustes, elija el modo y active **Cluster habilitado**. La [caché de estado](../getting-started/environment-variables.md#status-cache) debe estar activada, como lo está de forma predeterminada.

### 2. Añada un worker {#2-add-a-worker}

Añada un worker y rellene el formulario:

| Campo | Descripción |
|---|---|
| **Nombre** | Identifica el worker. |
| **Nombre de host** | La dirección que usan los clientes para conectarse a este worker. Se escribe en su configuración. |
| **País**, **Ciudad** | Se muestran a las personas cuando eligen un servidor. |
| **Token** | El secreto con el que se identifica el worker. Trátelo como una contraseña. |
| **Bloqueo de IP**, **Dirección IP** | Acepta el worker solo desde esa dirección. |

### 3. Inicie el worker {#3-start-the-worker}

En el otro servidor, con Docker instalado:

1. Cree un directorio y descargue uno de los archivos Compose:

   | Archivo | Qué ejecuta el worker |
   |---|---|
   | `cluster_node.yml` | WireGuard, firewall y DNS |
   | `cluster_node-gateway.yml` | Lo mismo, más el App Gateway. Necesita los puertos 80 y 443. |

   ```bash
   mkdir wireguard_worker && cd wireguard_worker
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/cluster_node.yml
   ```

2. Cree el archivo `.env`:

   ```env
   MASTER_SERVER_ADDRESS=https://vpn.example.com
   TOKEN=the-token-shown-in-the-panel
   TIMEZONE=America/New_York
   ```

3. Inícielo:

   ```bash
   docker compose up -d
   ```

Abra también en este servidor los puertos UDP de sus instancias. En uno o dos minutos, el worker aparece en el panel como en línea y sincronizado.

> [!NOTE]
> Si el panel está protegido por el App Gateway, añada una ruta pública para `/api`. Los workers no pueden pasar por una página de inicio de sesión.

### 4. Dé a los clientes el servidor correcto {#4-give-clients-the-right-server}

Cuando descargue una configuración o envíe una invitación en modo espejo, elija el servidor al que debe conectarse el cliente. En modo distribuido, elija el **Servidor** de cada instancia en su formulario, y las configuraciones lo usarán automáticamente.

## Publicar aplicaciones en los workers {#publish-applications-on-workers}

Los workers que usan `cluster_node-gateway.yml` pueden publicar aplicaciones del [App Gateway](../access/app-gateway.md). Selecciónelos en la aplicación.

- Apunte el dominio de la aplicación al worker.
- Use la validación DNS o un certificado autofirmado. La validación HTTP no está disponible en los workers. El servidor primario obtiene los certificados y se los envía a los workers.

## Usar el primario solo como panel {#use-the-primary-only-as-a-panel}

En modo espejo, desactive **Habilitar WireGuard primario** para dejar la VPN en manos de los workers. El primario detiene entonces sus interfaces y deja de ofrecerse a los clientes.

## Comprobar los workers {#check-the-workers}

La lista muestra si cada worker está en línea y sincronizado. Un worker se considera fuera de línea tras 10 minutos sin contacto. Abra uno para ver el estado de cada parte de su configuración y de sus servicios.

| Mensaje | Qué hacer |
|---|---|
| **Worker no está habilitado** | Habilítelo en el panel. |
| **Cluster no está habilitado** | Active **Cluster habilitado**. |
| El bloqueo de IP está habilitado, pero la dirección es distinta | Corrija la **Dirección IP** o desactive **Bloqueo de IP**. |
| **Se requiere la actualización del worker** | [Actualice el worker](#update-the-workers). |

Si el primario queda fuera de línea, los workers siguen funcionando con la última configuración que recibieron. Un worker que usted deshabilita apaga sus interfaces.

## Actualizar los workers {#update-the-workers}

Actualice primero el [servidor primario](../getting-started/upgrade-and-backup.md). Después, en cada worker:

```bash
docker compose pull
docker compose up -d
```

> [!WARNING]
> Un worker demasiado antiguo para el servidor primario detiene sus interfaces y sus aplicaciones publicadas hasta que lo actualice. Planifique actualizar los workers justo después del primario.

## Cambiar entre los dos archivos Compose {#switch-between-the-two-compose-files}

Descargue el otro archivo sobre `docker-compose.yml` y ejecute:

```bash
docker compose up -d --remove-orphans
```

## Quitar un worker {#remove-a-worker}

En modo distribuido, mueva antes sus instancias a otro servidor. Después, detenga los contenedores en el worker y elimínelo del panel.
