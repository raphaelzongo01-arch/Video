"""Lou : personnage mascotte des lyric videos.
Signes distinctifs : touffe de cheveux en nuage avec une mèche « antenne » recourbée,
gros casque audio dont les coussinets brillent de la couleur de l'émotion,
hoodie corail trop grand avec un patch étoile, taches de rousseur.

draw_lou(c, x, y, s, face=..., arms=..., mood=..., t=...)  (x, y = point entre les pieds)
"""
import math
import skia

SKIN = (214, 150, 105)
SKIN_D = (188, 124, 84)
HAIR = (38, 34, 58)
HAIR_L = (64, 58, 92)
HOOD = (255, 107, 90)
HOOD_D = (222, 80, 72)
PANTS = (52, 62, 98)
SHOE = (248, 246, 240)
SOLE = (255, 107, 90)
INK = (34, 28, 44)
STAR = (255, 211, 64)
PHONE = (46, 44, 64)
MOODS = {"calm": (120, 200, 255), "love": (255, 120, 170), "sad": (110, 140, 255),
         "joy": (255, 211, 64), "angry": (255, 80, 60)}


def P(rgb, a=1.0, stroke=0, blur=0):
    p = skia.Paint(AntiAlias=True, Color4f=skia.Color4f(rgb[0] / 255, rgb[1] / 255, rgb[2] / 255, a))
    if stroke:
        p.setStyle(skia.Paint.kStroke_Style)
        p.setStrokeWidth(stroke)
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    if blur:
        p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur))
    return p


def rrect(c, x0, y0, x1, y1, r, p):
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(x0, y0, x1, y1), r, r), p)


def star(cx, cy, r):
    pa = skia.Path()
    for i in range(10):
        a = -math.pi / 2 + i * math.pi / 5
        rr = r if i % 2 == 0 else r * 0.45
        (pa.moveTo if i == 0 else pa.lineTo)(cx + rr * math.cos(a), cy + rr * math.sin(a))
    pa.close()
    return pa


def heart(cx, cy, r):
    pa = skia.Path()
    pa.moveTo(cx, cy + r * 0.9)
    pa.cubicTo(cx - r * 1.5, cy - r * 0.1, cx - r * 0.7, cy - r * 1.2, cx, cy - r * 0.45)
    pa.cubicTo(cx + r * 0.7, cy - r * 1.2, cx + r * 1.5, cy - r * 0.1, cx, cy + r * 0.9)
    return pa


def _arm(c, sx, sy, hx, hy, side):
    mx, my = (sx + hx) / 2 + side * 18, (sy + hy) / 2
    pa = skia.Path(); pa.moveTo(sx, sy); pa.quadTo(mx, my, hx, hy)
    c.drawPath(pa, P(HOOD_D, stroke=58))
    c.drawPath(pa, P(HOOD, stroke=50))
    c.drawCircle(hx, hy, 24, P(SKIN))


def _face(c, face, mood, t):
    # coordonnées tête centrées en (0,0), rayon ~110
    ey, ex = 8, 42
    blink = (t % 3.7) < 0.12
    if face in ("neutral", "sing") and not blink:
        for sx in (-1, 1):
            c.drawOval(skia.Rect(sx * ex - 15, ey - 22, sx * ex + 15, ey + 22), P(INK))
            c.drawCircle(sx * ex + 5, ey - 9, 6, P((255, 255, 255)))
    elif face in ("neutral", "sing"):
        for sx in (-1, 1):
            c.drawLine(sx * ex - 14, ey, sx * ex + 14, ey, P(INK, stroke=7))
    elif face in ("happy", "calm"):
        for sx in (-1, 1):
            pa = skia.Path(); pa.moveTo(sx * ex - 16, ey + 6)
            if face == "happy":
                pa.quadTo(sx * ex, ey - 18, sx * ex + 16, ey + 6)
            else:
                pa.quadTo(sx * ex, ey + 16, sx * ex + 16, ey + 2)
            c.drawPath(pa, P(INK, stroke=8))
    elif face == "love":
        for sx in (-1, 1):
            c.drawPath(heart(sx * ex, ey, 24), P((255, 92, 140)))
            c.drawCircle(sx * ex - 7, ey - 8, 5, P((255, 255, 255), 0.9))
    elif face == "sad":
        for sx in (-1, 1):
            c.drawOval(skia.Rect(sx * ex - 13, ey - 12, sx * ex + 13, ey + 20), P(INK))
            c.drawCircle(sx * ex + 4, ey - 2, 5, P((255, 255, 255)))
            c.drawLine(sx * ex - sx * 20, ey - 34, sx * ex + sx * 14, ey - 24, P(INK, stroke=6))
        tear = skia.Path(); tx, ty = ex + 4, ey + 30 + (t * 40) % 40
        tear.moveTo(tx, ty - 14); tear.quadTo(tx + 11, ty + 2, tx, ty + 6); tear.quadTo(tx - 11, ty + 2, tx, ty - 14)
        c.drawPath(tear, P((140, 200, 255)))
    elif face == "shock":
        for sx in (-1, 1):
            c.drawCircle(sx * ex, ey, 20, P((255, 255, 255)))
            c.drawCircle(sx * ex, ey + 2, 10, P(INK))
    # joues + taches de rousseur
    for sx in (-1, 1):
        c.drawOval(skia.Rect(sx * 68 - 20, 42, sx * 68 + 20, 62), P((255, 120, 120), 0.45))
        for dx, dy in ((-8, 30), (2, 36), (10, 29)):
            c.drawCircle(sx * 66 + dx, dy, 3.2, P(SKIN_D))
    # bouche
    my = 60
    if face == "sing" or face == "shock":
        o = 14 + 8 * abs(math.sin(t * 9)) if face == "sing" else 18
        c.drawOval(skia.Rect(-14, my - 6, 14, my - 6 + o * 1.4), P(INK))
        c.drawOval(skia.Rect(-8, my - 6 + o * 0.8, 8, my - 6 + o * 1.3), P((255, 120, 130)))
    elif face == "sad":
        pa = skia.Path(); pa.moveTo(-16, my + 8); pa.quadTo(0, my - 8, 16, my + 8)
        c.drawPath(pa, P(INK, stroke=6))
    elif face == "calm":
        pa = skia.Path(); pa.moveTo(-10, my); pa.quadTo(0, my + 6, 10, my)
        c.drawPath(pa, P(INK, stroke=6))
    else:
        pa = skia.Path(); pa.moveTo(-22, my - 4); pa.quadTo(0, my + 20, 22, my - 4); pa.close()
        c.drawPath(pa, P(INK))


def draw_lou(c, x, y, s=1.0, face="neutral", arms="down", mood="calm", t=0.0, glow=1.0):
    mc = MOODS.get(mood, mood) if isinstance(mood, str) else mood
    c.save(); c.translate(x, y); c.scale(s, s)
    bob = math.sin(t * 2.2) * 4
    # ombre
    c.drawOval(skia.Rect(-120, -14, 120, 14), P((0, 0, 0), 0.25, blur=6))
    # jambes + chaussures
    for sx in (-1, 1):
        rrect(c, sx * 48 - 30, -200, sx * 48 + 30, -40, 22, P(PANTS))
        rrect(c, sx * 52 - 46, -52, sx * 52 + 46, -2, 24, P(SHOE))
        rrect(c, sx * 52 - 46, -16, sx * 52 + 46, -2, 8, P(SOLE))
    c.translate(0, bob)
    # bras (derrière ou devant selon pose)
    sh = -420
    hands = {"down": ((-150, -230), (150, -230)), "open": ((-215, -330), (215, -330)),
             "up": ((-190, -600), (190, -600)), "heart": ((-40, -360), (40, -360)),
             "wave": ((-150, -230), (200, -580 + 30 * math.sin(t * 8)))}[arms]
    # corps : hoodie oversize
    body = skia.Path()
    body.moveTo(-120, sh); body.cubicTo(-170, sh + 40, -175, -230, -150, -180)
    body.lineTo(150, -180); body.cubicTo(175, -230, 170, sh + 40, 120, sh); body.close()
    c.drawPath(body, P(HOOD))
    rrect(c, -152, -215, 152, -175, 20, P(HOOD_D))              # bord côtelé
    rrect(c, -78, -320, 78, -245, 26, P(HOOD_D))                 # poche kangourou
    c.drawPath(star(70, -360, 26), P(STAR))                      # patch étoile
    for sx in (-1, 1):                                           # cordons
        c.drawLine(sx * 26, sh + 10, sx * 30, sh + 90, P((255, 245, 235), stroke=7))
        c.drawCircle(sx * 30, sh + 94, 7, P((255, 245, 235)))
    for i, (hx, hy) in enumerate(hands):
        _arm(c, (-1 if i == 0 else 1) * 120, sh + 40, hx, hy, -1 if i == 0 else 1)
    if arms == "heart":
        c.drawPath(heart(0, -420, 46), P((255, 92, 140)))
    # cou + capuche
    rrect(c, -95, sh - 30, 95, sh + 30, 30, P(HOOD_D))
    # tête
    c.save(); c.translate(0, -560 + math.sin(t * 2.2 + 0.6) * 3)
    c.drawRRect(skia.RRect.MakeRectXY(skia.Rect(-118, -110, 118, 112), 104, 104), P(SKIN))
    for sx in (-1, 1):
        c.drawCircle(sx * 118, 10, 20, P(SKIN))
    # cheveux : nuage + mèche antenne
    for cx, cy, r in ((-90, -70, 52), (-45, -108, 60), (15, -118, 62), (72, -96, 56), (108, -50, 42),
                      (-112, -40, 30), (0, -112, 62), (-60, -78, 34), (60, -82, 32)):
        c.drawCircle(cx, cy, r, P(HAIR))
    for cx, cy, r in ((-40, -130, 16), (30, -140, 14)):
        c.drawCircle(cx, cy, r, P(HAIR_L))
    ant = skia.Path(); sw = math.sin(t * 3) * 8
    ant.moveTo(10, -170); ant.cubicTo(20, -240, 90 + sw, -250, 80 + sw, -205)
    ant.quadTo(74 + sw, -185, 56 + sw, -200)
    c.drawPath(ant, P(HAIR, stroke=18))
    _face(c, face, mood, t)
    # casque : arceau + coussinets lumineux
    band = skia.Path(); band.moveTo(-132, -10); band.cubicTo(-150, -190, 150, -190, 132, -10)
    c.drawPath(band, P(PHONE, stroke=20))
    for sx in (-1, 1):
        if glow > 0:
            c.drawCircle(sx * 140, 15, 70, P(mc, 0.35 * glow, blur=26))
        rrect(c, sx * 140 - 34, -42, sx * 140 + 34, 70, 30, P(PHONE))
        rrect(c, sx * 140 - 22, -26, sx * 140 + 22, 54, 20, P(mc))
        c.drawLine(sx * 140 - 8, -10, sx * 140 - 8, 20, P((255, 255, 255), 0.6, stroke=6))
    c.restore()
    c.restore()
