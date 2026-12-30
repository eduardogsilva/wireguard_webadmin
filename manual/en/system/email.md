---
title: Email
description: Connect an SMTP server to send invites and sign-in codes.
weight: 20
---

# Email

WireGuard WebAdmin sends email through your own SMTP server. It is used for:

- [VPN Invites](../access/vpn-invite.md) sent by email;
- **Email Code** sign-ins, in the App Gateway and the VPN Portal.

## Set it up

Administrators find these settings in **Email**.

| Field | Description |
|---|---|
| **Host**, **Port** | The address of the SMTP server. Port 587 is usual with TLS, and 465 with SSL. |
| **Encryption** | TLS, SSL or none. |
| **Username**, **Password** | The account that sends the messages. |
| **From Address** | The sender people see. Many providers require it to match the account. |
| **Enabled** | Turns email on. |

To test the settings, send yourself a [VPN Invite](../access/vpn-invite.md).

> [!IMPORTANT]
> Use an account just for this, with an app password if your provider has them. For Email Code, the App Gateway keeps a copy of the password, including on the cluster workers that publish applications.

## Messages are not sent

- Many cloud providers block outgoing SMTP ports, often 25 and sometimes 465 and 587. Ask them to open the port, or use one that your email service offers as an alternative, such as 2525.
- If the connection works but messages do not arrive, check the spam folder and the SPF and DKIM records of your domain.
