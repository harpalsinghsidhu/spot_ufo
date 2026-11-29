# SPOT THE UFO - touch-only landscape Kivy game for Android.
# Find the one real UFO in a random sky. Wrong tap or timeout = lose a life.
import math, random
from kivy.app import App
from kivy.clock import Clock
from kivy.graphics import Color, Rectangle, Line, PushMatrix, PopMatrix, Scale
from kivy.uix.button import Button 
from kivy.uix.label import Label 
from kivy.uix.screenmanager import ScreenManager, Screen, FadeTransition
from kivy.uix.widget import Widget
from scene import Scene, H


class Banner(Label):
    """Label with a dark box behind it (shown only when it has text)."""
    def __init__(self, **kw):
        super(Banner, self).__init__(**kw)
        with self.canvas.before:
            self.col = Color(0, 0, 0, 0)
            self.rect = Rectangle()
        self.bind(pos=self.upd, size=self.upd, text=self.upd)
        
    def upd(self, *a):
        self.rect.pos, self.rect.size = self.pos, self.size
        self.col.a = .65 if self.text else 0
        
        
class GameWidget(Widget):
    def __init__(self, **kw):
        super(GameWidget, self).__init__(**kw)
        self.s, self.W, self.running, self._ev = 1.0, 1280.0, False, None
        self.l_hud = Label(bold=True, halign='left', valign='middle')
        self.l_time = Label(bold=True, halign='right', valign='middle')
        self.l_msg = Banner(bold=True, halign='center', valign='middle')
        for l in (self.l_hud, self.l_time, self.l_msg):
            l.size_hint = (None, None)
            self.add_widget(l)
        self.best = 0
        self.bind(size=self.resize)
        self.reset()
        
    def resize(self, *a):
        s = self.s = max(self.height, 1) / H
        self.W = max(self.width, 1) / s
        for l, x, y, w, h, fs in ((self.l_hud, 14, H - 46, self.W * .7, 44, 20), 
                                  (self.l_time, self.W - 214, H - 46, 200, 44, 22),
                                  (self.l_msg, self.W / 2 - 380, H / 2 - 130, 760, 260, 30)):
            l.pos, l.size, l.font_size = (x * s, y * s), (w * s, h * s), fs * s
            l.text_size = l.size
        if self.running:
            self.new_round()
            
    def reset(self):
        self.level, self.score, self.lives, self.wait = 1, 0, 3, 0.0
        self.state, self.flash, self.misses, self.t, self.tmax, self.t_left = 'play', [], 0, 0.0, 30.0, 30.0
        self.sc = None
        
    def start(self):
        self.reset()
        self.new_round()
        self.running = True
        if not self._ev:
            self._ev = Clock.schedule_interval(self.update, 1 / 30.0)
            
    def stop(self):
        self.running = False
        if self._ev:
            self._ev.cancel()
            self._ev = None
            
    def new_round(self):
        self.sc = Scene(self.level, self.W, random.Random())
        self.tmax = self.t_left = max(8.0, 32 - self.level * 1.6)
        self.misses, self.state, self.flash = 0, 'play', []
        self.l_msg.text = ''
        cv = self.canvas.before 
        cv.clear()
        with cv:
            PushMatrix()
            Scale(self.s, self.s, 1)
            self.sc.draw()
            Color(0, 0, 0, .5)
            Rectangle(pos=(0, H - 48), size=(self.W, 48))
            PopMatrix()
            
    def lose_life(self, why):
        self.lives -= 1
        if self.lives <= 0:
            self.state, self.wait = 'over', .8
            self.best = max(self.best, self.score)
            self.l_msg.text = "GAME OVER\n%s\n\nLevel %d    Score %d    Best %d\n\ntap to play again" % (
                why, self.level, self.score, self.best)
        elif why == 'timeout':
            self.state, self.wait = 'timeout', .8
            self.l_msg.text = "TIME'S UP\nIt got away. -1 life\n\ntap for a new sky"
            
    def on_touch_down(self, touch):
        ux, uy = touch.x / self.s, touch.y / self.s
        if self.wait > 0 or not self.sc:
            return True
        if self.state == 'play':
            if math.hypot(ux - self.sc.x, uy - self.sc.y) <= max(self.sc.size * .9, 32):
                bonus = 100 + int(self.t_left * 10) + self.level * 20
                self.score += bonus
                self.state, self.wait = 'found', .8
                self.l_msg.text = "UFO SPOTTED!\n+%d points\n\ntap for level %d" % (bonus, self.level + 1)
            else:
                self.misses += 1
                self.flash.append([ux, uy, .7])
                self.lose_life('Wrong tap!')
                if self.state == 'over':
                    self.l_msg.text = self.l_msg.text.replace('GAME OVER\nWrong tap!', 'GAME OVER\nThat was not the UFO.')
        elif self.state == 'found':
            self.level += 1
            self.new_round()
        elif self.state == 'timeout':
            self.new_round()
        elif self.state == 'over':
            self.start()
        return True
        
    def update(self, dt):
        self.t += dt
        self.wait = max(0.0, self.wait - dt)
        if self.state == 'play':
            self.t_left -= dt
            if self.t_left <= 0:
                self.t_left = 0
                self.lose_life('timeout')
                if self.state == 'over':
                    self.l_msg.text = self.l_msg.text.replace('GAME OVER\ntimeout', 'GAME OVER\nTime ran out.')
        for f in self.flash:
            f[2] -= dt
        self.flash = [f for f in self.flash if f[2] > 0]
        hud = "LEVEL %d     SCORE %d     LIVES %d" % (self.level, self.score, self.lives)
        if self.l_hud.text != hud:
            self.l_hud.text = hud
        self.l_time.text = "TIME %d" % math.ceil(self.t_left)
        self.draw_dynamic()
        
    def draw_dynamic(self):
        sc, ca = self.sc, self.canvas.after 
        ca.clear()
        if not sc:
            return 
        with ca:
            PushMatrix()
            Scale(self.s, self.s, 1)
            Color(1, .3, .2, .9) if self.t_left < 5 else Color(.4, 1, .6, .9)
            Rectangle(pos=(0, 0), size=(self.W * self.t_left / self.tmax, 8))
            for x, y, a in self.flash:
                Color(1, .2, .2, min(1, a * 1.5))
                Line(circle=(x, y, 26), width=3)
                Line(points=[x - 14, y - 14, x + 14, y + 14], width=3)
                Line(points=[x - 14, y + 14, x + 14, y - 14], width=3)
            if self.state == 'play' and self.misses >= 2:      # hint after 2 misses
                Color(1, 1, .4, .5)
                Line(circle=(sc.x + sc.hint[0], sc.y + sc.hint[1], 150), width=2)
            elif self.state != 'play':
                Color(.4, 1, .5, .9)
                Line(circle=(sc.x, sc.y, max(sc.size * .9, 32) + 8 + 3 * math.sin(self.t * 6)), width=3)
            PopMatrix()
            
            
STORY = ("SKYWATCH\n\nStrange lights are reported over the hills every night. Among the birds, planes, "
         "balloons and satellites, ONE object is a real UFO.\n\nTAP the UFO to log the sighting.\n"
         "Wrong tap = lose a life.  Time runs out = lose a life.  3 lives.\n\n"
         "Every level the UFO gets smaller, fainter and better hidden.")
         
         
class MenuScreen(Screen):
    def __init__(self, **kw):
        super(MenuScreen, self).__init__(**kw)
        with self.canvas.before:
            Color(.02, .03, .08, 1)
            self.bg = Rectangle()
        self.bind(size=lambda *a: setattr(self.bg, 'size', self.size))
        body = Label(text=STORY, size_hint=(.8, .65), pos_hint={'center_x': .5, 'top': .95},
                     font_size='18sp', halign='center', valign='middle')
        body.bind(size=lambda i, v: setattr(i, 'text_size', v))
        btn = Button(text='START', size_hint=(.3, .16), pos_hint={'center_x': .5, 'y': .06}, font_size='22sp',
                     background_normal='', background_color=(.1, .6, .45, 1))
        btn.bind(on_release=lambda *a: setattr(self.manager, 'current', 'game'))
        self.add_widget(body)
        self.add_widget(btn)
        
        
class GameScreen(Screen):
    def __init__(self, **kw):
        super(GameScreen, self).__init__(**kw)
        self.game = GameWidget()
        self.add_widget(self.game)
        
    def on_enter(self, *a):
        self.game.start()
        
    def on_pre_leave(self, *a):
        self.game.stop()
        
        
class SpotUfoApp(App):
    title = 'Spot The UFO'
    
    def build(self):
        sm = ScreenManager(transition=FadeTransition(duration=.3))
        sm.add_widget(MenuScreen(name='menu'))
        sm.add_widget(GameScreen(name='game'))
        return sm
        
        
if __name__ == '__main__':
    SpotUfoApp().run()
    
    
