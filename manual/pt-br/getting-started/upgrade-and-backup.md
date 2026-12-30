---
title: Atualização e backup
description: Mantenha o WireGuard WebAdmin atualizado e seus dados seguros.
weight: 50
source_hash: ef12055300de
---

# Atualização e backup

## Fazer backup {#back-up}

Rode estes comandos no diretório da instalação. Pare os contêineres antes, para que o banco de dados não seja copiado no meio de uma gravação:

```bash
docker compose down
mkdir -p backup
tar czf backup/wireguard-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data .
tar czf backup/rrd-$(date +%F).tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data .
cp .env docker-compose.yml backup/
docker compose up -d
```

O primeiro arquivo guarda o banco de dados e a configuração do WireGuard. O segundo guarda o histórico de tráfego.

Os nomes dos volumes começam com o nome do diretório da instalação. Se o seu não for `wireguard_webadmin`, descubra os nomes certos com `docker volume ls`.

> [!IMPORTANT]
> O backup contém chaves privadas e senhas. Guarde-o em um lugar seguro e mantenha uma cópia fora do servidor.

> [!CAUTION]
> Nunca rode `docker compose down -v`. A opção `-v` exclui os volumes e, com eles, todos os seus dados.

## Atualizar {#upgrade}

O painel verifica se há versões novas e mostra um aviso no rodapé, com as notas da versão.

1. [Faça backup](#back-up) dos seus dados.
2. Baixe o arquivo Compose de novo, porque versões novas podem alterá-lo:

   ```bash
   mv docker-compose.yml docker-compose.yml.old
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

   Use `docker-compose-no-caddy.yml` se foi esse que você instalou. Se você tinha alterado algo no arquivo antigo, como as portas, faça as mesmas alterações no novo.

3. Baixe as novas imagens e inicie-as:

   ```bash
   docker compose pull
   docker compose up -d
   ```

4. Acompanhe o log até o painel iniciar:

   ```bash
   docker compose logs -f wireguard-webadmin
   ```

Se você usa um [cluster](../system/cluster.md#update-the-workers), atualize primeiro o servidor primário e logo depois os workers. Workers desatualizados param de atender os clientes até serem atualizados.

> [!WARNING]
> Voltar para uma versão anterior não é suportado. Para desfazer uma atualização, restaure o backup feito antes dela.

## Restaurar {#restore}

1. Pare os contêineres com `docker compose down`.
2. Esvazie os diretórios dos volumes e extraia cada arquivo no seu:

   ```bash
   tar xzf backup/wireguard-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_wireguard/_data
   tar xzf backup/rrd-2026-01-31.tar.gz -C /var/lib/docker/volumes/wireguard_webadmin_rrd_data/_data
   ```

3. Inicie os contêineres com `docker compose up -d`.

Em um servidor novo, instale a mesma versão e inicie-a uma vez para que os volumes existam. Depois, siga os passos acima.
