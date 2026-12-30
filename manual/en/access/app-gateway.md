---
title: App Gateway
description: Publish web applications over HTTPS and protect them with a login.
weight: 20
---

# App Gateway

The App Gateway publishes web applications through your server. Visitors open `https://wiki.example.com`, and the server forwards the request to the application, which can be on your network, behind a peer or in another container. You can also require a login first, even if the application has none.

It is available when you install with the [Compose file that includes Caddy](../getting-started/installation.md). Administrators manage it, and **View Only** users and above can see it.

## Publish an application

This example publishes a wiki that runs at `http://10.188.0.20:3000`.

1. **Point the domain to the server.** Create a DNS record for `wiki.example.com`.
2. **Create the application.** In **App Gateway**, open **Applications** and add one. In **Upstream**, enter `http://10.188.0.20:3000`.
3. **Add the host.** On the page of the application, click **Add Host**, enter `wiki.example.com` and choose the type of [certificate](#certificates).
4. **Choose who can open it.** Create an [access policy](#access-policies). Then, on the page of the application, click **Set Policy** and select it as the default.

> [!IMPORTANT]
> An application without a default policy refuses every visitor. If you see an access denied page right after publishing, this is usually why.

### Upstream options

| Option | When to use it |
|---|---|
| **Allow invalid/self-signed certificate** | The application uses HTTPS with a certificate of its own. Common on routers and NAS devices. |
| **Send the upstream address as Host** | The application chooses the site by its name, as shared hosting and cloud services do. Leave it off otherwise, so the application knows its public address. |

The upstream is only an address and port, without a path: `http://10.188.0.20:3000`, not `http://10.188.0.20:3000/wiki`.

## Access policies

| Type | Result |
|---|---|
| **Public** | Anyone can open it, without signing in |
| **Protected** | Visitors sign in with the [Gatekeeper](gatekeeper.md) methods you select |
| **Deny** | Nobody can open it |

For a protected policy, select the authentication methods and, with Local Password, the groups that are allowed. The same policy can protect several applications.

To set how long sessions last, limit password guessing, block scanners or sign someone out, see [App Gateway security](app-gateway-security.md).

## Routes

Use routes to apply a different policy to part of an application. For example, a site can be public while its administration area requires a login:

| Route | Path prefix | Policy |
|---|---|---|
| Administration | `/admin` | Protected |
| Everything else | *(default policy)* | Public |

The longest matching path applies, so `/admin/reports` takes precedence over `/admin` for the pages it covers. **Order** only changes how the routes are listed. The path `/auth-gateway` is reserved for the login pages.

## Certificates

| Type | How it works |
|---|---|
| **Trusted certificate (HTTP validation)** | Needs the domain to point to this server and port 80 or 443 to be open to the internet. The simplest option for public applications. |
| **Trusted certificate (DNS validation)** | Proves that you own the domain through a DNS record. Works for internal applications that are not reachable from the internet. |
| **Self-signed certificate** | Works anywhere, but browsers show a warning. The only option for IP addresses. |

With **Use a self-signed certificate if the trusted certificate cannot be issued**, the application stays reachable, with a browser warning, until the trusted certificate is ready.

If validation fails, fix the cause before you click **Retry certificate**. Let's Encrypt accepts only 5 failed attempts per hour for each hostname.

### Set up DNS validation

DNS validation currently supports Cloudflare.

1. In Cloudflare, create an API token with the permissions **Zone / Zone / Read** and **Zone / DNS / Edit** for your domain.
2. In **App Gateway > DNS Credentials**, add a credential with that token.
3. Select the credential in the host.

If your domain uses another DNS provider, you can still delegate the validation to a domain hosted in Cloudflare. Fill in **Delegation domain** in the credential, for example `acme.example.net`. Then create this record once at your provider, for each host:

```text
_acme-challenge.wiki.example.com  CNAME  wiki.example.com.acme.example.net
```

## Protect the panel itself

The application **wireguard_webadmin** is the panel. It exists by default, and its hosts come from `SERVER_ADDRESS` and `EXTRA_ALLOWED_HOSTS`. Apply a protected policy to require a Gatekeeper login before anyone even sees the panel's own login page.

Some addresses of the panel are used by people or systems that cannot go through that login. Keep the ones you use open by adding routes with a public policy:

| Path prefix | Needed for |
|---|---|
| `/portal` | The [VPN Portal](vpn-portal.md) |
| `/invite` | [VPN Invites](vpn-invite.md) |
| `/api` | The [API](../api/overview.md) and the workers of a [cluster](../system/cluster.md) |

They all have their own authentication. *Public* here only means that the App Gateway does not ask for another login.

> [!TIP]
> If a mistake locks you out, you can [remove the policy from the command line](../troubleshooting/recovery.md#the-app-gateway-blocks-the-panel).

## Apply changes

Changes are applied automatically. If automatic apply is off, the page shows a notice with an **Export now** button. Until you click it, the gateway keeps using the previous configuration.
