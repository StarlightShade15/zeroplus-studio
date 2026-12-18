from languages import tr
"""Non-exclusive, hotplug-aware reader of the corrected evdev output."""
import os, time
from pathlib import Path
import libevdev as ev
from gi.repository import GLib

KEYS=(308,304,305,307,310,311,312,313,314,315,317,318,316,704)
AXES=(0,1,3,4,2,5,16,17)

class Pad:
    def __init__(self,refresh):
        self.refresh=refresh
        self.file=None
        self.reset()
        GLib.timeout_add(1300,self.connect)
        GLib.idle_add(lambda:self.connect() and False)

    def reset(self):
        self.axes=[128]*4+[0]*4
        self.down=set()
        self.node=''
        self.dev=None
        self.message=tr("Récepteur débranché")
        self.last_input=None

    def recent(self):
        return self.last_input is not None and time.monotonic()-self.last_input<30

    def connect(self):
        if self.file: return True
        old=self.message
        for path in Path('/sys/bus/hid/devices').glob('0003:0C12:0E19.*/input/input*/event*'):
            stream=None
            try:
                stream=open('/dev/input/'+path.name,'rb')
                os.set_blocking(stream.fileno(),False)
                dev=ev.Device(stream)
                if (dev.id['vendor'],dev.id['product'])!=(0xc12,0xe19):
                    stream.close()
                    continue
                self.file,self.dev=stream,dev
                self.node=path.name
                self.message=tr("Récepteur détecté")
                GLib.io_add_watch(stream.fileno(),GLib.PRIORITY_DEFAULT,GLib.IO_IN|GLib.IO_HUP|GLib.IO_ERR,self.event)
                self.sample()
                self.refresh()
                return True
            except (OSError,ev.InvalidFileError):
                if stream: stream.close()
                self.file=None
                self.message=tr("Accès USB indisponible")
        if old!=self.message: self.refresh()
        return True

    def sample(self):
        d=self.dev
        self.axes=[d.value[ev.evbit(3,c)] or 0 for c in AXES]
        self.down={i for i,c in enumerate(KEYS) if d.value[ev.evbit(1,c)]}
        x,y=self.axes[6:]
        if x: self.down.add(15 if x>0 else 17)
        if y: self.down.add(16 if y>0 else 14)

    def event(self,fd,cond):
        if not cond & (GLib.IO_HUP|GLib.IO_ERR):
            try:
                try:
                    for _ in self.dev.events(): pass
                except ev.EventsDroppedException:
                    for _ in self.dev.sync(): pass
                last=self.axes,self.down
                self.sample()
                if last!=(self.axes,self.down):
                    axes,buttons=last
                    if (buttons!=self.down or self.axes[6:]!=axes[6:] or
                        any(abs(v-128)>25 and v!=old for v,old in zip(self.axes[:4],axes)) or
                        any(v>15 and v!=old for v,old in zip(self.axes[4:6],axes[4:6]))):
                        self.last_input=time.monotonic()
                    self.refresh()
                return True
            except (OSError,ev.InvalidFileError): pass
        self.file.close()
        self.file=None
        self.reset()
        self.refresh()
        return False
