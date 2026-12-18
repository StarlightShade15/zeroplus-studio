#!/bin/bash
# Real dpkg operations in a private, disposable filesystem without systemd or hardware.
set -euo pipefail
cd "$(dirname "$0")/.."
deb=$(realpath "${1:-dist/zeroplus-studio_1.0.0_amd64.deb}")
work=$(mktemp -d)
trap 'rm -r -- "$work"' EXIT
dpkg-deb -R "$deb" "$work/files"
(cd "$work/files" && md5sum --quiet -c DEBIAN/md5sums)
systemd-analyze verify "$work"/files/usr/lib/systemd/system/zeroplus-*
desktop-file-validate "$work/files/usr/share/applications/zeroplus-studio.desktop"
appstreamcli validate --no-net "$work"/files/usr/share/metainfo/*.xml
pkg="$work/files/usr/lib/zeroplus-studio"
cmp "$pkg/zeroplus.bpf.o" backend/studio.o
"$pkg/bpftool" version
/usr/bin/python3 -B - "$pkg" <<'PY'
import sys
sys.path.insert(0,sys.argv[1])
import studio,access,control,output
assert not access.allowed(0)
assert not access.allowed(4294967294)
assert len(studio.languages.LANGS)==5
PY
root=$work/root
mkdir -p "$root"/{usr/bin,usr/lib,usr/share,usr/sbin,etc/systemd/system,run,tmp,sys,dev,var/lib/dpkg/{info,updates,triggers},var/log}
ln -s usr/bin "$root/bin"
ln -s usr/lib "$root/lib"
ln -s usr/sbin "$root/sbin"
touch "$root/var/lib/dpkg/status"
for tool in ldconfig start-stop-daemon dash perl env dpkg dpkg-split dpkg-deb dpkg-query tar rm mv cat mkdir rmdir unlink install chmod ln sed readlink md5sum sh deb-systemd-helper grep find cmp diff head tail true false; do
    cp -L "$(command -v "$tool" | grep '^/' || echo /usr/bin/"$tool")" "$root/usr/bin/$tool"
done
echo "root:x:0:0:root:/root:/bin/sh" > "$root/etc/passwd"
echo "root:x:0:" > "$root/etc/group"
bwrap --unshare-all --uid 0 --gid 0 --die-with-parent --bind "$root" / \
  --ro-bind /usr/lib/x86_64-linux-gnu /usr/lib/x86_64-linux-gnu \
  --ro-bind /usr/lib64 /lib64 --ro-bind /usr/share/perl /usr/share/perl \
  --ro-bind /usr/share/dpkg /usr/share/dpkg --ro-bind "$deb" /package.deb \
  --dev /dev --proc /proc --clearenv --setenv PATH /usr/sbin:/usr/bin:/bin:/sbin --setenv HOME /root \
  --chdir / /bin/sh -eu -c '
    export DPKG_COLORS=never
    # The minimal root deliberately lacks desktop dependencies. Resolve them separately with apt-get -s.
    run_install(){
        dpkg --force-depends -i /package.deb 2>/tmp/install.log || { cat /tmp/install.log; exit 1; }
    }
    mkdir -p /usr/local/lib/zeroplus-studio
    if dpkg --force-depends -i /package.deb >/tmp/conflict 2>&1; then exit 1; fi
    grep "Existing manual installation" /tmp/conflict || { cat /tmp/conflict; exit 1; }
    rmdir /usr/local/lib/zeroplus-studio
    run_install
    dpkg -s zeroplus-studio | grep "Status: install ok installed"
    test -x /usr/bin/zeroplus-studio
    test -L /etc/systemd/system/sockets.target.wants/zeroplus-studio.socket
    test -L /etc/systemd/system/multi-user.target.wants/zeroplus-effects.service
    echo test > /var/lib/zeroplus-studio/profil
    run_install
    grep -q test /var/lib/zeroplus-studio/profil
    dpkg -r zeroplus-studio
    test ! -e /usr/bin/zeroplus-studio
    grep -q test /var/lib/zeroplus-studio/profil
    dpkg -P zeroplus-studio
    test ! -e /var/lib/zeroplus-studio
    test ! -L /etc/systemd/system/sockets.target.wants/zeroplus-studio.socket
    echo "OK: conflict guard, dpkg install, reinstall, remove and purge"
  '
