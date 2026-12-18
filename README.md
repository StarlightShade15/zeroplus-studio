# Zeroplus Studio

[English](README.en.md) · [Français](README.md) · [Español](README.es.md) · [Русский](README.ru.md) · [简体中文](README.zh.md)

Zeroplus Studio configure la **Steelplay / Lexip Metaltech Slim Pack JVAMUL00153** avec son récepteur USB **0c12:0e19**. Testez les boutons en direct et appliquez des profils à Linux. Le correctif sépare les gâchettes du stick droit via HID-BPF, sans reprogrammer la manette.

## Installation par double-clic

[**Télécharger Zeroplus Studio 1.0.0 pour Linux 64 bits (.deb)**](https://github.com/StarlightShade15/zeroplus-studio/releases/download/v1.0.0/zeroplus-studio_1.0.0_amd64.deb) · [SHA-256](https://github.com/StarlightShade15/zeroplus-studio/releases/download/v1.0.0/zeroplus-studio_1.0.0_amd64.deb.sha256)

1. Sur Linux Mint 22 ou Ubuntu 24.04 **amd64**, téléchargez le fichier et double-cliquez dessus. Si une archive s’ouvre, utilisez **Ouvrir avec → Installateur de paquets**.
2. Cliquez sur **Installer** et validez l’authentification Linux. Gardez Internet disponible pour les dépendances. Le filtre HID-BPF est déjà compilé. Vous pouvez brancher le récepteur après l’installation.
3. Lancez **Zeroplus Studio** depuis le menu, appuyez sur **Options + Home** et testez **Croix**. Passez directement à la section 4.

Le noyau doit prendre en charge HID-BPF avec struct_ops et BTF. Le paquet utilise le compte actif sur le poste local (`seat0`). Une ancienne installation manuelle doit être retirée avec son propre désinstalleur. Les étapes 2, 3 et 8 ci-dessous concernent la version source. Pour retirer le paquet, utilisez le gestionnaire de logiciels ou `sudo apt remove zeroplus-studio`. Les profils personnels sont conservés.

![Zeroplus Studio · FPS](docs/fr-0.png)

## 1. Compatibilité et préparation

Projet communautaire expérimental pour **Linux x86-64**, systemd, udev, GTK 3 et HID-BPF avec struct_ops. La manette a été testée sur Linux Mint 22.3 avec le noyau 7.0.0-44-generic. Les nouveaux scripts d’installation ont été vérifiés en environnement simulé. Une installation complète sur un deuxième PC reste à confirmer.

1. Quittez Steam et les jeux. Branchez un seul récepteur. Le câble sert à charger la manette.
2. Appuyez sur **Options + Home (PS)** pour le mode PC, puis sur **Croix**. Le récepteur peut apparaître dans Linux même si la manette dort.
3. Vérifiez le matériel ci-dessous. Le pilote attendu est `hid-generic`. Les trois options du noyau doivent valoir `y`. Le descripteur original doit correspondre exactement. Une révision différente exige sa propre validation.

```bash
uname -r
lsusb -d 0c12:0e19
grep -E '^CONFIG_(HID_BPF|BPF_SYSCALL|DEBUG_INFO_BTF)=' /boot/config-$(uname -r)
ls -l /sys/bus/hid/devices/0003:0C12:0E19.*/driver
test -r /sys/kernel/btf/vmlinux && echo BTF-OK
stat -f -c %T /sys/fs/bpf
```

## 2. Installation sur Linux Mint ou Ubuntu

Exécutez les commandes dans un terminal du compte de bureau qui utilisera Studio. Le paquet des outils Linux doit correspondre au noyau démarré. Si la distribution fournit directement `bpftool`, utilisez son paquet équivalent. Installez `fonts-noto-cjk` si les caractères chinois ne s’affichent pas.

```bash
sudo apt update
sudo apt install git build-essential clang python3 python3-gi python3-gi-cairo python3-cairo python3-libevdev gir1.2-gtk-3.0 libbpf1 desktop-file-utils xdg-user-dirs usbutils evtest
sudo apt install linux-tools-common "linux-tools-$(uname -r)"
bpftool version
```

Vérifiez les scripts avant installation. `check.sh` compile le filtre et lance les tests locaux sans modifier les services. `install.sh` refait ces tests, puis demande sudo pour le service système. Lancez-le **sans sudo**. L’installation s’arrête si un ancien correctif ou lanceur est détecté. Utilisez alors la procédure de retrait de l’ancienne version avant de recommencer.

```bash
git clone https://github.com/StarlightShade15/zeroplus-studio.git
cd zeroplus-studio
cmp backend/original.bin /sys/bus/hid/devices/0003:0C12:0E19.*/report_descriptor
./check.sh
./install.sh
```

## 3. Première ouverture et langue

Ouvrez **Zeroplus Studio** depuis le menu des applications ou le bureau. Si nécessaire, autorisez le lancement du raccourci dans votre environnement graphique. Dans le menu **⋮** près du profil, choisissez **Langue** puis relancez Studio. La langue du système est utilisée au premier démarrage, avec l’anglais par défaut. Les noms de vos profils sont conservés.

### Application et vérification

```bash
systemctl is-active zeroplus-studio.socket zeroplus-effects.socket zeroplus-effects.service
systemctl status 'zeroplus-p4@*.service' --no-pager
cmp backend/fixed.bin /sys/bus/hid/devices/0003:0C12:0E19.*/report_descriptor
/usr/bin/python3 -EsB "$HOME/.local/share/zeroplus-studio/studio.py"
```

```bash
ZEROPLUS_LANG=fr /usr/bin/python3 -EsB "$HOME/.local/share/zeroplus-studio/studio.py"
```

## 4. Créer un profil et régler les commandes

1. Sélectionnez **FPS**, puis **Nouveau**. Nommez la copie, par exemple « Précision ». Le bouton **Enregistrer** conserve les valeurs sur disque. **Appliquer** les enregistre et active le profil pour Linux, même après fermeture. Les raccourcis sont Ctrl+N, Ctrl+S et Ctrl+Entrée.
2. **Gâchettes** — Pour un tir instantané, choisissez Instantané avec un seuil de 0 %. L2 et R2 atteignent 100 % dès le premier signal positif. Pour accélérer progressivement, partez du profil **Course** et réglez début et fin séparément.
3. **Sticks** — Augmentez la zone morte juste assez pour stabiliser le repos. Commencez à 100 % de sensibilité. Inversez X ou Y si nécessaire.
4. **Boutons** — Cliquez sur une commande du dessin et choisissez sa destination. Les deux commandes s’échangent. Pour retrouver les affectations initiales, utilisez **Rétablir l’ordre des boutons**, puis **Appliquer**.
5. Les jauges montrent la sortie actuellement reçue par Linux. Le dessin de la LED affiche une prévisualisation. Les captures de ce guide utilisent des entrées simulées.

## 5. Éclairage et vibrations

![Zeroplus Studio · LED](docs/fr-3.png)

- **Effets → LED** — Cliquez sur une couleur ou **Cycle RGB** pour un aperçu de quatre secondes. Réglez la vitesse entre 1 et 45 tours/min, puis appliquez. À 5 tours/min, un tour dure 12 secondes. Le cycle sinusoïdal peut encore sembler saccadé sur ce matériel. Les niveaux de luminosité et les couleurs ne sont pas tous reproductibles. L’allumage physique après la dernière restauration reste à confirmer.
- **Essai libre des couleurs** maintient une couleur jusqu’au choix suivant. En mode Sans changement, la dernière couleur reçue peut rester visible.
- **Vibrations** — Réglez chaque moteur, testez-les séparément puis ensemble. Sous **Vibrer à l’appui**, choisissez par exemple R2 et 160 ms, puis appliquez. Une pression déclenche une impulsion. Cette fonction locale ne fournit pas le retour de force natif des jeux.
- Si rien ne se passe, vérifiez d’abord le mode PC et le dessin. Essayez ensuite **Réglages USB → Séparé · USB**. Un envoi accepté par Linux ne prouve pas une réaction physique.

## 6. Validation dans Linux et les jeux

Gardez les affectations par défaut. Exécutez `evtest` et choisissez **ZEROPLUS P4 Wireless Controller**. Faites chaque geste seul et revenez au repos. Puis maintenez R1, appuyez sur R2 et relâchez séparément. R1 et R2 ne doivent pas déplacer le stick droit. Un léger bruit au repos est possible.

```bash
evtest
```

| Commande | Événement Linux |
|---|---|
| R1 | `BTN_TR` (311) |
| R2 | `BTN_TR2` (313) + `ABS_RZ` (5) |
| Stick droit X | `ABS_RX` (3) |
| Stick droit Y | `ABS_RY` (4) |
| L1 | `BTN_TL` (310) |
| L2 | `BTN_TL2` (312) + `ABS_Z` (2) |
| □ | `BTN_WEST` (308) |
| △ | `BTN_NORTH` (307) |

Si les événements sont corrects mais que le jeu inverse Carré et Triangle, essayez le lanceur SDL ci-dessous en remplaçant le chemin du jeu. Le fichier fourni cible le GUID mesuré **après** correction. Certains jeux utilisent un autre GUID ou ignorent la variable. Dans Steam, vérifiez aussi le test d’entrées et comparez Steam Input activé et désactivé pour ce jeu. L’installation ne réécrit pas les préférences Steam.

```bash
./with-sdl.sh /path/to/game
```

## 7. Dépannage, sauvegarde et retrait

- **Récepteur détecté** signifie que Linux voit le dongle. **Manette active** indique une commande reçue depuis moins de 30 secondes. Si le dessin ne répond pas, essayez Options + Home, puis Croix, et rebranchez le récepteur.
- En cas d’échec, vérifiez les services et journaux ci-dessous. Après un changement de noyau, vérifiez de nouveau BTF, HID-BPF et bpftool. Ne contournez pas une erreur de descripteur. Si les permissions evdev manquent, vérifiez la session graphique locale et les ACL du périphérique.
- Fermez Studio pour copier ou restaurer `~/.config/zeroplus-studio/profils.json`. Le service conserve séparément les valeurs actives dans `/var/lib/zeroplus-studio`. Après restauration, sélectionnez le profil et appliquez-le.

```bash
journalctl -b -u 'zeroplus-p4@*.service' -u 'zeroplus-studio@*.service' -u zeroplus-effects.service -n 50 --no-pager
cp -i ~/.config/zeroplus-studio/profils.json ~/zeroplus-profiles-backup.json
```

## 8. Retrait et mise à jour

Quittez Studio et les jeux, puis lancez la procédure de retrait depuis le dépôt avec le compte d’installation. L’outil retire ses unités et sa règle udev, archive les fichiers de l’application et l’état du service, et conserve vos profils. Rebranchez le récepteur pour revenir au descripteur d’origine. Pour mettre à jour une installation issue de ce dépôt, retirez-la puis relancez le programme d’installation depuis la nouvelle version.

```bash
./install.sh remove
```

## 9. Architecture et tests

Le filtre de `backend/studio.bpf.c` corrige le descripteur de 160 à 184 octets. `backend/filter.h` transforme les entrées. Le service local applique 32 octets de profil et traite 13 octets de réglages d’effets. Pour l’installation manuelle, les sockets sous `/run` sont limitées au compte d’installation. Le profil actif affecte les applications qui utilisent ce périphérique sous Linux. Pour tester les langues et fenêtres sans manipuler la manette, exécutez la boucle suivante depuis une session graphique.

```bash
for lang in en fr es ru zh; do ZEROPLUS_LANG=$lang /usr/bin/python3 -B test_ui.py; done
```
