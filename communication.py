from languages import tr
import socket, sys
from settings import SOCKET,FPS,validate
def exchange(profile=None):
    query=b'?' if profile is None else b'!'+validate(profile)
    with socket.socket(socket.AF_UNIX) as s:
        s.settimeout(4)
        s.connect(SOCKET)
        s.sendall(query)
        s.shutdown(socket.SHUT_WR)
        answer=b''
        while len(answer)<35:
            block=s.recv(35-len(answer))
            if not block: break
            answer+=block
    if len(answer)!=35 or answer[:2]!=b'OK':
        raise OSError(tr("Le module n’a pas confirmé le profil. Vérifiez la connexion USB."))
    if profile is not None and answer[3:]!=bytes(profile):
        raise OSError(tr("Profil non confirmé par Linux."))
    return bool(answer[2]),validate(answer[3:])
if __name__=='__main__':
    active,profile=exchange()
    assert active and profile==FPS
    assert exchange(FPS)==(True,FPS)
    print("Profil FPS confirmé par le module HID.")
