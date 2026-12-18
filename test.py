import ctypes as C
from pathlib import Path
from settings import *
from random import Random
lib=C.CDLL('./backend/host.so')
d=C.create_string_buffer(Path('backend/original.bin').read_bytes(),4096)
assert lib.desc(d)==184 and d.raw[:184]==Path('backend/fixed.bin').read_bytes()
def run(p,t,kind=0):
    b=C.create_string_buffer(p,len(p))
    assert lib.run(b,t,len(p),kind)==0
    return b.raw
def put(n,p):
    return p[:5]+bytes([(p[5]&15)|((n&15)<<4),(n>>4)&255,(p[7]&252)|((n>>12)&3)])+p[8:]
def bits(p):
    return (int.from_bytes(p[5:8],'little')>>4)&16383
rng=Random(27)
a,b=table(FPS),table(RACE)
for _ in range(5000):
    p=b'\1'+rng.randbytes(63)
    assert run(p,a)==run(p,None)
    assert run(p,a,1)==p
    assert run(p[:9],b)==p[:9]
    q=put((bits(p)&~192)|(64 if p[8] else 0)|(128 if p[9] else 0),p)
    assert run(q,b)==q
neutral=bytes([1,128,128,128,128,8,0,0,0,0])+bytes(54)
for i in range(18):
    for j in range(18):
        cfg=bytearray(FPS)
        cfg[i+14],cfg[j+14]=j,i
        def signal(k):
            p=bytearray(neutral)
            if k<14: p=bytearray(put(1<<k,p))
            else: p[5]=(k-14)*2
            if k in (6,7):p[k+2]=255
            return bytes(p)
        assert run(signal(i),table(cfg))==signal(j),(i,j)
assert axis(0,100,False)==bytes(range(256))
assert axis(0,100,True)==bytes(reversed(range(256)))
assert trigger(0,0,100)==bytes(range(256))
assert trigger(1,0,100)==bytes([0]+[255]*255)
assert trigger(0,10,75)[26]==0 and trigger(0,10,75)[191]==255
for offset,bad in [(0,2),(1,100),(2,0),(6,60),(7,0),(8,2),(14,1)]:
    s=bytearray(FPS);s[offset]=bad
    try: validate(s)
    except ValueError: pass
    else: raise AssertionError(offset)
print('OK: 5000 reports, 324 swaps, descriptor, stick and trigger curves, invalid profiles')
