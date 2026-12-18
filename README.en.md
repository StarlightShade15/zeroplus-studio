# Zeroplus Studio

[English](README.en.md) · [Français](README.md) · [Español](README.es.md) · [Русский](README.ru.md) · [简体中文](README.zh.md)

Configure the **Steelplay / Lexip Metaltech Slim Pack JVAMUL00153** with USB receiver **0c12:0e19**. See live button presses and apply Linux-wide profiles. HID-BPF separates the triggers from the right stick without flashing the controller.

## Install by double-clicking

[**Download Zeroplus Studio 1.0.0 for 64-bit Linux (.deb)**](https://github.com/StarlightShade15/zeroplus-studio/releases/download/v1.0.0/zeroplus-studio_1.0.0_amd64.deb) · [SHA-256](https://github.com/StarlightShade15/zeroplus-studio/releases/download/v1.0.0/zeroplus-studio_1.0.0_amd64.deb.sha256)

1. On Linux Mint 22 or Ubuntu 24.04 **amd64**, download and double-click the package. If it opens as an archive, choose **Open With → Package Installer**.
2. Click **Install** and authenticate. Stay online for dependencies. The HID-BPF filter is prebuilt. The receiver can be connected later.
3. Open **Zeroplus Studio** in the application menu, press **Options + Home** and test **Cross**. Skip to section 4.

The kernel needs HID-BPF struct_ops and BTF. This package authorizes the active local account on `seat0`. Remove any manual installation with its own uninstaller first. Sections 2, 3 and 8 below cover source installs. To uninstall the package use the software manager or `sudo apt remove zeroplus-studio`. Personal profiles are kept.

![Zeroplus Studio · FPS](docs/en-0.png)

## 1. Compatibility and preparation

Experimental community project for **x86-64 Linux** with systemd, udev, GTK 3 and HID-BPF struct_ops. The hardware was tested on Linux Mint 22.3 with kernel 7.0.0-44-generic. The packaged installer was tested in a simulation. A clean install on a second PC still needs verification.

1. Quit Steam and games. Connect one receiver. The cable charges the controller.
2. Press **Options + Home (PS)** for PC mode, then **Cross**. Linux may see the receiver while the controller sleeps.
3. Check the hardware below. Expect `hid-generic`, three kernel options set to `y`, and an exact descriptor match. Other revisions require separate validation.

```bash
uname -r
lsusb -d 0c12:0e19
grep -E '^CONFIG_(HID_BPF|BPF_SYSCALL|DEBUG_INFO_BTF)=' /boot/config-$(uname -r)
ls -l /sys/bus/hid/devices/0003:0C12:0E19.*/driver
test -r /sys/kernel/btf/vmlinux && echo BTF-OK
stat -f -c %T /sys/fs/bpf
```

## 2. Install on Linux Mint or Ubuntu

Use the desktop account that will run Studio. Match the Linux tools package to the running kernel. If your distribution packages `bpftool` separately, use its equivalent package. Install `fonts-noto-cjk` if Chinese characters are missing.

```bash
sudo apt update
sudo apt install git build-essential clang python3 python3-gi python3-gi-cairo python3-cairo python3-libevdev gir1.2-gtk-3.0 libbpf1 desktop-file-utils xdg-user-dirs usbutils evtest
sudo apt install linux-tools-common "linux-tools-$(uname -r)"
bpftool version
```

Review the scripts before running them. `check.sh` builds the filter and runs offline tests without changing services. `install.sh` repeats the tests, then requests sudo for the system service. Start it **without sudo**. If an earlier launcher or correction is detected, remove it using that version’s instructions first.

```bash
git clone https://github.com/StarlightShade15/zeroplus-studio.git
cd zeroplus-studio
cmp backend/original.bin /sys/bus/hid/devices/0003:0C12:0E19.*/report_descriptor
./check.sh
./install.sh
```

## 3. First launch and language

Open **Zeroplus Studio** in the application menu or allow launching the desktop shortcut. Under **⋮** next to the profile, select **Language** and reopen the app. It initially follows the system language and falls back to English. Saved profile names are preserved.

### Launch and verification

```bash
systemctl is-active zeroplus-studio.socket zeroplus-effects.socket zeroplus-effects.service
systemctl status 'zeroplus-p4@*.service' --no-pager
cmp backend/fixed.bin /sys/bus/hid/devices/0003:0C12:0E19.*/report_descriptor
/usr/bin/python3 -EsB "$HOME/.local/share/zeroplus-studio/studio.py"
```

```bash
ZEROPLUS_LANG=en /usr/bin/python3 -EsB "$HOME/.local/share/zeroplus-studio/studio.py"
```

## 4. Create a profile and tune controls

1. Select **FPS → New** and name the copy. **Save** writes it to disk. **Apply** also activates it across Linux, even after the window closes. Shortcuts are Ctrl+N, Ctrl+S and Ctrl+Enter.
2. **Triggers** — For instant firing choose Instant with a 0% threshold. L2 and R2 reach 100% on the first positive signal. For gradual acceleration, start with **Racing** and adjust each trigger’s start and full-output thresholds.
3. **Sticks** — Raise the dead zone just enough to suppress idle drift. Start at 100% sensitivity. Invert X or Y as needed.
4. **Buttons** — Click a control on the drawing and select its destination to swap both assignments. Use **Reset button order** and **Apply** to restore the layout.
5. The gauges show current Linux events. The LED drawing previews the requested color. Screenshots use simulated inputs.

## 5. Lighting and vibration

![Zeroplus Studio · LED](docs/en-3.png)

- **Effects → LED** — Click a color or **RGB cycle** for a four-second preview. Set 1–45 cycles/min and apply. At 5 cycles/min, one cycle takes 12 seconds. The sine fade can still look stepped. Hardware may ignore brightness levels or reproduce colors differently. Physical LED operation after the latest rollback remains unconfirmed.
- **Try colors** holds a color until the next selection. Keep as is may leave the last color visible.
- **Vibration** — Adjust each motor and test separately, then together. Under **Vibrate on press**, choose a button such as R2, set 160 ms and apply. Each press starts one pulse. This is separate from native game force feedback.
- If nothing happens, check PC mode and live inputs first. Then try **USB settings → Separate · USB**. A successful write cannot confirm a physical response.

## 6. Validate Linux and game input

Use the default mapping. Start `evtest` and select **ZEROPLUS P4 Wireless Controller**. Test each action separately, returning to neutral. Hold R1, press R2 and release each separately. Neither trigger should move the right stick. Minor idle jitter is possible.

```bash
evtest
```

| Control | Linux event |
|---|---|
| R1 | `BTN_TR` (311) |
| R2 | `BTN_TR2` (313) + `ABS_RZ` (5) |
| Right stick X | `ABS_RX` (3) |
| Right stick Y | `ABS_RY` (4) |
| L1 | `BTN_TL` (310) |
| L2 | `BTN_TL2` (312) + `ABS_Z` (2) |
| □ | `BTN_WEST` (308) |
| △ | `BTN_NORTH` (307) |

If events look right but a game swaps Square and Triangle, try the optional SDL wrapper with your actual game path. The file targets the GUID measured **after** correction. A game may use a different GUID or ignore this variable. In Steam, check the input test and compare Steam Input enabled and disabled for that game. The installer leaves Steam preferences alone.

```bash
./with-sdl.sh /path/to/game
```

## 7. Troubleshooting and backup

- **Receiver detected** means Linux sees the dongle. **Controller active** means input arrived in the last 30 seconds. If the drawing does not respond, try Options + Home, Cross, then reconnect the receiver.
- Check services and logs below. After a kernel change recheck BTF, HID-BPF and bpftool. Do not bypass a descriptor mismatch. For evdev access errors, check the local desktop session and device ACLs.
- Close Studio before copying or restoring `~/.config/zeroplus-studio/profils.json`. The service stores active values separately in `/var/lib/zeroplus-studio`. Select and apply the restored profile.

```bash
journalctl -b -u 'zeroplus-p4@*.service' -u 'zeroplus-studio@*.service' -u zeroplus-effects.service -n 50 --no-pager
cp -i ~/.config/zeroplus-studio/profils.json ~/zeroplus-profiles-backup.json
```

## 8. Removal and updates

Close Studio and games. Run the removal command from the repository as the installing user. It removes its units and udev rule, archives application and service state, and keeps personal profiles. Reconnect the receiver for the original descriptor. To upgrade this package, uninstall first and install the new version.

```bash
./install.sh remove
```

## 9. Architecture and tests

The filter in `backend/studio.bpf.c` changes the descriptor from 160 to 184 bytes. `backend/filter.h` transforms input. Local services process a 32-byte input profile and 13 bytes of effects settings. For manual installations, sockets in `/run` are restricted to the installing account. The profile affects Linux applications using the device. Exercise all languages and tabs with simulated input from a graphical session.

```bash
for lang in en fr es ru zh; do ZEROPLUS_LANG=$lang /usr/bin/python3 -B test_ui.py; done
```
