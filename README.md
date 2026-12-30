# WireGuard WebAdmin

Run WireGuard on your own infrastructure. Manage VPN servers, let users connect their own devices through a self-service portal, and put a sign-in page in front of internal apps.

**[Documentation and project website](https://wireguard-webadmin.com/)** · [Installation guide](https://wireguard-webadmin.com/deployment/) · [Discussions](https://github.com/eduardogsilva/wireguard_webadmin/discussions)

[🇬🇧 English](https://wireguard-webadmin.com/) · [🇧🇷 Português](https://wireguard-webadmin.com/pt-br/) · [🇪🇸 Español](https://wireguard-webadmin.com/es/) · [🇫🇷 Français](https://wireguard-webadmin.com/fr/) · [🇩🇪 Deutsch](https://wireguard-webadmin.com/de/) · [🇮🇹 Italiano](https://wireguard-webadmin.com/it/) · [🇸🇰 Slovenčina](https://wireguard-webadmin.com/sk/) · [🇳🇱 Nederlands](https://wireguard-webadmin.com/nl/) · [🇵🇱 Polski](https://wireguard-webadmin.com/pl/) · [🇷🇺 Русский](https://wireguard-webadmin.com/ru/)

## What you can do

- **Manage your VPN.** Create WireGuard instances and peers, check handshakes and traffic, and configure DNS, firewall rules and port forwarding.
- **Let users manage their devices.** With the VPN Portal, users can register devices and start time-limited VPN sessions. You decide who can connect, for how long and what they can reach.
- **Protect internal apps.** Use Gatekeeper to define who can sign in, then publish apps through the [App Gateway](https://wireguard-webadmin.com/zero-trust/).
- **Manage multiple servers.** Control a [WireGuard cluster](https://wireguard-webadmin.com/wireguard-cluster/) from one panel and automate routine tasks with the REST API.

## Getting started

Follow the [Docker Compose installation guide](https://wireguard-webadmin.com/deployment/) to set up the panel on Linux, configure your domain and enable HTTPS. For configuration guides and troubleshooting, visit [wireguard-webadmin.com](https://wireguard-webadmin.com/) and select your language.

## Support and contributions

Ask questions in [Discussions](https://github.com/eduardogsilva/wireguard_webadmin/discussions) or [report a bug](https://github.com/eduardogsilva/wireguard_webadmin/issues). Before submitting a pull request, read the [contribution guide](CONTRIBUTING.md) and sign the [Contributor License Agreement](CLA.md).

## License

WireGuard WebAdmin is licensed under the [GNU Affero General Public License, version 3 or later](LICENSE).

WireGuard WebAdmin up to version 0.9984 and the cluster worker up to version 19 remain available under the MIT License. See [NOTICE.md](NOTICE.md).
