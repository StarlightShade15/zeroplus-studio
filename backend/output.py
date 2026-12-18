"""Write only fixed-size HID output reports to the verified Zeroplus USB node."""
import fcntl, sys, os, stat, socket, select, signal, struct, time, hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from access import allowed
from effects import DEFAULT,valid,rgb,packet
CLOCK=time.monotonic
ROOT=Path('/sys/bus/hid/devices')
DIGEST='ec0a7999ad24166e9d29c78942d9c0f971885e96d6433c6d06733e168df984fc'
STATE=Path('/var/lib/zeroplus-studio/effets')
KEYS=(308,304,305,307,310,311,312,313,314,315,317,318,316,704)
EVENT=struct.Struct('@llHHi')
def node(path,raw):
    if not path.name.removeprefix('hidraw' if raw else 'event').isdigit(): raise ValueError()
    dev=Path('/dev' if raw else '/dev/input')/path.name
    fd=os.open(dev,(os.O_WRONLY if raw else os.O_RDONLY)|os.O_NONBLOCK|os.O_NOFOLLOW)
    try:
        s=os.fstat(fd)
        if not stat.S_ISCHR(s.st_mode) or f'{os.major(s.st_rdev)}:{os.minor(s.st_rdev)}'!= (path/'dev').read_text().strip(): raise ValueError()
        if raw:
            import fcntl
            bus,v,p=struct.unpack('IHH',fcntl.ioctl(fd,0x80084803,bytes(8)))
            if (bus,v,p)!=(3,0xc12,0xe19):raise ValueError()
        return fd
    except Exception:
        os.close(fd)
        raise
class Device:
    def __init__(self):
        self.raw=self.ev=None
        self.active=valid(STATE.read_bytes()) if STATE.exists() else DEFAULT
        self.light=self.active
        self.retry=self.deadline=self.last=self.frame=0
        self.motors=(0,0)
        self.preview=0
        self.hat=[0,0]
        self.last_led=None
        self.dropped=False
        self.protocol=self.active[12]
    def send(self,light=None,motors=None):
        if self.protocol!=3:
            if light is None: light=self.last_led
            if motors is None: motors=self.motors
        data=bytearray(packet(light,motors))
        if self.protocol in (0,1) and light is not None:data[1]|=4
        if self.protocol==1:
            if fcntl.ioctl(self.raw,0xC020480B,data)!=len(data):raise OSError()
        elif os.write(self.raw,data)!=len(data):raise OSError()
    def close(self):
        if self.raw is not None:
            if self.deadline:
                try:self.send(motors=(0,0))
                except OSError:pass
            os.close(self.raw)
        if self.ev is not None: os.close(self.ev)
        self.raw=self.ev=None
        self.deadline=self.preview=0
        self.light=self.active
        self.last_led=None
        self.hat=[0,0]
        self.dropped=False
    def connect(self):
        devices=list(ROOT.glob('0003:0C12:0E19.*'))
        if len(devices)!=1:return
        d=devices[0]
        if hashlib.sha256((d/'report_descriptor').read_bytes()).hexdigest()!=DIGEST:return
        raws=list(d.glob('hidraw/hidraw*'))
        events=list(d.glob('input/input*/event*'))
        if len(raws)!=1 or len(events)!=1:return
        self.raw=node(raws[0],True)
        self.ev=node(events[0],False)
        self.protocol=self.active[12]
        self.show(self.active)
    def show(self,p):
        self.light=p
        if not p[0]:
            self.last_led=None
        if p[0]:
            self.last_led=rgb(p,CLOCK())
            self.send(self.last_led)
        self.frame=CLOCK()+1/30
    def stop(self):
        if self.raw is not None:self.send(motors=(0,0))
        self.deadline=0
        self.motors=(0,0)
    def buzz(self,p,side=b'B',test=False):
        now=CLOCK()
        if now<self.last+.1:return False
        powers=tuple(round(x*255/100) for x in p[6:8])
        if side==b'L':powers=(powers[0],0)
        if side==b'R':powers=(0,powers[1])
        if not any(powers):self.stop();return True
        if self.deadline and not test:return False
        span=max(.35,p[8]/100) if test else p[8]/100
        if self.protocol!=3 and self.last_led is None:
            self.last_led=rgb(self.active,now)
        self.deadline=now+span
        self.last=now
        self.motors=powers
        self.send(motors=powers)
        return True
    def inputs(self):
        data=os.read(self.ev,EVENT.size*64)
        if not data:raise OSError()
        mask=int.from_bytes(self.active[9:],'little')
        for _,__,kind,code,value in EVENT.iter_unpack(data):
            if kind==0:
                if code==3:self.dropped=True
                if code==0:self.dropped=False
            if self.dropped or not mask:continue
            key=None
            if kind==1 and value==1 and code in KEYS:key=KEYS.index(code)
            elif kind==3 and code in (16,17):
                n=code-16
                if self.hat[n]!=value and value:
                    key=(15 if value>0 else 17) if n==0 else (16 if value>0 else 14)
                self.hat[n]=value
            if key is not None and mask&(1<<key):self.buzz(self.active)
    def tick(self):
        now=CLOCK()
        if self.raw is None:
            if now>=self.retry:
                self.retry=now+2
                self.connect()
            return
        if self.deadline and now>=self.deadline:self.stop()
        if self.preview and now>=self.preview:
            self.preview=0
            self.protocol=self.active[12]
            self.show(self.active)
        if now>=self.frame and self.light[0] in (2,3):
            self.frame=now+1/30
            value=rgb(self.light,now)
            if value!=self.last_led:
                self.send(value)
                self.last_led=value
    def command(self,msg):
        if len(msg)!=14:return b'BAD'
        op,p=msg[:1],valid(msg[1:])
        if op==b'?':return b'OK'+self.active
        if op==b'!':
            if self.raw is not None:
                self.stop()
                self.protocol=p[12]
                self.show(p)
            tmp=STATE.with_suffix('.tmp')
            tmp.write_bytes(p)
            tmp.replace(STATE)
            self.active=p
            self.preview=0
        elif self.raw is None:return b'USB'
        elif op==b'S':self.stop()
        elif op==b'C':
            if self.deadline:self.stop()
            self.protocol=p[12]
            self.show(p)
            self.preview=CLOCK()+4
        elif op in (b'L',b'R',b'B'):
            if self.deadline:self.stop()
            self.protocol=p[12]
            if self.protocol!=3 and self.last_led is None:
                self.last_led=rgb(p,CLOCK())
            self.preview=CLOCK()+4
            if not self.buzz(p,op,True):return b'WAIT'
        else:return b'BAD'
        return b'OK'+self.active
def main():
    sock=socket.socket(fileno=3)
    dev=Device()
    signal.signal(signal.SIGTERM,lambda *_:sys.exit(0))
    try:
        while True:
            try:
                dev.tick()
                delay=.4
                if dev.raw is not None and dev.light[0] in (2,3): delay=min(delay,max(0,dev.frame-CLOCK()))
                if dev.deadline: delay=min(delay,max(0,dev.deadline-CLOCK()))
                ready=select.select([sock]+([dev.ev] if dev.ev is not None else []),[],[],delay)[0]
                if dev.ev in ready:dev.inputs()
                if sock in ready:
                    with sock.accept()[0] as peer:
                        uid=struct.unpack('3i',peer.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))[1]
                        if not allowed(uid):continue
                        peer.settimeout(.03)
                        try:msg=peer.recv(64)
                        except OSError:continue
                        try:out=dev.command(msg)
                        except ValueError:out=b'BAD'
                        except OSError as e:
                            print('USB',e,file=sys.stderr)
                            dev.close()
                            out=b'IO'
                        try:peer.sendall(out)
                        except OSError:pass
            except (OSError,ValueError) as e:
                if dev.raw is not None:print('Zeroplus',e,file=sys.stderr)
                dev.close()
                dev.retry=CLOCK()+1
    finally:dev.close()
if __name__=='__main__':main()
