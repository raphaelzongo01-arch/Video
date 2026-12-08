"""Personnages de « Zombie-Apokalypse im Nachtzug » (création originale).
Jonas : contrôleur, casquette marine à bande rouge, cravate rouge, poche de poitrine où vit Krümel.
Krümel : furet crème à masque brun.
"""
import math, random, os, sys
import skia
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "lyrics"))
from lou import P, rrect

INK = (28, 24, 34)
J_SKIN = (238, 192, 152)
J_SKIN_D = (214, 162, 124)
J_HAIR = (104, 62, 38)
NAVY = (34, 46, 92)
NAVY_L = (52, 66, 120)
NAVY_D = (24, 32, 66)
RED = (214, 46, 52)
GOLD = (245, 196, 72)
SHIRT = (246, 246, 250)

F_CREAM = (246, 230, 204)
F_MASK = (120, 82, 58)
F_DARK = (86, 58, 42)


def limb(c, x0, y0, x1, y1, bend, col, w):
    pa = skia.Path(); pa.moveTo(x0, y0); pa.quadTo((x0 + x1) / 2 + bend, (y0 + y1) / 2, x1, y1)
    c.drawPath(pa, P(col, stroke=w))


# ------------------------------------------------------------------ Krümel
def draw_ferret(c, x, y, s=1.0, mood="calm", t=0.0, body=True, look=0.0):
    """Tête centrée en (x, y). mood : calm, sniff, hiss, happy, eat."""
    c.save(); c.translate(x, y); c.scale(s, s)
    puff = 1.18 if mood == "hiss" else 1.0
    if body:
        rrect(c, -46 * puff, 10, 46 * puff, 200, 44, P(F_CREAM))
        rrect(c, -30, 120, 30, 200, 30, P((236, 214, 186)))
    # oreilles
    for sx in (-1, 1):
        c.drawCircle(sx * 52 * puff, -46, 22, P(F_CREAM))
        c.drawCircle(sx * 52 * puff, -46, 12, P((240, 170, 170)))
    # tête
    c.drawOval(skia.Rect(-72 * puff, -64, 72 * puff, 60), P(F_CREAM))
    # masque
    mask = skia.Path()
    mask.moveTo(-70, -8); mask.cubicTo(-60, -40, -20, -34, 0, -18); mask.cubicTo(20, -34, 60, -40, 70, -8)
    mask.cubicTo(60, 14, 22, 10, 0, 4); mask.cubicTo(-22, 10, -60, 14, -70, -8); mask.close()
    c.drawPath(mask, P(F_MASK))
    if mood == "hiss":  # poils hérissés
        for i in range(9):
            a = math.pi * (1.1 + i * 0.1)
            c.drawLine(math.cos(a) * 70, math.sin(a) * 60, math.cos(a) * 92, math.sin(a) * 80, P(F_CREAM, stroke=8))
    # yeux
    lx = look * 6
    for sx in (-1, 1):
        if mood == "happy" or mood == "eat":
            pa = skia.Path(); pa.moveTo(sx * 32 - 11 + lx, -8); pa.quadTo(sx * 32 + lx, -20, sx * 32 + 11 + lx, -8)
            c.drawPath(pa, P((255, 255, 255), stroke=5))
        else:
            r = 14 if mood == "hiss" else 11
            c.drawCircle(sx * 32 + lx, -10, r, P((20, 16, 20)))
            c.drawCircle(sx * 32 + 4 + lx, -15, 4, P((255, 255, 255)))
        if mood == "hiss":
            c.drawLine(sx * 16, -34, sx * 48, -26, P((20, 16, 20), stroke=6))
    # museau
    c.drawOval(skia.Rect(-26, 8, 26, 44), P((252, 242, 226)))
    wig = math.sin(t * 30) * 3 if mood == "sniff" else 0
    c.drawOval(skia.Rect(-11, 6 + wig, 11, 20 + wig), P((236, 120, 130)))
    for sx in (-1, 1):  # moustaches
        for k in (-1, 1):
            c.drawLine(sx * 22, 24, sx * 70, 24 + k * 10 + wig, P((255, 255, 255), 0.8, stroke=2.5))
    if mood == "hiss":
        rrect(c, -18, 28, 18, 52, 10, P((90, 20, 40)))
        for sx in (-1, 1):
            pa = skia.Path(); pa.moveTo(sx * 12 - 5, 28); pa.lineTo(sx * 12 + 5, 28); pa.lineTo(sx * 12, 40); pa.close()
            c.drawPath(pa, P((255, 255, 255)))
    elif mood == "eat":
        c.drawCircle(0, 40, 8 + 3 * abs(math.sin(t * 12)), P((60, 30, 30)))
    else:
        pa = skia.Path(); pa.moveTo(-10, 32); pa.quadTo(0, 40, 10, 32)
        c.drawPath(pa, P((120, 70, 60), stroke=4))
    c.restore()


# ------------------------------------------------------------------ Jonas
def _jonas_face(c, face, t, look):
    lx = look * 10
    ey = 10
    blink = (t % 3.9) < 0.12 and face not in ("shock",)
    for sx in (-1, 1):
        cx = sx * 40 + lx
        if face == "relief" or blink:
            pa = skia.Path(); pa.moveTo(cx - 14, ey); pa.quadTo(cx, ey + (10 if face == "relief" else 4), cx + 14, ey)
            c.drawPath(pa, P(INK, stroke=6))
        elif face == "shock":
            c.drawCircle(cx, ey, 20, P((255, 255, 255)))
            c.drawCircle(cx + lx * 0.3, ey, 8, P(INK))
        else:
            c.drawOval(skia.Rect(cx - 12, ey - 16, cx + 12, ey + 16), P(INK))
            c.drawCircle(cx + 4, ey - 7, 4.5, P((255, 255, 255)))
        # sourcils
        if face in ("worried", "shock"):
            c.drawLine(cx - sx * 18, ey - 26, cx + sx * 14, ey - 34 - (6 if face == "shock" else 0), P(J_HAIR, stroke=7))
        elif face == "determined":
            c.drawLine(cx - sx * 18, ey - 36, cx + sx * 14, ey - 26, P(J_HAIR, stroke=8))
        else:
            c.drawLine(cx - 14, ey - 30, cx + 14, ey - 32, P(J_HAIR, stroke=7))
        c.drawOval(skia.Rect(sx * 66 - 18, 38, sx * 66 + 18, 54), P((240, 120, 110), 0.4))
    # nez
    c.drawOval(skia.Rect(-9 + lx * 0.5, 24, 9 + lx * 0.5, 40), P(J_SKIN_D))
    my = 66
    if face == "talk":
        o = 6 + 12 * abs(math.sin(t * 8.1) * math.sin(t * 3.3 + 1))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-16, my - 4, 16, my - 4 + o), 8, 8), P(INK))
    elif face == "shock":
        c.drawOval(skia.Rect(-14, my - 8, 14, my + 22), P(INK))
    elif face == "worried":
        pa = skia.Path(); pa.moveTo(-16, my + 6); pa.quadTo(-6, my - 2, 2, my + 4); pa.quadTo(10, my + 10, 16, my + 2)
        c.drawPath(pa, P(INK, stroke=5))
    elif face == "determined":
        c.drawLine(-14, my + 2, 14, my, P(INK, stroke=6))
    else:  # neutral / relief / smile
        pa = skia.Path(); pa.moveTo(-20, my - 2); pa.quadTo(0, my + 16, 20, my - 2)
        c.drawPath(pa, P(INK, stroke=6))


def draw_jonas(c, x, y, s=1.0, face="neutral", t=0.0, look=0.0, arms="down", walk=0.0,
               ferret=0.0, ferret_mood="calm", flip=False):
    """Pieds en (x, y), ~820 unités de haut. walk : vitesse de marche (0 = immobile).
    ferret : 0 → caché, 1 → la tête sort de la poche."""
    c.save(); c.translate(x, y); c.scale(-s if flip else s, s)
    c.drawOval(skia.Rect(-120, -12, 120, 12), P((0, 0, 0), 0.25, blur=6))
    ph = t * 7 * (1 if walk else 0)
    for i, sx in enumerate((-1, 1)):
        sw = math.sin(ph + i * math.pi) * 40 * min(1, walk)
        limb(c, sx * 38, -250, sx * 34 + sw, -30, 0, NAVY_D, 58)
        rrect(c, sx * 34 + sw - 40, -46, sx * 34 + sw + 50, -2, 20, P((24, 22, 28)))
    bob = -abs(math.sin(ph)) * 10 * min(1, walk) + math.sin(t * 2.1) * 2
    c.translate(0, bob)
    sh = -520
    # torse (veste)
    body = skia.Path()
    body.moveTo(-110, sh); body.cubicTo(-150, sh + 40, -140, -260, -130, -230)
    body.lineTo(130, -230); body.cubicTo(140, -260, 150, sh + 40, 110, sh); body.close()
    c.drawPath(body, P(NAVY))
    # chemise + cravate
    v = skia.Path(); v.moveTo(-50, sh - 2); v.lineTo(50, sh - 2); v.lineTo(0, sh + 130); v.close()
    c.drawPath(v, P(SHIRT))
    tie = skia.Path(); tie.moveTo(-12, sh + 6); tie.lineTo(12, sh + 6); tie.lineTo(18, sh + 110); tie.lineTo(0, sh + 130); tie.lineTo(-18, sh + 110); tie.close()
    c.drawPath(tie, P(RED))
    for side in (-1, 1):  # revers
        lp = skia.Path(); lp.moveTo(side * 50, sh - 4); lp.lineTo(side * 84, sh + 20); lp.lineTo(side * 8, sh + 150); lp.close()
        c.drawPath(lp, P(NAVY_L))
    for k in range(3):
        c.drawCircle(-6, sh + 180 + k * 70, 9, P(GOLD))
    # badge
    rrect(c, -110, sh + 90, -50, sh + 120, 6, P(GOLD))
    # Krümel derrière la poche
    pk_x, pk_y = 66, sh + 150
    if ferret > 0:
        c.save(); c.clipRect(skia.Rect(pk_x - 200, pk_y - 400, pk_x + 200, pk_y + 6))
        draw_ferret(c, pk_x, pk_y + 70 - 140 * ferret, 0.62, ferret_mood, t)
        c.restore()
    rrect(c, pk_x - 46, pk_y - 6, pk_x + 46, pk_y + 70, 10, P(NAVY_L))
    c.drawLine(pk_x - 46, pk_y + 4, pk_x + 46, pk_y + 4, P(NAVY_D, stroke=5))
    # bras
    hands = {"down": ((-150, -250), (150, -250)), "lever": ((-60, sh - 40), (60, sh - 60)),
             "point": ((-150, -250), (250, sh - 120)), "wipe": ((-150, -250), (60, sh - 210)),
             "open": ((-220, sh + 60), (220, sh + 60))}[arms]
    swing = math.sin(ph) * 30 * min(1, walk)
    for i, (hx, hy) in enumerate(hands):
        sx = -1 if i == 0 else 1
        if arms == "down":
            hx += swing * (1 if i == 0 else -1)
        limb(c, sx * 112, sh + 40, hx, hy, sx * 30, NAVY, 54)
        c.drawCircle(hx, hy, 22, P(J_SKIN))
    # tête
    c.save(); c.translate(0, sh - 150)
    c.drawRect(skia.Rect(-32, 80, 32, 140), P(J_SKIN_D))
    c.drawOval(skia.Rect(-112, -104, 112, 114), P(J_SKIN))
    for sx in (-1, 1):
        c.drawCircle(sx * 110, 14, 20, P(J_SKIN))
    # cheveux sous la casquette
    for sx in (-1, 1):
        hp = skia.Path(); hp.moveTo(sx * 112, -40); hp.quadTo(sx * 124, 0, sx * 104, 30); hp.lineTo(sx * 92, -30); hp.close()
        c.drawPath(hp, P(J_HAIR))
    fr = skia.Path(); fr.moveTo(-100, -50); fr.quadTo(-50, -10, -10, -40); fr.quadTo(30, -6, 100, -50); fr.lineTo(100, -70); fr.lineTo(-100, -70); fr.close()
    c.drawPath(fr, P(J_HAIR))
    _jonas_face(c, face, t, look)
    # casquette
    cap = skia.Path(); cap.moveTo(-104, -66); cap.lineTo(-118, -150); cap.quadTo(0, -190, 118, -150); cap.lineTo(104, -66); cap.close()
    c.drawPath(cap, P(NAVY))
    rrect(c, -108, -96, 108, -64, 8, P(RED))
    c.drawCircle(0, -130, 18, P(GOLD))
    c.drawCircle(0, -130, 9, P(NAVY))
    visor = skia.Path(); visor.moveTo(-110, -70); visor.quadTo(0, -36, 110, -70); visor.quadTo(0, -54, -110, -70); visor.close()
    c.drawPath(visor, P((18, 18, 24)))
    c.restore()
    c.restore()


# ------------------------------------------------------------------ passagers / silhouettes
PAL = [(70, 140, 200), (220, 120, 60), (120, 170, 90), (180, 80, 120), (230, 190, 70), (110, 100, 170), (200, 90, 80)]
SKINS = [(238, 196, 160), (200, 146, 104), (150, 100, 70), (110, 72, 50), (246, 210, 180)]
HAIRS = [(40, 30, 28), (120, 70, 40), (200, 160, 90), (90, 90, 96), (30, 24, 22)]


def draw_person(c, x, y, s, seed, t=0.0, walk=0.0, face="neutral", back=False, flip=False):
    r = random.Random(seed)
    coat = PAL[r.randrange(len(PAL))]; skin = SKINS[r.randrange(len(SKINS))]; hair = HAIRS[r.randrange(len(HAIRS))]
    tall = r.uniform(0.9, 1.08)
    c.save(); c.translate(x, y); c.scale(s * (-1 if flip else 1), s * tall)
    ph = t * 7 + seed
    for i, sx in enumerate((-1, 1)):
        sw = math.sin(ph + i * math.pi) * 30 * walk
        limb(c, sx * 26, -200, sx * 24 + sw, -20, 0, (50, 50, 64), 40)
        rrect(c, sx * 24 + sw - 28, -30, sx * 24 + sw + 34, -2, 12, P((30, 28, 34)))
    c.translate(0, -abs(math.sin(ph)) * 8 * walk)
    rrect(c, -80, -440, 80, -180, 60, P(coat))
    for sx in (-1, 1):
        limb(c, sx * 74, -400, sx * 96 + math.sin(ph) * 16 * walk * sx, -230, sx * 10, coat, 36)
        c.drawCircle(sx * 96 + math.sin(ph) * 16 * walk * sx, -226, 16, P(skin))
    c.drawCircle(0, -520, 86, P(skin))
    hs = r.randrange(3)
    if back:
        c.drawCircle(0, -526, 88, P(hair))
    else:
        if hs == 0:
            c.drawOval(skia.Rect(-90, -620, 90, -520), P(hair))
        elif hs == 1:
            pa = skia.Path(); pa.addCircle(0, -540, 90)
            c.save(); c.clipRect(skia.Rect(-120, -650, 120, -540)); c.drawPath(pa, P(hair)); c.restore()
            rrect(c, -96, -560, -70, -430, 12, P(hair)); rrect(c, 70, -560, 96, -430, 12, P(hair))
        else:
            c.drawOval(skia.Rect(-80, -614, 80, -540), P(hair))
        for sx in (-1, 1):
            if face == "scared":
                c.drawCircle(sx * 28, -520, 12, P((255, 255, 255))); c.drawCircle(sx * 28, -520, 5, P(INK))
            else:
                c.drawCircle(sx * 28, -518, 8, P(INK))
        if face == "scared":
            c.drawOval(skia.Rect(-10, -486, 10, -462), P(INK))
        else:
            c.drawLine(-12, -476, 12, -476, P(INK, stroke=4))
    c.restore()


def draw_shadow_figure(c, x, y, s, t=0.0, eyes=1.0, col=(16, 14, 22), sway=1.0):
    """Silhouette dans le noir : on ne voit que la forme et deux yeux pâles."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.rotate(math.sin(t * 1.3) * 3 * sway)
    pa = skia.Path()
    pa.moveTo(-90, 0); pa.lineTo(-100, -420); pa.cubicTo(-110, -470, -60, -480, -50, -470)
    pa.addCircle(0, -540, 84)
    c.drawPath(pa, P(col))
    rrect(c, -100, -460, 100, 0, 50, P(col))
    limb(c, -90, -420, -150, -200 + math.sin(t * 2) * 20, -20, col, 40)
    limb(c, 90, -420, 160, -240 + math.cos(t * 2) * 20, 20, col, 40)
    if eyes > 0:
        for sx in (-1, 1):
            c.drawCircle(sx * 30, -548, 26, P((200, 255, 210), 0.35 * eyes, blur=12))
            c.drawOval(skia.Rect(sx * 30 - 13, -556, sx * 30 + 13, -540), P((220, 255, 225), eyes))
    c.restore()


def draw_stranger(c, x, y, s, t=0.0):
    """L'homme du quai : manteau long, chapeau, main bandée."""
    c.save(); c.translate(x, y); c.scale(s, s)
    for sx in (-1, 1):
        rrect(c, sx * 30 - 22, -200, sx * 30 + 22, -20, 18, P((40, 40, 48)))
        rrect(c, sx * 30 - 30, -32, sx * 30 + 34, -2, 12, P((22, 20, 26)))
    coat = skia.Path(); coat.moveTo(-80, -460); coat.lineTo(80, -460); coat.lineTo(110, -150); coat.lineTo(-110, -150); coat.close()
    c.drawPath(coat, P((92, 80, 70)))
    c.drawLine(0, -440, 0, -160, P((70, 60, 52), stroke=5))
    limb(c, -76, -440, -110, -250, -10, (92, 80, 70), 38)
    c.drawCircle(-110, -246, 18, P((200, 190, 170)))
    limb(c, 76, -440, 120, -250, 10, (92, 80, 70), 38)
    c.drawCircle(120, -244, 22, P((236, 236, 236)))  # bandage
    c.drawCircle(126, -240, 9, P((200, 30, 40)))
    c.drawCircle(0, -540, 76, P((206, 196, 176)))
    for sx in (-1, 1):
        c.drawOval(skia.Rect(sx * 26 - 9, -552, sx * 26 + 9, -536), P(INK))
        c.drawOval(skia.Rect(sx * 26 - 16, -536, sx * 26 + 16, -524), P((150, 130, 140), 0.6))
    c.drawLine(-12, -500, 12, -502, P(INK, stroke=4))
    rrect(c, -110, -604, 110, -584, 10, P((40, 36, 34)))
    rrect(c, -70, -680, 70, -598, 18, P((40, 36, 34)))
    c.restore()
