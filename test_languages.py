"""Check the UTF-8 catalogue and all five UI imports without touching a device."""
import csv,os,subprocess,sys
from pathlib import Path
from languages import LANGS

rows=list(csv.DictReader(Path('translations.tsv').open(encoding='utf-8'),delimiter='\t'))
assert len(rows)==len({r['fr'] for r in rows})
assert all(set(row)==set(LANGS) and all(row.values()) for row in rows)
for lang in LANGS:
    subprocess.run([sys.executable,'-B','-c',"""
import os,studio,languages
from effects_ui import PALETTE
assert languages.code==os.environ['ZEROPLUS_LANG']
assert studio.BUTTONS[0]==languages.tr('Carré') and PALETTE[0][0]==languages.tr('Rouge')
assert len(studio.BUTTONS)==18
"""],env=dict(os.environ,ZEROPLUS_LANG=lang),check=True)
print('OK •',len(rows),'messages ×',len(LANGS),'languages')
