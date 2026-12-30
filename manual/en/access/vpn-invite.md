---
title: VPN Invite
description: Send someone a temporary link to their VPN configuration.
weight: 60
---

# VPN Invite

A VPN Invite is a temporary link to the configuration of one peer. The person opens it, enters a password, and gets the QR code, the configuration file and links to download WireGuard.

Use it to hand over a single configuration. If people need to come back regularly, consider the [VPN Portal](vpn-portal.md).

## Set it up

An administrator does this once, in **VPN Invite**.

| Setting | Description |
|---|---|
| **Invite URL** | The public address of the invites. It must use HTTPS and end with `/invite/`, such as `https://vpn.example.com/invite/`. |
| **Required User Level** | The lowest user level that can create invites. |
| **Expiration (minutes)** | How long an invite lasts, from 1 minute to 24 hours. The default is 30 minutes. |
| **Random Password** | Creates a different password for each invite. Recommended. If you turn it off, every invite uses the **Default Password**. |

You can also edit the text of the web page, the download buttons and the email, WhatsApp and text messages. In the messages, `{invite_url}` becomes the link and is required, and `{expire_minutes}` becomes the duration.

To send invites by email, turn on **Email Enabled** here and fill in the [email settings](../system/email.md).

## Send an invite

1. In **Peers**, open the preview of the peer and click **VPN Invite**.
2. Enter an email address or phone number and choose how to send it, or copy the text.
3. Send the password through another channel, such as a phone call.

The password is not part of the message. If someone intercepts the link, they still cannot open the configuration.

The invite can be opened as many times as needed until it expires. You can renew it or delete it before that. Deleting an invite does not affect the peer: if the configuration was already downloaded, it still works.
