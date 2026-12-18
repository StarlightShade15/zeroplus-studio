from languages import tr
from pathlib import Path
import json, tempfile, os
from fullprofile import FPS, RACE, validate

BASE=Path.home()/'.config/zeroplus-studio'
class Profiles:
    def __init__(self,folder=BASE):
        self.folder=folder
        self.path=folder/'profils.json'
        self.active='FPS'
        self.saved={'FPS':FPS,tr('Course'):RACE}
        if self.path.is_file():
            obj=json.loads(self.path.read_text())
            self.saved={n:validate(bytes(p)) for n,p in obj['profils'].items()}
            self.active=obj['actif']
            if not self.saved: raise ValueError(tr('Aucun profil enregistré'))

    def name_for(self,data):
        if self.saved.get(self.active)==data: return self.active
        return next((n for n,p in self.saved.items() if p==data),None)

    def write(self):
        payload={'actif':self.active,'profils':{n:list(validate(p)) for n,p in self.saved.items()}}
        self.folder.mkdir(parents=True,exist_ok=True,mode=0o700)
        with tempfile.NamedTemporaryFile('w',dir=self.folder,delete=False) as t:
            json.dump(payload,t,ensure_ascii=False,indent=2)
            t.flush()
            os.fsync(t.fileno())
        os.replace(t.name,self.path)

def swap(values,index,target):
    other=values.index(target,14,32)
    values[other],values[index+14]=values[index+14],target
