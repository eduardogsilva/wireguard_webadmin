---
title: Problèmes courants
description: Causes et solutions des problèmes les plus fréquents.
weight: 10
source_hash: ad62e41fecb1
---

# Problèmes courants

## Où regarder en premier {#where-to-look-first}

```bash
docker compose ps
docker compose logs --tail 100 wireguard-webadmin
```

Les autres services que vous pourriez devoir vérifier sont `wireguard-webadmin-caddy` pour HTTPS et les applications publiées, `wireguard-webadmin-auth-gateway` pour les connexions, `wireguard-webadmin-dns` et `wireguard-webadmin-cron`.

## Le panneau {#the-panel}

### Erreur CSRF à la connexion {#csrf-error-when-signing-in}

`SERVER_ADDRESS` ne correspond pas à l'adresse dans le navigateur. Corrigez-le dans le fichier `.env`, ou ajoutez l'adresse à `EXTRA_ALLOWED_HOSTS`, avec le port si ce n'est pas 443. Exécutez ensuite `docker compose up -d`.

Si vous utilisez votre propre proxy inverse, vérifiez qu'il transmet l'en-tête `Host` d'origine.

### Le navigateur affiche un avertissement sur le certificat {#the-browser-warns-about-the-certificate}

Le certificat de confiance n'a pas été émis. Vérifiez que :

- le domaine pointe vers ce serveur ;
- le port 80 ou 443 est ouvert sur Internet ;
- aucun autre programme du serveur n'utilise ces ports.

La raison se trouve dans le journal :

```bash
docker compose logs --tail 100 wireguard-webadmin-caddy
```

### "Please upgrade your docker compose file"

Les conteneurs sont plus récents que votre fichier Compose. Téléchargez-le de nouveau, comme décrit dans [Mettre à jour](../getting-started/upgrade-and-backup.md#upgrade).

### "Nous n'avons pas pu vérifier votre navigateur" {#we-could-not-verify-your-browser}

Avant une connexion, votre navigateur résout un petit calcul qui ralentit la recherche de mots de passe. Rechargez la page et réessayez, avec JavaScript activé et les extensions qui bloquent les scripts désactivées pour cette adresse.

Si l'échec persiste, ouvrez les détails de la vérification sous le bouton de connexion et cliquez sur **Copier les détails**. Joignez-les lorsque vous [signalez le problème](https://github.com/eduardogsilva/wireguard_webadmin/issues). En attendant, vous pouvez [désactiver la vérification](recovery.md#browser-verification-does-not-work).

## Connexions WireGuard {#wireguard-connections}

### Le client ne se connecte pas {#the-client-does-not-connect}

Si le peer n'affiche jamais de handshake :

1. Vérifiez que le port UDP de l'instance est ouvert dans le pare-feu du serveur et dans celui de votre fournisseur cloud.
2. Vérifiez que le port est dans la plage publiée dans le fichier Compose.
3. Vérifiez l'**Point de terminaison** dans la configuration du client. Ce doit être une adresse publique de votre serveur.
4. Vérifiez que le peer n'est pas suspendu, hors de son planning ou en attente d'une session du VPN Portal.
5. Cherchez l'avis **Mise à jour requise**. Le peer ou l'instance n'a peut-être pas encore été appliqué.
6. Réinstallez la configuration, au cas où les clés auraient changé.

Certains réseaux bloquent UDP. Essayer un autre réseau, comme les données mobiles, permet de l'écarter rapidement.

### Le client se connecte mais n'a pas accès à Internet {#the-client-connects-but-has-no-internet-access}

1. Ouvrez une adresse par son numéro, comme `https://1.1.1.1`. Si elle s'ouvre, le problème vient du DNS : vérifiez les serveurs DNS de l'instance et le [service DNS](../network/dns.md).
2. Si elle ne s'ouvre pas, vérifiez le [pare-feu](../network/firewall.md). La règle de masquerade et celle qui laisse le VPN atteindre le WAN doivent être présentes, et **Interface WAN** doit être correcte. **Réinitialiser le pare‑feu** les rétablit, mais supprime aussi vos propres règles.
3. Vérifiez que les routes du client incluent Internet. Avec des routes personnalisées, seuls ces réseaux passent par le VPN.

### Certains sites s'ouvrent et d'autres ne se chargent pas {#some-sites-open-and-others-do-not-load}

C'est généralement un problème de MTU. Donnez à `WIREGUARD_MTU` une valeur plus basse, comme `1380` ou `1280`, et [réinstallez la configuration](../getting-started/environment-variables.md#general) sur le client.

### Deux appareils se déconnectent sans cesse l'un l'autre {#two-devices-keep-disconnecting-each-other}

Ils utilisent la même configuration. Créez un peer pour chaque appareil.

### Un peer ne peut pas atteindre un réseau derrière un autre peer {#a-peer-cannot-reach-a-network-behind-another-peer}

Vérifiez, dans cet ordre :

1. Le peer qui mène au réseau a celui-ci dans ses IP autorisées sur le serveur.
2. L'autre peer a une route vers ce réseau et a installé la configuration actuelle.
3. L'appareil à destination transmet le trafic et sait comment répondre au réseau VPN.
4. Aucune règle de pare-feu ni politique de routage appliquée ne le bloque.

## Applications publiées {#published-applications}

### Accès refusé juste après la publication {#access-denied-right-after-publishing}

L'application n'a pas de politique par défaut. [Créez-en une et sélectionnez-la](../access/app-gateway.md#access-policies).

### Erreur 502 {#502-error}

Le serveur ne peut pas joindre l'application. Vérifiez l'adresse de l'upstream et utilisez la [console](../system/console.md) pour lui envoyer un ping. Si l'application utilise HTTPS avec son propre certificat, activez **Autoriser un certificat invalide/autosigné**.

### La connexion refuse tout le monde {#the-login-refuses-everyone}

Avec OIDC ou le code par e-mail, vérifiez que **E-mails et domaines autorisés** contient les bonnes entrées pour *cette* méthode et qu'elles sont actives. Avec le mot de passe local, vérifiez que l'utilisateur appartient à un groupe autorisé par la politique.

### Le fournisseur signale une adresse de redirection non valide {#the-provider-reports-an-invalid-redirect-address}

Enregistrez l'adresse exacte chez votre fournisseur, avec `https://` et le chemin. Chaque nom d'hôte publié a besoin de la sienne. Voir [OpenID Connect](../access/gatekeeper.md#openid-connect).

### Trop de tentatives échouées {#too-many-failed-attempts}

L'adresse a été bloquée pour un certain temps. Un administrateur peut la libérer dans **App Gateway > IP restreintes**.

## E-mail {#email}

### Les codes ou les invitations n'arrivent pas {#codes-or-invites-do-not-arrive}

Voir [Les messages ne partent pas](../system/email.md#messages-are-not-sent).

## Signaler un problème {#report-a-problem}

Ouvrez un ticket sur [GitHub](https://github.com/eduardogsilva/wireguard_webadmin/issues) avec votre version, indiquée au pied du panneau, ce que vous attendiez et ce qui s'est passé. Retirez les clés, les jetons et les adresses de tout journal que vous joignez.
