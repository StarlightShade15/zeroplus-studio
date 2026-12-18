"""Tester les trames de couleur sans toucher à la manette."""
from pathlib import Path
import tempfile, os
from unittest.mock import patch
import effects
import backend.output as out

def run():
    with tempfile.TemporaryDirectory() as work, patch.object(out,'STATE',Path(work)/'effects'), patch.object(out,'CLOCK',return_value=1000.) as clock:
        d=out.Device()
        reader,d.raw=os.pipe()
        try:
            active=bytearray(effects.DEFAULT)
            active[:5]=bytes([1,60,30,10,100])
            active[6:9]=bytes([100,100,80])
            active[12]=2
            d.command(b'!'+active)
            assert len(os.read(reader,64))==64
            for method in (0,2,3):
                for code in ('ff0000','00ff00','0000ff','ff00ff','00ffff','ffff00','ffffff','000000','ff1020','00ff55','9742ff'):
                    p=active.copy()
                    p[12]=method
                    p[1:4]=bytes.fromhex(code)
                    assert d.command(b'C'+p)==b'OK'+active
                    raw=os.read(reader,32)
                    assert raw[:6]==bytes([5,{0:7,2:3,3:2}[method],0,0,0,0])
                    assert raw[6:9]==bytes.fromhex(code)
                    assert raw[9:]==bytes(23)
                    clock.return_value+=4.5
                    d.tick()
                    assert os.read(reader,32)[6:9]==active[1:4]
                    assert out.STATE.read_bytes()==active
        finally:
            d.close()
            os.close(reader)
    print('OK  •  33 trames, canaux RVB, retour au profil, conservation des moteurs')
if __name__=='__main__':run()
