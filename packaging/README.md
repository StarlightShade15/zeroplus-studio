# Debian package

Use an amd64 Mint 22 or Ubuntu 24.04 build machine with the dependencies in the source installation guide. Also install `dpkg-dev`, `appstream` and `bubblewrap`. Run from the repository root as an ordinary user.

```bash
./check.sh
./packaging/build-deb.sh
./packaging/test-deb.sh
apt-get -s install ./dist/zeroplus-studio_1.0.0_amd64.deb
```

The build produces a package and a SHA-256 file in `dist/`. The test uses a disposable mount and user namespace with a real dpkg database. It exercises package scripts, conflict detection, reinstallation, removal and purge. The minimal root lacks the desktop dependency set and a live systemd instance. It uses `--force-depends` only inside that isolated test. Check dependency resolution separately with the apt simulation. A hardware test still needs a compatible kernel and receiver.

The launcher lives in `/usr/bin`, the GUI and backend in `/usr/lib/zeroplus-studio`, the desktop entry in `/usr/share/applications`. Package-managed units and rules live under `/usr/lib`. No home directory is written by the installer. The receiver is optional at installation time. The udev rule starts the filter on insertion. Existing source installations are detected before unpacking.

For desktop installation, the package manager runs as root and may not identify the desktop user. The two local Unix sockets allow connections and check each caller’s kernel-supplied UID against logind’s active account on seat0 before reading a command. Manual installations keep their single-user policy. The applied controller profile is machine-wide. The current desktop user can change it. Personal profiles are saved in the user's home directory.

To verify a downloaded package, save the matching checksum file beside it and run `sha256sum -c zeroplus-studio_1.0.0_amd64.deb.sha256`. The checksum detects damaged downloads. This is a standalone package without a signed apt repository. For a terminal installation use `sudo apt install ./zeroplus-studio_1.0.0_amd64.deb`.
