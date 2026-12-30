---
title: Cluster
description: Prevádzkujte WireGuard na viacerých serveroch a spravujte ich z jedného panela.
weight: 30
source_hash: 740e3b41dc55
---

# Cluster

Cluster má jeden **primárny server**, na ktorom beží panel, a jeden alebo viac **workerov**. Všetko spravujete na primárnom serveri a workery z neho dostávajú konfiguráciu.

## Výber režimu {#choose-a-mode}

|  | Zrkadlový | Distribuovaný |
|---|---|---|
| **Inštancie** | Každý server prevádzkuje všetky | Každá inštancia beží na jednom serveri |
| **Peeri sa pripájajú** | K ľubovoľnému serveru | K serveru svojej inštancie |
| **Vhodné pre** | Dostupnosť a servery vo viacerých regiónoch | Oddelené lokality alebo rozloženie záťaže |

V zrkadlovom režime smeruje každý server len k peerom, ktorí sú k nemu pripojení. Dvaja peeri na rôznych serveroch sa cez VPN nespoja, takže ak potrebujete stále cesty medzi lokalitami, vhodnejší je distribuovaný režim.

V distribuovanom režime nemožno pravidlá firewallu viazať na konkrétne rozhranie, napríklad `wg0`. Použite namiesto toho adresy alebo `wg+`.

## Nastavenie clustera {#set-up-the-cluster}

### 1. Zapnite ho na primárnom serveri {#1-enable-it-on-the-primary-server}

Otvorte **Cluster**, prejdite do nastavení, vyberte režim a zapnite **Cluster povolený**. [Vyrovnávacia pamäť stavu](../getting-started/environment-variables.md#status-cache) musí byť zapnutá, čo predvolene je.

### 2. Pridajte workera {#2-add-a-worker}

Pridajte workera a vyplňte formulár:

| Pole | Popis |
|---|---|
| **Názov** | Označuje workera. |
| **Názov hostiteľa** | Adresa, cez ktorú sa klienti pripájajú k tomuto workerovi. Zapíše sa do ich konfigurácie. |
| **Krajina**, **Mesto** | Zobrazujú sa ľuďom pri výbere servera. |
| **Token** | Tajný údaj, ktorým sa worker preukazuje. Zaobchádzajte s ním ako s heslom. |
| **IP zámok**, **IP adresa** | Prijíma workera len z tejto adresy. |

### 3. Spustite workera {#3-start-the-worker}

Na druhom serveri s nainštalovaným Dockerom:

1. Vytvorte adresár a stiahnite jeden z Compose súborov:

   | Súbor | Čo worker prevádzkuje |
   |---|---|
   | `cluster_node.yml` | WireGuard, firewall a DNS |
   | `cluster_node-gateway.yml` | To isté a navyše App Gateway. Potrebuje porty 80 a 443. |

   ```bash
   mkdir wireguard_worker && cd wireguard_worker
   wget -O docker-compose.yml https://raw.githubusercontent.com/eduardogsilva/wireguard_webadmin/main/cluster_node.yml
   ```

2. Vytvorte súbor `.env`:

   ```env
   MASTER_SERVER_ADDRESS=https://vpn.example.com
   TOKEN=the-token-shown-in-the-panel
   TIMEZONE=America/New_York
   ```

3. Spustite ho:

   ```bash
   docker compose up -d
   ```

Aj na tomto serveri otvorte UDP porty svojich inštancií. Do minúty či dvoch sa worker v paneli zobrazí ako online a synchronizovaný.

> [!NOTE]
> Ak je panel chránený cez App Gateway, pridajte verejnú trasu pre `/api`. Workery cez prihlasovaciu stránku neprejdú.

### 4. Dajte klientom správny server {#4-give-clients-the-right-server}

Keď v zrkadlovom režime sťahujete konfiguráciu alebo posielate pozvánku, vyberte server, ku ktorému sa má klient pripojiť. V distribuovanom režime vyberte **Server** každej inštancie v jej formulári a konfigurácie ho použijú automaticky.

## Publikovanie aplikácií na workeroch {#publish-applications-on-workers}

Workery, ktoré používajú `cluster_node-gateway.yml`, môžu publikovať aplikácie [App Gateway](../access/app-gateway.md). Vyberte ich v aplikácii.

- Nasmerujte doménu aplikácie na workera.
- Použite overenie cez DNS alebo certifikát s vlastným podpisom. Overenie cez HTTP na workeroch nie je dostupné. Certifikáty získava primárny server a posiela ich workerom.

## Primárny server len ako panel {#use-the-primary-only-as-a-panel}

V zrkadlovom režime vypnite **Primárne povolenie WireGuard**, ak chcete VPN nechať na workery. Primárny server zastaví svoje rozhrania a klientom sa už nebude ponúkať.

## Kontrola workerov {#check-the-workers}

Zoznam ukazuje, či je každý worker online a synchronizovaný. Worker sa považuje za offline po 10 minútach bez kontaktu. Otvorte ho a uvidíte stav každej časti jeho konfigurácie a služieb.

| Správa | Čo robiť |
|---|---|
| **Worker nie je povolený** | Zapnite ho v paneli. |
| **Cluster nie je povolený** | Zapnite **Cluster povolený**. |
| Zámok IP je zapnutý, ale adresa je iná | Opravte **IP adresa** alebo vypnite **IP zámok**. |
| **Vyžaduje sa aktualizácia workera** | [Aktualizujte workera](#update-the-workers). |

Ak primárny server vypadne, workery bežia ďalej s poslednou prijatou konfiguráciou. Worker, ktorého vypnete, vypne svoje rozhrania.

## Aktualizácia workerov {#update-the-workers}

Najprv aktualizujte [primárny server](../getting-started/upgrade-and-backup.md). Potom na každom workeri:

```bash
docker compose pull
docker compose up -d
```

> [!WARNING]
> Worker, ktorý je pre primárny server príliš starý, zastaví svoje rozhrania a publikované aplikácie, kým ho neaktualizujete. Aktualizáciu workerov naplánujte hneď po primárnom serveri.

## Prechod medzi Compose súbormi {#switch-between-the-two-compose-files}

Stiahnite druhý súbor namiesto `docker-compose.yml` a spustite:

```bash
docker compose up -d --remove-orphans
```

## Odstránenie workera {#remove-a-worker}

V distribuovanom režime najprv presuňte jeho inštancie na iný server. Potom na workeri zastavte kontajnery a odstráňte ho z panela.
