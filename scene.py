# Scene generator: builds and draws a random sky picture with one hidden UFO.
# Every level the UFO gets smaller and fainter, and there are more decoys.
import math
from kivy.graphics import Color, Rectangle, Ellipse, Triangle, Line

H, GY = 720.0, 130.0
THEMES = {
    'night': dict(top=(.01, .02, .08), bot=(.09, .11, .26), hill=(.05, .07, .12), cloud=(.2, .23, .36)),
    'day': dict(top=(.25, .5, .85), bot=(.72, .87, .97), hill=(.22, .5, .26), cloud=(.97, .97, 1.0)),
    'dusk': dict(top=(.2, .1, .36), bot=(.96, .52, .3), hill=(.14, .09, .17), cloud=(.92, .62, .56)),
}
KINDS = ('bird', 'plane', 'balloon', 'satellite', 'blimp')


def mix(a, b, t):
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))
    
    
class Scene(object):
    def __init__(self, level, W, rng):
        self.level, self.W = level, W
        self.name = rng.choice(list(THEMES))
        self.t = THEMES[self.name]
        self.size = max(16.0, 78 - level * 6)                     # UFO width
        self.contrast = max(.2, 1 - level * .09)                  # how visible the UFO is
        self.x, self.y = rng.uniform(100, W - 100), rng.uniform(270, H - 100)
        base = (.42, .45, .52) if self.name == 'day' else (.7, .73, .8)
        self.color = mix(self.bg(self.y), base, self.contrast)
        self.stars = [(rng.uniform(0, W), rng.uniform(GY + 60, H), rng.choice((2, 3))) for _ in range(110)]
        self.clouds = [(rng.uniform(0, W), rng.uniform(260, H - 60), rng.uniform(150, 300), rng.uniform(40, 80))
                       for _ in range(3 + level // 2)]
        self.hills = [(sh, [(i * 210 - 100, GY + rng.uniform(.6, 1) * hb) for i in range(int(W // 210) + 3)])
                      for sh, hb in ((1.4, 130), (1.0, 90), (.7, 50))]
        self.trees = [(rng.uniform(0, W), rng.uniform(30, 55)) for _ in range(14)]
        self.decoys = [(rng.choice(KINDS), rng.uniform(40, W - 40), rng.uniform(250, H - 60),
                        max(self.size, 26) * rng.uniform(.8, 1.5)) for _ in range(min(26, 3 + level * 2))]
        self.cover = level >= 3                                # a cloud drifts over
        self.cx = rng.uniform(-.5, .5) * self.size 
        self.hint = (rng.uniform(-60, 60), rng.uniform(-60, 60))
        
    def bg(self, y):
        return mix(self.t['bot'], self.t['top'], min(1.0, max(0.0, (y - GY) / (H  - GY))))
        
    def draw(self):
        th, W = self.t, self.W
        for i in range(8):
            c = mix(th['bot'], th['top'], i / 7.0)
            Color(c[0], c[1], c[2], 1)
            Rectangle(pos=(0, GY + i * (H - GY) / 8), size=(W, (H - GY) / 8 + 1))
        if self.name != 'day':
            Color(1, 1, 1, .9 if self.name == 'night' else .3)
            for (x, y, s) in self.stars:
                Rectangle(pos=(x, y), size=(s, s))
        if self.name == 'night':
            Color(.95, .95, .85, 1)
            Ellipse(pos=(W * .8, H * .78), size=(64, 64))
            Color(.09, .11, .26, 1)
            Ellipse(pos=(W * .8 + 16, H * .78 + 6), size=(56, 56))
        for c in self.clouds:
            self.puff(c, .85)
        self.saucer(self.x, self.y, self.size, self.color)
        for (k, x, y, s) in self.decoys:
            self.decoy(k, x, y, s)
        hc = th['hill']
        for sh, pts in self.hills:
            Color(min(1, hc[0] * sh), min(1, hc[1] * sh), min(1, hc[2] * sh), 1)
            Rectangle(pos=(0, 0), size=(W, GY))
            for (x, h) in pts:
                Triangle(points=[x - 210, GY - 20, x + 210, GY - 20, x, h])
        Color(hc[0] * .5, hc[1] * .6, hc[2] * .5, 1)
        for (x, h) in self.trees:
            Triangle(points=[x - h * .3, 20, x + h * .3, 20, x, 20 + h])
        if self.cover:
            self.puff((self.x + self.cx, self.y, self.size * 3 + 60, self.size + 30), .6)
            
    def puff(self, c, a):
        x, y, w, h = c
        cc = self.t['cloud']
        Color(cc[0], cc[1], cc[2], a)
        Ellipse(pos=(x - w / 2, y - h / 2), size=(w, h))
        Ellipse(pos=(x - w * .3, y), size=(w * .5, h * .8))
        Ellipse(pos=(x + w * .05, y - h * .1), size=(w * .45, h * .8))
        
    def saucer(self, x, y, w, col):
        Color(col[0], col[1], col[2], 1)
        Ellipse(pos=(x - w / 2, y - w * .15), size=(w, w * .3))
        lc = mix(col, (1, 1, 1), .25)
        Color(lc[0], lc[1], lc[2], 1)
        Ellipse(pos=(x - w * .22, y), size=(w * .44, w * .3))
        if self.level < 5:
            Color(1, .9, .4, 1)
            for i in (-1, 0, 1):
                Ellipse(pos=(x + i * w * .25 - w * .04, y - w * .1), size=(w * .08, w * .08))
                
    def decoy(self, kind, x, y, s):
        dark = (.12, .12, .15) if self.name == 'day' else (.7, .72, .78)
        c = mix(self.bg(y), dark, min(1.0, self.contrast + .15))
        Color(c[0], c[1], c[2], 1)
        if kind == 'bird':
            Line(points=[x - s * .5, y + s * .15, x, y - s * .05, x + s * .5, y + s * .15], width=2)
        elif kind == 'plane':
            Rectangle(pos=(x - s * .5, y - s * .05), size=(s, s * .1))
            Triangle(points=[x - s * .1, y, x + s * .1, y, x - s * .25, y + s * .3])
        elif kind == 'balloon':
            Ellipse(pos=(x - s * .3, y), size=(s * .6, s * .75))
            Line(points=[x, y, x, y - s * .4], width=1)
        elif kind == 'satellite':
            Rectangle(pos=(x - s * .12, y - s * .12), size=(s * .24, s * .24))
            Rectangle(pos=(x - s * .55, y - s * .05), size=(s * .35, s * .1))
            Rectangle(pos=(x + s * .2, y - s * .05), size=(s * .35, s * .1))
        else:
            Ellipse(pos=(x - s * .6, y - s * .18), size=(s * 1.2, s * .36))
            Triangle(points=[x - s * .5, y, x - s * .75, y + s * .2, x - s * .75, y - s * .2])
            
            
