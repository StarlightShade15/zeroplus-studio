#!/usr/bin/python3 -I
"""Bind a descriptor correction only to the tested USB gamepad."""
from pathlib import Path
import os, re, subprocess, sys, tempfile, time
home = Path(__file__).resolve().parent
action, name = sys.argv[1:]
if not re.fullmatch(r'0003:0C12:0E19\.[A-F0-9]{4,8}', name):
    raise SystemExit('Identifiant HID inattendu')
idnum = int(name.split('.')[1],16)
device = Path('/sys/bus/hid/devices') / name
rd = device / 'report_descriptor'
directory = Path('/sys/fs/bpf') / f'zp_p4_{idnum}'
pin = directory / 'zp_p4'
def detach():
    pin.unlink(missing_ok=True)
    if directory.exists():
        directory.rmdir()
if action == 'remove':
    detach()
    raise SystemExit(0)
if action != 'add':
    raise SystemExit(2)
old = (home/'original.bin').read_bytes()
new = (home/'fixed.bin').read_bytes()
for retry in range(50):
    try:
        if rd.read_bytes() and (device/'driver').exists(): break
    except FileNotFoundError:
        pass
    time.sleep(.1)
if rd.read_bytes() == new and pin.exists():
    raise SystemExit(0)
if rd.read_bytes() != old or (device/'driver').resolve().name != 'hid-generic':
    raise SystemExit('Descripteur ou pilote différent, aucune modification')
blob = (home/'zeroplus.bpf.o').read_bytes()
if blob.count(b'ZDPM') != 1:
    raise SystemExit('Objet BPF incorrect')
blob = blob.replace(b'ZDPM',idnum.to_bytes(4,'little'))
directory.mkdir(mode=0o700)
try:
    with tempfile.NamedTemporaryFile(dir='/run',suffix='.bpf.o') as fo:
        fo.write(blob)
        fo.flush()
        subprocess.run(['@BPFTOOL@','struct_ops','register',fo.name,str(directory)],check=True)
    for retry in range(50):
        if pin.exists() and rd.read_bytes()==new and list(device.glob('input/input*/event*')):
            print('Zeroplus P4 HID-BPF OK',name)
            break
        time.sleep(.1)
    else:
        raise RuntimeError('Échec de vérification du descripteur HID ou du périphérique evdev')
except BaseException:
    detach()
    raise
