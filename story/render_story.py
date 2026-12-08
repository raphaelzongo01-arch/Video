"""« Zombie-Apokalypse im Nachtzug — Teil 1 » (histoire originale, allemand).
Voix : voice_de.json (ElevenLabs, minutage au caractère). Rendu :
    python3 render_story.py ../zombie_nachtzug_teil1_DE.mp4
"""
import base64, json, math, os, random, subprocess, sys, tempfile, multiprocessing as mp
import numpy as np
import soundfile as sf
import skia
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from cast import (P, rrect, draw_jonas, draw_ferret, draw_person, draw_shadow_figure, draw_stranger,
                  NAVY, RED, GOLD)
from script_de import LINES

W, H, FPS, SR = 1080, 1920, 30, 44100
FONTS = os.path.join(HERE, "..", "assets", "fonts")
TF = skia.Typeface.MakeFromFile(os.path.join(FONTS, "Inter-ExtraBold.otf"))
TF_T = skia.Typeface.MakeFromFile(os.path.join(FONTS, "LilitaOne-Regular.ttf"))
KEY = (255, 70, 70)


def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def eout(x):
    x = clamp(x); return 1 - (1 - x) ** 3


def eback(x, s=1.7):
    x = clamp(x); return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


# ------------------------------------------------------------------ minutage
DATA = json.load(open(os.path.join(HERE, "voice_de.json")))
AL = DATA["alignment"]
CH, CS, CE = AL["characters"], AL["character_start_times_seconds"], AL["character_end_times_seconds"]
WORDS = []          # (texte, début, fin, clé, scène, fin_de_phrase)
SCENE_T = {}
pos = 0
for sid, line in LINES:
    for raw in line.split():
        key = "*" in raw
        clean = raw.replace("*", "")
        while CH[pos] == " ":
            pos += 1
        st = CS[pos]; en = CE[pos + len(clean) - 1]
        pos += len(clean)
        SCENE_T.setdefault(sid, st)
        WORDS.append([clean, st, en, key, sid, clean[-1] in ".:,?!"])
# le mot clé suit sa marque même si l'astérisque englobe plusieurs mots
inkey = False
for sid, line in LINES:
    pass
for i, w in enumerate(WORDS):
    pass
VOICE_END = CE[-1]
TOTAL = VOICE_END + 3.2
ORDER = [s for s, _ in LINES]
STARTS = [0.0 if i == 0 else SCENE_T[s] - 0.12 for i, s in enumerate(ORDER)]
ENDS = STARTS[1:] + [TOTAL]


def wt(sid, n=0):
    """Début du n-ième mot de la scène."""
    ws = [w for w in WORDS if w[4] == sid]
    return ws[min(n, len(ws) - 1)][1]


def wfind(text):
    for w in WORDS:
        if w[0].strip(".,:!?").lower() == text.strip(".,:!?").lower():
            return w[1]
    return 0.0


# groupes de sous-titres : 1 à 3 mots, coupure à la ponctuation
GROUPS, cur = [], []
for w in WORDS:
    cur.append(w)
    if w[5] or len(cur) == 3:
        GROUPS.append(cur); cur = []
if cur:
    GROUPS.append(cur)


# ------------------------------------------------------------------ outils graphiques
def grad(c, top, bot, y0=0, y1=H, x0=0, x1=W):
    p = skia.Paint(Shader=skia.GradientShader.MakeLinear([(0, y0), (0, y1)], [skia.Color(*top), skia.Color(*bot)]))
    c.drawRect(skia.Rect(x0, y0, x1, y1), p)


def text(c, s, x, y, size, rgb, tf=TF, a=1.0, center=True, outline=0):
    f = skia.Font(tf, size); w = f.measureText(s)
    xx = x - w / 2 if center else x
    if outline:
        c.drawString(s, xx, y, f, P((0, 0, 0), a, stroke=outline))
    c.drawString(s, xx, y, f, P(rgb, a))
    return w


def tag(c, x, y, label, sub=None, a=1.0, col=(255, 255, 255), bg=(20, 20, 26)):
    """Étiquette type « fiche personnage »."""
    if a <= 0:
        return
    f = skia.Font(TF_T, 58); w = f.measureText(label)
    w2 = skia.Font(TF, 26).measureText(sub) if sub else 0
    bw = max(w, w2) + 50
    c.save(); c.translate(x, y); c.scale(eback(a), eback(a))
    rrect(c, 0, -60, bw, 22 + (40 if sub else 0), 12, P(bg, 0.92))
    c.drawString(label, 25, 2, f, P(col))
    if sub:
        c.drawString(sub, 25, 48, skia.Font(TF, 26), P((255, 210, 80)))
    c.restore()


def caption(c, t):
    g = None
    for gr in GROUPS:
        if gr[0][1] - 0.05 <= t <= gr[-1][2] + 0.25:
            g = gr
    if g is None:
        return
    f = skia.Font(TF, 82)
    words = [w[0].upper() for w in g]
    widths = [f.measureText(w) for w in words]
    sp = f.measureText(" ") * 1.9
    tot = sum(widths) + sp * (len(words) - 1)
    scale = min(1.0, (W - 100) / tot)
    x = W / 2 - tot * scale / 2
    y = 1260
    for (wd, st, en, key, *_), s, w in zip(g, words, widths):
        if t < st - 0.05:
            x += (w + sp) * scale
            continue
        k = eback((t - st + 0.05) / 0.18)
        active = st - 0.05 <= t <= en + 0.08
        c.save(); c.translate(x + w * scale / 2, y); c.scale(scale * (0.7 + 0.3 * k) * (1.06 if active else 1.0),
                                                           scale * (0.7 + 0.3 * k) * (1.06 if active else 1.0))
        c.drawString(s, -w / 2 + 5, 7, f, P((0, 0, 0), 0.6))
        c.drawString(s, -w / 2, 0, f, P((0, 0, 0), 1, stroke=14))
        c.drawString(s, -w / 2, 0, f, P(KEY if key else (255, 255, 255)))
        c.restore()
        x += (w + sp) * scale


def mountains(c, off, y, col, seed, amp=260, step=180):
    r = random.Random(seed)
    pa = skia.Path(); pa.moveTo(-200, H)
    xs = -400 - (off % (step * 2))
    while xs < W + 400:
        pa.lineTo(xs, y - r.uniform(0.3, 1) * amp); pa.lineTo(xs + step / 2, y - r.uniform(0, 0.4) * amp * 0.5)
        xs += step
    pa.lineTo(W + 200, H); pa.close()
    c.drawPath(pa, P(col))


def pines(c, off, y, col, seed, size=1.0, gap=70):
    r = random.Random(seed)
    x = -100 - (off % gap)
    i = 0
    while x < W + 100:
        h = r.uniform(160, 260) * size
        pa = skia.Path(); pa.moveTo(x, y - h); pa.lineTo(x + h * 0.28, y); pa.lineTo(x - h * 0.28, y); pa.close()
        c.drawPath(pa, P(col))
        x += gap * r.uniform(0.7, 1.3); i += 1


def stars(c, t, n=80, ymax=900, seed=3):
    r = random.Random(seed)
    for i in range(n):
        x, y = r.uniform(0, W), r.uniform(0, ymax)
        c.drawCircle(x, y, r.uniform(1.4, 3.2), P((255, 255, 255), 0.35 + 0.4 * (0.5 + 0.5 * math.sin(t * 2 + i))))


def moon(c, x, y, r):
    c.drawCircle(x, y, r * 2, P((255, 240, 210), 0.12, blur=50))
    c.drawCircle(x, y, r, P((255, 244, 220)))
    c.drawCircle(x - r * 0.3, y - r * 0.2, r * 0.18, P((236, 224, 196)))


def train_side(c, x0, y, t, wagons=6, lit=1.0, w=520, last_red=True):
    """Train vu de côté, x0 = avant de la loco."""
    for k in range(wagons):
        x = x0 + k * (w + 16)
        body = (52, 62, 110) if k else (180, 40, 48)
        rrect(c, x, y - 230, x + w, y, 26, P(body))
        c.drawRect(skia.Rect(x, y - 70, x + w, y - 52), P((240, 240, 245), 0.9))
        if k == 0:
            nose = skia.Path(); nose.moveTo(x + 10, y - 230); nose.quadTo(x - 120, y - 200, x - 130, y); nose.lineTo(x + 20, y); nose.close()
            c.drawPath(nose, P(body))
            c.drawCircle(x - 110, y - 40, 14, P((255, 250, 210)))
            c.drawCircle(x - 110, y - 40, 60, P((255, 250, 210), 0.25, blur=20))
        else:
            for j in range(5):
                wx = x + 30 + j * 98
                on = lit * (0.6 + 0.4 * (random.Random(k * 10 + j).random() > 0.2))
                rrect(c, wx, y - 190, wx + 74, y - 110, 10, P((255, 222, 150), on))
            c.drawString(str(k + 3), x + w - 60, y - 90, skia.Font(TF, 34), P((255, 255, 255), 0.7))
        for wx in (x + 70, x + w - 70):
            c.drawCircle(wx, y + 10, 30, P((20, 20, 26)))
            c.drawCircle(wx, y + 10, 10, P((90, 90, 100)))
        if k == wagons - 1 and last_red:
            c.drawCircle(x + w - 4, y - 40, 12, P((255, 40, 40)))
            c.drawCircle(x + w - 4, y - 40, 40, P((255, 40, 40), 0.3, blur=16))


def vignette(c, strength=170):
    p = skia.Paint(Shader=skia.GradientShader.MakeRadial((W / 2, H / 2), H * 0.72,
                   [skia.Color(0, 0, 0, 0), skia.Color(0, 0, 0, strength)]))
    c.drawRect(skia.Rect(0, 0, W, H), p)


def corridor(c, t, dark=0.0, sign=None, lights=1.0, flicker=0.0):
    """Couloir de wagon en perspective (point de fuite au centre)."""
    vx, vy = W / 2, 820
    grad(c, (70, 76, 110), (40, 44, 70))
    # sol
    fl = skia.Path(); fl.moveTo(vx - 120, vy + 120); fl.lineTo(vx + 120, vy + 120); fl.lineTo(W + 300, H); fl.lineTo(-300, H); fl.close()
    c.drawPath(fl, P((86, 64, 70)))
    c.drawLine(vx, vy + 120, vx, H, P((110, 84, 88), stroke=40))
    # plafond
    ce = skia.Path(); ce.moveTo(vx - 120, vy - 140); ce.lineTo(vx + 120, vy - 140); ce.lineTo(W + 300, 0); ce.lineTo(-300, 0); ce.close()
    c.drawPath(ce, P((200, 204, 216)))
    on = lights * (0.25 if flicker and (math.sin(t * 37) > 0.4 or (t % 1.7) < 0.15) else 1.0)
    for k in range(6):
        z = (k + 1) / 7
        y = vy - 140 - (vy - 140) * z ** 1.6
        half = 120 + 700 * z ** 1.6
        c.drawLine(vx - half * 0.15, y, vx + half * 0.15, y, P((255, 250, 230), on, stroke=8 + 18 * z))
    # sièges des deux côtés
    for side in (-1, 1):
        for k in range(7):
            z = (k + 1) / 8
            zz = z ** 1.7
            x = vx + side * (130 + 640 * zz)
            yb = vy + 120 + (H - vy - 120) * zz
            hh = 160 + 640 * zz
            ww = 60 + 260 * zz
            rrect(c, x - ww / 2, yb - hh, x + ww / 2, yb - hh * 0.2, 18 * zz + 6, P((40, 90, 150)))
            rrect(c, x - ww / 2, yb - hh, x + ww / 2, yb - hh * 0.84, 12 * zz + 4, P((236, 236, 236)))
    # porte du fond
    rrect(c, vx - 90, vy - 120, vx + 90, vy + 120, 8, P((120, 126, 150)))
    rrect(c, vx - 60, vy - 96, vx + 60, vy + 10, 6, P((30, 34, 54)))
    if sign:
        rrect(c, vx - 70, vy - 200, vx + 70, vy - 150, 8, P((20, 20, 30)))
        text(c, sign, vx, vy - 162, 30, (255, 220, 90))
    if dark > 0:
        c.drawRect(skia.Rect(0, 0, W, H), P((6, 6, 16), dark))
    if on < 1:
        c.drawRect(skia.Rect(0, 0, W, H), P((0, 0, 0), 0.5))


# ------------------------------------------------------------------ scènes  (t global, lt local, d durée)
def s_hook(c, t, lt, d):
    grad(c, (14, 16, 44), (80, 50, 110))
    stars(c, t); moon(c, 820, 360, 80)
    mountains(c, lt * 20, 1200, (50, 40, 90), 1)
    mountains(c, lt * 50, 1320, (34, 30, 66), 2, amp=200)
    pines(c, lt * 160, 1440, (20, 24, 44), 4)
    c.drawRect(skia.Rect(0, 1440, W, H), P((16, 18, 32)))
    c.drawRect(skia.Rect(0, 1440, W, 1452), P((90, 90, 110)))
    train_side(c, 160 - lt * 40, 1430, t, wagons=4)
    pines(c, lt * 600, H + 80, (8, 10, 20), 9, size=2.4, gap=260)
    a = eout(lt / 0.6)
    rrect(c, 120, 220, 960, 300, 14, P((200, 30, 40), a))
    text(c, "ZOMBIE-APOKALYPSE IM NACHTZUG", W / 2, 276, 44, (255, 255, 255), TF_T, a)
    rrect(c, 420, 320, 660, 400, 14, P((255, 255, 255), a))
    text(c, "TEIL 1", W / 2, 380, 56, (20, 20, 26), TF_T, a)
    text(c, "02:04 UHR  ·  SCHWARZWALD", W / 2, 460, 34, (255, 220, 120), TF, a)


def s_rule(c, t, lt, d):
    grad(c, (10, 10, 24), (40, 14, 30))
    pines(c, lt * 100, 1500, (14, 12, 26), 5, size=1.6, gap=120)
    train_side(c, -2300 + lt * 30, 1600, t, wagons=6, lit=0.5)
    c.drawRect(skia.Rect(0, 1600, W, H), P((8, 8, 14)))
    k = eback(lt / 0.35)
    c.save(); c.translate(W / 2, 640); c.rotate(-3); c.scale(k, k)
    rrect(c, -420, -200, 420, 200, 24, P((250, 246, 236)))
    rrect(c, -420, -200, 420, -110, 24, P((210, 30, 40)))
    c.drawRect(skia.Rect(-420, -130, 420, -110), P((210, 30, 40)))
    text(c, "DIE REGEL", 0, -136, 56, (255, 255, 255), TF_T)
    text(c, "BLEIB NIE IM", 0, -10, 76, (24, 24, 30), TF_T)
    text(c, "LETZTEN WAGEN", 0, 90, 90, (210, 30, 40), TF_T)
    c.restore()


def s_jonas(c, t, lt, d):
    corridor(c, t)
    tk = wfind("Krümel,") - SCENE_T["jonas"] if wfind("Krümel,") else 2.5
    fer = eback((lt - tk) / 0.4) if lt > tk else 0.0
    mood = "sniff" if lt > tk + 1.6 else "happy"
    draw_jonas(c, 540, 2350, 2.1, face="talk" if lt < 1.4 else "neutral", t=t, ferret=fer, ferret_mood=mood,
               look=-0.3 if fer > 0.5 else 0)
    tag(c, 60, 300, "JONAS · 23", "ZUGBEGLEITER · NACHTZUG 471", eout(lt / 0.4))
    if fer > 0:
        tag(c, 560, 520, "KRÜMEL", "FRETTCHEN · RIECHT ÄRGER", eout((lt - tk) / 0.4), bg=(120, 82, 58))
    if lt > tk + 1.6:  # le flair
        for i in range(3):
            ph = (lt * 1.2 + i / 3) % 1
            c.drawCircle(780 + ph * 60, 1040 - ph * 160, 10 + ph * 20, P((255, 255, 255), 0.4 * (1 - ph), stroke=4))


def s_station(c, t, lt, d):
    grad(c, (12, 14, 34), (40, 34, 70))
    stars(c, t, 40, 700, 9)
    mountains(c, 0, 1000, (30, 28, 56), 7, amp=320)
    c.drawRect(skia.Rect(0, 1000, W, 1500), P((40, 40, 60)))
    train_side(c, -2400, 1500, t, wagons=6, lit=0.9, last_red=False)
    # porte ouverte (lumière)
    c.drawRect(skia.Rect(560, 1270, 700, 1500), P((255, 230, 170)))
    c.drawRect(skia.Rect(0, 1500, W, H), P((70, 70, 84)))
    c.drawRect(skia.Rect(0, 1500, W, 1530), P((240, 200, 60)))
    # panneau de gare
    c.drawRect(skia.Rect(160, 300, 176, 1500), P((40, 40, 50)))
    rrect(c, 40, 300, 520, 420, 12, P((24, 60, 150)))
    text(c, "BERGHEIM", 280, 384, 70, (255, 255, 255), TF_T)
    # lampadaire
    c.drawRect(skia.Rect(900, 500, 914, 1500), P((40, 40, 50)))
    c.drawCircle(907, 500, 22, P((255, 220, 150)))
    cone = skia.Path(); cone.moveTo(890, 510); cone.lineTo(924, 510); cone.lineTo(1100, 1500); cone.lineTo(700, 1500); cone.close()
    c.drawPath(cone, P((255, 220, 150), 0.1, blur=10))
    # l'homme avance vers la porte
    x = 300 + eout(lt / max(1, d - 0.5)) * 330
    draw_stranger(c, x, 1720, 1.25, t)
    tb = wfind("blutet.") - SCENE_T["station"]
    if lt > tb - 0.2:  # zoom sur la main
        a = eout((lt - tb + 0.2) / 0.3)
        c.drawCircle(x + 150 * 1.25, 1720 - 244 * 1.25, 60 + 20 * a, P((255, 40, 40), 0.35 * a, stroke=8))
    vignette(c, 140)


def s_wagon9(c, t, lt, d):
    c.save()
    z = 1 + 0.12 * lt / d
    c.translate(W / 2, 820); c.scale(z, z); c.translate(-W / 2, -820)
    corridor(c, t, dark=0.55, sign="WAGEN 9", lights=0.8)
    c.restore()
    # silhouettes immobiles assises
    for i, (x, y, s) in enumerate(((250, 1500, 0.9), (840, 1560, 1.0), (380, 1120, 0.5))):
        draw_shadow_figure(c, x, y, s, t, eyes=0.0, col=(10, 10, 20), sway=0.2)
    vignette(c, 210)
    text(c, "· · ·", W / 2, 1050, 60, (255, 255, 255), a=0.5)


def s_hiss(c, t, lt, d):
    grad(c, (60, 30, 40), (20, 10, 20))
    for i in range(18):  # lignes de choc
        a = i / 18 * 2 * math.pi + lt * 0.4
        c.drawLine(W / 2 + math.cos(a) * 300, 880 + math.sin(a) * 300, W / 2 + math.cos(a) * 1400, 880 + math.sin(a) * 1400,
                   P((255, 80, 80), 0.18, stroke=18))
    sh = math.sin(t * 60) * 6 * clamp(1 - lt / 1.2)
    draw_ferret(c, W / 2 + sh, 880, 3.2, "hiss", t)
    tj = wfind("Jonas") if False else wt("hiss", 2) - SCENE_T["hiss"]
    if lt > tj:
        c.save(); c.translate(0, (1 - eout((lt - tj) / 0.4)) * 400)
        draw_jonas(c, 220, 2500, 1.4, face="determined", t=t)
        c.restore()


def s_plan(c, t, lt, d):
    grad(c, (12, 30, 70), (8, 20, 50))
    for i in range(0, W, 60):
        c.drawLine(i, 0, i, H, P((80, 140, 220), 0.12, stroke=2))
    for j in range(0, H, 60):
        c.drawLine(0, j, W, j, P((80, 140, 220), 0.12, stroke=2))
    text(c, "NACHTZUG 471 · DRAUFSICHT", W / 2, 260, 40, (140, 200, 255))
    split_t = wfind("Hälften.") - SCENE_T["plan"] - 0.6
    gap = eout((lt - split_t) / 1.0) * 140 if lt > split_t else 0
    # 9 wagons en 3 rangées serpentin -> on fait une colonne verticale
    x0, y0, ww, hh = 390, 310, 300, 70
    for k in range(9):
        y = y0 + k * (hh + 18) + (gap if k == 8 else 0)
        col = (60, 110, 200) if k < 8 else (150, 40, 50)
        rrect(c, x0, y, x0 + ww, y + hh, 14, P(col, 0.9))
        rrect(c, x0, y, x0 + ww, y + hh, 14, P((160, 210, 255), 0.9, stroke=3))
        text(c, f"WAGEN {k + 1}" if k else "LOK", x0 + ww / 2, y + 58, 36, (255, 255, 255))
    # la kupplung entre 8 et 9
    cy = y0 + 8 * (hh + 18) - 9 + gap / 2
    tk = wt("plan", 7) - SCENE_T["plan"]
    if lt > tk - 0.2:
        pul = 0.6 + 0.4 * math.sin(lt * 8)
        c.drawCircle(x0 + ww / 2, cy, 40 + 8 * pul, P((255, 60, 60), 0.9, stroke=8))
        c.drawCircle(x0 + ww / 2, cy, 90, P((255, 60, 60), 0.25 * pul, blur=30))
        c.drawLine(x0 + ww + 40, cy, x0 + ww + 150, cy, P((255, 210, 80), stroke=6))
        text(c, "KUPPLUNG", x0 + ww + 160, cy + 14, 40, (255, 210, 80), center=False)
    # il reste de la place en bas : le personnel / Jonas en mini
    c.drawCircle(x0 - 60, y0 + 7 * (hh + 18) + 40, 22, P((255, 210, 80)))
    text(c, "J", x0 - 60, y0 + 7 * (hh + 18) + 52, 30, (20, 20, 30))


def s_crowd(c, t, lt, d):
    corridor(c, t, sign="WAGEN 8")
    # passagers qui avancent vers le fond (vers l'avant du train)
    for i in range(9):
        ph = (lt * 0.22 + i / 9) % 1
        z = 1 - ph
        zz = z ** 1.6
        x = W / 2 + (-1 if i % 2 else 1) * (40 + 120 * zz) + math.sin(i * 3.1) * 30 * zz
        y = 940 + (1300) * zz
        draw_person(c, x, y, 0.25 + 1.35 * zz, i + 20, t=t, walk=1.0, back=True)
    ta = wfind("allein") - SCENE_T["crowd"]
    n = int(clamp((lt - (wt("crowd", 5) - SCENE_T["crowd"])) / 1.0) * 200)
    if n > 0:
        rrect(c, 340, 220, 740, 360, 20, P((20, 20, 26), 0.85))
        text(c, f"{n}", W / 2, 330, 110, (255, 210, 80), TF_T)
        text(c, "FAHRGÄSTE → NACH VORNE", W / 2, 420, 36, (255, 255, 255))
    if lt > ta - 0.8:  # Jonas à contre-courant, face caméra
        k = eout((lt - ta + 0.8) / 0.8)
        draw_jonas(c, 540, 2200 + (1 - k) * 300, 1.5, face="determined", t=t, walk=1.0)


def s_door(c, t, lt, d):
    grad(c, (30, 30, 46), (14, 14, 22))
    on = 0.3 if (math.sin(t * 31) > 0.5 or (lt % 1.3) < 0.2) else 1.0
    # porte d'intercirculation
    rrect(c, 190, 340, 890, 1720, 30, P((130, 136, 160)))
    rrect(c, 230, 380, 850, 1680, 20, P((110, 116, 140)))
    rrect(c, 340, 460, 740, 980, 20, P((16, 18, 28)))
    # silhouette derrière la vitre
    c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect(340, 460, 740, 980), 20, 20))
    draw_shadow_figure(c, 540 + math.sin(lt * 1.6) * 30, 1500, 1.1, t, eyes=clamp(lt / 1.5), col=(30, 30, 40))
    c.restore()
    c.drawLine(360, 480, 520, 600, P((255, 255, 255), 0.12, stroke=14))
    rrect(c, 760, 1060, 820, 1200, 12, P((60, 60, 70)))
    text(c, "WAGEN 9", 540, 1110, 48, (40, 40, 50), TF_T)
    # traces de griffures qui apparaissent
    tk = wt("door", 4) - SCENE_T["door"]
    r = random.Random(4)
    for i in range(4):
        k = clamp((lt - tk - i * 0.12) / 0.25)
        if k <= 0:
            continue
        x = 400 + i * 70 + r.uniform(-10, 10)
        c.drawLine(x, 1000, x + 30 * k, 1000 + 260 * k, P((50, 50, 60), stroke=9))
    c.drawRect(skia.Rect(0, 0, W, H), P((0, 0, 0), 0.6 * (1 - on)))
    sh = math.sin(t * 50) * 8 if lt > tk else 0
    c.translate(sh, 0)
    vignette(c, 200)


def s_uncouple(c, t, lt, d):
    tr = wfind("Ruck.") - SCENE_T["uncouple"]
    if lt < tr + 0.5:
        # gros plan : levier
        grad(c, (40, 40, 56), (20, 20, 30))
        c.drawRect(skia.Rect(0, 1100, W, 1400), P((60, 60, 72)))
        for x in (200, 880):
            c.drawCircle(x, 1250, 120, P((40, 40, 50)))
        rrect(c, 300, 1200, 780, 1300, 30, P((90, 90, 104)))
        ang = -50 + 100 * eout((lt - tr + 0.15) / 0.25) if lt > tr - 0.15 else -50
        c.save(); c.translate(540, 1250); c.rotate(ang)
        rrect(c, -20, -500, 20, 0, 18, P((220, 40, 50)))
        rrect(c, -50, -560, 50, -480, 24, P((40, 40, 48)))
        # main
        c.drawCircle(0, -520, 60, P((238, 192, 152)))
        c.drawRect(skia.Rect(-60, -580, 60, -540), P(NAVY))
        c.restore()
        text(c, "KUPPLUNG 8 | 9", W / 2, 560, 60, (255, 210, 80), TF_T)
        if lt > tr - 0.1:
            k = clamp((lt - tr + 0.1) / 0.3)
            c.drawCircle(540, 1250, 100 + 400 * k, P((255, 255, 255), 0.6 * (1 - k), stroke=20))
    else:
        # vue arrière : le wagon 9 s'éloigne dans le tunnel
        lt2 = lt - tr - 0.5
        grad(c, (6, 6, 12), (16, 14, 24))
        for i in range(8):  # anneaux du tunnel
            z = ((i / 8) + lt2 * 0.3) % 1
            rad = 80 + 1200 * z ** 2
            c.drawCircle(W / 2, 900, rad, P((60, 56, 70), 0.6, stroke=6 + 30 * z))
        s = 1.1 / (1 + lt2 * 0.45)
        c.save(); c.translate(W / 2, 900); c.scale(s, s)
        rrect(c, -260, -300, 260, 300, 40, P((52, 62, 110)))
        rrect(c, -120, -220, 120, 60, 16, P((20, 22, 34)))
        c.save(); c.clipRRect(skia.RRect.MakeRectXY(skia.Rect(-120, -220, 120, 60), 16, 16))
        draw_shadow_figure(c, 0, 600, 0.9, t, eyes=1.0, col=(30, 30, 40))
        c.restore()
        for sx in (-1, 1):
            c.drawCircle(sx * 190, 220, 30, P((255, 40, 40)))
            c.drawCircle(sx * 190, 220, 90, P((255, 40, 40), 0.3, blur=30))
        text(c, "9", 0, -240, 70, (255, 255, 255), TF_T)
        c.restore()
        # bord de la plateforme du wagon 8 au premier plan
        c.drawRect(skia.Rect(0, 1600, W, H), P((40, 40, 50)))
        c.drawRect(skia.Rect(0, 1600, W, 1630), P((240, 200, 60)))


def s_relief(c, t, lt, d):
    corridor(c, t, sign="WAGEN 8", lights=0.9)
    draw_jonas(c, 540, 2350, 2.1, face="relief", t=t, ferret=1.0, ferret_mood="happy", arms="wipe")
    tag(c, 70, 330, "GESCHAFFT?", None, eout(lt / 0.3), col=(120, 255, 150))


def s_behind(c, t, lt, d):
    corridor(c, t, dark=0.62, sign="WAGEN 8", flicker=1.0)
    # yeux qui apparaissent derrière lui
    te = wfind("hinter") - SCENE_T["behind"]
    if lt > te - 1.0:
        a = clamp((lt - te + 1.0) / 0.8)
        draw_shadow_figure(c, 540, 1500, 0.95, t, eyes=a, col=(8, 8, 14))
    draw_jonas(c, 540, 2400, 2.1, face="worried" if lt < te else "shock", t=t, ferret=1.0 if lt < te else 0.6,
               ferret_mood="hiss", look=0.0)
    vignette(c, 230)
    if lt > te:
        c.drawRect(skia.Rect(0, 0, W, H), P((255, 255, 255), 0.6 * clamp(1 - (lt - te) / 0.25)))


def s_end(c, t, lt, d):
    grad(c, (14, 16, 26), (6, 6, 12))
    a = eout(lt / 0.6)
    text(c, "ZOMBIE-APOKALYPSE IM NACHTZUG", W / 2, 620, 38, (200, 200, 210), TF, a)
    text(c, "TEIL 2", W / 2, 820, 190, (255, 255, 255), TF_T, a)
    text(c, "WAS IST HINTER JONAS?", W / 2, 960, 56, (255, 70, 70), TF_T, a)
    b = eout((lt - 1.0) / 0.6)
    rrect(c, 280, 1080, 800, 1170, 45, P((255, 210, 80), b))
    text(c, "FOLGEN FÜR TEIL 2", W / 2, 1140, 44, (20, 20, 26), TF_T, b)
    draw_ferret(c, 540, 1500 + (1 - b) * 400, 1.3, "sniff", t)


SCENES = dict(hook=s_hook, rule=s_rule, jonas=s_jonas, station=s_station, wagon9=s_wagon9, hiss=s_hiss,
              plan=s_plan, crowd=s_crowd, door=s_door, uncouple=s_uncouple, relief=s_relief,
              behind=s_behind, end=s_end)


def frame(t):
    surf = skia.Surface(W, H); c = surf.getCanvas()
    i = max(k for k in range(len(ORDER)) if STARTS[k] <= t)
    sid = ORDER[i]; lt = t - STARTS[i]; d = ENDS[i] - STARTS[i]
    # léger mouvement de caméra + secousse du train
    z = 1.0 + 0.04 * lt / max(d, 0.1)
    c.save(); c.translate(W / 2, H / 2); c.scale(z, z); c.translate(-W / 2, -H / 2)
    c.translate(math.sin(t * 13) * 1.5, math.sin(t * 9.7) * 2)
    SCENES[sid](c, t, lt, d)
    c.restore()
    if sid != "end":
        caption(c, t)
    # flash de transition
    if 0 < lt < 0.12 and i > 0:
        c.drawRect(skia.Rect(0, 0, W, H), P((255, 255, 255), 0.25 * (1 - lt / 0.12)))
    if t > TOTAL - 0.6:
        c.drawRect(skia.Rect(0, 0, W, H), P((0, 0, 0), (t - (TOTAL - 0.6)) / 0.6))
    return surf.makeImageSnapshot().toarray(colorType=skia.kRGBA_8888_ColorType).tobytes()


# ------------------------------------------------------------------ audio
def audio(path):
    with tempfile.TemporaryDirectory() as td:
        mp3 = os.path.join(td, "v.mp3"); wav = os.path.join(td, "v.wav")
        open(mp3, "wb").write(base64.b64decode(DATA["audio_base64"]))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ar", str(SR), "-ac", "1", wav], check=True)
        v, _ = sf.read(wav, dtype="float32")
    n = int(TOTAL * SR) + SR
    out = np.zeros(n, np.float32)
    out[:len(v)] += v / (np.abs(v).max() + 1e-6) * 0.9
    rng = np.random.default_rng(1)
    tt = np.arange(n) / SR
    # roulement : bruit filtré grave + « tac-tac » des rails
    noise = rng.normal(0, 1, n).astype(np.float32)
    k = 400
    low = np.convolve(noise, np.ones(k) / k, mode="same") * 6
    rumble = low * 0.08
    clack = np.zeros(n, np.float32)
    for st in np.arange(0.4, TOTAL, 0.9):
        for off in (0, 0.13):
            i0 = int((st + off) * SR)
            L = int(0.08 * SR)
            if i0 + L < n:
                e = np.exp(-np.arange(L) / (0.012 * SR))
                clack[i0:i0 + L] += (rng.normal(0, 1, L) * e * 0.06 + np.sin(2 * np.pi * 90 * np.arange(L) / SR) * e * 0.08)
    # nappe grave inquiétante
    drone = (np.sin(2 * np.pi * 55 * tt) + 0.5 * np.sin(2 * np.pi * 82.4 * tt + 1) + 0.3 * np.sin(2 * np.pi * 110.3 * tt)) * 0.035
    drone *= 0.6 + 0.4 * np.sin(2 * np.pi * 0.07 * tt)
    amb = rumble + clack + drone
    # coupure du roulement pendant la fin
    amb *= np.clip((VOICE_END + 0.5 - tt) / 1.5, 0.2, 1)
    # impacts aux moments clés
    for sid in ("rule", "hiss", "door", "behind", "end"):
        i0 = int(SCENE_T[sid] * SR)
        L = int(1.6 * SR)
        if i0 + L < n:
            x = np.arange(L) / SR
            hit = (np.sin(2 * np.pi * (60 - 25 * x) * x) * np.exp(-x * 2.2) * 0.45
                   + rng.normal(0, 1, L) * np.exp(-x * 9) * 0.12)
            amb[i0:i0 + L] += hit.astype(np.float32)
    ti = wfind("Ruck.")
    i0 = int(ti * SR); L = int(0.5 * SR)
    amb[i0:i0 + L] += (rng.normal(0, 1, L) * np.exp(-np.arange(L) / (0.05 * SR)) * 0.3).astype(np.float32)
    # ducking sous la voix
    env = np.zeros(n, np.float32)
    env[:len(v)] = np.abs(v)
    env = np.convolve(env, np.ones(4410) / 4410, mode="same")
    duck = 1 - 0.45 * np.clip(env / (env.max() + 1e-6) * 4, 0, 1)
    mix = out + amb * duck
    mix = mix / (np.abs(mix).max() + 1e-6) * 0.95
    sf.write(path, mix[:int(TOTAL * SR)], SR)


def _worker(args):
    f0, f1, path = args
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgba", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "18",
                          "-pix_fmt", "yuv420p", path], stdin=subprocess.PIPE)
    for k in range(f0, f1):
        p.stdin.write(frame(k / FPS))
    p.stdin.close(); p.wait()
    return path


def render(out, jobs=4):
    n = int(TOTAL * FPS)
    tmp = out + ".parts"; os.makedirs(tmp, exist_ok=True)
    cuts = [n * i // (jobs * 3) for i in range(jobs * 3 + 1)]
    tasks = [(cuts[i], cuts[i + 1], os.path.join(tmp, f"{i:03d}.mp4")) for i in range(len(cuts) - 1)]
    with mp.Pool(jobs) as pool:
        parts = pool.map(_worker, tasks)
    lst = os.path.join(tmp, "list.txt")
    open(lst, "w").write("".join(f"file '{os.path.abspath(p)}'\n" for p in parts))
    wav = os.path.join(tmp, "a.wav"); audio(wav)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-i", wav,
                    "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out], check=True)
    for p in parts + [lst, wav]:
        os.remove(p)
    os.rmdir(tmp)


if __name__ == "__main__":
    if sys.argv[1] == "--stills":
        d = sys.argv[2]; os.makedirs(d, exist_ok=True)
        for i, s in enumerate(ORDER):
            t = (STARTS[i] + ENDS[i]) / 2 + 0.6
            arr = np.frombuffer(frame(t), np.uint8).reshape(H, W, 4).copy()
            skia.Image.fromarray(arr, colorType=skia.kRGBA_8888_ColorType).save(os.path.join(d, f"{i:02d}_{s}.png"))
    else:
        render(sys.argv[1])
