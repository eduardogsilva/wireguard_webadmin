---
title: E-mail
description: Pripojte SMTP server na posielanie pozvánok a prihlasovacích kódov.
weight: 20
source_hash: 112a5c2588b3
---

# E-mail

WireGuard WebAdmin posiela e-maily cez váš vlastný SMTP server. Používa sa na:

- [VPN pozvánky](../access/vpn-invite.md) posielané e-mailom;
- prihlásenie metódou **Kód e-mailom** v App Gateway a VPN Portal.

## Prvé nastavenie {#set-it-up}

Administrátori nájdu tieto nastavenia v časti **E-mail**.

| Pole | Popis |
|---|---|
| **Hostiteľ**, **Port** | Adresa SMTP servera. S TLS sa bežne používa port 587, s SSL port 465. |
| **Šifrovanie** | TLS, SSL alebo žiadne. |
| **Používateľské meno**, **Heslo** | Účet, ktorý správy posiela. |
| **Odosielateľská adresa** | Odosielateľ, ktorého ľudia vidia. Mnohí poskytovatelia vyžadujú, aby zodpovedal účtu. |
| **Povolené** | Zapne posielanie e-mailov. |

Nastavenia vyskúšate tak, že si pošlete [VPN pozvánku](../access/vpn-invite.md).

> [!IMPORTANT]
> Použite samostatný účet len na tento účel, s heslom aplikácie, ak ho poskytovateľ ponúka. Pre kód z e-mailu uchováva App Gateway kópiu hesla, aj na workeroch clustera, ktoré publikujú aplikácie.

## Správy sa neodosielajú {#messages-are-not-sent}

- Mnohí poskytovatelia cloudu blokujú odchádzajúce SMTP porty, často 25 a niekedy 465 a 587. Požiadajte o otvorenie portu alebo použite iný, ktorý ponúka vaša e-mailová služba, napríklad 2525.
- Ak spojenie funguje, ale správy neprichádzajú, skontrolujte priečinok so spamom a záznamy SPF a DKIM svojej domény.
