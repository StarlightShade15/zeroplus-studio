"""Simulated controller and temporary profiles. Needs a graphical session."""
import sys, tempfile, time
from pathlib import Path
import cairo
import studio
from studio import G, Profiles, Studio, FPS, install_css
from languages import code

class Pad:
    def __init__(self,refresh):
        self.axes=[128,128,164,92,0,255,0,0]
        self.file=True
        self.message='USB'
        self.node='demo'
        self.down={7,1}
    def recent(self):
        return True

def pump():
    end=time.monotonic()+.16
    while time.monotonic()<end:
        while G.events_pending():G.main_iteration_do(False)
        time.sleep(.005)

def children(w):
    yield w
    if isinstance(w,G.Container):
        for c in w.get_children():yield from children(c)

studio.Pad=Pad
studio.exchange=lambda *a:(True,FPS)
install_css()
with tempfile.TemporaryDirectory() as work:
    w=Studio(None,Profiles(Path(work)))
    w.set_accept_focus(False)
    w.move(-4000,-4000)
    pump()
    w.refresh()
    assert w.active==FPS
    for tab in range(5):
        w.ef_tab=int(tab==4)
        w.switch(min(tab,3))
        pump()
        assert w.editor.get_children()
        if tab==2:assert len(w.combos)==18
        if tab==3:assert any(isinstance(c,G.Button) and c.get_tooltip_text()==studio.tr('Cycle RGB') for c in children(w.editor))
        if '--screenshots' in sys.argv and tab in (0,3):
            w.check_resize()
            surface=cairo.ImageSurface(cairo.FORMAT_ARGB32,w.get_allocated_width(),w.get_allocated_height())
            w.draw(cairo.Context(surface))
            surface.write_to_png(f'docs/{code}-{tab}.png')
    w.destroy()
    print('OK',code)
