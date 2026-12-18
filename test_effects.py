from pathlib import Path
import tempfile, os
import effects
import backend.output as out
from profiles import Profiles,swap
from fullprofile import validate,FPS
def run():
    assert effects.packet((255,10,5),(100,70))==bytes([5,3,0,0,70,100,255,10,5])+bytes(23)
    with tempfile.TemporaryDirectory() as work:
        d=Path(work)
        out.STATE=d/'test'
        now=[1000.]
        out.CLOCK=lambda:now[0]
        dev=out.Device()
        reader,dev.raw=os.pipe()
        dev.ev,w=os.pipe()
        for i in range(18):
            p=bytearray(effects.DEFAULT)
            p[0]=1
            p[9:12]=(1<<i).to_bytes(3,'little')
            assert dev.command(b'!'+p)==b'OK'+p
            assert len(os.read(reader,64))==64
            code=(1,out.KEYS[i],1) if i<14 else [(3,17,-1),(3,16,1),(3,17,1),(3,16,-1)][i-14]
            os.write(w,out.EVENT.pack(0,0,*code))
            dev.inputs()
            assert dev.deadline>now[0]
            report=os.read(reader,32)
            assert report[:9]==bytes([5,7,0,0,128,140,113,50,191]),report.hex()
            now[0]+=.17
            dev.tick()
            assert os.read(reader,32)[4:6]==bytes(2)
        assert out.Device().active==p
        dev.close();os.close(reader);os.close(w)
        obj=Profiles(d)
        vals=bytearray(FPS[:32]+p)
        swap(vals,1,7)
        obj.saved['LED']=validate(vals)
        obj.write()
        assert Profiles(d).saved['LED']==vals
        for ix,bad in [(0,9),(4,101),(5,0),(6,101),(8,255),(11,4),(12,5)]:
            v=bytearray(p);v[ix]=bad
            try:effects.valid(v)
            except ValueError:pass
            else:raise AssertionError(ix)
        print('OK  •  LED, 18 déclencheurs, intensités, arrêt automatique, profil, validation')
if __name__=='__main__':run()
