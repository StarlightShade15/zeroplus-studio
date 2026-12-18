import os,tempfile
from pathlib import Path
from unittest.mock import patch
import effects
from backend import output
with tempfile.TemporaryDirectory() as td,patch.object(output,'STATE',Path(td)/'state'),patch.object(output,'CLOCK',return_value=60.) as clock:
    dev=output.Device()
    r,dev.raw=os.pipe()
    p=bytearray(effects.DEFAULT)
    p[0]=3;p[4]=100;p[5]=10;p[12]=3
    assert dev.command(b'!'+p)==b'OK'+p
    os.read(r,32)
    for i in range(7):
        clock.return_value=60+i
        dev.tick()
        data=os.read(r,32)
        assert data[:6]==bytes([5,2,0,0,0,0])
        assert data[6:9]==bytes(effects.RGB_STEPS[i%6])
    assert output.Device().active==p
    assert dev.command(b'L'+p)==b'OK'+p
    assert os.read(r,32)[4:6]==bytes([0,140])
    clock.return_value+=.5
    dev.tick()
    assert os.read(r,32)[4:6]==bytes(2)
    dev.close();os.close(r)
    for speed in (1,5,10,18,30,45):
        p[5]=speed
        assert [effects.rgb(p,i*10/speed) for i in range(6)]==list(effects.RGB_STEPS)
print('OK  •  Cycle complet, vitesse, sauvegarde et impulsion moteur')

samples=[effects.sine_cycle(i/360) for i in range(361)]
assert samples[0]==samples[-1]
assert all(max(v)==255 and min(v)==0 for v in samples)
assert len(set(samples))>150
assert max(max(abs(x-y) for x,y in zip(a,b)) for a,b in zip(samples,samples[1:]))<=14
assert 127<=effects.sine_cycle(.75/6)[1]<=128
print('OK  •  Fondu sinusoïdal, continuité et absence de blanc')
