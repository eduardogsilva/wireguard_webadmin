---
title: Retrouver l'accès
description: Des commandes pour revenir quand le panneau est inaccessible.
weight: 20
source_hash: a1942d22f3fe
---

# Retrouver l'accès

Exécutez ces commandes sur le serveur. Celles qui modifient des paramètres indiquent ce qu'elles vont faire et demandent confirmation.

## Mot de passe administrateur perdu {#lost-administrator-password}

```bash
docker exec -it wireguard-webadmin python manage.py changepassword admin
```

Remplacez `admin` par votre nom d'utilisateur. Si vous ne vous en souvenez pas, listez les utilisateurs :

```bash
docker exec -it wireguard-webadmin python manage.py shell -c "from django.contrib.auth.models import User; print(list(User.objects.values_list('username', flat=True)))"
```

## L'App Gateway bloque le panneau {#the-app-gateway-blocks-the-panel}

Si une politique vous empêche d'ouvrir le panneau, rendez-le de nouveau public :

```bash
docker exec -it wireguard-webadmin python manage.py disable_webadmin_gateway_auth
```

La connexion propre au panneau le protège toujours.

## Votre adresse est bloquée {#your-address-is-blocked}

Si le panneau est protégé et que votre adresse a été bloquée après des échecs de connexion ou par la protection contre les scanners, rétablissez les paramètres de sécurité par défaut et effacez les blocages :

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_security_policy
```

```bash
docker restart wireguard-webadmin-auth-gateway
```

Si le panneau utilise les paramètres globaux, les réinitialiser affecte aussi les autres applications qui les utilisent. La commande les liste d'abord.

## Le certificat du panneau ne fonctionne pas {#the-certificate-of-the-panel-does-not-work}

Choisissez un autre type de certificat pour le panneau, par exemple auto-signé :

```bash
docker exec -it wireguard-webadmin python manage.py reset_webadmin_certificate
```

## La vérification du navigateur ne fonctionne pas {#browser-verification-does-not-work}

Ceci désactive la vérification sur les pages de connexion du panneau, du VPN Portal et de l'invitation VPN :

```bash
docker exec -it wireguard-webadmin python manage.py disable_browser_verification
```

Rechargez la page de connexion avant de vous connecter. Les mots de passe restent exigés. La vérification revient au redémarrage du conteneur, ou lorsque vous exécutez la même commande avec `--enable`.

Vous ne devriez normalement pas en avoir besoin. La vérification se déroule entièrement dans le navigateur et sur votre serveur, et n'envoie rien à d'autres services. Si elle échoue chez vous, merci de [le signaler](https://github.com/eduardogsilva/wireguard_webadmin/issues).
