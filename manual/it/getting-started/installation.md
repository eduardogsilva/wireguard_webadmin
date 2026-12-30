---
title: Installazione
description: Installa WireGuard WebAdmin con Docker Compose.
weight: 20
source_hash: d157f6bf3d1d
---

# Installazione

WireGuard WebAdmin funziona su Docker. Puoi scegliere tra due file Compose:

| File Compose | Usalo quando |
|---|---|
| `docker-compose-caddy.yml` (consigliato) | Vuoi HTTPS già configurato e funzionalità come l'App Gateway |
| `docker-compose-no-caddy.yml` | Hai già un reverse proxy che gestisce HTTPS |

## Requisiti {#requirements}

- Un server Linux con Docker e Docker Compose. Il kernel deve supportare WireGuard, come fanno le distribuzioni attuali.
- Un nome di dominio che punti al server, come `vpn.example.com`.
- Queste porte, aperte nel firewall del server e in quello del tuo provider cloud:

| Porta | Usata per |
|---|---|
| 80 e 443 TCP | Il pannello e le applicazioni pubblicate (con Caddy) |
| 51820-51839 UDP | Istanze WireGuard |
| 8080-8089 TCP | [Port forwarding](../network/firewall.md#port-forwarding), solo se lo usi |

Gli intervalli di WireGuard e del port forwarding provengono dal file Compose. Modifica la sua sezione `ports` se te ne servono altri.

## Installare con Caddy {#install-with-caddy}

1. Crea una directory e scarica il file Compose:

   ```bash
   mkdir wireguard_webadmin && cd wireguard_webadmin
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-caddy.yml
   ```

2. Crea un file chiamato `.env` nella stessa directory:

   ```env
   SERVER_ADDRESS=vpn.example.com
   DEBUG_MODE=False
   TIMEZONE=America/New_York
   ```

   `SERVER_ADDRESS` deve essere esattamente l'indirizzo che digiterai nel browser, senza `https://`. Vedi [Variabili d'ambiente](environment-variables.md) per le altre impostazioni.

3. Avvia i container:

   ```bash
   docker compose up -d
   ```

4. Apri `https://vpn.example.com` e crea il primo amministratore.

> [!WARNING]
> Finché non esiste il primo account, chiunque apra il pannello può crearlo. Fai questo passaggio subito dopo aver avviato i container.

Caddy richiede il certificato da solo. Per questo il dominio deve puntare al server e la porta 80 o 443 deve essere raggiungibile da Internet. Se il certificato non è ancora pronto, aspetta un minuto e ricarica la pagina.

## Installare senza Caddy {#install-without-caddy}

Segui gli stessi passaggi con l'altro file:

```bash
wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/docker-compose-no-caddy.yml
```

Il pannello resta in ascolto su `127.0.0.1:8000`, quindi solo il server stesso può raggiungerlo. Punta il tuo reverse proxy a quell'indirizzo e configuralo in modo che:

- serva il pannello in HTTPS;
- passi l'header `Host` originale;
- invii l'indirizzo del visitatore in `X-Forwarded-For`.

L'App Gateway non è disponibile in questa configurazione. VPN Portal e invito VPN funzionano comunque attraverso il tuo proxy.

## Passo successivo {#next-step}

Continua con i [Primi passi](first-steps.md) per connettere il tuo primo dispositivo.
