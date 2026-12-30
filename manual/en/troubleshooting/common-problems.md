---
title: Common problems
description: Causes and solutions for the problems people run into most often.
weight: 10
---

# Common problems

## Where to look first

```bash
docker compose ps
docker compose logs --tail 100 wireguard-webadmin
```

The other services you may need to check are `wireguard-webadmin-caddy` for HTTPS and published applications, `wireguard-webadmin-auth-gateway` for logins, `wireguard-webadmin-dns` and `wireguard-webadmin-cron`.

## The panel

### CSRF error when signing in

`SERVER_ADDRESS` does not match the address in the browser. Correct it in the `.env` file, or add the address to `EXTRA_ALLOWED_HOSTS`, including the port if it is not 443. Then run `docker compose up -d`.

If you use your own reverse proxy, check that it passes the original `Host` header.

### The browser warns about the certificate

The trusted certificate has not been issued. Check that:

- the domain points to this server;
- port 80 or 443 is open to the internet;
- no other program on the server uses those ports.

The reason is in the log:

```bash
docker compose logs --tail 100 wireguard-webadmin-caddy
```

### "Please upgrade your docker compose file"

The containers are newer than your Compose file. Download it again, as described in [Upgrade](../getting-started/upgrade-and-backup.md#upgrade).

### "We could not verify your browser"

Before a login, your browser solves a small calculation that slows down password guessing. Reload the page and try again, with JavaScript enabled and extensions that block scripts turned off for this address.

If it keeps failing, open the verification details below the sign-in button and click **Copy details**. Include them when you [report the problem](https://github.com/eduardogsilva/wireguard_webadmin/issues). Meanwhile, you can [turn the verification off](recovery.md#browser-verification-does-not-work).

## WireGuard connections

### The client does not connect

If the peer never shows a handshake:

1. Check that the UDP port of the instance is open in the server's firewall and in your cloud provider's.
2. Check that the port is within the range published in the Compose file.
3. Check the **Endpoint** in the client's configuration. It must be a public address of your server.
4. Check that the peer is not suspended, outside its schedule or waiting for a VPN Portal session.
5. Look for the **Update Required** notice. The peer or the instance may not have been applied yet.
6. Install the configuration again, in case the keys have changed.

Some networks block UDP. Trying another network, such as mobile data, quickly rules this out.

### The client connects but has no internet access

1. Open an address by number, such as `https://1.1.1.1`. If it opens, the problem is DNS: check the DNS servers of the instance and the [DNS service](../network/dns.md).
2. If it does not open, check the [firewall](../network/firewall.md). The masquerade rule and the rule that lets the VPN reach the WAN must be there, and **WAN Interface** must be correct. **Reset firewall to default** restores them, but also deletes your own rules.
3. Check that the routes of the client include the internet. With custom routes, only those networks use the VPN.

### Some sites open and others do not load

This is usually an MTU problem. Set `WIREGUARD_MTU` to a lower value, such as `1380` or `1280`, and [install the configuration again](../getting-started/environment-variables.md#general) on the client.

### Two devices keep disconnecting each other

They are using the same configuration. Create one peer for each device.

### A peer cannot reach a network behind another peer

Check, in this order:

1. The peer that leads to the network has it in its allowed IPs on the server.
2. The other peer has a route to it, and has installed the current configuration.
3. The device at the destination forwards traffic, and knows how to reply to the VPN network.
4. No firewall rule or enforced route policy blocks it.

## Published applications

### Access denied right after publishing

The application has no default policy. [Create one and select it](../access/app-gateway.md#access-policies).

### 502 error

The server cannot reach the application. Check the upstream address, and use the [console](../system/console.md) to ping it. If the application uses HTTPS with its own certificate, turn on **Allow invalid/self-signed certificate**.

### The login refuses everyone

With OIDC or Email Code, check that **Allowed Emails & Domains** has the right entries for *that* method, and that they are active. With Local Password, check that the user belongs to a group allowed by the policy.

### The provider reports an invalid redirect address

Register the exact address with your provider, including `https://` and the path. Each published hostname needs its own. See [OpenID Connect](../access/gatekeeper.md#openid-connect).

### Too many failed attempts

The address was blocked for a while. An administrator can release it in **App Gateway > Restricted IPs**.

## Email

### Codes or invites do not arrive

See [Messages are not sent](../system/email.md#messages-are-not-sent).

## Report a problem

Open an issue on [GitHub](https://github.com/eduardogsilva/wireguard_webadmin/issues) with your version, shown in the footer of the panel, what you expected and what happened. Remove keys, tokens and addresses from any log you include.
