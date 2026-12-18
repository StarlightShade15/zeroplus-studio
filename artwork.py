"""Vector controller. Coordinates are also used for button hit testing."""
import cairo
from math import pi,cos,sin
TAU=2*pi
VIOLET='#ae82ff'
HITS={}
def rgb(hex):
    return tuple(int(hex[i:i+2],16)/255 for i in (1,3,5))
def color(c,col,alpha=1): c.set_source_rgba(*rgb(col),alpha)
def shade(c,x,y,end,cols):
    grad=cairo.LinearGradient(x,y,x,end)
    for n,col in enumerate(cols): grad.add_color_stop_rgb(n/(len(cols)-1),*rgb(col))
    c.set_source(grad)
def circle(c,x,y,r):
    c.new_sub_path(); c.arc(x,y,r,0,TAU); c.close_path()
def rect(c,x,y,w,h,r):
    r=min(r,h/2,w/2)
    c.new_sub_path()
    for i,(cx,cy) in enumerate(((x+w-r,y+r),(x+w-r,y+h-r),(x+r,y+h-r),(x+r,y+r))):
        c.arc(cx,cy,r,(i-1)*pi/2,i*pi/2)
    c.close_path()
def fill(c,col,a=1): color(c,col,a);c.fill()
def stroke(c,col,w=1,a=1): color(c,col,a);c.set_line_width(w);c.stroke()
def label(c,x,y,text,size=13,col='#d8d6e5',bold=True,left=False):
    c.select_font_face('Ubuntu',0,1 if bold else 0)
    c.set_font_size(size)
    a,b,w,h,*_=c.text_extents(text)
    c.move_to(x if left else x-a-w/2,y-b-h/2); color(c,col);c.show_text(text)
def glow(c,x,y,r,col,a):
    g=cairo.RadialGradient(x,y,0,x,y,r)
    g.add_color_stop_rgba(0,*rgb(col),a);g.add_color_stop_rgba(1,*rgb(col),0)
    c.set_source(g);circle(c,x,y,r);c.fill()
def shape(c):
    c.move_to(320,82)
    c.curve_to(250,82,199,78,152,78)
    c.curve_to(97,78,72,109,60,159)
    c.curve_to(44,211,20,309,39,353)
    c.curve_to(50,378,78,382,98,365)
    c.curve_to(123,345,151,284,174,268)
    c.curve_to(198,281,222,279,246,268)
    c.line_to(394,268)
    c.curve_to(418,279,442,281,466,268)
    c.curve_to(489,284,517,345,542,365)
    c.curve_to(562,382,590,378,601,353)
    c.curve_to(620,309,596,211,580,159)
    c.curve_to(568,109,543,78,488,78)
    c.curve_to(441,78,390,82,320,82)
    c.close_path()
def button(c,x,y,r,active,col):
    if active: glow(c,x,y,r*2.35,col,.82)
    circle(c,x,y+2,r+2); fill(c,'#06060a',.9)
    circle(c,x,y,r)
    shade(c,x,y-r,y+r,[col,'#472e75'] if active else ['#53515f','#292832','#191820'])
    c.fill_preserve();stroke(c,col if active else '#65626e',1.25)
    circle(c,x,y-1,r-3)
    shade(c,x,y-r,y+r,[col,'#653eca'] if active else ['#262630','#14141b'])
    c.fill()
def symbols(c,x,y,idx,col):
    c.save();c.translate(x,y)
    if idx==0:rect(c,-8,-8,16,16,1)
    if idx==1:
        c.move_to(-8,-8);c.line_to(8,8);c.move_to(-8,8);c.line_to(8,-8)
    if idx==2:circle(c,0,0,9.3)
    if idx==3:
        c.move_to(0,-10);c.line_to(10,8);c.line_to(-10,8);c.close_path()
    stroke(c,col,2.7);c.restore()
def stick(c,x,y,sx,sy,active):
    circle(c,x,y,49);shade(c,x,y-49,y+49,['#22212d','#5f5c70']);c.fill()
    circle(c,x,y,46);fill(c,'#0a0a11')
    circle(c,x,y,43);stroke(c,VIOLET,1.3,.5)
    dx,dy=(sx-127.5)/127.5,(sy-127.5)/127.5
    k=13/max(1,(dx*dx+dy*dy)**.5)
    x+=dx*k; y+=dy*k
    if active or abs(dx)+abs(dy)>.05: glow(c,x,y,57,VIOLET,.9)
    circle(c,x,y+3,35);fill(c,'#05040a')
    circle(c,x,y,35)
    shade(c,x,y-35,y+35,['#757081','#343340','#201f2b']);c.fill_preserve()
    stroke(c,VIOLET if active else '#686578',1.5)
    for i in range(52):
        a=i*TAU/52
        c.move_to(x+32*cos(a),y+32*sin(a));c.line_to(x+34*cos(a),y+34*sin(a))
    stroke(c,'#100e1a',1,.65)
    circle(c,x,y,28);shade(c,x,y-28,y+28,['#0f0f15','#32313b']);c.fill()
    circle(c,x,y,25);shade(c,x,y-25,y+25,['#1d1c26','#403d4c'] if not active else ['#572d9d','#ac7bff']);c.fill()
def draw(c,w,h,axes,down,light='#bd93ff'):
    c.save()
    s=min(w/640,h/424)
    c.translate((w-640*s)/2,(h-424*s)/2);c.scale(s,s)
    c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.save();c.translate(320,201);c.scale(1,.7);glow(c,0,0,365,'#6931be',.42);c.restore()
    for side in range(2):
        x=144+side*352
        for row in (0,1):
            idx=6+side-2*row
            y=41+row*28
            active=idx in down
            HITS[idx]=(x,y,42,15)
            rect(c,x-40-row*7,y-14,80+row*14,37,11)
            shade(c,x,y-14,y+16,['#bb86ff','#5328a6'] if active else ['#4c485c','#191721'])
            c.fill_preserve();stroke(c,VIOLET if active else '#77708c',1)
            label(c,x,y,('L','R')[side]+str(2-row),13,'#ffffff' if active else '#d3cede')
    for n in range(10,0,-1):
        c.save();c.translate(0,n*1.6);shape(c);stroke(c,'#030307',n*2,.055);c.restore()
    shape(c);shade(c,0,75,375,['#595767','#383647','#292735','#191924']);c.fill_preserve();stroke(c,'#807b93',1.7)
    for side in range(2):
        c.save()
        if side:c.translate(640,0);c.scale(-1,1)
        c.move_to(65,154);c.curve_to(35,257,19,370,66,373)
        c.curve_to(94,391,130,326,173,268);c.line_to(173,205)
        c.curve_to(146,239,98,215,65,154)
        shade(c,0,174,376,['#343343','#1c1b27','#111119'])
        c.fill_preserve();stroke(c,'#171620',1.2)
        circle(c,143,167,81);shade(c,0,84,252,['#514e60','#32303e','#282633']);c.fill_preserve();stroke(c,'#1c1a28',2)
        c.restore()
    # Touch surface, light bar and two utility buttons.
    rect(c,224,86,192,103,23);fill(c,'#11101b')
    rect(c,228,88,184,97,20)
    shade(c,0,88,185,['#4c426e','#2f2349'] if 13 in down else ['#272633','#191821'])
    c.fill_preserve();stroke(c,VIOLET if 13 in down else '#555364',1.2)
    for y in range(100,179,6):
        for x in range(242,402,6):circle(c,x,y,.68)
    fill(c,'#b7b1d0',.26)
    rect(c,256,86,128,3.8,2);fill(c,light)
    rect(c,258,84,124,8,4);fill(c,light,.24)
    HITS[13]=(320,139,90,44)
    for i,x in enumerate((206,434)):
        rect(c,x-8,102,16,32,8);fill(c,'#0d0c14')
        rect(c,x-6,104,12,26,6);fill(c,VIOLET if 8+i in down else '#4c4a59')
        HITS[8+i]=(x,118,12,18)
    for y in range(199,211,6):
        for x in range(302,339,6):circle(c,x,y,1.5)
    fill(c,'#0d0d12')
    button(c,320,238,17,12 in down,VIOLET); label(c,320,238,'PS',12)
    HITS[12]=(320,238,18,18)
    circle(c,143,167,59);fill(c,'#282634')
    for i in range(4):
        a=pi*i/2
        c.save();c.translate(143,167);c.rotate(a)
        c.move_to(-15,-45);c.line_to(-15,-22);c.line_to(-4,-10);c.line_to(4,-10);c.line_to(15,-22);c.line_to(15,-45)
        c.curve_to(15,-53,-15,-53,-15,-45);c.close_path()
        shade(c,0,-51,-10,['#be92ff','#7340d8'] if 14+i in down else ['#4b4959','#1a1924'])
        c.fill_preserve();stroke(c,'#0d0c15',2)
        c.move_to(-6,-34);c.line_to(0,-40);c.line_to(6,-34);stroke(c,'#ddd8f4' if 14+i in down else '#878397',2)
        c.restore()
        HITS[14+i]=(143+32*sin(a),167-32*cos(a),17,20)
    for i,(x,y,col) in enumerate(((453,167,'#ff8fc8'),(497,211,'#7ec2ff'),(541,167,'#ff808c'),(497,123,'#6cebd2'))):
        button(c,x,y,21.5,i in down,col);symbols(c,x,y,i,'#ffffff' if i in down else col)
        HITS[i]=(x,y,22,22)
    for i,x in enumerate((226,414)):
        stick(c,x,235,*axes[i*2:i*2+2],10+i in down)
        HITS[10+i]=(x,235,49,49)
    c.restore()
def hit(w,h,x,y):
    s=min(w/640,h/424)
    x=(x-w/2)/s+320;y=(y-h/2)/s+212
    return next((i for i,(cx,cy,a,b) in HITS.items() if abs(x-cx)<a and abs(y-cy)<b),None)
def icon(path):
    s=cairo.ImageSurface(cairo.FORMAT_ARGB32,256,256);c=cairo.Context(s)
    rect(c,6,6,244,244,58); shade(c,0,0,252,['#a16afa','#6225d2']);c.fill()
    c.save();c.translate(7,38);c.scale(.378,.378);shape(c);fill(c,'#f9f6ff');c.restore()
    rect(c,49,113,47,13,5);rect(c,66,96,13,47,5);fill(c,'#6d36c8')
    circle(c,175,125,10);circle(c,198,103,10);fill(c,'#7437d7')
    s.write_to_png(path)
if __name__=='__main__':icon('studio.png')
