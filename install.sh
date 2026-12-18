#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
[[ $EUID -ne 0 ]] || { echo "Run without sudo"; exit 1; }
base="$HOME/.local/share/zeroplus-studio"
menu="$HOME/.local/share/applications/zeroplus-studio.desktop"
desktop="$(xdg-user-dir DESKTOP)/zeroplus-studio.desktop"
if [[ ${1:-} == remove ]]; then
    [[ -f "$base/.studio-install" ]] || { echo "Unknown installation"; exit 1; }
    sudo bash backend/system.sh remove
    for f in "$desktop" "$menu"; do
        if [[ -f "$f" ]] && cmp -s "$f" "$base/zeroplus-studio.desktop"; then unlink "$f"; fi
    done
    backup=$(mktemp -d "$HOME/.local/share/zeroplus-old.XXXXXXXX")
    mv "$base" "$backup/app"
    echo "Backup $backup"
    exit 0
fi
[[ ! -e $base && ! -L $base && ! -e $menu && ! -e $desktop ]] || { echo "Existing app or launcher. Aborting."; exit 1; }
bash check.sh
tmp=$(mktemp -d)
export APP_DIR="$base" DEST="$tmp/zeroplus-studio.desktop"
/usr/bin/python3 - <<'PY'
import os
from pathlib import Path
base=os.environ['APP_DIR']
if any(c in base for c in '\n\r"\\$%`'):raise SystemExit('Unsupported home path')
Path(os.environ['DEST']).write_text(Path('zeroplus-studio.desktop.in').read_text().replace('@APP@',base))
PY
desktop-file-validate "$DEST"
install -d "$base" "$(dirname "$menu")"
install -m 644 studio.py effects.py effects_ui.py fullprofile.py settings.py communication.py profiles.py device.py artwork.py style.css studio.png languages.py translations.tsv "$DEST" "$base/"
touch "$base/.studio-install"
if ! sudo bash backend/system.sh install; then
    mv "$base" "$tmp/failed-install"
    exit 1
fi
install -m 644 "$DEST" "$menu"
if [[ -d $(dirname "$desktop") && $(dirname "$desktop") != "$HOME" ]]; then
    install -m 755 "$DEST" "$desktop"
    gio set "$desktop" metadata::trusted true || true
fi
echo "Zeroplus Studio installed"
