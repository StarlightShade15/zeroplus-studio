"""Format fixe validé des profils de la Zeroplus USB."""
import struct

SOCKET = '/run/zeroplus-studio.sock'
BUTTONS = ('Carré', 'Croix', 'Rond', 'Triangle', 'L1', 'R1', 'L2', 'R2',
           'Share', 'Options', 'L3', 'R3', 'PS', 'Auxiliaire', 'Haut', 'Droite', 'Bas', 'Gauche')
# L2 and R2: digital, start, end. Left and right sticks: dead zone, gain, invert X and Y.
FPS = bytes([1,0,100]*2 + [0,100,0,0]*2 + list(range(18)))
RACE = bytes([0,0,100]*2 + [0,100,0,0]*2 + list(range(18)))

def validate(data):
    if len(data)!=32 or sorted(data[14:])!=list(range(18)):
        raise ValueError("Échange de boutons invalide.")
    for i in [0,3]:
        mode,lo,hi=data[i:i+3]
        if mode>1 or not 0<=lo<hi<=100:
            raise ValueError("Réglage de gâchette invalide.")
    for i in [6,10]:
        dead,gain,x,y=data[i:i+4]
        if dead>50 or not 25<=gain<=200 or max(x,y)>1:
            raise ValueError("Réglage de stick invalide.")
    return bytes(data)

def trigger(mode,lo,hi):
    start=round(255*lo/100)
    end=round(255*hi/100)
    return bytes(0 if i<=start else 255 if mode or i>=end else
                 max(1,round((i-start)*255/(end-start))) for i in range(256))

def axis(dead,gain,invert):
    # Map the two centre samples 127/128 symmetrically and preserve identity.
    def transform(i):
        d=(2*i-255)/255
        value=max(0,(abs(d)*100-dead)/(100-dead))*gain/100
        positive=(d>0) != bool(invert)
        return round(127.5 + (127.5 if positive else -127.5)*min(1,value))
    return bytes(transform(i) for i in range(256))

def table(profile):
    p=validate(profile)
    masks=struct.pack('<18I',*(1<<i for i in p[14:]))
    axes=b''.join(axis(p[i],p[i+1],p[i+j]) for i in (6,10) for j in (2,3))
    return masks+axes+trigger(*p[:3])+trigger(*p[3:6])
