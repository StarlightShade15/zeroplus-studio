#!/bin/bash
# Build the binary package without modifying the running system.
set -euo pipefail
umask 022
cd "$(dirname "$0")/.."
[[ $(dpkg --print-architecture) == amd64 ]] || exit 1
export LC_ALL=C.UTF-8
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-$(git log -1 --format=%ct 2>/dev/null || date +%s)}"
bash backend/build.sh
work=$(mktemp -d)
trap 'rm -r -- "$work"' EXIT
pkg=$work/pkg
lib=$pkg/usr/lib/zeroplus-studio
doc=$pkg/usr/share/doc/zeroplus-studio
units=$pkg/usr/lib/systemd/system
app=$pkg/usr/share/applications/zeroplus-studio.desktop
version=$(awk '/^Version:/ {print $2}' packaging/deb/control)
name="zeroplus-studio_${version}_amd64.deb"
install -d "$pkg/DEBIAN" "$lib" "$doc/bpf" "$units" "$(dirname "$app")" "$pkg/usr/share/metainfo" dist
install -m 755 packaging/deb/{preinst,postinst,prerm,postrm} "$pkg/DEBIAN/"
install -m 644 packaging/deb/control "$pkg/DEBIAN/"
install -m 644 studio.py effects.py effects_ui.py fullprofile.py settings.py communication.py profiles.py device.py artwork.py style.css studio.png languages.py translations.tsv "$lib/"
install -m 644 backend/{access.py,control.py,output.py,original.bin,fixed.bin} "$lib/"
install -m 644 backend/studio.o "$lib/zeroplus.bpf.o"
install -m 755 packaging/deb/bpftool "$lib/"
sed 's|@BPFTOOL@|/usr/lib/zeroplus-studio/bpftool|' backend/attach.py > "$lib/attach.py"
echo seat0 > "$lib/owner"
for file in backend/*.service backend/*.socket; do
    # GUI installers need not expose an installing uid. Both services check
    # SO_PEERCRED against the active logind seat before reading any command.
    sed -e 's|/usr/local/lib/zeroplus-studio|/usr/lib/zeroplus-studio|g' \
        -e '/^SocketUser=/d' -e 's/^SocketMode=0600/SocketMode=0666/' "$file" > "$units/${file##*/}"
done
install -Dm 644 backend/91-zeroplus-p4.rules "$pkg/usr/lib/udev/rules.d/91-zeroplus-p4.rules"
install -Dm 755 packaging/deb/zeroplus-studio "$pkg/usr/bin/zeroplus-studio"
install -Dm 644 studio.png "$pkg/usr/share/icons/hicolor/256x256/apps/zeroplus-studio.png"
sed -e 's|^Exec=.*|Exec=zeroplus-studio|' -e 's|^Icon=.*|Icon=zeroplus-studio|' zeroplus-studio.desktop.in > "$app"
desktop-file-validate "$app"
install -m 644 packaging/deb/*.xml "$pkg/usr/share/metainfo/"
install -m 644 packaging/deb/copyright README*.md gamecontrollerdb.txt "$doc/"
install -m 644 backend/{studio.bpf.c,filter.h,build.sh} "$doc/bpf/"
printf 'Installed-Size: %s\n' "$(du -sk "$pkg/usr" | cut -f1)" >> "$pkg/DEBIAN/control"
(cd "$pkg" && find usr -type f -print0 | sort -z | xargs -0 md5sum > DEBIAN/md5sums)
dpkg-deb --root-owner-group -Zxz -z6 --build "$pkg" "dist/$name"
(cd dist && sha256sum "$name" > "$name.sha256" && sha256sum -c "$name.sha256")
