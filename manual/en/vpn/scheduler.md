---
title: Scheduler
description: Allow VPN access only on certain days and at certain times.
weight: 50
---

# Scheduler

The scheduler controls *when* people can use the VPN. You create a schedule profile with the days and times when access is allowed, such as office hours, and use it in two places:

| Used in | What it controls |
|---|---|
| A [peer](peers.md#schedule-access) | When that device can connect |
| A [VPN Portal profile](../access/vpn-portal.md#session) | When people can start a session, and when open sessions end |

The same schedule can serve any number of peers and portal profiles. You need the **Peer Manager** level to manage schedules.

## Create a schedule

1. Go to **Scheduler** and click **Add Profile**.
2. Give it a name, such as *Office hours*, and save.
3. Open the profile again and click **Add Interval** for each period when access is allowed.

An interval has a start day and time, and an end day and time. The chart on the page shows the resulting week.

### Rules for intervals

- Each interval lasts at least 10 minutes.
- Intervals cannot overlap, and need at least 10 minutes between them.
- Times follow the server's time zone, set in [`TIMEZONE`](../getting-started/environment-variables.md#general), and not the time zone of the user.

> [!NOTE]
> A schedule with no intervals does not restrict access.

## Examples

**Office hours, Monday to Friday**

| Start | End |
|---|---|
| Monday 08:00 | Monday 18:00 |
| Tuesday 08:00 | Tuesday 18:00 |
| Wednesday 08:00 | Wednesday 18:00 |
| Thursday 08:00 | Thursday 18:00 |
| Friday 08:00 | Friday 18:00 |

**Weeknight maintenance window that runs past midnight**

| Start | End |
|---|---|
| Monday 22:00 | Tuesday 04:00 |
| Wednesday 22:00 | Thursday 04:00 |

**Whole weekend**

| Start | End |
|---|---|
| Friday 18:00 | Monday 08:00 |

## Use it on a peer

Open the peer and select the profile in **Peer Schedule**. From then on, the peer is disabled at the end of each interval and enabled at the start of the next one, usually within a minute. Its page shows both times in **Next enable** and **Next disable**.

> [!IMPORTANT]
> A schedule acts on a peer when an interval starts or ends, not when you select it. If you apply *Office hours* to an enabled peer on a Saturday, it can still connect until Monday at 18:00. To block it right away, [suspend the peer](peers.md#suspend-a-peer) and schedule its reactivation for the start of the next interval.

A suspended peer stays off during its scheduled hours, until you reactivate it.

## Use it in the VPN Portal

Select the schedule in **Schedule Profile**, on the **Session** tab of the [portal profile](../access/vpn-portal.md#session). It takes effect within a minute:

- Outside the allowed times, people can sign in but cannot activate access. The page tells them when it will be available again.
- Open sessions end when the interval ends, even if their duration has not been reached. For example, with 12-hour sessions and *Office hours*, someone who signs in at 14:00 is disconnected at 18:00.

People can activate access again in the next interval.

## Change or remove a schedule

Changes to the intervals affect everything that uses the schedule. The VPN Portal follows them within a minute, and peers follow them from the next start or end of an interval.

To stop restricting a peer, open it and clear the profile in **Peer Schedule**. If the peer was disabled by the schedule, it is enabled immediately.

> [!WARNING]
> Clear the schedule from its peers *before* you delete it or remove its last interval. Otherwise, a peer that is disabled at that moment can stay disabled. **Show Peers**, on the page of the schedule, lists the peers that use it.

A schedule used by a VPN Portal profile cannot be deleted. Remove it from the profile first.

## Schedule or suspension?

| You want to... | Use |
|---|---|
| Allow access at the same times every week | A schedule |
| Block a device now, or on a specific date | [Suspend the peer](peers.md#suspend-a-peer) |
| Give access until a certain date | **Valid Until** in [Gatekeeper](../access/gatekeeper.md#temporary-access), or a scheduled suspension of the peer |

## A peer is off when it should be on

1. Check that the peer is not suspended.
2. Compare the server's time with the schedule. A wrong `TIMEZONE` shifts every interval.
3. Check that the `wireguard-webadmin-cron` container is running. It is what applies the schedules.
