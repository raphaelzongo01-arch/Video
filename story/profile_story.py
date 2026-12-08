"""Photo de profil TikTok « histoires » : livre ouvert lumineux d'où sort une petite scène de nuit,
Krümel le furet qui regarde par-dessus. 1080×1080 + aperçu rond."""
import math, os, sys, random
import skia
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cast import P, rrect, draw_ferret

S = 1080
OUT = sys.argv[1]


def grad_r(c, cx, cy, r, cols):
    p = skia.Paint(Shader=skia.GradientShader.MakeRadial((cx, cy), r, [skia.Color(*k) for k in cols]))
    c.drawRect(skia.Rect(0, 0, S, S), p)


surf = skia.Surface(S, S); c = surf.getCanvas()
grad_r(c, S / 2, 620, 760, [(60, 44, 120), (22, 18, 54), (10, 8, 26)])
r = random.Random(5)
for i in range(70):
    x, y = r.uniform(0, S), r.uniform(0, 600)
    c.drawCircle(x, y, r.uniform(1.5, 4), P((255, 255, 255), r.uniform(0.3, 0.9)))
# étincelles autour du livre
for i in range(26):
    a = r.uniform(math.pi * 1.05, math.pi * 1.95); d = r.uniform(300, 470)
    x, y = S / 2 + math.cos(a) * d, 700 + math.sin(a) * d * 0.9
    c.drawCircle(x, y, r.uniform(3, 8), P((255, 220, 130), r.uniform(0.4, 0.9)))

# halo du livre
c.drawCircle(S / 2, 680, 380, P((255, 200, 110), 0.35, blur=90))

# scène « pop-up » qui sort du livre
c.save()
clip = skia.Path(); clip.addCircle(S / 2, 560, 300)
c.clipPath(clip, doAntiAlias=True)
p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, 260), (0, 760)], [skia.Color(40, 40, 110), skia.Color(240, 130, 110)]))
c.drawRect(skia.Rect(0, 0, S, S), p)
c.drawCircle(640, 420, 70, P((255, 240, 210)))
c.drawCircle(640, 420, 130, P((255, 240, 210), 0.25, blur=30))
mt = skia.Path(); mt.moveTo(200, 760)
for i, (x, y) in enumerate([(300, 560), (390, 640), (500, 500), (620, 620), (720, 540), (880, 760)]):
    mt.lineTo(x, y)
mt.close(); c.drawPath(mt, P((60, 40, 100)))
# petit train qui traverse
for k in range(4):
    x = 300 + k * 118
    col = (214, 46, 52) if k == 0 else (40, 52, 104)
    rrect(c, x, 650, x + 110, 712, 14, P(col))
    if k:
        for j in range(3):
            rrect(c, x + 12 + j * 32, 662, x + 34 + j * 32, 684, 5, P((255, 222, 150)))
c.drawCircle(296, 690, 8, P((255, 250, 210)))
c.drawRect(skia.Rect(0, 712, S, 760), P((30, 24, 56)))
c.restore()

# livre ouvert
cx, cy = S / 2, 760
for side in (-1, 1):  # couverture rouge sous les pages
    cv = skia.Path()
    cv.moveTo(cx, cy + 40)
    cv.cubicTo(cx + side * 120, cy - 10, cx + side * 310, cy + 20, cx + side * 425, cy + 40)
    cv.lineTo(cx + side * 425, cy + 170)
    cv.cubicTo(cx + side * 310, cy + 150, cx + side * 120, cy + 160, cx, cy + 196)
    cv.close()
    c.drawPath(cv, P((170, 40, 50)))
for side in (-1, 1):
    for k in range(4, -1, -1):  # tranches de pages
        pg = skia.Path()
        pg.moveTo(cx, cy + 20 + k * 6)
        pg.cubicTo(cx + side * 120, cy - 40 + k * 6, cx + side * 300, cy - 10 + k * 6, cx + side * 400, cy + 10 + k * 6)
        pg.lineTo(cx + side * 400, cy + 120 + k * 6)
        pg.cubicTo(cx + side * 300, cy + 100 + k * 6, cx + side * 120, cy + 110 + k * 6, cx, cy + 150 + k * 6)
        pg.close()
        c.drawPath(pg, P((250, 240, 220) if k == 0 else (220, 200, 170)))
    for j in range(4):  # lignes de texte
        y0 = cy + 30 + j * 22
        c.drawLine(cx + side * 60, y0 + 4, cx + side * (300 - j * 30), y0 - 2, P((200, 180, 150), stroke=6))
c.drawLine(cx, cy + 20, cx, cy + 170, P((180, 150, 120), stroke=4))

# Krümel qui regarde par-dessus le livre
c.save()
c.clipRect(skia.Rect(0, 0, S, cy + 60))
draw_ferret(c, 830, cy + 10, 1.25, "happy", 0.3)
c.restore()
for sx in (-1, 1):  # pattes posées sur la page
    c.drawOval(skia.Rect(830 + sx * 40 - 24, cy + 30, 830 + sx * 40 + 24, cy + 64), P((246, 230, 204)))

img = surf.makeImageSnapshot()
img.save(OUT + ".png")
# aperçu rond tel qu'affiché par TikTok
s2 = skia.Surface(S, S); c2 = s2.getCanvas(); c2.clear(skia.Color(255, 255, 255))
cl = skia.Path(); cl.addCircle(S / 2, S / 2, S / 2); c2.clipPath(cl, doAntiAlias=True); c2.drawImage(img, 0, 0)
s2.makeImageSnapshot().save(OUT + "_apercu_rond.png")
