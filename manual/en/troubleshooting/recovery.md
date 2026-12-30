---
title: Recover access
description: Commands that let you back in when the panel is out of reach.
weight: 20
---

# Recover access

Run these commands on the server. Those that change settings show what they will do and ask for confirmation.

## Lost administrator password

```bash
docker exec -it wireguard-webadmin python manage.py changepassword admin
```

Replace `admin` with your username. If you do not remember it, list the users:

```bash
docker exec -it wireguard-webadmin python manage.py shell -c "from django.contrib.auth.models import User; print(list(User.objects.values_list('username', flat=True)))"
```

## The App Gateway blocks the panel

If a policy prevents you from opening the panel, set it back to public:

```bash
docker exec -it wireguard-webadmin python manage.py disable_webadmin_gateway_auth
```

The panel's own login still protects it.

## Your address is blocked

If the panel is protected and your address was blocked after failed logins or by the scanner protection, restore the default security settings and clear the blocks:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_security_policy
```

```bash
docker restart wireguard-webadmin-auth-gateway
```

If the panel uses the global settings, resetting them affects the other applications that use them too. The command lists them first.

## The certificate of the panel does not work

Choose another type of certificate for the panel, such as self-signed:

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_certificate
```

## Browser verification does not work

This turns off the verification on the login pages of the panel, VPN Portal and VPN Invite:

```bash
docker exec -it wireguard-webadmin python manage.py disable_browser_verification
```

Reload the login page before you sign in. Passwords are still required. The verification comes back when the container restarts, or when you run the same command with `--enable`.

You should not normally need this. The verification runs entirely in the browser and on your server, and sends nothing to other services. If it fails for you, please [report it](https://github.com/eduardogsilva/wireguard_webadmin/issues).
