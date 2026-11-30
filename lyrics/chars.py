"""Personnages des clips : le rappeur (original, inspiré d'une ambiance, pas d'un vrai visage)
et « elle ». Dessin plat, coordonnées locales : pieds en (0, 0), ~760 unités de haut.
"""
import math
import skia
from lou import P, rrect, heart

INK = (24, 20, 28)

R_SKIN = (122, 80, 56)
R_SKIN_D = (96, 60, 42)
R_BEARD = (30, 24, 24)
R_BEANIE = (26, 26, 32)
R_JACKET = (34, 34, 44)
R_JACKET_L = (58, 58, 74)
R_TEE = (238, 236, 232)
R_PANTS = (66, 66, 82)
R_SHOE = (240, 240, 240)
SILVER = (210, 214, 224)

G_SKIN = (198, 140, 100)
G_HAIR = (40, 24, 22)
G_DRESS = (214, 40, 60)
G_DRESS_D = (170, 26, 46)
GOLD = (255, 200, 80)


def _limb(c, x0, y0, x1, y1, bend, col, w, col_d=None):
    mx, my = (x0 + x1) / 2 + bend, (y0 + y1) / 2
    pa = skia.Path(); pa.moveTo(x0, y0); pa.quadTo(mx, my, x1, y1)
    if col_d:
        c.drawPath(pa, P(col_d, stroke=w + 8))
    c.drawPath(pa, P(col, stroke=w))


def _rapper_face(c, face, t, look=0.0):
    ex, ey = 40, 6
    lx = look * 8
    blink = (t % 4.3) < 0.13
    closed = face == "closed" or blink
    for sx in (-1, 1):
        cx = sx * ex + lx
        if closed:
            pa = skia.Path(); pa.moveTo(cx - 15, ey + 2); pa.quadTo(cx, ey + 12, cx + 15, ey + 2)
            c.drawPath(pa, P(INK, stroke=6))
        else:
            c.drawOval(skia.Rect(cx - 15, ey - 13, cx + 15, ey + 17), P((250, 248, 244)))
            c.drawCircle(cx + (2 if face != "sad" else 0), ey + (4 if face == "sad" else 2), 10, P(INK))
            c.drawCircle(cx + 5, ey - 2, 3.5, P((255, 255, 255)))
            # paupière lourde (regard posé / mélancolique)
            lid = skia.Path(); lid.addRect(skia.Rect(cx - 19, ey - 20, cx + 19, ey - 2 + (4 if face == "sad" else 0)))
            c.drawPath(lid, P(R_SKIN))
            c.drawLine(cx - 17, ey - 2 + (4 if face == "sad" else 0), cx + 17, ey - 2 + (4 if face == "sad" else 0), P(INK, stroke=5))
        # sourcils
        if face == "sad":
            c.drawLine(cx - sx * 18, ey - 26, cx + sx * 14, ey - 34, P(R_BEARD, stroke=8))
        elif face == "angry":
            c.drawLine(cx - sx * 18, ey - 36, cx + sx * 14, ey - 24, P(R_BEARD, stroke=8))
        else:
            c.drawLine(cx - 16, ey - 30, cx + 16, ey - 30, P(R_BEARD, stroke=8))
    # nez
    pa = skia.Path(); pa.moveTo(-6 + lx, 22); pa.quadTo(0 + lx, 40, 10 + lx, 36)
    c.drawPath(pa, P(R_SKIN_D, stroke=6))
    # barbe courte qui suit la mâchoire
    beard = skia.Path()
    beard.moveTo(-100, 10); beard.cubicTo(-96, 96, -50, 118, 0, 118); beard.cubicTo(50, 118, 96, 96, 100, 10)
    beard.lineTo(86, 12); beard.cubicTo(80, 80, 40, 96, 0, 96); beard.cubicTo(-40, 96, -80, 80, -86, 12); beard.close()
    c.drawPath(beard, P(R_BEARD))
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-34, 50, 34, 66), 8, 8), P(R_BEARD))  # moustache
    my = 72
    if face == "rap":
        o = 6 + 14 * abs(math.sin(t * 7.3) * math.sin(t * 3.1 + 1))
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-18, my - 4, 18, my - 4 + o), 9, 9), P(INK))
        c.drawRect(skia.Rect(-12, my - 4, 12, my), P((250, 250, 250)))
    elif face == "sad":
        pa = skia.Path(); pa.moveTo(-14, my + 6); pa.quadTo(0, my - 4, 14, my + 6)
        c.drawPath(pa, P(INK, stroke=5))
    elif face == "smile":
        pa = skia.Path(); pa.moveTo(-18, my - 2); pa.quadTo(0, my + 14, 18, my - 2)
        c.drawPath(pa, P(INK, stroke=5))
    else:
        c.drawLine(-14, my + 2, 14, my + 2, P(INK, stroke=5))


def draw_rapper(c, x, y, s=1.0, face="cool", arms="pocket", pose="stand", t=0.0, look=0.0,
                prop_glow=1.0, sway=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    bob = math.sin(t * 2.0) * 3 * sway
    if pose != "drive":
        c.drawOval(skia.Rect(-130, -14, 130, 14), P((0, 0, 0), 0.3, blur=6))
    # jambes
    if pose == "stand":
        for sx in (-1, 1):
            rrect(c, sx * 46 - 32, -220, sx * 46 + 32, -40, 24, P(R_PANTS))
            rrect(c, sx * 50 - 48, -54, sx * 50 + 48, -2, 22, P(R_SHOE))
            c.drawLine(sx * 50 - 30, -22, sx * 50 + 30, -22, P(INK, stroke=4))
    elif pose == "walk":
        for i, sx in enumerate((-1, 1)):
            ph = math.sin(t * 5 + i * math.pi)
            fx = sx * 30 + ph * 50
            _limb(c, sx * 40, -220, fx, -40, 0, R_PANTS, 62)
            rrect(c, fx - 48, -54 + max(0, ph) * -8, fx + 48, -2 + max(0, ph) * -8, 22, P(R_SHOE))
    elif pose == "sit":  # assis face caméra, genoux vers l'avant
        for sx in (-1, 1):
            rrect(c, sx * 56 - 36, -250, sx * 56 + 36, -175, 30, P(R_PANTS))
            rrect(c, sx * 62 - 32, -190, sx * 62 + 32, -40, 24, P(R_PANTS))
            rrect(c, sx * 66 - 48, -54, sx * 66 + 48, -2, 22, P(R_SHOE))
    c.translate(0, bob)
    base = -200 if pose != "sit" else -230
    sh = base - 230
    # bras arrière-plan : coudes
    hands = {
        "pocket": ((-110, base - 30), (110, base - 30)),
        "down": ((-150, base + 20), (150, base + 20)),
        "mic": ((-150, base + 20), (95, sh + 10)),
        "phone": ((-40, sh + 70), (40, sh + 70)),
        "reach": ((-150, base + 20), (240, sh - 40)),
        "wheel": ((-150, sh + 90), (150, sh + 90)),
        "chest": ((-30, sh + 90), (30, sh + 90)),
    }[arms]
    # doudoune
    body = skia.Path()
    body.moveTo(-130, sh); body.cubicTo(-190, sh + 30, -180, base + 10, -160, base + 30)
    body.lineTo(160, base + 30); body.cubicTo(180, base + 10, 190, sh + 30, 130, sh); body.close()
    c.drawPath(body, P(R_JACKET))
    c.save(); c.clipPath(body, doAntiAlias=True)
    for k in range(1, 5):
        yy = sh + k * (base + 30 - sh) / 5
        c.drawLine(-200, yy, 200, yy + 6, P(R_JACKET_L, stroke=5))
    c.restore()
    # t-shirt + chaîne + fermeture
    tee = skia.Path(); tee.moveTo(-44, sh - 4); tee.lineTo(44, sh - 4); tee.lineTo(0, sh + 120); tee.close()
    c.drawPath(tee, P(R_TEE))
    chain = skia.Path(); chain.moveTo(-36, sh); chain.quadTo(0, sh + 100, 36, sh)
    c.drawPath(chain, P(SILVER, stroke=6))
    c.drawCircle(0, sh + 52, 11, P(SILVER))
    c.drawLine(-2, sh + 120, -6, base + 30, P(R_JACKET_L, stroke=4))
    # col montant
    rrect(c, -110, sh - 40, -40, sh + 30, 28, P(R_JACKET_L))
    rrect(c, 40, sh - 40, 110, sh + 30, 28, P(R_JACKET_L))
    # bras
    for i, (hx, hy) in enumerate(hands):
        sx = -1 if i == 0 else 1
        _limb(c, sx * 128, sh + 40, hx, hy, sx * 26, R_JACKET, 66, R_JACKET_L)
        if arms != "pocket":
            c.drawCircle(hx, hy, 24, P(R_SKIN))
    if arms == "phone":
        rrect(c, -46, sh + 10, 46, sh + 150, 14, P((20, 20, 26)))
        rrect(c, -38, sh + 20, 38, sh + 140, 10, P((150, 200, 255), 0.9 * prop_glow + 0.1))
        if prop_glow > 0:
            c.drawCircle(0, sh + 40, 150, P((120, 180, 255), 0.18 * prop_glow, blur=40))
    if arms == "chest":
        c.drawPath(heart(0, sh + 75, 30), P((230, 40, 70)))
    # tête
    c.save(); c.translate(0, sh - 170 + math.sin(t * 2.0 + 0.5) * 2 * sway)
    c.drawRect(skia.Rect(-40, 90, 40, 150), P(R_SKIN_D))  # cou
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-108, -100, 108, 120), 98, 104), P(R_SKIN))
    for sx in (-1, 1):
        c.drawCircle(sx * 106, 12, 20, P(R_SKIN))
    _rapper_face(c, face, t, look)
    if arms == "phone" and prop_glow > 0:  # lumière bleue de l'écran sur le visage
        c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-108, -100, 108, 120), 98, 104),
                    P((120, 170, 255), 0.16 * prop_glow))
    # bonnet
    bn = skia.Path(); bn.moveTo(-116, -24); bn.cubicTo(-120, -170, 120, -170, 116, -24); bn.close()
    c.drawPath(bn, P(R_BEANIE))
    rrect(c, -122, -60, 122, -10, 22, P((40, 40, 50)))
    for k in range(-5, 6):
        c.drawLine(k * 20, -56, k * 20, -14, P((52, 52, 64), stroke=4))
    rrect(c, 54, -50, 86, -24, 4, P((235, 235, 235)))
    c.restore()
    if arms == "mic":
        hx, hy = hands[1]
        c.save(); c.translate(hx, hy); c.rotate(-28)
        rrect(c, -11, -100, 11, 20, 10, P((50, 50, 56)))
        c.drawCircle(0, -112, 30, P((160, 160, 170)))
        for k in (-14, 0, 14):
            c.drawLine(k, -138, k, -86, P((110, 110, 120), stroke=3))
        c.restore()
        c.drawCircle(hx, hy, 24, P(R_SKIN))
    c.restore()


def draw_her(c, x, y, s=1.0, face="smile", t=0.0, back=False, dance=0.0, sil=None):
    """sil = couleur unie pour une silhouette à contre-jour."""
    col = (lambda k: sil) if sil else (lambda k: k)
    c.save(); c.translate(x, y); c.scale(s, s)
    sw = math.sin(t * 3.2) * dance
    c.rotate(sw * 4)
    for sx in (-1, 1):
        _limb(c, sx * 30, -300, sx * 34 + sw * 10 * sx, -20, 0, col(G_SKIN), 34)
        rrect(c, sx * 34 - 26, -30, sx * 34 + 26, -2, 12, P(col((30, 20, 24))))
    # robe
    d = skia.Path(); d.moveTo(-70, -560); d.lineTo(70, -560); d.cubicTo(90, -420, 140 + sw * 30, -320, 120 + sw * 30, -240)
    d.lineTo(-120 + sw * 30, -240); d.cubicTo(-140 + sw * 30, -320, -90, -420, -70, -560); d.close()
    c.drawPath(d, P(col(G_DRESS)))
    if not sil:
        c.drawLine(-60, -470, 60, -470, P(G_DRESS_D, stroke=10))
    # bras
    up = dance > 0.3
    for sx in (-1, 1):
        if up:
            hx, hy = sx * (90 + 20 * math.sin(t * 3.2 + sx)), -820 + 20 * math.cos(t * 3.2 + sx)
        else:
            hx, hy = sx * 92, -330
        _limb(c, sx * 66, -540, hx, hy, sx * 30, col(G_SKIN), 30)
    # tête + cheveux longs
    c.save(); c.translate(0, -650)
    hair = skia.Path(); hair.moveTo(-90, -40); hair.cubicTo(-140, 60, -120, 140, -100 + sw * 20, 170)
    hair.lineTo(100 + sw * 20, 170); hair.cubicTo(120, 140, 140, 60, 90, -40); hair.close()
    c.drawPath(hair, P(col(G_HAIR)))
    c.drawRect(skia.Rect(-26, 60, 26, 110), P(col(G_SKIN)))
    c.drawOval(skia.Rect(-82, -92, 82, 92), P(col(G_SKIN) if not back else col(G_HAIR)))
    if not back and not sil:
        ey = 4
        for sx in (-1, 1):
            if face == "smile":
                pa = skia.Path(); pa.moveTo(sx * 32 - 12, ey + 4); pa.quadTo(sx * 32, ey - 10, sx * 32 + 12, ey + 4)
                c.drawPath(pa, P(INK, stroke=5))
            else:
                c.drawOval(skia.Rect(sx * 32 - 10, ey - 12, sx * 32 + 10, ey + 12), P(INK))
                c.drawCircle(sx * 32 + 3, ey - 4, 3, P((255, 255, 255)))
            c.drawLine(sx * 32 - 12, ey - 8, sx * 32 + 12 + sx * 4, ey - 14, P(INK, stroke=4))
            c.drawOval(skia.Rect(sx * 50 - 14, 30, sx * 50 + 14, 44), P((240, 110, 110), 0.5))
            c.drawCircle(sx * 82, 40, 14, P(GOLD, stroke=4))
        pa = skia.Path(); pa.moveTo(-14, 52); pa.quadTo(0, 64 if face == "smile" else 56, 14, 52)
        c.drawPath(pa, P((180, 40, 60), stroke=7))
    # frange
    fr = skia.Path(); fr.moveTo(-86, -10); fr.cubicTo(-90, -110, 90, -110, 86, -10); fr.cubicTo(40, -60, -20, -70, -86, -10)
    c.drawPath(fr, P(col(G_HAIR)))
    c.restore()
    c.restore()
