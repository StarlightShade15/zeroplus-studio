#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
export LC_ALL=C.UTF-8
/usr/bin/python3 -c 'import gi,cairo,libevdev; gi.require_version("Gtk","3.0"); from gi.repository import Gtk'
gcc -O2 -fPIC -shared backend/host.c -o backend/host.so
for test in test.py test_visual.py test_effects.py test_led.py test_rgb.py test_languages.py; do
    /usr/bin/python3 -B "$test"
done
bash backend/build.sh
echo 'OK • HID-BPF'
