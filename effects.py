"""Fixed length, bounded output commands for a Zeroplus P4 USB."""
import math, socket
SOCKET='/run/zeroplus-effects.sock'
# mode, red, green, blue, brightness, cycles/min, left %, right %, pulse/10ms, 18-bit logical button mask
DEFAULT=bytes([0,151,66,255,75,18,55,50,16,0,0,0,0])
PROTOCOLS=('Combiné · USB','Combiné · contrôle USB','LED + moteurs · USB','Séparé · USB')
MODES=('Sans changement','Fixe','Respiration','Cycle RGB','Éteinte')
def valid(p):
    p=bytes(p)
    if len(p)!=13 or p[12]>3 or p[0]>=len(MODES) or p[4]>100 or not 1<=p[5]<=45 or max(p[6:8])>100 or not 5<=p[8]<=80 or p[11]>3:
        raise ValueError('Réglage des effets hors limites')
    return p
# One RGB channel changes at a time. Each half-sine has zero slope
# at both ends. Hold the primaries so even an on/off receiver can show them.
RGB_STEPS=((255,0,0),(255,255,0),(0,255,0),(0,255,255),(0,0,255),(255,0,255))
def sine_cycle(phase):
    pos=(phase%1)*6
    i=int(pos)
    t=pos-i
    t=min(1.,t*2) if i%2 else max(0.,2*t-1)
    weight=(1+math.sin(math.pi*(t-.5)))*.5
    return tuple(round(a+(b-a)*weight)
                 for a,b in zip(RGB_STEPS[i],RGB_STEPS[(i+1)%6]))

def rgb(p,t):
    v=p[4]/100
    c=p[1:4]
    phase=t*p[5]/60
    if p[0]==4:return (0,0,0)
    if p[0]==2:v*=.55+.45*math.cos(phase*math.tau)
    if p[0]==3:return sine_cycle(phase)
    return tuple(round(v*x) for x in c)
def packet(light=None,motors=None):
    if light is None and motors is None: raise ValueError()
    buf=bytearray(32)
    buf[0]=5
    if light is not None:
        buf[1]|=2
        buf[6:9]=bytes(light)
    if motors is not None:
        buf[1]|=1
        buf[4:6]=bytes(reversed(motors))
    if len(buf)!=32:raise ValueError()
    return bytes(buf)
def exchange_effect(cmd=b'?',p=DEFAULT):
    with socket.socket(socket.AF_UNIX,socket.SOCK_SEQPACKET) as s:
        s.settimeout(3)
        s.connect(SOCKET)
        s.sendall(cmd+valid(p))
        s.shutdown(socket.SHUT_WR)
        result=s.recv(64)
    if result[:2]!=b'OK':
        raise OSError({b'USB':'Manette absente ou inaccessible.',b'WAIT':'Patientez avant le prochain test.',b'IO':'La commande USB a échoué.'}.get(result,'Service des effets indisponible.'))
    return valid(result[2:])
