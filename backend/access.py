"""Access policies for manual installs (one UID) and desktop packages (seat0)."""
from pathlib import Path
import ctypes

def allowed(uid):
    owner = Path(__file__).with_name('owner').read_text(encoding='ascii').strip()
    if owner != 'seat0':
        return str(uid) == owner
    if uid == 0:
        return False
    # Ask logind for every request so a session switch takes effect immediately.
    on_seat = ctypes.CDLL('libsystemd.so.0').sd_uid_is_on_seat
    on_seat.argtypes = (ctypes.c_uint, ctypes.c_int, ctypes.c_char_p)
    on_seat.restype = ctypes.c_int
    return on_seat(uid, 1, b'seat0') > 0
