---
title: Snelheidsprofielen
description: Beperk de download- en uploadsnelheid van peers.
weight: 60
source_hash: 06481304e93f
---

# Snelheidsprofielen

Een snelheidsprofiel beperkt hoe snel een peer kan downloaden en uploaden. Elke peer krijgt de volledige limiet; die wordt niet verdeeld over de peers die het profiel gebruiken.

## Een profiel maken {#create-a-profile}

Ga naar **Snelheidsprofielen** en klik op **Profiel toevoegen**.

| Veld | Beschrijving |
|---|---|
| **Download (Mbit/s)** | Verkeer dat bij de peer aankomt. `0` betekent geen limiet. |
| **Upload (Mbit/s)** | Verkeer dat de peer verstuurt. `0` betekent geen limiet. |
| **Download-burst (MB)**, **Upload-burst (MB)** | Gegevens die op volle snelheid door mogen voordat de limiet ingaat. |

Stel minstens één van de twee limieten in.

Snelheden zijn in mega*bits* per seconde, terwijl downloadprogramma's meestal mega*bytes* tonen. Een limiet van 10 Mbit/s zie je als ongeveer 1,25 MB/s.

Met een burst van 5 tot 10 MB laden webpagina's snel, terwijl lange downloads toch op de limiet uitkomen.

## Een profiel toepassen {#apply-a-profile}

- **Op een peer**: open de peer en pas de snelheidslimiet aan.
- **Op nieuwe peers van een instantie**: selecteer het als **Standaard Snelheidsprofiel** van de [instantie](instances.md). Bestaande peers veranderen niet.
- **Op gebruikers van het VPN Portal**: selecteer het in het [profiel](../access/vpn-portal.md).

Peers zonder profiel hebben geen limiet.
