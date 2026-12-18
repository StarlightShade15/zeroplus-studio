## Zeroplus Studio 1.0.0

[**Télécharger le paquet .deb pour Linux 64 bits**](https://github.com/StarlightShade15/zeroplus-studio/releases/download/v1.0.0/zeroplus-studio_1.0.0_amd64.deb) · [SHA-256](https://github.com/StarlightShade15/zeroplus-studio/releases/download/v1.0.0/zeroplus-studio_1.0.0_amd64.deb.sha256)

**Linux Mint 22 / Ubuntu 24.04 · amd64 · Steelplay JVAMUL00153 · USB 0c12:0e19**

1. Téléchargez le fichier `.deb`, double-cliquez dessus et choisissez **Installer**. Si votre gestionnaire d’archives s’ouvre, faites un clic droit et choisissez l’installateur de paquets.
2. Authentifiez-vous dans Linux et laissez le gestionnaire télécharger les dépendances. Le filtre HID-BPF est déjà compilé.
3. Ouvrez **Zeroplus Studio** depuis le menu. Branchez le récepteur, appuyez sur **Options + Home** puis testez **Croix**.

Le paquet nécessite systemd, une session locale sur seat0 et un noyau compatible HID-BPF avec struct_ops et BTF. Une installation manuelle existante doit être retirée avec son propre désinstalleur avant de passer au paquet. Les nuances de la LED dépendent du matériel.

### English

Download the **.deb** asset, double-click it and select **Install**. Open Zeroplus Studio from the applications menu. Connect the receiver, press **Options + Home** for PC mode and test **Cross**. Requires a compatible HID-BPF kernel, systemd and an active local seat0 session. Remove any manual installation first.

Package installation, reinstallation, removal and purge were checked with dpkg in an isolated filesystem. Dependency resolution was checked separately with apt. A clean graphical installation on another PC with the controller is still unverified.

[Français](https://github.com/StarlightShade15/zeroplus-studio/blob/v1.0.0/README.md) · [English](https://github.com/StarlightShade15/zeroplus-studio/blob/v1.0.0/README.en.md) · [Español](https://github.com/StarlightShade15/zeroplus-studio/blob/v1.0.0/README.es.md) · [Русский](https://github.com/StarlightShade15/zeroplus-studio/blob/v1.0.0/README.ru.md) · [简体中文](https://github.com/StarlightShade15/zeroplus-studio/blob/v1.0.0/README.zh.md)
