---
title: VPN Portal
description: Laissez les utilisateurs se connecter et gérer leur propre accès VPN, dans les limites que vous fixez.
weight: 40
source_hash: 8179d594a2f7
---

# VPN Portal

Avec le VPN Portal, les utilisateurs se connectent sur une page web, ajoutent leurs appareils et activent leur propre accès VPN. L'accès dure aussi longtemps que vous le décidez et prend fin de lui-même.

Vous définissez les règles dans un **profil** : qui peut l'utiliser, pendant combien de temps, sur combien d'appareils et pour accéder à quoi. Créez un profil pour chaque groupe aux besoins différents, comme *Personnel* et *Prestataires*.

| Niveau | Ce qu'il permet |
|---|---|
| **Lecture seule** | Voir les appareils et les sessions |
| **Gestionnaire de peers** | Approuver, bloquer et retirer des appareils, et mettre fin aux sessions |
| **Administrateur** | Gérer les profils |

## Créer un profil {#create-a-profile}

Avant de commencer, créez au moins une [méthode d'authentification](gatekeeper.md) dans Gatekeeper.

1. Allez dans **VPN Portal > Profils** et ajoutez un profil.
2. Dans **Profil**, saisissez un nom et une **Adresse de la page**. Avec `staff`, les utilisateurs ouvrent `https://vpn.example.com/portal/staff/`.
3. Sélectionnez l'instance et les méthodes d'authentification. Avec le mot de passe local, sélectionnez aussi les groupes autorisés.
4. Passez en revue les autres onglets et enregistrez.
5. Ouvrez la page dans une fenêtre de navigation privée et connectez-vous pour la tester.
6. Envoyez l'adresse à vos utilisateurs, avec le [guide de l'utilisateur](vpn-portal-user-guide.md).

Il n'existe pas de liste publique des profils : les utilisateurs ont besoin de l'adresse complète.

> [!NOTE]
> Si le panneau est protégé par l'App Gateway, ajoutez une route publique pour `/portal`. Voir [Protéger le panneau lui-même](app-gateway.md#protect-the-panel-itself).

## Paramètres du profil {#profile-settings}

### Session

| Paramètre | Description |
|---|---|
| **Durée de la session (heures)** | Durée de l'accès, comptée à partir de la connexion de l'utilisateur. La valeur par défaut est de 12 heures. |
| **Profil de Planification** | N'autorise l'accès qu'aux jours et heures définis dans le [Planificateur](../vpn/scheduler.md). Les sessions ouvertes prennent fin avec la période autorisée. Voir [L'utiliser dans le VPN Portal](../vpn/scheduler.md#use-it-in-the-vpn-portal). |
| **Valable à partir du**, **Valable jusqu'au** | Dates entre lesquelles le profil fonctionne. |
| **À la fin de la session** | **Suspendre le peer** conserve la configuration : la fois suivante, l'utilisateur n'a qu'à se reconnecter. **Supprimer le peer** exige une nouvelle configuration à chaque session et supprime aussi l'historique du trafic. |

La suspension convient à la plupart des équipes. Supprimez le peer lorsqu'une configuration ne doit jamais servir deux fois.

### Réseau {#network}

| Paramètre | Description |
|---|---|
| **Réseau réservé** | Une plage de l'instance utilisée uniquement par ce profil, comme `10.188.0.128/26`. |
| **Modèle de Routage** | Les [routes](../vpn/routing-templates.md) des appareils. Vide, la valeur par défaut de l'instance s'applique. |
| **Profil de Vitesse** | Les [limites de vitesse](../vpn/speed-profiles.md) des appareils. Vide, la valeur par défaut de l'instance s'applique. |
| **Groupe de peers** | Ajoute les appareils à un [groupe de peers](../system/users.md#peer-groups), pour que les utilisateurs du panneau à accès limité puissent les voir. |

Un réseau réservé est le moyen le plus simple d'écrire des règles de pare-feu pour un profil entier : utilisez la plage comme source. Les modifications de ces paramètres ne s'appliquent qu'aux nouveaux appareils.

> [!IMPORTANT]
> Les routes indiquent seulement à l'appareil ce qu'il doit envoyer par le VPN. Pour réellement limiter ce que les utilisateurs peuvent atteindre, activez **Appliquer la politique de routage** dans le modèle de routage ou écrivez des règles de pare-feu.

### Appareils {#devices}

| Paramètre | Description |
|---|---|
| **Appareils par compte** | Nombre d'appareils que chaque personne peut avoir. La valeur par défaut est 1, et `0` signifie sans limite. |
| **Exiger une approbation pour le premier appareil** | Personne ne se connecte avant votre approbation. |
| **Autoriser les demandes d'appareils supplémentaires** | Les personnes qui atteignent la limite peuvent demander un appareil de plus, qui attend votre approbation. |
| **Afficher la configuration une seule fois** | Efface la clé privée du serveur après que l'utilisateur a ouvert la configuration. S'il la perd, il en génère une nouvelle. |
| **Empêcher les utilisateurs de retirer leurs appareils** | Seuls les administrateurs peuvent les retirer. Utile pour conserver l'historique du trafic. |
| **Retirer les appareils inutilisés après (jours)** | Comptés à partir de la fin de la dernière session. |

## Approuver les appareils {#approve-devices}

Les appareils en attente d'approbation apparaissent dans **Demandes**, et le menu indique leur nombre. Approuvez ou refusez chacun d'eux. Les utilisateurs ne sont pas prévenus : ils voient le résultat en revenant sur la page.

## Gérer les appareils {#manage-devices}

| Action | Résultat |
|---|---|
| **Bloquer** | Met fin à l'accès immédiatement. L'appareil reste dans la liste, et tout nouvel appareil de cette personne nécessite une approbation. |
| **Débloquer** | Permet à la personne d'utiliser à nouveau l'appareil. |
| **Retirer** | Supprime l'appareil, sa configuration et son historique de trafic. La personne peut le rajouter. |

Pour empêcher quelqu'un d'utiliser le VPN, désactivez son compte dans [Gatekeeper](gatekeeper.md#temporary-access). Retirer l'appareil ne suffit pas, car la personne pourrait se connecter et l'ajouter de nouveau.

## Gérer les sessions {#manage-sessions}

**Sessions** affiche les sessions en cours et celles des 90 derniers jours, avec la raison de la fin de chacune. Mettre fin à une session coupe l'accès en quelques instants, et la personne doit se reconnecter pour revenir.

Les sessions prennent aussi fin d'elles-mêmes lorsque :

- elles atteignent leur durée limite ou que la plage horaire se termine ;
- le compte est désactivé, expire ou quitte la liste ou le groupe autorisé ;
- le mot de passe ou le secret TOTP de l'utilisateur change ;
- les méthodes d'authentification du profil changent ;
- le profil est désactivé.

Ces vérifications ont lieu chaque minute.
