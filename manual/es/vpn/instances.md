---
title: Instancias
description: Cree y administre interfaces de WireGuard en el servidor.
weight: 10
source_hash: fe242092ef06
---

# Instancias

Una instancia es una interfaz de WireGuard en el servidor: `wg0`, `wg1`, etc. En la mayoría de los casos basta con una. Cree más para mantener grupos separados, por ejemplo personal y contratistas.

Necesita el nivel **Gestor de WireGuard** para ver las instancias y **Administrador** para cambiarlas.

## Crear una instancia {#create-an-instance}

Vaya a **WireGuard** y haga clic en **Crear instancia**. El formulario ya viene relleno con claves nuevas y el siguiente ID, puerto y red libres.

| Campo | Descripción |
|---|---|
| **Nombre para mostrar** | Un nombre para su propia referencia. |
| **Instancia** | El número de la interfaz. `0` crea `wg0`. |
| **Clave privada**, **Clave pública** | Las claves del servidor. |
| **Dirección pública** | El dominio o la dirección IP a la que se conectan los clientes. Se escribe en su configuración. |
| **Puerto** | El puerto UDP. Debe ser único, estar publicado en el archivo Compose y abierto en su firewall. |
| **Dirección IP interna**, **Máscara de red** | La dirección del servidor dentro de la VPN y el tamaño de la red. Las redes no pueden solaparse. |
| **Intervalo de actualización web** | Cada cuántos segundos se actualiza la lista de peers. Con la [caché de estado](../getting-started/environment-variables.md#status-cache) activada, sigue el intervalo de la caché. |
| **DNS primario**, **DNS secundario** | Servidores DNS para los clientes. La dirección interna de la instancia usa el [servicio DNS integrado](../network/dns.md). |
| **Dominios de búsqueda DNS** | Dominios que prueba el cliente cuando se usa un nombre corto. Con `example.com`, abrir `intranet` busca `intranet.example.com`. |
| **Forzar Política de Enrutamiento** | Bloquea el tráfico hacia redes que no están en las rutas del peer. Consulte [Plantillas de enrutamiento](routing-templates.md#enforce-the-routes). |
| **Perfil de Velocidad Predeterminado** | El [perfil de velocidad](speed-profiles.md) que reciben los peers nuevos. |

En un [cluster](../system/cluster.md) distribuido, el formulario también tiene un campo **Servidor**, que selecciona el servidor que ejecuta la instancia.

Después de guardar, use el aviso **Actualización requerida** para aplicar el cambio. Elija **Actualizar y reiniciar servicio** para una instancia nueva o una dirección nueva.

## Cambiar una instancia en uso {#change-an-instance-in-use}

Algunos valores forman parte de la configuración instalada en cada cliente. Si cambia la clave pública, la dirección pública, el puerto, la dirección interna o el DNS, los clientes necesitan una configuración nueva.

## Eliminar una instancia {#delete-an-instance}

Abra la instancia, haga clic en **Eliminar** y escriba la confirmación que se muestra, como `delete wg0`. Una instancia que aún tiene peers o perfiles del [VPN Portal](../access/vpn-portal.md) no se puede eliminar.
