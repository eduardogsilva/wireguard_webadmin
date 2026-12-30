---
title: App Gateway security
description: Session limits, brute force protection, blocked scanners and active sessions.
weight: 30
---

# App Gateway security

These settings apply to every application. An application can also have its own, which replace the global ones.

The defaults suit most installations.

## Sessions

| Setting | Default | Description |
|---|---|---|
| **Session duration** | 12 hours | Counted from the login. A new login is then required, even if the person is using the application. |
| **Idle timeout** | Off | Ends the session after a period without use: at least 10 minutes, or `0` to turn it off. |
| **Persistent session cookie** | | Keeps people signed in after they close the browser. |

## Protection against password guessing

| Setting | Default | Description |
|---|---|---|
| **Login rate limit (attempts per minute)** | 5 | Counts every attempt, right or wrong. |
| **Failed attempts per hour, per IP** | 20 | Counts only wrong passwords and codes. `0` means no limit. |
| **Proof of work difficulty** | Normal | Makes the browser solve a small calculation before a login. |
| **Double the difficulty after each failed attempt** | | Slows down an address that keeps failing. Returns to normal after 15 minutes without failures. |

Proof of work happens in the background, usually while the person types. It has no images to identify and sends nothing to third parties, but it makes guessing thousands of passwords expensive. Phones and older computers take longer, so avoid the highest levels for public applications.

## Block scanners

Automated scanners look for files that should never be public, such as `/.env` or `/wp-admin/`. When **Block IPs that request a honeypot path** is on, asking for one of these paths blocks the address for a while: 60 minutes by default.

- Use only paths that do not exist in your application. If you publish a WordPress site, remove `/wp-admin/*` from the list.
- Add your own networks to **Scanner blocking exempt networks**, so a security test does not lock you out.

This option is off by default.

> [!WARNING]
> Behind a CDN or another proxy, many visitors can share one address, and a single scanner could block them all. In that case, leave scanner blocking off and set **Failed attempts per hour, per IP** to `0`.

## Active sessions

The **Sessions** tab lists who is signed in. A session appears as online if it was used in the last 10 minutes. **End session** signs the person out, on every server of the cluster.

With OIDC, the provider may still have the person signed in, so they can choose their account and come back. To really remove access, disable or delete their entry in [Gatekeeper](gatekeeper.md#temporary-access).

## Restricted IPs

The **Restricted IPs** tab lists the addresses that are blocked or slowed down, and why. Click **Release IP** to remove a restriction, for example after a colleague mistypes their password too many times. The list updates every 30 seconds, so a release can take a moment.

IPv6 addresses are grouped by `/64` network, because one person usually has a whole network of that size.
