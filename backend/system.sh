#!/bin/bash
# Host-wide installation for one local account. Run from install.sh.
set -euo pipefail
umask 022
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
cd "$(dirname "$0")"
[[ $EUID -eq 0 && ${SUDO_UID:-} =~ ^[1-9][0-9]*$ ]] || exit 1
lib=/usr/local/lib/zeroplus-studio
state=/var/lib/zeroplus-studio
units=/etc/systemd/system
rule=/etc/udev/rules.d/91-zeroplus-p4.rules
names=(zeroplus-p4@.service zeroplus-studio.socket zeroplus-studio@.service zeroplus-effects.socket zeroplus-effects.service)
remove() {
    systemctl disable --now zeroplus-effects.service zeroplus-effects.socket zeroplus-studio.socket || true
    systemctl stop 'zeroplus-studio@*.service' 'zeroplus-p4@*.service' || true
    unlink "$rule" 2>/dev/null || true
    for name in "${names[@]}"; do unlink "$units/$name" 2>/dev/null || true; done
    udevadm control --reload-rules
    systemctl daemon-reload
    for f in owner attach.py access.py control.py output.py settings.py effects.py original.bin fixed.bin zeroplus.bpf.o; do
        unlink "$lib/$f" 2>/dev/null || true
    done
    rmdir "$lib" || true
    if [[ -d $state ]]; then
        backup=$(mktemp -d /var/backups/zeroplus-studio.XXXXXXXX)
        mv "$state" "$backup/state"
        echo "Backup $backup/state"
    fi
}
if [[ ${1:-} == remove ]]; then
    [[ -f $lib/owner && $(cat "$lib/owner") == "$SUDO_UID" ]] || exit 1
    remove
    exit 0
fi
[[ ${1:-} == install ]] || exit 1
for path in /usr/lib/zeroplus-studio "$lib" "$state" "$rule" /usr/local/lib/zeroplus-p4 "$units"/zeroplus-p4@.service.d "${names[@]/#/$units/}"; do
    if [[ -e $path || -L $path ]]; then echo "Already exists: $path" >&2; exit 1; fi
done
[[ $(stat --file-system --format=%T /sys/fs/bpf) == bpf_fs && -r /sys/kernel/btf/vmlinux ]]
tool=$(command -v bpftool)
"$tool" version
shopt -s nullglob
devices=(/sys/bus/hid/devices/0003:0C12:0E19.*)
[[ ${#devices[@]} == 1 ]] || { echo "Connect one 0c12:0e19 receiver" >&2; exit 1; }
d=${devices[0]}
[[ $(basename "$(readlink -f "$d/driver")") == hid-generic ]]
cmp original.bin "$d/report_descriptor"
test -s studio.o
install -d -m 755 "$lib"
trap 'trap - ERR INT TERM; remove; exit 1' ERR INT TERM
install -d -m 700 "$state"
printf '%s\n' "$SUDO_UID" > "$lib/owner"
install -m 644 access.py control.py output.py ../settings.py ../effects.py original.bin fixed.bin "$lib/"
install -m 644 studio.o "$lib/zeroplus.bpf.o"
sed "s|@BPFTOOL@|$tool|g" attach.py > "$lib/attach.py"
for name in "${names[@]}"; do
    sed "s/@UID@/$SUDO_UID/g" "$name" > "$units/$name"
done
install -m 644 91-zeroplus-p4.rules "$rule"
systemctl daemon-reload
udevadm control --reload-rules
systemctl enable --now zeroplus-studio.socket zeroplus-effects.socket
systemctl start "zeroplus-p4@${d##*/}.service"
cmp fixed.bin "$d/report_descriptor"
systemctl enable --now zeroplus-effects.service
trap - ERR INT TERM
