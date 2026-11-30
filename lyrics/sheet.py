import os, sys, skia
sys.path.insert(0, os.path.dirname(__file__))
from lou import draw_lou, P, MOODS
FONTS = os.path.join(os.path.dirname(__file__), "..", "assets", "fonts")
TF = skia.Typeface.MakeFromFile(os.path.join(FONTS, "Inter-ExtraBold.otf"))
OUT = sys.argv[1]

def bg(c, w, h, top, bot):
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 0), (0, h)], [skia.Color(*top), skia.Color(*bot)]))
    c.drawRect(skia.Rect(0, 0, w, h), p)

def text(c, s, x, y, size, rgb, center=True):
    f = skia.Font(TF, size); w = f.measureText(s)
    c.drawString(s, x - w / 2 if center else x, y, f, P(rgb))

# planche perso
W, H = 2400, 1300
surf = skia.Surface(W, H); c = surf.getCanvas()
bg(c, W, H, (58, 40, 96), (24, 20, 48))
text(c, "LOU", W / 2, 120, 96, (255, 211, 64))
text(c, "le casque change de couleur selon l'émotion de la chanson", W / 2, 185, 40, (235, 230, 255))
poses = [("neutral", "down", "calm", "CALME"), ("sing", "open", "joy", "CHANTE"), ("love", "heart", "love", "AMOUREUX"),
         ("sad", "down", "sad", "TRISTE"), ("happy", "wave", "joy", "HEUREUX")]
for i, (f, a, m, lab) in enumerate(poses):
    x = 260 + i * 470
    c.drawOval(skia.Rect(x - 170, 1080, x + 170, 1130), P((0, 0, 0), 0.2))
    draw_lou(c, x, 1110, 1.12, face=f, arms=a, mood=m, t=0.8)
    text(c, lab, x, 1230, 44, MOODS[m])
surf.makeImageSnapshot().save(OUT + "_planche.png")

# aperçu d'une image de lyric video
W, H = 1080, 1920
surf = skia.Surface(W, H); c = surf.getCanvas()
bg(c, W, H, (40, 30, 80), (230, 120, 110))
c.drawCircle(780, 760, 150, P((255, 214, 150)))
c.drawCircle(780, 760, 220, P((255, 200, 140), 0.25, blur=40))
import random; r = random.Random(3)
for i in range(14):
    bx = i * 80 - 20; bh = r.randint(250, 620)
    c.drawRect(skia.Rect(bx, 1420 - bh, bx + 76, 1420), P((60, 40, 90)))
    for wy in range(1420 - bh + 30, 1400, 60):
        for wx in (bx + 14, bx + 44):
            if r.random() < 0.45: c.drawRect(skia.Rect(wx, wy, wx + 18, wy + 26), P((255, 210, 120), 0.9))
c.drawRect(skia.Rect(0, 1420, W, H), P((36, 26, 60)))
f = skia.Font(TF, 92)
def line(words, y):
    tot = sum(f.measureText(w + " ") for w, _ in words); x = (W - tot) / 2
    for w, rgb in words:
        c.drawString(w, x + 3, y + 5, f, P((0, 0, 0), 0.35)); c.drawString(w, x, y, f, P(rgb)); x += f.measureText(w + " ")
line([("I", (255, 255, 255)), ("WAIT", (255, 255, 255)), ("FOR", (255, 255, 255))], 300)
line([("YOU", (255, 211, 64)), ("TONIGHT", (255, 255, 255, ))], 405)
draw_lou(c, 540, 1700, 1.35, face="sing", arms="open", mood="love", t=1.1)
surf.makeImageSnapshot().save(OUT + "_apercu.png")
