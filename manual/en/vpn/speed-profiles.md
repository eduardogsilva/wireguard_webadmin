---
title: Speed profiles
description: Limit the download and upload speed of peers.
weight: 60
---

# Speed profiles

A speed profile limits how fast a peer can download and upload. Each peer gets the full limit for itself; it is not shared among the peers that use the profile.

## Create a profile

Go to **Speed Profiles** and click **Add Profile**.

| Field | Description |
|---|---|
| **Download (Mbit/s)** | Traffic that reaches the peer. `0` means no limit. |
| **Upload (Mbit/s)** | Traffic that the peer sends. `0` means no limit. |
| **Download burst (MB)**, **Upload burst (MB)** | Data that can pass at full speed before the limit applies. |

Set at least one of the two limits.

Speeds are in mega*bits* per second, while download tools usually show mega*bytes*. A limit of 10 Mbit/s appears as roughly 1.25 MB/s.

A burst of 5 to 10 MB lets web pages load quickly, while long downloads still settle at the limit.

## Apply a profile

- **To one peer**: open the peer and edit its speed limit.
- **To new peers of an instance**: select it as the **Default Speed Profile** of the [instance](instances.md). Existing peers do not change.
- **To VPN Portal users**: select it in the [profile](../access/vpn-portal.md).

Peers without a profile have no limit.
