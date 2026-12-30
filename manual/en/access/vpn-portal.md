---
title: VPN Portal
description: Let people sign in and manage their own VPN access, within the rules you set.
weight: 40
---

# VPN Portal

With the VPN Portal, people sign in on a web page, add their devices and turn on their own VPN access. Access lasts for as long as you decide, and ends on its own.

You define the rules in a **profile**: who can use it, for how long, on how many devices and what they can reach. Create one profile for each group with different needs, such as *Staff* and *Contractors*.

| Level | What they can do |
|---|---|
| **View Only** | See devices and sessions |
| **Peer Manager** | Approve, block and remove devices, and end sessions |
| **Administrator** | Manage profiles |

## Create a profile

Before you start, create at least one [authentication method](gatekeeper.md) in Gatekeeper.

1. Go to **VPN Portal > Profiles** and add a profile.
2. In **Profile**, enter a name and a **Page address**. With `staff`, people open `https://vpn.example.com/portal/staff/`.
3. Select the instance and the authentication methods. With Local Password, also select the allowed groups.
4. Review the other tabs and save.
5. Open the page in a private browser window and sign in to test it.
6. Send the address to your users, along with the [user guide](vpn-portal-user-guide.md).

There is no public list of profiles, so people need the full address.

> [!NOTE]
> If the panel is protected by the App Gateway, add a public route for `/portal`. See [Protect the panel itself](app-gateway.md#protect-the-panel-itself).

## Profile settings

### Session

| Setting | Description |
|---|---|
| **Session duration (hours)** | How long access lasts, counted from the time the user signs in. The default is 12 hours. |
| **Schedule Profile** | Allows access only on the days and at the times you set in the [Scheduler](../vpn/scheduler.md). Open sessions end when the allowed period ends. See [Use it in the VPN Portal](../vpn/scheduler.md#use-it-in-the-vpn-portal). |
| **Valid from**, **Valid to** | Dates between which the profile works. |
| **When the session ends** | **Suspend the peer** keeps the configuration, so the user only signs in again next time. **Delete the peer** requires a new configuration for every session, and also deletes the traffic history. |

Suspending is the right choice for most teams. Delete the peer when a configuration must never be used twice.

### Network

| Setting | Description |
|---|---|
| **Reserved network** | A range of the instance used only by this profile, such as `10.188.0.128/26`. |
| **Routing Template** | The [routes](../vpn/routing-templates.md) of the devices. Empty uses the default of the instance. |
| **Speed Profile** | The [speed limits](../vpn/speed-profiles.md) of the devices. Empty uses the default of the instance. |
| **Peer Group** | Adds the devices to a [peer group](../system/users.md#peer-groups), so panel users with limited access can see them. |

A reserved network is the easiest way to write firewall rules for a whole profile: use the range as the source. Changes to these settings apply to new devices only.

> [!IMPORTANT]
> Routes only tell the device what to send through the VPN. To really limit what users can reach, turn on **Enforce Route Policy** in the routing template or write firewall rules.

### Devices

| Setting | Description |
|---|---|
| **Devices per account** | How many devices each person can have. The default is 1, and `0` means no limit. |
| **Require approval for the first device** | Nobody connects until you approve them. |
| **Allow requests for more devices** | People who reach the limit can ask for another device, which waits for your approval. |
| **Show the configuration only once** | Erases the private key from the server after the user opens the configuration. If they lose it, they generate a new one. |
| **Prevent users from removing their devices** | Only administrators can remove them. Useful to keep the traffic history. |
| **Remove unused devices after (days)** | Counted from the end of the last session. |

## Approve devices

Devices waiting for approval appear in **Requests**, and the menu shows how many there are. Approve or deny each one. Users are not notified: they see the result when they return to the page.

## Manage devices

| Action | Result |
|---|---|
| **Block** | Ends access now. The device stays in the list, and any new device of that person needs approval. |
| **Unblock** | Lets the person use the device again. |
| **Remove** | Deletes the device, its configuration and its traffic history. The person can add it again. |

To stop someone from using the VPN, disable their account in [Gatekeeper](gatekeeper.md#temporary-access). Removing the device alone is not enough, because they could sign in and add it again.

## Manage sessions

**Sessions** lists the current sessions and those of the last 90 days, with the reason each one ended. Ending a session cuts access within moments, and the person has to sign in again to return.

Sessions also end on their own when:

- they reach their time limit, or the schedule closes;
- the account is disabled, expires or leaves the allowed list or group;
- the password or TOTP secret of the user changes;
- the authentication methods of the profile change;
- the profile is disabled.

These checks run every minute.
