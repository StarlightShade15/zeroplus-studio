"""Render held states and verify click targets without displaying a second window."""
import cairo
from artwork import draw,HITS,hit
for w,h in [(670,448),(460,300),(900,600)]:
    frame=cairo.ImageSurface(cairo.FORMAT_ARGB32,w,h)
    c=cairo.Context(frame)
    draw(c,w,h,[128]*4+[0]*4,set())
    assert len(HITS)==18
    s=min(w/640,h/424)
    for n,(x,y,*_) in HITS.items():
        assert hit(w,h,w/2+(x-320)*s,h/2+(y-212)*s)==n,n
    pixels=bytes(frame.get_data())
    draw(c,w,h,[0,255,255,0,255,255,1,1],set(range(18)))
    assert bytes(frame.get_data())!=pixels
print('OK  •  18 zones cliquables, 3 dimensions, dessin animé')
