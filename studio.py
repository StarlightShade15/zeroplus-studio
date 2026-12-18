#!/usr/bin/python3
from languages import tr
import gi
gi.require_version('Gtk','3.0')
gi.require_version('Gdk','3.0')
from gi.repository import Gtk as G, Gdk, GLib, Gio, Pango
from pathlib import Path
import sys, os, threading
import artwork
import languages
from settings import BUTTONS as NAMES
BUTTONS=tuple(map(tr,NAMES))
from fullprofile import FPS,RACE,exchange
from effects_ui import Effects
from profiles import Profiles,swap

from device import Pad

HOME=Path(__file__).resolve().parent
def css(w,*classes):
    for k in classes:w.get_style_context().add_class(k)
    return w
def flag(w,k,on):
    c=w.get_style_context()
    (c.add_class if on else c.remove_class)(k)
def pad(w,v,h=None):
    if h is None:h=v
    w.set_margin_top(v);w.set_margin_bottom(v);w.set_margin_start(h);w.set_margin_end(h)
    return w
def box(v=False,space=0):
    return G.Box(orientation=G.Orientation.VERTICAL if v else G.Orientation.HORIZONTAL,spacing=space)
def row(space=0):return box(False,space)
def col(space=0):return box(True,space)
def put(b,w,expand=False):
    b.pack_start(w,expand,True,0)
    return w
def txt(s,k='',align=0):
    w=G.Label(label=s,xalign=align)
    return css(w,k) if k else w
def clipped(s,k=''):
    w=txt(s,k);w.set_ellipsize(Pango.EllipsizeMode.END);w.set_max_width_chars(32)
    return w
def btn(s,cb,*styles,icon=None,tip=None):
    w=G.Button()
    if s:w.set_label(s)
    if icon:
        w.set_image(G.Image.new_from_icon_name(icon,G.IconSize.BUTTON))
        w.set_always_show_image(True)
    w.connect('clicked',lambda *_:cb())
    if tip:w.set_tooltip_text(tip)
    return css(w,*styles)
def sep():return G.Separator(orientation=G.Orientation.HORIZONTAL)
def combo(opts,idx):
    w=G.ComboBoxText()
    for s in opts:w.append_text(s)
    w.set_active(idx)
    return w
def segment(options,idx,cb,primary=False):
    b=css(row(3),'tabbar')
    if primary:css(b,'tabs')
    b.set_homogeneous(True)
    def setsel(n):
        for i,w in enumerate(b.get_children()):flag(w,'selected',i==n)
    for i,s in enumerate(options):
        put(b,btn(s,lambda i=i:(setsel(i),cb(i))),True)
    setsel(idx)
    b.select_index=setsel
    return b
def scrolled(child):
    w=G.ScrolledWindow()
    w.set_policy(G.PolicyType.NEVER,G.PolicyType.AUTOMATIC)
    w.add(child);return w

class Studio(G.ApplicationWindow,Effects):
    def __init__(self,app,profiles):
        super().__init__(application=app,title='Zeroplus Studio')
        self.set_default_size(1160,788)
        self.set_position(G.WindowPosition.CENTER)
        self.set_icon_from_file(str(HOME/'studio.png'))
        self.store=profiles
        self.busy=False
        self.ready=False
        self.active=None
        self.initialized=False
        self.ef_tab=0
        self.test_seq=0
        self.tab=3 if "--effects" in sys.argv else 0
        self.updating=False
        self.online=None
        self.badge_state=None
        self.sel=self.store.active if self.store.active in self.store.saved else next(iter(self.store.saved))
        self.values=bytearray(self.store.saved[self.sel])
        self.pad=Pad(self.refresh)
        head=G.HeaderBar(show_close_button=True)
        self.set_titlebar(head)
        logo=G.Image.new_from_file(str(HOME/'studio.png'))
        logo.set_from_pixbuf(logo.get_pixbuf().scale_simple(32,32,2))
        head.pack_start(logo);head.pack_start(txt('Zeroplus Studio','brand'))
        self.connected=txt(tr('Connexion…'),'muted');self.connected.set_valign(G.Align.CENTER);head.pack_end(self.connected)
        body=pad(col(18),18,22);self.add(body)
        self.top=put(body,row(10))
        put(self.top,txt(tr('PROFIL'),'kicker'))
        self.choose=put(self.top,G.ComboBoxText());self.choose.set_size_request(205,-1)
        self.choose.get_cells()[0].set_property('ellipsize',Pango.EllipsizeMode.END)
        self.choose.get_cells()[0].set_property('max-width-chars',21)
        self.choose.connect('changed',self.change_profile)
        put(self.top,btn(tr('Nouveau'),self.create,'mini',icon='list-add-symbolic',tip=tr('Créer une copie de ces réglages')))
        menu=put(self.top,css(G.MenuButton(),'mini'))
        menu.set_image(G.Image.new_from_icon_name('view-more-symbolic',G.IconSize.BUTTON))
        menu.set_tooltip_text(tr('Gérer ce profil'))
        popup=G.Popover.new(menu);menu.set_popover(popup)
        options=pad(col(3),6);popup.add(options)
        for word,fn in [(tr('Renommer'),self.rename),(tr('Dupliquer'),self.create),(tr('Supprimer'),self.delete)]:
            put(options,btn(word,lambda fn=fn:(popup.popdown(),fn()),'quiet','danger' if fn==self.delete else 'normal'))
        put(options,sep())
        put(options,txt(tr('Langue'),'muted'))
        lang=put(options,G.ComboBoxText())
        for key,label in languages.LANGS.items():lang.append(key,label)
        lang.set_active_id(languages.code)
        lang.connect('changed',self.set_language)
        options.show_all()
        put(self.top,row(),True)
        self.working=put(self.top,clipped(tr('Lecture du profil actif…'),'muted'))
        put(self.top,btn('',self.help,'mini','quiet',icon='help-about-symbolic',tip=tr('Aide et fonctionnement')))
        main=put(body,row(18),True)
        self.left=put(main,css(col(),'card','live'),True)
        self.left.set_size_request(460,442)
        self.build_live()
        self.right=put(main,css(col(),'card'))
        self.right.set_size_request(466,-1)
        controls=put(self.right,pad(col(14),16),True)
        self.tabs=put(controls,segment([tr('Gâchettes'),tr('Sticks'),tr('Boutons'),tr('Effets')],self.tab,self.switch,True))
        self.editor=put(controls,col(),True)
        self.bottom=put(body,row(10))
        self.note=put(self.bottom,clipped('','muted'),True)
        self.reset=put(self.bottom,btn(tr('Annuler'),self.discard,'quiet',icon='edit-undo-symbolic',tip=tr('Reprendre les valeurs enregistrées')))
        self.savebtn=put(self.bottom,btn(tr('Enregistrer'),self.save,icon='document-save-symbolic'))
        self.applybtn=put(self.bottom,btn(tr('Appliquer'),self.apply,'primary',icon='object-select-symbolic',tip=tr('Enregistrer et appliquer à tout Linux')))
        self.connect('delete-event',self.close_check)
        self.connect('key-press-event',self.keypress)
        self.relist();self.rebuild();self.status()
        self.show_all()
        self.sync()
        GLib.timeout_add(33,self.animate)
        GLib.timeout_add_seconds(1,self.radio_badge)

    def build_live(self):
        top=put(self.left,pad(row(10),18,22))
        put(top,txt(tr('Test en direct'),'section'),True)
        put(top,txt('Steelplay  ·  JVAMUL00153','muted'))
        bars=put(self.left,pad(row(34),0,24))
        bars.set_homogeneous(True)
        self.gauges=[]
        for which in ['L2','R2']:
            b=put(bars,col(8),True);h=put(b,row())
            put(h,txt(which,'b'),True);val=put(h,txt('0 %','num'))
            bar=put(b,G.ProgressBar());self.gauges.append((bar,val))
        self.canvas=put(self.left,G.DrawingArea(),True)
        self.canvas.set_size_request(380,232)
        self.canvas.connect('draw',self.draw_pad)
        self.canvas.add_events(Gdk.EventMask.BUTTON_PRESS_MASK|Gdk.EventMask.POINTER_MOTION_MASK)
        self.canvas.connect('button-press-event',self.click_pad)
        self.canvas.set_has_tooltip(True);self.canvas.connect('query-tooltip',self.tip)
        self.current=put(self.left,clipped(tr('Cliquez sur un bouton du dessin pour le réaffecter.'),'muted'))
        self.current.set_max_width_chars(65);self.current.set_xalign(.5);self.current.set_margin_bottom(14)
        put(self.left,sep())
        parts=put(self.left,pad(row(15),13,22));parts.set_homogeneous(True)
        self.coords=[]
        for label in (tr('Stick gauche'),tr('Stick droit')):
            b=put(parts,col(5),True);put(b,txt(label,'muted',.5));self.coords.append(put(b,txt('X   0 %      Y   0 %','b',.5)))
    def check_ready(self):
        if not self.busy:
            def worker():
                try: connected,active=exchange()
                except OSError:connected,active=False,None
                def done():
                    if not self.busy:
                        self.ready,self.active=connected,active
                        self.status()
                    return False
                GLib.idle_add(done)
            threading.Thread(target=worker,daemon=True).start()
        return False

    def draw_pad(self,w,c):
        artwork.draw(c,w.get_allocated_width(),w.get_allocated_height(),self.pad.axes,self.pad.down,self.led_hex())
    def target(self,w,x,y):
        return artwork.hit(w.get_allocated_width(),w.get_allocated_height(),x,y)
    def tip(self,w,x,y,key,t):
        i=self.target(w,x,y)
        if i is None:return False
        t.set_text(f'{BUTTONS[i]}  →  {BUTTONS[self.values[14+i]]}');return True
    def click_pad(self,w,event):
        i=self.target(w,event.x,event.y)
        if i is not None and not self.busy:
            self.switch(2)
            def focus():
                if self.tab==2:
                    for k,r in enumerate(self.maprows):flag(r,'focused',k==i)
                    self.combos[i].grab_focus()
                    a=self.scroll.get_vadjustment()
                    a.set_value(self.maprows[i].get_allocation().y-a.get_page_size()/3)
                return False
            GLib.idle_add(focus)
    def radio_badge(self):
        p=self.pad
        state=(p.message,p.node,p.recent())
        if self.badge_state!=state:
            self.badge_state=state
            self.effect_link()
            recent=state[2]
            self.connected.set_text(tr('●  Manette active') if recent else '○  '+p.message)
            flag(self.connected,'livebadge',recent)
            flag(self.connected,'warn',not recent)
            self.connected.set_tooltip_text(
                (tr('Commande reçue dans les 30 dernières secondes.') if recent else
                 tr('Vérifiez la liaison avec Croix. Mode PC avec Options + Home.'))+
                '\n'+tr('Récepteur USB')+' 0c12:0e19  •  '+p.node)
        return True

    def refresh(self):
        p=self.pad
        online=bool(p.file)
        if self.online!=online:
            self.online=online
            if self.initialized:GLib.timeout_add(850,self.check_ready)
        self.radio_badge()
        for i,(bar,n) in enumerate(self.gauges):
            x=p.axes[4+i]/255
            bar.set_fraction(x);n.set_text(f'{x:.0%}'.replace('%',' %'))
        def num(x):return round((x-127.5)/127.5*100)
        for i,w in enumerate(self.coords):
            x,y=p.axes[2*i:2*i+2]
            w.set_text(f'X   {num(x)} %       Y   {num(y)} %' if online else '—')
        s='  ·  '.join(BUTTONS[i] for i in sorted(p.down))
        self.current.set_text(s or (tr('Cliquez sur un bouton du dessin pour le réaffecter.') if online else tr('Branchez le récepteur USB pour tester la manette.')))
        flag(self.current,'num',bool(s))
        self.canvas.queue_draw()

    def switch(self,n):
        self.tab=n
        self.tabs.select_index(n)
        self.rebuild()
    def rebuild(self):
        for w in self.editor.get_children():w.destroy()
        content=col(12)
        self.scroll=put(self.editor,scrolled(content),True)
        self.canvas.queue_draw()
        if self.tab==3:self.effect_panel(content)
        elif self.tab==2:
            put(content,txt(tr('Échanger deux boutons'),'section'))
            put(content,txt(tr('Choisir une destination échange les deux commandes.'),'muted'))
            self.maprows=[];self.combos=[]
            for n,s in enumerate(BUTTONS):
                b=put(content,css(row(12),'maprow'))
                self.maprows.append(b)
                if n<4:
                    glyph=put(b,txt('','b'))
                    ink=('#ff8fc8','#7ec2ff','#ff808c','#6cebd2')[n]
                    face=('□','×','○','△')[n]
                    glyph.set_markup(f'<span font="DejaVu Sans Bold 14" foreground="{ink}">{face}</span>')
                put(b,txt(s,'b'),True)
                put(b,txt('→','muted'))
                w=put(b,combo(BUTTONS,self.values[14+n]));w.set_size_request(162,-1)
                w.connect('changed',self.move_button,n)
                self.combos.append(w)
            put(content,btn(tr("Rétablir l’ordre des boutons"),self.default_buttons,'quiet'))
        else:
            for n in range(2):
                block=put(content,css(col(),'nested'))
                b=put(block,pad(col(11),14,15))
                h=put(b,row(9))
                tag=('L2','R2')[n] if self.tab==0 else ('L','R')[n]
                put(h,txt(tag,'chip'))
                put(h,txt(((tr('Gâchette gauche'),tr('Gâchette droite')) if not self.tab else (tr('Stick gauche'),tr('Stick droit')))[n],'b'),True)
                put(h,btn('',lambda n=n:self.default_side(n),'mini','quiet',icon='edit-undo-symbolic',tip=tr('Rétablir les valeurs par défaut de ce côté')))
                if self.tab==0:
                    i=n*3
                    put(b,segment([tr('Instantané'),tr('Progressif')],1-self.values[i],lambda x,i=i:self.mode(i,1-x)))
                    self.slider(b,tr('Seuil de départ'),i+1,0,99)
                    if self.values[i]==0:self.slider(b,tr('Pleine puissance à'),i+2,1,100)
                    else:put(b,txt(tr('100 % dès que le seuil est franchi.'),'muted'))
                else:
                    i=6+n*4
                    self.slider(b,tr('Zone morte'),i,0,50)
                    self.slider(b,tr('Sensibilité'),i+1,25,200)
                    checks=put(b,row(22))
                    for j,key in enumerate(('X','Y')):
                        w=put(checks,G.CheckButton(label=tr('Inverser ')+key))
                        w.set_active(bool(self.values[i+2+j]))
                        w.connect('toggled',lambda w,i=i+2+j:self.change(i,int(w.get_active())))
            put(content,btn(tr('Copier les réglages gauche → droite'),self.mirror,'quiet'))
        self.editor.show_all()

    def move_button(self,w,n):
        if self.updating or w.get_active()<0:return
        target=w.get_active()
        swap(self.values,n,target)
        self.updating=True
        for num,c in enumerate(self.combos):
            c.set_active(self.values[14+num])
        self.updating=False
        self.status()

    def default_buttons(self):
        self.values[14:32]=FPS[14:32]
        self.rebuild();self.status()
    def default_side(self,n):
        i,size=(3*n,3) if not self.tab else (6+4*n,4)
        self.values[i:i+size]=FPS[i:i+size]
        self.rebuild();self.status()
    def mirror(self):
        i,size=(0,3) if not self.tab else (6,4)
        self.values[i+size:i+2*size]=self.values[i:i+size]
        self.rebuild();self.status()
    def change(self,i,value):
        self.values[i]=value;self.status();self.canvas.queue_draw()
    def mode(self,i,value):
        if value!=self.values[i]:
            self.change(i,value)
            self.rebuild()
    def slider(self,b,name,i,lo,hi):
        part=put(b,col(3));h=put(part,row())
        put(h,txt(name,'muted'),True);val=put(h,txt(f'{self.values[i]} %','num'))
        w=put(part,G.Scale.new_with_range(G.Orientation.HORIZONTAL,lo,hi,1))
        w.set_draw_value(False);w.set_digits(0);w.set_value(self.values[i])
        w.get_accessible().set_name(name)
        def adjust(w):
            target=round(w.get_value())
            if i in (1,4):
                if self.values[i-1]: self.values[i+1]=100
                target=min(target,self.values[i+1]-1)
            if i in (2,5):target=max(target,self.values[i-1]+1)
            if target!=round(w.get_value()):w.set_value(target)
            self.change(i,target);val.set_text(f'{target} %')
        w.connect('value-changed',adjust)

    def dirty(self):
        return self.values!=self.store.saved[self.sel]
    def relist(self):
        self.updating=True
        self.choose.remove_all()
        for name in self.store.saved:self.choose.append_text(name)
        self.choose.set_active(list(self.store.saved).index(self.sel))
        self.updating=False
    def status(self):
        dirty=self.dirty()
        self.reset.set_sensitive(dirty)
        self.savebtn.set_sensitive(dirty)
        self.applybtn.set_sensitive(not self.busy)
        self.top.set_sensitive(not self.busy);self.right.set_sensitive(not self.busy)
        working=self.store.name_for(self.active) if self.active is not None else None
        self.working.set_text(tr('●   Profil actif   ·   ')+(working or tr('Personnalisé')) if self.active is not None else tr('Service indisponible'))
        flag(self.working,'ok',self.active is not None)
        flag(self.working,'warn',self.active is None)
        if self.busy:msg=tr('Communication avec la manette…')
        elif dirty:msg=tr('Modifications en attente. Appliquer les enregistre aussi.')
        elif not self.ready and self.online and self.active is not None:msg=tr('Module indisponible. Rebranchez la manette.')
        elif self.active==self.values:msg=tr('Profil actif sous Linux.') if self.ready else tr('Profil prêt pour la prochaine connexion USB.')
        elif self.active is None:msg=tr('Service indisponible. Cliquez sur Appliquer pour réessayer.')
        else:msg=tr('Profil enregistré. Cliquez sur Appliquer pour l’activer.')
        self.note.set_max_width_chars(65);self.note.set_text(msg)
        self.note.set_tooltip_text(msg)

    def confirm(self,text,action):
        dlg=G.MessageDialog(transient_for=self,modal=True,message_type=G.MessageType.QUESTION,buttons=G.ButtonsType.NONE,text=text)
        dlg.add_button(tr('Annuler'),G.ResponseType.CANCEL);dlg.add_button(action,G.ResponseType.OK)
        ret=dlg.run();dlg.destroy()
        return ret==G.ResponseType.OK
    def alert(self,title,details):
        dlg=G.MessageDialog(transient_for=self,modal=True,message_type=G.MessageType.INFO,buttons=G.ButtonsType.CLOSE,text=title)
        dlg.format_secondary_text(details)
        dlg.run();dlg.destroy()
    def abandon(self):
        return not self.dirty() or self.confirm(tr('Abandonner les modifications non enregistrées ?'),tr('Abandonner'))
    def close_check(self,*_):
        return self.busy or not self.abandon()
    def keypress(self,w,event):
        if event.state & Gdk.ModifierType.CONTROL_MASK and not self.busy:
            if event.keyval==Gdk.KEY_s:self.save();return True
            if event.keyval==Gdk.KEY_Return:self.apply();return True
            if event.keyval==Gdk.KEY_n:self.create();return True
        return False

    def change_profile(self,w):
        if self.updating:return
        n=w.get_active_text()
        if n and n!=self.sel:
            if self.abandon():self.sel=n;self.discard()
            else:self.relist()

    def discard(self):
        self.values=bytearray(self.store.saved[self.sel]);self.rebuild();self.status()

    def ask_name(self,rename=False):
        dlg=G.Dialog(title=tr('Renommer le profil') if rename else tr('Nouveau profil'),transient_for=self,modal=True)
        dlg.add_button(tr('Annuler'),G.ResponseType.CANCEL)
        ok=dlg.add_button(tr('Renommer') if rename else tr('Créer'),G.ResponseType.OK)
        dlg.set_default_response(G.ResponseType.OK)
        b=pad(col(10),18);dlg.get_content_area().add(b)
        put(b,txt(tr('Nom du profil'),'b'))
        field=put(b,G.Entry(max_length=32,width_chars=36,activates_default=True));field.set_placeholder_text(tr('Ex. Aventure'))
        hint=put(b,txt('','muted'))
        def update(*_):
            name=field.get_text().strip()
            exists=any(n.casefold()==name.casefold() for n in self.store.saved if not rename or n!=self.sel)
            ok.set_sensitive(bool(name) and not exists)
            hint.set_text(tr('Ce nom existe déjà.') if exists else (tr('Le nom sera modifié.') if rename else tr('Ce profil reprend les réglages affichés.')))
        field.connect('changed',update);field.set_text(self.sel if rename else '')
        update();dlg.show_all();field.grab_focus()
        x=dlg.run();name=field.get_text().strip();dlg.destroy()
        return name if x==G.ResponseType.OK and name else None

    def persist(self):
        try:self.store.write();return True
        except OSError as e:self.alert(tr("Échec de l’enregistrement"),str(e));return False
    def create(self):
        name=self.ask_name()
        if name:
            self.store.saved[name]=bytes(self.values)
            if not self.persist():del self.store.saved[name];return
            self.sel=name;self.relist();self.discard()
    def rename(self):
        name=self.ask_name(True)
        if name and name!=self.sel:
            old,act=self.store.saved,self.store.active
            self.store.saved={name if k==self.sel else k:v for k,v in old.items()}
            if act==self.sel:self.store.active=name
            if not self.persist():self.store.saved=old;self.store.active=act;return
            self.sel=name;self.relist();self.status()
    def delete(self):
        if len(self.store.saved)<2 or self.store.name_for(self.active)==self.sel:
            self.alert(tr('Profil conservé'),tr('Activez un autre profil avant de supprimer celui-ci.'));return
        if self.confirm(tr('Supprimer ce profil et ses modifications ?')+'\n'+self.sel,tr('Supprimer')):
            old=self.store.saved.copy()
            del self.store.saved[self.sel]
            if not self.persist():self.store.saved=old;return
            self.sel=next(iter(self.store.saved));self.relist();self.discard()
    def save(self):
        old=self.store.saved[self.sel]
        self.store.saved[self.sel]=bytes(self.values)
        if not self.persist():self.store.saved[self.sel]=old;return False
        self.status();return True
    def apply(self):
        if not self.busy and self.save():self.sync(bytes(self.values))
    def sync(self,p=None):
        self.test_seq+=1
        self.busy=True;self.status()
        def worker():
            try:result=exchange(p)
            except (OSError,ValueError) as e:result=str(e)
            GLib.idle_add(self.synced,p,result)
        threading.Thread(target=worker,daemon=True).start()
    def synced(self,p,result):
        self.busy=False
        if isinstance(result,str):
            self.active=None;self.ready=False;self.status()
            if p is not None:self.alert(tr("Le profil n’a pas pu être appliqué"),tr(result))
            return False
        self.ready,self.active=result
        if p is None:
            current=self.store.name_for(self.active)
            if not current:
                current=tr('Manette')
                while current in self.store.saved:current+=' +'
                self.store.saved[current]=self.active
            self.sel=current;self.relist();self.discard()
        self.store.active=self.sel;self.persist();self.status()
        if p is not None and self.ready:self.note.set_text(tr('✓  Profil appliqué sous Linux.'))
        self.initialized=True
        return False

    def help(self):
        self.alert(tr('Guide rapide'),'\n\n'.join((
            tr('Options + Home active le mode PC. Appuyez sur Croix pour vérifier la liaison.'),
            tr('Cliquez sur le dessin pour échanger deux boutons. Le mode instantané donne 100 % dès le seuil franchi.'),
            tr('Ctrl+S enregistre. Ctrl+Entrée applique le profil dans Linux, même après fermeture.'))))

    def set_language(self,widget):
        language=widget.get_active_id()
        if language:
            try:languages.choose(language)
            except OSError as exc:self.alert(tr('Échec de l’enregistrement'),str(exc));return
            self.alert(tr('Langue'),tr('Relancez Zeroplus Studio pour changer de langue.'))

class App(G.Application):
    def __init__(self):
        super().__init__(application_id='fr.zeroplus.Studio',flags=Gio.ApplicationFlags.FLAGS_NONE)
    def do_activate(self):
        if self.get_windows():
            self.get_windows()[0].present()
            return
        install_css()
        try: profiles=Profiles()
        except (ValueError,TypeError,KeyError,OSError) as exc:
            dlg=G.MessageDialog(message_type=G.MessageType.ERROR,buttons=G.ButtonsType.CLOSE,text=tr("Impossible de lire les profils."))
            dlg.format_secondary_text(tr(str(exc)));dlg.run();dlg.destroy();return
        Studio(self,profiles).present()
def install_css():
    provider=G.CssProvider()
    provider.load_from_path(str(HOME/'style.css'))
    G.StyleContext.add_provider_for_screen(Gdk.Screen.get_default(),provider,G.STYLE_PROVIDER_PRIORITY_APPLICATION)
if __name__=='__main__':
    GLib.set_application_name('Zeroplus Studio')
    sys.modules['studio']=sys.modules[__name__]
    sys.exit(App().run([x for x in sys.argv if x!='--effects']))
