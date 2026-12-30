---
title: Prehľad API
description: Vytvorte kľúč, pošlite prvú požiadavku a spracujte odpovede.
weight: 10
source_hash: 2b1319ad0f00
---

# Prehľad API

Cez API môžu iné systémy spravovať peerov, pozvánky, DNS záznamy, účty Gatekeeper a cluster. Váš personálny systém môže napríklad vytvoriť VPN prístup pre nového zamestnanca a po jeho odchode ho vypnúť.

Táto stránka sa venuje kľúčom, požiadavkám a príkladom. Všetky endpointy s metódami, poľami a odpoveďami opisuje [Referencia API](reference.md).

## Vytvorenie kľúča {#create-a-key}

Administrátori vytvárajú kľúče v časti **Kľúče API**.

| Nastavenie | Popis |
|---|---|
| **Povolené inštancie** | Inštancie, ktoré môže kľúč spravovať. Ak nevyberiete žiadnu, môže spravovať všetky. |
| **Spravovať cluster** | Povolí endpointy clustera. |
| **Spravovať Gatekeeper** | Povolí endpointy Gatekeeper. |
| **Povolené** | Vypnutím kľúč pozastavíte. |

Pre každý systém vytvorte samostatný kľúč, len s potrebnými oprávneniami. Tak môžete jeden zrušiť bez vplyvu na ostatné.

> [!WARNING]
> Kľúč dokáže čítať súkromné kľúče peerov, ktorých spravuje. Uchovávajte ho ako heslo. Ak unikne, vygenerujte token znova: starý okamžite prestane fungovať.

## Odoslanie požiadavky {#make-a-request}

Kľúč pošlite v hlavičke `token`. Základná adresa je `/api/v2/` a cesty sa končia lomkou.

```bash
curl -X POST https://vpn.example.com/api/v2/peer_list/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0"}'
```

Každá odpoveď je vo formáte JSON a má pole `status` s hodnotou `success` alebo `error`. Chyby obsahujú aj `error_message`:

```json
{"status": "error", "error_message": "Invalid or missing WireGuard instance."}
```

| Kód | Význam |
|---|---|
| `200` | Hotovo |
| `201` | Vytvorené |
| `400` | V požiadavke niečo chýba alebo je neplatné |
| `403` | Kľúč je neplatný, vypnutý alebo na to nemá oprávnenie |
| `404` | Položka neexistuje |
| `405` | Endpoint túto metódu neprijíma |
| `500` | Zmenu sa na serveri nepodarilo dokončiť |

## Príklad: vytvorenie peera a odoslanie pozvánky {#example-create-a-peer-and-send-an-invite}

Vytvorte peera:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_peer/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "name": "Maria laptop"}'
```

Odpoveď obsahuje `peer_uuid`. Použite ho na vytvorenie a odoslanie [pozvánky](../access/vpn-invite.md):

```bash
curl -X POST https://vpn.example.com/api/v2/peer_invite/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"instance": "wg0", "peer_uuid": "PEER_UUID", "email": "maria@example.com"}'
```

Odpoveď na druhú požiadavku obsahuje heslo pozvánky. Pošlite ho osobe iným kanálom.

## Príklad: dočasný prístup do VPN Portal {#example-temporary-access-to-the-vpn-portal}

Povoľte e-mailovej adrese prihlásenie do určitého dátumu. Najprv získajte UUID metódy overenia:

```bash
curl https://vpn.example.com/api/v2/manage_gatekeeper/options/ \
  -H "token: YOUR_API_KEY"
```

Potom pridajte adresu:

```bash
curl -X POST https://vpn.example.com/api/v2/manage_gatekeeper/email/ \
  -H "token: YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"email": "maria@example.com", "auth_methods": ["METHOD_UUID"], "valid_to": "2026-12-31T18:00:00-03:00"}'
```

Všetky ďalšie možnosti opisuje [Referencia API](reference.md#all-endpoints).

## Veľa zmien naraz {#many-changes-at-once}

Predvolene sa každá zmena peera alebo DNS záznamu uplatní hneď. Ak ich robíte veľa, pošlite `"skip_reload": true` vo všetkých okrem poslednej, aby sa rozhranie znova načítalo len raz.

## Ak je panel chránený cez App Gateway {#if-the-panel-is-protected-by-the-app-gateway}

Pridajte verejnú trasu pre `/api`, aby vaše požiadavky neskončili na prihlasovacej stránke. Pozrite si [Ochrana samotného panela](../access/app-gateway.md#protect-the-panel-itself).
