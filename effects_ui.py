from languages import tr
"""Presentation of per-profile light and haptic controls."""
import threading,time
import effects
from gi.repository import Gtk as G,Gdk,GLib
PALETTE=((tr('Rouge'),'#ff0000'),(tr('Jaune-vert'),'#ffff00'),(tr('Vert'),'#00ff00'),
         (tr('Bleu clair'),'#00ffff'),(tr('Violet'),'#ff00ff'),(tr('Blanc'),'#ffffff'))
DISPLAY={'#ffff00':'#d6f445','#ff00ff':'#bc70ff','#00ffff':'#55ddff'}
TRIALS=tuple((name,code[1:]) for name,code in PALETTE)

class Effects:
    def animate(self):
        if self.values[32] in (2,3) and self.get_mapped():self.canvas.queue_draw()
        return True
    def led_hex(self):
        if not self.values[32]:return '#bd93ff'
        code='#%02x%02x%02x'%effects.rgb(self.values[32:],time.monotonic())
        return code if self.values[32]==3 else DISPLAY.get(code,code)
    def effect_link(self):
        if self.tab!=3 or not hasattr(self,'link_hint'):return
        from studio import flag
        recent=self.pad.recent()
        message=(tr('Commande reçue • liaison active') if recent else
                 tr('Mode PC  ·  Options + Home, puis testez Croix.') if self.pad.file else
                 tr('Branchez le récepteur USB.'))
        self.link_hint.set_text(message)
        flag(self.link_hint,'ok',recent)
        flag(self.link_hint,'warn',not recent)
    def effect_panel(self,content):
        from studio import put,txt,btn,col,row,css,pad,segment,combo
        def titled(name):
            block=put(content,css(col(),'nested'))
            b=put(block,pad(col(11),13,14))
            put(b,txt(name,'b'))
            return b
        def slide(b,title,i,lo,hi,suffix=' %',factor=1):
            part=put(b,col(3));h=put(part,row())
            put(h,txt(title,'muted'),True)
            val=put(h,txt(str(self.values[i]*factor)+suffix,'num'))
            w=put(part,G.Scale.new_with_range(G.Orientation.HORIZONTAL,lo,hi,1))
            w.set_draw_value(False);w.set_digits(0);w.set_value(self.values[i])
            w.get_accessible().set_name(title)
            def adjust(w):
                x=round(w.get_value())
                val.set_text(str(x*factor)+suffix)
                self.change(i,x)
            w.connect('value-changed',adjust)
        def section(n):
            self.ef_tab=n;self.rebuild()
        put(content,segment(['LED',tr('Vibrations')],self.ef_tab,section))
        self.link_hint=put(content,txt('','muted'))
        self.effect_link()
        if self.ef_tab==0:
            b=titled(tr('Barre lumineuse'))
            mode=self.values[32]
            def cycle():
                if self.values[32]!=3 and self.values[37]==18:self.values[37]=5
                self.values[32]=3
                self.values[36]=100
                self.status()
                self.test_effect(b'C')
                GLib.idle_add(self.rebuild)
            rgb_button=put(b,btn('',cycle,'tone','chosen' if mode==3 else 'normal',tip=tr('Cycle RGB')))
            rgb_button.get_accessible().set_name(tr('Cycle RGB'))
            title=row(10)
            rgb_button.add(title)
            dots=put(title,G.DrawingArea())
            dots.set_size_request(87,23)
            def paint_cycle(w,c):
                import artwork
                for n,rgb in enumerate(effects.RGB_STEPS):
                    code='#%02x%02x%02x'%rgb
                    artwork.circle(c,7+14*n,w.get_allocated_height()/2,6)
                    artwork.fill(c,DISPLAY.get(code,code))
            dots.connect('draw',paint_cycle)
            put(title,txt(tr('Cycle RGB'),'b'),True)
            put(title,txt('✓' if mode==3 else tr('Tester'),'num'))
            if mode==3:
                slide(b,tr('Vitesse du cycle'),37,1,45,tr(' tours/min'))
            grid=put(b,G.Grid(column_spacing=9,row_spacing=9,column_homogeneous=True))
            def choose(code):
                self.values[32:37]=bytes([1])+bytes.fromhex(code[1:])+bytes([100])
                self.status()
                self.test_effect(b'C')
                GLib.idle_add(self.rebuild)
            for i,(label,code) in enumerate(PALETTE):
                active=mode==1 and code[1:]==self.values[33:36].hex()
                w=btn('',lambda x=code:choose(x),'tone',tip=label)
                w.get_accessible().set_name(label)
                if active:css(w,'chosen')
                inner=row(10);w.add(inner)
                dot=put(inner,G.DrawingArea())
                dot.set_size_request(22,28)
                def paint(w,c,x=code):
                    import artwork
                    artwork.circle(c,11,w.get_allocated_height()/2,9)
                    artwork.fill(c,DISPLAY.get(x,x))
                dot.connect('draw',paint)
                put(inner,txt(label,'b'),True)
                if active:put(inner,txt('✓','num'))
                grid.attach(w,i%2,i//2,1,1)
            h=put(b,row(6))
            def rest(m):
                self.change(32,m)
                if m==4:self.test_effect(b'C')
                GLib.idle_add(self.rebuild)
            for name,m in [(tr('Sans changement'),0),(tr('Éteindre'),4)]:
                put(h,btn(name,lambda x=m:rest(x),'chosen' if mode==m else 'quiet'),True)
            hint=(tr('Fondu sinusoïdal. Pour un effet plus lent, essayez 1 à 5 tours/min. Cliquez sur Cycle RGB pour tester.') if mode==3 else tr('Cliquez pour tester pendant 4 secondes. Appliquez le profil pour conserver le réglage.'))
            info=put(content,txt(hint,'muted'))
            info.set_line_wrap(True);info.set_max_width_chars(44)
            put(content,btn(tr('Essai libre des couleurs'),self.free_led,icon='media-playback-start-symbolic'))
        else:
            b=titled(tr('Vibrations'))
            slide(b,tr('Moteur gauche'),38,0,100)
            slide(b,tr('Moteur droit'),39,0,100)
            slide(b,tr('Durée à chaque appui'),40,5,80,' ms',10)
            h=put(b,row(5))
            for s,k in [(tr('Gauche'),b'L'),(tr('Droit'),b'R'),(tr('Les deux'),b'B'),(tr('Stop'),b'S')]:
                put(h,btn(s,lambda k=k:self.test_effect(k),'mini','danger' if k==b'S' else 'normal'),True)
            b=titled(tr('Vibrer à l’appui'))
            h=put(b,row(8))
            put(h,btn(self.key_title(),self.pick_keys),True)
            put(h,btn(tr('Effacer'),self.no_keys,'quiet'))
            put(b,txt(tr('Une impulsion par pression. Le maintien ne la répète pas.'),'muted'))
        advanced=put(content,G.Expander(label=tr('Réglages USB')))
        body=pad(col(8),8)
        advanced.add(body)
        method=put(body,combo(tuple(map(tr,effects.PROTOCOLS)),self.values[44]))
        method.connect('changed',lambda w:self.change(44,w.get_active()) if w.get_active()>=0 else None)
        put(body,txt(tr('Méthode commune aux moteurs et à la LED.'),'muted'))
    def key_title(self):
        from studio import BUTTONS
        mask=int.from_bytes(self.values[41:44],'little')
        names=[s for i,s in enumerate(BUTTONS) if mask&(1<<i)]
        if not names:return tr('Choisir les boutons')
        if len(names)<=2:return '  +  '.join(names)
        return str(len(names))+tr(' boutons sélectionnés')
    def no_keys(self):
        self.values[41:44]=bytes(3)
        self.rebuild();self.status()
    def pick_keys(self):
        from studio import put,pad,col,txt,BUTTONS,btn
        d=G.Dialog(title=tr('Vibrer à l’appui'),transient_for=self,modal=True)
        d.add_button(tr('Annuler'),G.ResponseType.CANCEL)
        d.add_button(tr('Valider'),G.ResponseType.OK)
        b=pad(col(14),20);d.get_content_area().add(b)
        put(b,txt(tr('Une impulsion par appui, après échange des boutons.'),'muted'))
        grid=put(b,G.Grid(column_spacing=22,row_spacing=14,column_homogeneous=True))
        mask=int.from_bytes(self.values[41:44],'little')
        checks=[]
        for i,s in enumerate(BUTTONS):
            w=G.CheckButton(label=s);w.set_active(bool(mask&(1<<i)))
            checks.append(w);grid.attach(w,i%3,i//3,1,1)
        put(b,btn(tr('Tout désélectionner'),lambda:[w.set_active(False) for w in checks],'quiet'))
        d.show_all()
        if d.run()==G.ResponseType.OK:
            bits=sum(1<<i for i,w in enumerate(checks) if w.get_active())
            self.values[41:44]=bits.to_bytes(3,'little')
            self.rebuild();self.status()
        d.destroy()
    def test_effect(self,op):
        p=bytearray(self.values[32:])
        if op in (b'L',b'R',b'B'):
            if not any(p[6:8] if op==b'B' else [p[6 if op==b'L' else 7]]):
                self.note.set_text(tr('Augmentez l’intensité du moteur pour le tester.'))
                return
            p[8]=max(65,p[8])
        self.test_seq+=1
        seq=self.test_seq
        def worker():
            sent=False
            try:
                effects.exchange_effect(op,p)
                if op==b'C' and p[0] in (1,4):
                    time.sleep(.35)
                    if self.test_seq!=seq:return
                    effects.exchange_effect(op,p)
                sent=True
                msg={b'C':tr('Test LED envoyé. Vérifiez la lumière sur la manette.'),b'S':tr('Arrêt envoyé.')}.get(op,tr('Test envoyé. Vérifiez la vibration sur la manette.'))
            except (OSError,ValueError) as e:
                msg=tr('Test impossible • ')+tr(str(e))
            def finish():
                if self.test_seq==seq:
                    result=msg
                    if sent and op!=b'S' and not self.pad.recent():
                        result=tr('Si la manette ne répond pas, essayez Options + Home.')
                    self.note.set_text(result);self.note.set_tooltip_text(result)
                return False
            GLib.idle_add(finish)
        threading.Thread(target=worker,daemon=True).start()

    def free_led(self):
        from studio import col,row,put,pad,txt,btn,flag
        self.test_seq+=1
        d=G.Dialog(title=tr('Essai libre des couleurs'),transient_for=self,modal=True,destroy_with_parent=True)
        b=pad(col(14),18)
        d.get_content_area().add(b)
        head=put(b,txt(tr('Choisissez une couleur à envoyer'),'section'))
        put(b,txt(tr('Cliquez sur une couleur pour la maintenir jusqu’au prochain choix.'),'muted'))
        grid=put(b,G.Grid(column_spacing=8,row_spacing=8,column_homogeneous=True))
        controls=[]
        note=put(b,txt(tr('Aucun changement enregistré pendant le test.'),'muted'))
        current=None
        def resend():
            if current is None:return True
            p=bytearray(effects.DEFAULT)
            p[:5]=bytes([1])+bytes.fromhex(TRIALS[current][1])+bytes([100])
            p[12]=self.values[44]
            try:
                effects.exchange_effect(b'C',p)
                note.set_text(tr('Aucun changement enregistré pendant le test.'))
            except OSError as e:note.set_text(tr(str(e)))
            return True
        def choose(i):
            nonlocal current
            current=i%len(TRIALS)
            name,code=TRIALS[current]
            head.set_text(name)
            for j,w in enumerate(controls):flag(w,'primary',j==current)
            use.set_sensitive(True)
            resend()
        for i,(name,code) in enumerate(TRIALS):
            w=btn(name,lambda i=i:choose(i))
            controls.append(w)
            grid.attach(w,i%3,i//3,1,1)
        h=put(b,row(8))
        put(h,btn(tr('Précédent'),lambda:choose((current if current is not None else 0)-1)),True)
        put(h,btn(tr('Suivant'),lambda:choose((current if current is not None else -1)+1)),True)
        d.add_button(tr('Fermer'),G.ResponseType.CANCEL)
        use=d.add_button(tr('Choisir cette couleur'),G.ResponseType.OK)
        use.set_sensitive(False)
        d.show_all()
        timer=GLib.timeout_add(1800,resend)
        try:
            if d.run()==G.ResponseType.OK and current is not None:
                self.values[32:37]=bytes([1])+bytes.fromhex(TRIALS[current][1])+bytes([100])
                self.status()
                self.rebuild()
        finally:
            GLib.source_remove(timer)
            d.destroy()
