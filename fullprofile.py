from languages import tr
"""Client-side combination of the input and effect services."""
import settings, effects, communication
FPS=settings.FPS+effects.DEFAULT
RACE=settings.RACE+effects.DEFAULT
def validate(p):
    return settings.validate(p[:32])+(effects.DEFAULT if len(p)==32 else effects.valid(p[32:]))
def exchange(profile=None):
    ready,old=communication.exchange()
    prev=effects.exchange_effect()
    if profile is None:return ready,old+prev
    p=validate(profile)
    if p[:32]!=old: ready,_=communication.exchange(p[:32])
    try:
        actual=effects.exchange_effect(b'!',p[32:])
        if p[32:]!=actual:raise OSError(tr('Effets non confirmés'))
        return ready,p
    except (OSError,ValueError):
        if p[:32]!=old:communication.exchange(old)
        raise
