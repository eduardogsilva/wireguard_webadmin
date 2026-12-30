---
title: Using the VPN Portal
description: How to connect your phone or computer. Share this page with your users.
weight: 50
---

# Using the VPN Portal

This guide is for the people who use the VPN. You need the address of your portal, which your administrator gives you. It looks like `https://vpn.example.com/portal/staff/`.

## The first time

1. Install the [WireGuard app](https://www.wireguard.com/install/) on the device you want to connect.
2. Open the portal address and sign in.
3. Click **Add device** and give it a name, such as *Work laptop*. If you see **Waiting for approval**, come back once an administrator has approved it.
4. Open **QR Code and configuration file**:
   - On a **phone**, open the portal on another screen and scan the QR code from the WireGuard app.
   - On a **computer**, download the file and import it into the WireGuard app.
5. Turn on the tunnel in the WireGuard app.

> [!IMPORTANT]
> The configuration is personal. Do not send it to anyone or use it on a second device. Add each device separately.

## The next times

Your access expires after a while. The portal shows when. To get it back:

1. Open the portal and sign in.
2. Click **Activate access** on your device.
3. Turn on the tunnel in the WireGuard app. If it was already on, turn it off and on again.

You keep the same configuration, unless the portal tells you that a new one is generated each time.

## What the buttons do

| Button | What it does |
|---|---|
| **Activate access** | Allows your device to connect. You still turn on the tunnel in the WireGuard app. |
| **Renew** | Extends your access without interrupting the connection. |
| **End access** | Stops your device from connecting until you activate it again. |
| **Generate new configuration** | Replaces the configuration. The old one stops working, so install the new one. Use this if you lost the file or someone else saw it. |
| **Remove** | Deletes the device from your account. |

You may not see all of them, depending on how your administrator set up the portal.

## Something is not working

**The tunnel is on, but nothing loads.**
Your access has probably expired. Sign in to the portal, activate it, and turn the tunnel off and on.

**I do not receive the code by email.**
Check your spam folder and the spelling of the address. If it still does not arrive, ask your administrator whether your address is allowed.

**I cannot add another device.**
You reached the limit. Remove a device you no longer use, or ask your administrator.

**The portal says that access is unavailable.**
Access may only be allowed at certain times. The page shows when it opens again, if there is a set time.
