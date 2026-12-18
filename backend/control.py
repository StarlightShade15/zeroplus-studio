"""One fixed-size profile per request. Runs from a root-owned directory with -IS."""
import ctypes as C
import fcntl, os, socket, struct, sys, tempfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from settings import FPS, validate, table

STATE=Path('/var/lib/zeroplus-studio')
SAVED=STATE/'profil'
U=C.c_uint
PTR=C.c_void_p
lib=C.CDLL('libbpf.so.1',use_errno=True)
def bind(name,*args):
    f=getattr(lib,name)
    f.argtypes=args
    f.restype=C.c_int
    return f
next_map=bind('bpf_map_get_next_id',U,PTR)
open_map=bind('bpf_map_get_fd_by_id',U)
info=bind('bpf_obj_get_info_by_fd',C.c_int,PTR,PTR)
update=bind('bpf_map_update_elem',C.c_int,PTR,PTR,C.c_uint64)
read=bind('bpf_map_lookup_elem',C.c_int,PTR,PTR)
def error():
    err=C.get_errno()
    raise OSError(err,os.strerror(err))

pin=bind('bpf_obj_pin',C.c_int,C.c_char_p)
get=bind('bpf_obj_get',C.c_char_p)
def discover():
    idx=U(0)
    while True:
        if next_map(idx.value,C.byref(idx))<0:
            if C.get_errno()==2: return
            error()
        fd=open_map(idx.value)
        if fd<0: continue
        try:
            buf=C.create_string_buffer(256)
            size=U(256)
            if info(fd,buf,C.byref(size))<0: continue
            kind,mid,key,value,n,flags,name=struct.unpack_from('=6I16s',buf)
            if (kind,key,value,n,name.rstrip(b'\0'))==(1,4,1608,1,b'zp_studio_v1'):
                yield fd
        finally:
            os.close(fd)

def slot(name):
    import re
    if not re.fullmatch(r'0003:0C12:0E19\.[A-F0-9]{4,8}',name):
        raise ValueError()
    return Path('/sys/fs/bpf')/('zp_studio_'+name.split('.')[1])

def maps():
    for device in Path('/sys/bus/hid/devices').glob('0003:0C12:0E19.*'):
        path=slot(device.name)
        if path.exists():
            fd=get(bytes(path))
            if fd<0: error()
            try: yield fd
            finally: os.close(fd)

def connect(name):
    with (STATE/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        path=slot(name)
        path.unlink(missing_ok=True)
        existing=set()
        for fd in maps():
            buf=C.create_string_buffer(256)
            size=U(256)
            if info(fd,buf,C.byref(size))<0: error()
            existing.add(struct.unpack_from('=I',buf,4)[0])
        for fd in discover():
            buf=C.create_string_buffer(256)
            size=U(256)
            if info(fd,buf,C.byref(size))<0: error()
            if struct.unpack_from('=I',buf,4)[0] in existing: continue
            if pin(fd,bytes(path))<0: error()
            break
        else: raise OSError('Profil BPF manquant')
        apply(validate(SAVED.read_bytes()) if SAVED.exists() else FPS)

def apply(profile):
    raw=table(profile)
    key=U(0)
    out=C.create_string_buffer(len(raw))
    count=0
    for fd in maps():
        if update(fd,C.byref(key),raw,0)<0: error()
        if read(fd,C.byref(key),out)<0: error()
        if out.raw!=raw: raise OSError('Vérification du profil impossible')
        count+=1
    return count

def request(data):
    with (STATE/'lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX)
        old=validate(SAVED.read_bytes()) if SAVED.exists() else FPS
        if data==b'?':
            return b'OK'+bytes([bool(list(maps()))])+old
        if len(data)!=33 or data[:1]!=b'!': raise ValueError()
        new=validate(data[1:])
        with tempfile.NamedTemporaryFile(dir=STATE,delete=False) as tmp:
            tmp.write(new)
            tmp.flush()
            os.fsync(tmp.fileno())
        try:
            count=apply(new)
            if not count and list(Path('/sys/bus/hid/devices').glob('0003:0C12:0E19.*')):
                raise OSError('Manette sans module compatible')
            os.replace(tmp.name,SAVED)
        except Exception:
            Path(tmp.name).unlink(missing_ok=True)
            apply(old)
            raise
        return b'OK'+bytes([bool(count)])+new

def main():
    if len(sys.argv)==3:
        if sys.argv[1]=='boot': connect(sys.argv[2])
        elif sys.argv[1]=='stop': slot(sys.argv[2]).unlink(missing_ok=True)
        else: raise ValueError()
        return
    with socket.socket(fileno=0) as s:
        s.settimeout(2)
        pid,uid,gid=struct.unpack('3i',s.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))
        if uid!=int((Path(__file__).resolve().parent/'owner').read_text()): return
        data=s.recv(1)
        if data==b'!':
            while len(data)<33:
                part=s.recv(33-len(data))
                if not part: return
                data+=part
        try: answer=request(data)
        except ValueError: answer=b'ERR plage'
        except OSError as e:
            print(e,file=sys.stderr)
            answer=b'ERR module'
        s.sendall(answer)
if __name__=='__main__': main()
