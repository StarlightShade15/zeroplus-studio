"""Small UTF-8 catalogue shared by the five desktop languages."""
import csv
import os
from pathlib import Path

LANGS = {'en':'English','fr':'Français','es':'Español','ru':'Русский','zh':'简体中文'}
PREF = Path.home()/'.config/zeroplus-studio/language'
try:
    preference = PREF.read_text().strip()
except OSError:
    preference = ''
system = next((os.environ[k] for k in ('LANGUAGE','LC_ALL','LC_MESSAGES','LANG') if os.environ.get(k)), 'en')
code = (os.environ.get('ZEROPLUS_LANG') or preference or system).lower()[:2]
if code not in LANGS:
    code = 'en'
with Path(__file__).with_name('translations.tsv').open(encoding='utf-8') as stream:
    catalogue = {row['fr'].replace('␠',' '):row[code].replace('␠',' ') for row in csv.DictReader(stream,delimiter='\t')}

def tr(message):
    return catalogue.get(message,message)

def choose(language):
    if language not in LANGS:
        raise ValueError(language)
    PREF.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
    PREF.write_text(language+'\n')
