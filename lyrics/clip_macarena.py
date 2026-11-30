"""Clip animé (sans audio) pour « Macarena » — Damso.
Le son s'ajoute ensuite dans TikTok / CapCut. Aucune parole à l'écran : seulement le titre
et des phrases originales qui résument chaque partie.

Les TIMINGS sont approximatifs : ajuster la colonne « durée » de SECTIONS pour caler
chaque partie sur le morceau, puis relancer :
    python3 clip_macarena.py ../out/clip_macarena.mp4
"""
import math, os, random, subprocess, sys, multiprocessing as mp
import skia
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lou import P, rrect, heart
from chars import draw_rapper, draw_her

W, H, FPS = 1080, 1920, 30
FONTS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets", "fonts")
TF = skia.Typeface.MakeFromFile(os.path.join(FONTS, "Inter-ExtraBold.otf"))
YEL = (255, 206, 60)

# (nom, durée en s, scène, légendes [(début relatif, texte)])
SECTIONS = [
    ("intro",    12, "street_intro", []),
    ("couplet1", 30, "bedroom",  [(3, "2H DU MAT'."), (10, "ELLE EST *EN LIGNE*."), (18, "MAIS PAS POUR MOI.")]),
    ("refrain1", 20, "club",     []),
    ("couplet2", 30, "flashback", [(3, "AVANT, C'ÉTAIT *NOUS*."), (16, "J'AI RIEN VU *VENIR*.")]),
    ("refrain2", 20, "club_other", [(4, "ELLE DANSE. *POUR UN AUTRE*.")]),
    ("couplet3", 30, "drive",    [(3, "JE ROULE POUR *OUBLIER*."), (16, "MAIS TOUT ME *RAMÈNE* À ELLE.")]),
    ("pont",     18, "rooftop",  [(3, "LE CŒUR EN *MORCEAUX*.")]),
    ("refrain3", 20, "club_final", []),
    ("outro",    12, "street_outro", [(3, "ON OUBLIE JAMAIS *VRAIMENT*.")]),
]

STARTS, acc = [], 0.0
for s in SECTIONS:
    STARTS.append(acc); acc += s[1]
TOTAL = acc


# ------------------------------------------------------------------ outils
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def eout(x):
    x = clamp(x); return 1 - (1 - x) ** 3


def grad(c, top, bot, y0=0, y1=H):
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [skia.Color(*top), skia.Color(*bot)]))
    c.drawRect(skia.Rect(0, y0, W, y1), p)


def caption(c, text, lt):
    """Légende en haut, mots qui apparaissent un par un ; *mot* en jaune."""
    if lt < 0 or lt > 7.5:
        return
    fade = clamp((7.5 - lt) / 0.5)
    words = text.split()
    f = skia.Font(TF, 84)
    lines, cur = [], []
    for w in words:
        test = " ".join(x.strip("*") for x in cur + [w])
        if f.measureText(test) > W - 140 and cur:
            lines.append(cur); cur = [w]
        else:
            cur.append(w)
    lines.append(cur)
    k = 0
    hlstate = False
    for li, line in enumerate(lines):
        tw = f.measureText(" ".join(x.strip("*") for x in line))
        x = (W - tw) / 2
        y = 300 + li * 100
        for w in line:
            if w.startswith("*"):
                hlstate = True
            hl = hlstate
            if "*" in w[1:]:
                hlstate = False
            clean = w.replace("*", "")
            ap = eout((lt - k * 0.28) / 0.35)
            if ap > 0:
                a = ap * fade
                c.save(); c.translate(0, (1 - ap) * 30)
                c.drawString(clean, x + 4, y + 6, f, P((0, 0, 0), 0.45 * a))
                c.drawString(clean, x, y, f, P(YEL if hl else (255, 255, 255), a))
                c.restore()
            x += f.measureText(clean + " ")
            k += 1


def neon(c, text, x, y, size, rgb, t, flick=True):
    f = skia.Font(TF, size)
    w = f.measureText(text)
    on = 1.0
    if flick:
        on = 0.35 if (math.sin(t * 23) > 0.93 or (t % 5.0) < 0.12) else 1.0
    for blur, a in ((30, 0.55), (12, 0.7)):
        c.drawString(text, x - w / 2, y, f, P(rgb, a * on, blur=blur))
    c.drawString(text, x - w / 2, y, f, P((255, 240, 250), on))


def skyline(c, seed, ybase, col, win, hmin=250, hmax=700, wmin=70, wmax=140, lit=0.4, x_off=0.0):
    r = random.Random(seed)
    x = -200 + (x_off % 300) - 300
    while x < W + 200:
        bw = r.randint(wmin, wmax); bh = r.randint(hmin, hmax)
        c.drawRect(skia.Rect(x, ybase - bh, x + bw, ybase), P(col))
        for wy in range(int(ybase - bh + 24), int(ybase - 20), 44):
            for wx in range(int(x + 12), int(x + bw - 20), 30):
                if r.random() < lit:
                    c.drawRect(skia.Rect(wx, wy, wx + 14, wy + 22), P(win, 0.9))
        x += bw + r.randint(0, 10)


def rain(c, t, n=160, a=0.35, speed=1400, ang=0.18):
    r = random.Random(7)
    for i in range(n):
        x0 = r.uniform(-200, W + 200); y0 = r.uniform(0, H); v = speed * r.uniform(0.8, 1.2)
        y = (y0 + t * v) % (H + 100) - 50
        x = x0 + (y * ang)
        L = r.uniform(30, 60)
        c.drawLine(x, y, x + L * ang, y + L, P((180, 200, 255), a, stroke=2.5))


def moon(c, x, y, r, col=(255, 236, 200)):
    c.drawCircle(x, y, r * 1.8, P(col, 0.18, blur=50))
    c.drawCircle(x, y, r, P(col))


def lamp(c, x, ybase, t, h=700, col=(255, 200, 120)):
    c.drawRect(skia.Rect(x - 8, ybase - h, x + 8, ybase), P((30, 26, 40)))
    c.drawLine(x, ybase - h, x + 70, ybase - h - 10, P((30, 26, 40), stroke=14))
    c.drawCircle(x + 70, ybase - h + 6, 18, P(col))
    cone = skia.Path(); cone.moveTo(x + 55, ybase - h + 10); cone.lineTo(x + 85, ybase - h + 10)
    cone.lineTo(x + 260, ybase); cone.lineTo(x - 120, ybase); cone.close()
    c.drawPath(cone, P(col, 0.12 + 0.02 * math.sin(t * 9), blur=12))


def spotlights(c, t, cols, n=4, a=0.18):
    for i in range(n):
        ang = math.sin(t * 0.8 + i * 1.7) * 0.5
        x0 = W * (i + 0.5) / n
        pa = skia.Path(); pa.moveTo(x0 - 20, -20); pa.lineTo(x0 + 20, -20)
        pa.lineTo(x0 + 1500 * math.sin(ang) + 260, 1600); pa.lineTo(x0 + 1500 * math.sin(ang) - 260, 1600); pa.close()
        c.drawPath(pa, P(cols[i % len(cols)], a, blur=24))


def floor_tiles(c, t, y0, cols, beat=1.5):
    rows = 6
    for j in range(rows):
        ya = y0 + (H - y0) * (j / rows) ** 1.4
        yb = y0 + (H - y0) * ((j + 1) / rows) ** 1.4
        n = 8
        for i in range(n):
            def xp(ii, yy):
                k = (yy - y0) / (H - y0)
                half = W * 0.35 + W * 0.9 * k
                return W / 2 - half + 2 * half * ii / n
            pa = skia.Path()
            pa.moveTo(xp(i, ya), ya); pa.lineTo(xp(i + 1, ya), ya); pa.lineTo(xp(i + 1, yb), yb); pa.lineTo(xp(i, yb), yb); pa.close()
            on = (int(t * beat) + i + j) % 3 == 0
            c.drawPath(pa, P(cols[(i + j) % len(cols)], 0.55 if on else 0.12))
            c.drawPath(pa, P((0, 0, 0), 0.5, stroke=3))


# ------------------------------------------------------------------ scènes
def street(c, t, lt, dur, outro=False):
    grad(c, (18, 16, 40), (70, 40, 90))
    moon(c, 780, 520, 90)
    skyline(c, 3, 1350, (36, 30, 66), (255, 200, 120), lit=0.3, x_off=-lt * 6)
    skyline(c, 9, 1420, (24, 20, 46), (255, 190, 110), hmin=180, hmax=420, lit=0.25, x_off=-lt * 14)
    c.drawRect(skia.Rect(0, 1420, W, H), P((20, 18, 34)))
    # reflets mouillés
    for i in range(8):
        c.drawRect(skia.Rect(i * 140 + 30, 1460 + (i % 3) * 60, i * 140 + 110, 1468 + (i % 3) * 60), P((255, 200, 120), 0.15))
    lamp(c, 170, 1700, lt)
    if not outro:
        x = 560
        draw_rapper(c, x, 1720, 1.15, face="cool", arms="pocket", t=lt)
        a = eout((lt - 1.5) / 1.2)
        c.save(); c.translate(0, (1 - a) * 40)
        neon(c, "MACARENA", W / 2, 330, 150, (255, 60, 160), lt)
        f = skia.Font(TF, 56); s = "DAMSO"
        c.drawString(s, (W - f.measureText(s)) / 2, 420, f, P((255, 255, 255), a * 0.9))
        c.restore()
    else:
        x = 540 + lt * 45
        s = 1.15 - lt * 0.025
        draw_rapper(c, x, 1720 - lt * 14, s, face="sad", arms="pocket", pose="walk", t=lt)
        if lt > dur - 4:
            a = eout((lt - (dur - 4)) / 1.0)
            neon(c, "MACARENA", W / 2, 900, 150, (255, 60, 160), lt, flick=False)
            c.drawRect(skia.Rect(0, 0, W, H), P((0, 0, 0), 0.0))
    rain(c, lt)


def bedroom(c, t, lt, dur):
    grad(c, (22, 24, 54), (30, 30, 66))
    # fenêtre
    wx0, wy0, wx1, wy1 = 120, 360, 640, 980
    c.save(); c.clipRect(skia.Rect(wx0, wy0, wx1, wy1))
    grad(c, (12, 12, 34), (60, 36, 80), wy0, wy1)
    moon(c, 520, 480, 50)
    skyline(c, 5, wy1, (34, 28, 60), (255, 200, 120), hmin=120, hmax=380, wmin=40, wmax=80, lit=0.35)
    rain(c, lt, n=80, a=0.4)
    c.restore()
    c.drawRect(skia.Rect(wx0, wy0, wx1, wy1), P((50, 44, 80), stroke=22))
    c.drawLine((wx0 + wx1) / 2, wy0, (wx0 + wx1) / 2, wy1, P((50, 44, 80), stroke=14))
    c.drawLine(wx0, (wy0 + wy1) / 2, wx1, (wy0 + wy1) / 2, P((50, 44, 80), stroke=14))
    # poster + étagère
    rrect(c, 760, 420, 960, 680, 6, P((70, 50, 90)))
    c.drawPath(heart(860, 560, 50), P((200, 50, 90), 0.8))
    c.drawLine(740, 800, 1000, 800, P((70, 56, 90), stroke=14))
    # sol + lit
    c.drawRect(skia.Rect(0, 1500, W, H), P((26, 22, 44)))
    rrect(c, 60, 1330, 1020, 1520, 30, P((60, 70, 130)))
    rrect(c, 60, 1290, 360, 1380, 40, P((220, 220, 235)))
    rrect(c, 40, 1500, 1040, 1560, 10, P((44, 40, 70)))
    # lumière de l'écran
    glow = 0.7 + 0.3 * math.sin(lt * 1.3)
    c.drawRect(skia.Rect(0, 0, W, H), P((0, 0, 20), 0.25))
    draw_rapper(c, 560, 1700, 1.05, face="sad" if lt > 16 else "cool", arms="phone", pose="sit", t=lt, prop_glow=glow)
    # notifications qui arrivent
    notes = [(6, "en ligne"), (11, "vu ✓✓"), (19, "écrit…"), (24, "en ligne")]
    f = skia.Font(TF, 40)
    for i, (t0, s) in enumerate(notes):
        a = eout((lt - t0) / 0.4) * clamp((t0 + 4.5 - lt) / 0.5)
        if a <= 0:
            continue
        y = 880 + (1 - a) * 40
        tw = f.measureText(s)
        rrect(c, W - 120 - tw - 60, y - 52, W - 120, y + 22, 34, P((245, 245, 250), 0.92 * a))
        c.drawCircle(W - 120 - tw - 30, y - 15, 12, P((60, 200, 90), a))
        c.drawString(s, W - 120 - tw - 6, y, f, P((30, 30, 40), a))


def club(c, t, lt, dur, variant="solo"):
    pulse = 0.5 + 0.5 * math.sin(lt * 2 * math.pi * 1.5)
    grad(c, (20, 6, 34), (60, 10, 60))
    cols = [(255, 40, 160), (80, 120, 255), (160, 60, 255), (255, 80, 80)]
    spotlights(c, lt, cols, a=0.14 + 0.08 * (variant == "final"))
    neon(c, "MACARENA", W / 2, 700, 170 if variant == "final" else 140, (255, 60, 160), lt)
    floor_tiles(c, lt, 1200, cols)
    # foule en silhouettes
    r = random.Random(11)
    for i in range(9):
        x = i * 130 + r.randint(-20, 20)
        hgt = r.randint(250, 340)
        y = 1260 + math.sin(lt * 3 + i) * 10
        c.drawCircle(x, y - hgt, 44, P((14, 6, 24)))
        rrect(c, x - 60, y - hgt + 30, x + 60, y + 200, 50, P((14, 6, 24)))
    if variant in ("solo", "final"):
        draw_her(c, 540, 1640, 1.05, t=lt, back=False, dance=1.0, face="smile")
        draw_rapper(c, 900, 1880, 0.9, face="sad" if variant == "solo" else "rap",
                    arms="pocket" if variant == "solo" else "mic", t=lt, look=-1)
    else:  # elle danse avec un autre ; lui s'en va
        draw_her(c, 470, 1640, 1.0, t=lt, dance=1.0)
        lp = skia.Paint(ColorFilter=skia.ColorFilters.Blend(skia.Color(20, 14, 40), skia.BlendMode.kSrcIn))
        c.saveLayer(None, lp)
        draw_rapper(c, 700, 1660, 1.05, face="smile", arms="down", t=lt + 1, sway=1.5)
        c.restore()
        c.drawCircle(700, 1100, 160, P((255, 60, 160), 0.15, blur=40))
        a = clamp(lt / dur)
        draw_rapper(c, 960 + a * 200, 1900, 0.85, face="sad", arms="pocket", pose="walk", t=lt, look=-1)
    if variant == "final":
        c.drawRect(skia.Rect(0, 0, W, H), P((255, 255, 255), 0.06 * (pulse > 0.92)))
    # vignette
    p = skia.Paint(Shader=skia.GradientShader.MakeRadial((W / 2, H / 2), H * 0.7,
                   [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, 170)]))
    c.drawRect(skia.Rect(0, 0, W, H), p)


def club_other_tint(c):
    # « l'autre » n'est pas le rappeur : on le recolore en silhouette bleue par-dessus
    pass


def flashback(c, t, lt, dur):
    grad(c, (255, 170, 160), (255, 220, 180))
    c.drawCircle(780, 620, 140, P((255, 250, 220)))
    c.drawCircle(780, 620, 240, P((255, 240, 200), 0.4, blur=50))
    skyline(c, 21, 1300, (240, 150, 150), (255, 230, 200), hmin=150, hmax=420, lit=0.1)
    c.drawRect(skia.Rect(0, 1300, W, H), P((236, 160, 140)))
    # banc
    rrect(c, 150, 1480, 930, 1520, 10, P((150, 90, 80)))
    for x in (200, 880):
        c.drawRect(skia.Rect(x - 10, 1520, x + 10, 1640), P((120, 70, 64)))
    draw_her(c, 410, 1640, 0.95, t=lt * 0.5, face="smile")
    draw_rapper(c, 680, 1680, 0.95, face="smile", arms="down", t=lt)
    # cœurs qui montent
    r = random.Random(4)
    for i in range(12):
        x = r.uniform(150, 930); sp = r.uniform(60, 120); ph = r.uniform(0, 20)
        y = 1400 - ((lt + ph) * sp) % 1000
        c.drawPath(heart(x, y, r.uniform(14, 28)), P((255, 90, 130), 0.7))
    # grain sépia
    c.drawRect(skia.Rect(0, 0, W, H), P((255, 200, 160), 0.12))
    # fissure : le souvenir se brise
    k = clamp((lt - (dur - 6)) / 1.2)
    if k > 0:
        r = random.Random(1)
        cx, cy = 540, 1100
        for i in range(14):
            ang = i / 14 * 2 * math.pi + r.uniform(-0.2, 0.2)
            pa = skia.Path(); pa.moveTo(cx, cy)
            x, y = cx, cy
            for _ in range(5):
                x += math.cos(ang + r.uniform(-0.4, 0.4)) * 260 * k
                y += math.sin(ang + r.uniform(-0.4, 0.4)) * 260 * k
                pa.lineTo(x, y)
            c.drawPath(pa, P((255, 255, 255), 0.95, stroke=5))
            c.drawPath(pa, P((40, 20, 40), 0.6, stroke=2))
        c.drawRect(skia.Rect(0, 0, W, H), P((20, 10, 40), 0.55 * clamp((lt - (dur - 3)) / 3)))


def drive(c, t, lt, dur):
    grad(c, (10, 10, 30), (40, 20, 60))
    hy = 820
    skyline(c, 31, hy, (30, 26, 56), (255, 200, 120), hmin=60, hmax=240, wmin=30, wmax=70, lit=0.3, x_off=lt * 4)
    road = skia.Path(); road.moveTo(W / 2 - 30, hy); road.lineTo(W / 2 + 30, hy); road.lineTo(W + 400, 1500); road.lineTo(-400, 1500); road.close()
    c.drawPath(road, P((30, 28, 40)))
    for i in range(12):  # lignes centrales qui défilent
        k = ((i / 12) + lt * 0.9) % 1.0
        z0, z1 = k ** 2, min(1, (k + 0.04)) ** 2
        y0 = hy + (1500 - hy) * z0; y1 = hy + (1500 - hy) * z1
        c.drawLine(W / 2, y0, W / 2, y1, P((255, 230, 150), 0.9, stroke=4 + 26 * z0))
    for i in range(16):  # lampadaires latéraux, traînées de lumière
        k = ((i / 16) + lt * 0.6) % 1.0
        z = k ** 2
        for sx in (-1, 1):
            x = W / 2 + sx * (40 + 1400 * z); y = hy - 30 - 500 * z
            c.drawCircle(x, y, 4 + 30 * z, P((255, 190, 100), 0.8, blur=6))
    # pluie sur pare-brise
    r = random.Random(5)
    for i in range(70):
        x = r.uniform(0, W); y = r.uniform(300, 1350)
        c.drawCircle(x, y, r.uniform(3, 8), P((200, 210, 255), 0.25))
    wipe = math.sin(lt * 1.6)
    c.save(); c.translate(260, 1420); c.rotate(-80 + 70 * (wipe * 0.5 + 0.5))
    c.drawLine(0, 0, 0, -700, P((15, 15, 20), stroke=12)); c.restore()
    # tableau de bord
    c.drawRect(skia.Rect(0, 1350, W, H), P((18, 16, 26)))
    c.drawRect(skia.Rect(0, 0, W, 300), P((18, 16, 26)))
    c.drawRect(skia.Rect(0, 0, 70, H), P((18, 16, 26)))
    c.drawRect(skia.Rect(W - 70, 0, W, H), P((18, 16, 26)))
    c.drawRect(skia.Rect(530, 290, 550, 470), P((30, 30, 40)))
    rrect(c, 300, 460, 780, 600, 18, P((30, 30, 40)))  # rétro
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect(316, 474, 764, 586), 12, 12), doAntiAlias=True)
    c.drawRect(skia.Rect(316, 474, 764, 586), P((50, 36, 70)))
    draw_rapper(c, 540, 474 + 680 * 0.9, 0.9, face="sad" if lt > 15 else "cool", arms="pocket", t=lt, look=0.6 * math.sin(lt * 0.7))
    c.drawRect(skia.Rect(316, 474, 764, 586), P((120, 140, 255), 0.12))
    c.restore()
    c.drawCircle(540, 1640, 230, P((14, 14, 18), stroke=36))
    c.drawLine(330, 1640, 750, 1640, P((14, 14, 18), stroke=30))
    c.drawCircle(540, 1640, 50, P((24, 24, 32)))
    for sx in (-1, 1):  # mains + manches de doudoune
        hx, hy = 540 + sx * 215, 1600 + 6 * math.sin(lt * 1.2 + sx)
        c.drawLine(hx + sx * 30, hy + 40, hx + sx * 160, H + 40, P((34, 34, 44), stroke=110))
        c.drawCircle(hx, hy, 40, P((122, 80, 56)))
    # tableau de bord lumineux
    c.drawCircle(860, 1500, 60, P((80, 160, 255), 0.25, blur=20))


def rooftop(c, t, lt, dur):
    grad(c, (8, 10, 30), (40, 30, 80))
    r = random.Random(2)
    for i in range(90):
        x = r.uniform(0, W); y = r.uniform(0, 1000); tw = 0.5 + 0.5 * math.sin(lt * 2 + i)
        c.drawCircle(x, y, r.uniform(1.5, 3.5), P((255, 255, 255), 0.4 + 0.5 * tw))
    moon(c, 540, 640, 200)
    skyline(c, 41, 1500, (24, 20, 50), (255, 200, 120), hmin=200, hmax=650, lit=0.3)
    c.drawRect(skia.Rect(0, 1480, W, H), P((40, 34, 60)))
    c.drawRect(skia.Rect(0, 1480, W, 1520), P((58, 50, 84)))
    draw_rapper(c, 540, 1760, 1.05, face="closed" if lt % 8 < 4 else "sad", arms="chest", pose="sit", t=lt)
    # le cœur se fissure et flotte
    k = clamp((lt - 6) / 2)
    if k > 0:
        y = 1330 - eout(clamp((lt - 6) / 4)) * 690 + math.sin(lt * 1.5) * 10
        off = 16 * k
        c.save(); c.clipRect(skia.Rect(0, 0, 540, H)); c.translate(-off, 0); c.rotate(-6 * k, 540, y)
        c.drawPath(heart(540, y, 90), P((230, 40, 70))); c.restore()
        c.save(); c.clipRect(skia.Rect(540, 0, W, H)); c.translate(off, 0); c.rotate(6 * k, 540, y)
        c.drawPath(heart(540, y, 90), P((230, 40, 70))); c.restore()
        c.drawCircle(540, y, 200, P((230, 40, 70), 0.15 * k, blur=50))


SCENES = {
    "street_intro": lambda c, t, lt, d: street(c, t, lt, d),
    "street_outro": lambda c, t, lt, d: street(c, t, lt, d, outro=True),
    "bedroom": bedroom,
    "club": lambda c, t, lt, d: club(c, t, lt, d, "solo"),
    "club_other": lambda c, t, lt, d: club(c, t, lt, d, "other"),
    "club_final": lambda c, t, lt, d: club(c, t, lt, d, "final"),
    "flashback": flashback,
    "drive": drive,
    "rooftop": rooftop,
}


def frame(t):
    surf = skia.Surface(W, H); c = surf.getCanvas()
    i = max(k for k in range(len(SECTIONS)) if STARTS[k] <= t)
    name, dur, scene, caps = SECTIONS[i]
    lt = t - STARTS[i]
    z = 1.0 + 0.05 * lt / dur  # zoom lent
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
    SCENES[scene](c, t, lt, dur)
    c.restore()
    for t0, s in caps:
        caption(c, s, lt - t0)
    # fondus entre parties
    edge = min(lt, dur - lt)
    if edge < 0.35:
        c.drawRect(skia.Rect(0, 0, W, H), P((0, 0, 0), 1 - edge / 0.35))
    if t > TOTAL - 2:
        c.drawRect(skia.Rect(0, 0, W, H), P((0, 0, 0), (t - (TOTAL - 2)) / 2))
    img = surf.makeImageSnapshot()
    return img.toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()


def _worker(args):
    k, f0, f1, path = args
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "19",
                          "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for n in range(f0, f1):
        p.stdin.write(frame(n / FPS))
    p.stdin.close(); p.wait()
    return path


def render(out, jobs=4):
    n = int(TOTAL * FPS)
    tmp = out + ".parts"; os.makedirs(tmp, exist_ok=True)
    cuts = [n * i // (jobs * 3) for i in range(jobs * 3 + 1)]
    tasks = [(i, cuts[i], cuts[i + 1], os.path.join(tmp, f"{i:03d}.mp4")) for i in range(len(cuts) - 1)]
    with mp.Pool(jobs) as pool:
        parts = pool.map(_worker, tasks)
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy",
                    "-movflags", "+faststart", out], check=True)
    for p in parts:
        os.remove(p)
    os.remove(lst); os.rmdir(tmp)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--stills":
        d = sys.argv[2]; os.makedirs(d, exist_ok=True)
        for i, s in enumerate(SECTIONS):
            t = STARTS[i] + min(s[1] - 1, 7)
            img = skia.Image.fromarray(__import__("numpy").frombuffer(frame(t), "uint8").reshape(H, W, 4).copy(),
                                       colorType=skia.kRGBA_8888_ColorType)
            img.save(os.path.join(d, f"{i}_{s[0]}.png"))
    else:
        render(sys.argv[1] if len(sys.argv) > 1 else "../out/clip_macarena.mp4")
