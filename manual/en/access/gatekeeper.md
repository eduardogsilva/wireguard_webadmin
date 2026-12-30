---
title: Gatekeeper
description: Define who can sign in to your applications and to the VPN Portal, and how.
weight: 10
---

# Gatekeeper

Gatekeeper holds the accounts and sign-in methods used by the [App Gateway](app-gateway.md) and the [VPN Portal](vpn-portal.md). Set them up once here, then select them wherever you need them.

Gatekeeper accounts do not give access to the panel. Those are managed in [User Manager](../system/users.md).

## Authentication methods

| Method | How people sign in |
|---|---|
| **Local Password** | With a username and password created in Gatekeeper |
| **One-Time Password (TOTP)** | With a code from an authenticator app, usually as a second step |
| **OpenID Connect (OIDC)** | With an existing account, such as Google or Microsoft |
| **Email Code** | With a 6-digit code sent to their email address |
| **IP Address List** | Nothing to type: access depends on the address they connect from |

### Which methods can be combined

Everything you select is required. Local Password and TOTP together ask for the password *and* the code.

Choose one way to identify the person (Local Password, OIDC or Email Code), then add TOTP or an IP Address List if you want an extra check. IP Address Lists work only in the App Gateway.

## Local passwords

1. In **Authentication Methods**, add a method of the type **Local Password**. You only need one.
2. In **Groups**, create a group, such as *Support*.
3. In **Users**, create the users and add them to the group.
4. Select the method and the group in an access policy or VPN Portal profile.

Users without a group cannot sign in anywhere. Passwords need at least 8 characters, with an uppercase letter, a lowercase letter and a number.

The email address of a user is only for your reference. It does not let them sign in with OIDC or Email Code.

## Authenticator codes (TOTP)

There are two ways to use TOTP:

- **One secret per user**, set in the user's record. This is the better choice, because you can replace one person's secret without affecting anyone else.
- **One shared secret**, set in the authentication method. It is used for people who do not have their own, including those who sign in with OIDC or Email Code.

When you set a secret, enter a code from the authenticator app to confirm that it works.

## OpenID Connect

You need to register an application with your provider, which gives you a client ID and a client secret.

1. In your provider, create a *web application* and add the redirect addresses you need:

   | Used by | Redirect address |
   |---|---|
   | App Gateway | `https://app.example.com/auth-gateway/login/oidc/callback`, one for each published hostname |
   | VPN Portal | `https://vpn.example.com/portal/oidc/callback/`, on the address of the panel |

2. In Gatekeeper, add a method of the type **OpenID Connect (OIDC)** with the issuer address, client ID and client secret.
3. In **Allowed Emails & Domains**, add who can sign in.

Your provider sends the browser back to these addresses, so they only need to be reachable from the user's browser. They do not have to be open to the internet.

### Google

- Issuer: `https://accounts.google.com`
- In the Google Cloud console, configure the consent screen and create an OAuth client of the type *Web application*.
- While the Google app is in testing mode, only the test users you list there can sign in.

### Microsoft

- Issuer: `https://login.microsoftonline.com/<tenant-id>/v2.0`
- Use the ID of your own tenant. The shared addresses `common`, `organizations` and `consumers` are not accepted, because they allow accounts from any organization.

### Allow any account of the provider

This option skips the list of allowed emails. Use it only with a provider whose accounts are all yours, such as a Keycloak server run by your company. It is not available for Google, where anyone can create an account.

## Email codes

People enter their email address and receive a code that is valid for 10 minutes. There is no password to remember, which makes this method convenient for guests.

It needs working [email settings](../system/email.md) and at least one entry in **Allowed Emails & Domains**. The login page does not reveal whether an address is allowed, so someone who never receives a code may simply not be on the list.

## Allowed emails and domains

OIDC and Email Code only accept the addresses listed here. An empty list refuses everyone.

- An **email** allows one person.
- A **domain** allows every address in it. Subdomains are not included: `example.com` does not cover `sales.example.com`.
- An email takes precedence over its domain. To block one person from an allowed domain, add their email address and disable it.

## IP address lists

Each entry allows or denies an address or a network, such as `203.0.113.0/24`. When several entries match, the most specific one applies, so you can allow a network and deny one address in it. Addresses that match nothing are refused.

If the server is behind a CDN or another proxy, it may see the address of the proxy instead of the visitor's. Check this before you rely on an IP list.

## Temporary access

Users, emails, domains and IP addresses all have the same three settings:

| Setting | Description |
|---|---|
| **Enabled** | Turn it off to suspend access without deleting the entry. |
| **Valid From** | Access starts at this time. Leave it empty to start immediately. |
| **Valid Until** | Access ends at this time. Leave it empty to never expire. |

The list shows whether each entry is active, scheduled, expired or disabled. Losing access also ends open sessions: the App Gateway asks for a new login on the next request, and VPN Portal sessions end within about a minute.

> [!WARNING]
> An IP address entry with the action **Deny** stops blocking when it is disabled or expired.
