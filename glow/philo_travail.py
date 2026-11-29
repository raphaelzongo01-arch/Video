"""Vidéo pédagogique (FR) — « Travailler moins, est-ce vivre mieux ? »
Format 1920×1080, fond sombre animé, voix locale (Kokoro « siwis »), sous-titres en haut,
mots-clés affichés au moment où ils sont expliqués."""
import math, os
import engine
from engine import *
from extras import *

engine.LANG = "fr"
import voice as _V
_V.EL_TAG = "[storytelling] [warm]"   # ton de conteuse
_V.EL_MODEL = "eleven_v3"
_V.EL_TEMPO = 1.0                    # pas d'accélération : débit de conteuse
_V.EL_PAUSE = (0.36, 0.16)            # respirations naturelles
engine.PAUSE_SCENE = 0.5
SEED = 7
SPEED = 1.0
VOICE = "el_jessica"
CACHE = os.path.join(ROOT, "out", "tts_philo_el")
MUSIC = {}
GAP = 0.32             # pause entre deux phrases
SCENE_GAP = 0.75       # pause entre deux scènes

GOLD = (255, 214, 110)
BLUE = (150, 185, 255)
RED = (255, 130, 130)
GREEN = (150, 235, 170)


# ------------------------------------------------------------------ outils de mise en page
def wrap(text, size, tf, maxw):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if text_w(t, tf, size) > maxw and cur:
            lines.append(cur); cur = w
        else:
            cur = t
    if cur:
        lines.append(cur)
    return lines


def para(c, text, x, y, size=34, a=1.0, maxw=1100, tf=None, rgb=WHITE, lh=1.35, align="center"):
    tf = tf or TF_SEMI
    for i, ln in enumerate(wrap(text, size, tf, maxw)):
        draw_text(c, ln, x, y + i * size * lh, size, tf, a=a, rgb=rgb, align=align, glow=0.25)


def term(c, word, x, y, a=1.0, size=96, rgb=WHITE):
    draw_text(c, word, x, y, size, TF_ITAL, a=a, rgb=rgb, glow=0.9)


def pop(c, x, y, k):
    c.save(); c.translate(x, y); c.scale(k, k); c.translate(-x, -y)


def arrow(c, p0, p1, a=1.0, k=1.0, rgb=WHITE, w=3.5):
    if a <= 0 or k <= 0:
        return
    x0, y0 = p0; x1, y1 = p1
    xe, ye = lerp(x0, x1, k), lerp(y0, y1, k)
    line(c, [(x0, y0), (xe, ye)], a, w, 0.8, rgb=rgb)
    ang = math.atan2(ye - y0, xe - x0)
    for s in (-1, 1):
        line(c, [(xe, ye), (xe - 22 * math.cos(ang + s * 0.5), ye - 22 * math.sin(ang + s * 0.5))], a, w, 0.8, rgb=rgb)


def example_tag(c, x, y, a):
    """Étiquette qui distingue clairement un EXEMPLE d'une idée de philosophe."""
    if a > 0:
        rrect(c, x, y, 190, 44, 22, a, stroke=2, glow=0.6, fill=(30, 26, 12), rgb=GOLD)
        draw_text(c, "EXEMPLE", x, y + 7, 18, TF_BOLD, a=a, rgb=GOLD, spacing=4, glow=0.3)


def philo(c, name, x, y, a=1.0, k=1.0, sub=None):
    """Médaillon de philosophe (silhouette stylisée + nom)."""
    if a <= 0:
        return
    pop(c, x, y, k)
    c.drawCircle(x, y, 120, paint((20, 24, 36), a))
    ring(c, x, y, 120, a * 0.9, w=3)
    figure(c, x, y + 70, 1.25, a, lit=0.5, halo=0)
    c.restore()
    draw_text(c, name.upper(), x, y + 175, 34, TF_BOLD, a=a, spacing=6, glow=0.6)
    if sub:
        tag(c, sub, x, y + 215, a * 0.75, 15, 4)


def section(c, T, num, title):
    k = T.pc(0, 0.7, f=eback)
    light_bloom(c, 960, 560, 480, 0.5 * T.pc(0, 0.8))
    pop(c, 960, 520, k)
    circle(c, 960, 520, 70, 1, stroke=3, glow=1)
    draw_text(c, str(num), 960, 545, 76, TF_BOLD, a=1, glow=0.9)
    c.restore()
    para(c, title, 960, 700, 52, a=T.pc(1, 0.6) if len(T.s["chunks"]) > 1 else T.pc(0, 0.6, delay=0.3),
         tf=TF_ITAL, maxw=1300)


def bar_day(c, x, y, w, work_frac, a=1.0, k=1.0, labels=True):
    """Barre de journée : travail (plein) / temps libre."""
    rrect(c, x, y, w, 60, 12, a, stroke=2.5, glow=0.6, fill=(10, 12, 18))
    ww = w * work_frac
    rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - w / 2 + 4, y - 26, ww - 8, 52), 9, 9)
    c.drawRRect(rr, paint(BLUE, 0.55 * a))
    if labels:
        tag(c, "TRAVAIL", x - w / 2 + ww / 2, y + 7, a, 16, 5)
        tag(c, "TEMPS LIBRE", x - w / 2 + ww + (w - ww) / 2, y + 7, a * 0.8, 16, 5)


def coin(c, x, y, a=1.0, s=1.0, label="€"):
    c.save(); c.translate(x, y); c.scale(s, s)
    circle(c, 0, 0, 46, a, stroke=3.5, glow=0.9, rgb=GOLD)
    draw_text(c, label, 0, 14, 40, TF_BOLD, a=a, rgb=GOLD, glow=0.5)
    c.restore()


def heart(c, x, y, s, a, rgb=RED):
    p = skia.Path()
    p.moveTo(x, y + 30 * s); p.cubicTo(x - 60 * s, y - 10 * s, x - 30 * s, y - 50 * s, x, y - 20 * s)
    p.cubicTo(x + 30 * s, y - 50 * s, x + 60 * s, y - 10 * s, x, y + 30 * s); p.close()
    glowdraw(lambda q: c.drawPath(p, q), a, rgb, 1.0, 3.5)


def book_icon(c, x, y, a, s=1.0):
    c.save(); c.translate(x, y); c.scale(s, s)
    for sg in (-1, 1):
        p = skia.Path(); p.moveTo(0, -40); p.quadTo(sg * 35, -55, sg * 70, -40); p.lineTo(sg * 70, 40)
        p.quadTo(sg * 35, 25, 0, 40); p.close()
        glowdraw(lambda q: c.drawPath(p, q), a, WHITE, 0.8, 3)
    c.restore()


def bed(c, x, y, a):
    rrect(c, x, y, 200, 40, 8, a, stroke=3, glow=0.7, fill=(10, 12, 18))
    rrect(c, x - 70, y - 30, 50, 24, 8, a, stroke=2.5, glow=0.5)
    line(c, [(x - 100, y + 20), (x - 100, y + 45)], a, 3, 0); line(c, [(x + 100, y + 20), (x + 100, y + 45)], a, 3, 0)
    draw_text(c, "z", x + 40, y - 50 - 6 * math.sin(engine._G.get("t", 0) * 3), 34, TF_ITAL, a=a, glow=0.6)


def battery(c, x, y, level, a):
    rrect(c, x, y, 150, 70, 10, a, stroke=3, glow=0.7, fill=(10, 12, 18))
    rrect(c, x + 82, y, 12, 26, 3, a, stroke=0, glow=0.4, fill=WHITE)
    col = RED if level < 0.3 else (GOLD if level < 0.6 else GREEN)
    w = 130 * level
    if w > 2:
        rr = skia.RRect.MakeRectXY(skia.Rect.MakeXYWH(x - 65, y - 25, w, 50), 6, 6)
        c.drawRRect(rr, paint(col, 0.8 * a))


def chair(c, x, y, s, a):
    c.save(); c.translate(x, y); c.scale(s, s)
    line(c, [(-30, -70), (-30, 40)], a, 4, 0.6); line(c, [(30, 0), (30, 40)], a, 4, 0.6)
    line(c, [(-30, 0), (30, 0)], a, 4, 0.6); line(c, [(-30, -70), (-10, -70)], a, 4, 0.6)
    c.restore()


def curve(c, pts, a=1.0, k=1.0, rgb=WHITE, w=3.5):
    line(c, pts, a, w, 1.0, rgb=rgb, progress=max(0.001, k), smooth=True)


def pause_timer(c, T, x=960, y=880):
    """Petit chrono pendant la pause avant la réponse."""
    end = T.s["chunks"][-1]["end"] - T.s["start"]
    d = T.t - end
    if d > 0.1:
        n = max(0, 3 - int(d))
        k = clamp(d)
        ring(c, x, y, 50, 0.6, w=2.5)
        draw_text(c, str(max(1, n)), x, y + 18, 50, TF_BOLD, a=0.9, glow=0.7)
        tag(c, "À TOI DE RÉPONDRE", x, y + 90, 0.7, 15, 5)


# ------------------------------------------------------------------ 0 — titre
def s_title(c, T):
    light_bloom(c, 960, 560, 600, 0.6 * T.pc(0, 1.0))
    para(c, "Travailler moins,", 960, 470, 84, a=T.pc(0, 0.8), tf=TF_ITAL, maxw=1500)
    para(c, "est-ce vivre mieux ?", 960, 580, 84, a=T.pc(0, 0.8, delay=0.4), tf=TF_ITAL, maxw=1500)
    tag(c, "PHILOSOPHIE · LE TRAVAIL ET LE BONHEUR", 960, 700, T.pc(0, 0.6, delay=0.8) * 0.8, 18, 6)


# ------------------------------------------------------------------ 1 — situation concrète
def s_imagine(c, T):
    figure(c, 960, 900, 1.2, T.pc(0, 0.5), lit=0.3)
    k = T.pc(1, 1.2, f=ease)
    bar_day(c, 960, 560, 1100, lerp(0.62, 0.44, k), T.pc(0, 0.5))
    if k > 0:
        draw_text(c, "− 2 h", 960 - 550 + 1100 * 0.53, 480, 44, TF_BOLD, a=k, rgb=GOLD, glow=0.8)


def s_free(c, T):
    bar_day(c, 960, 420, 1100, 0.44, 1, labels=False)
    tag(c, "TEMPS LIBRE GAGNÉ", 960 + 140, 427, 0.8, 16, 5)
    xs = [560, 960, 1360]
    for i, x in enumerate(xs):
        k = T.pc(i, 0.5, f=eback)
        if k <= 0:
            continue
        pop(c, x, 720, k)
        if i == 0:
            bed(c, x, 740, k)
        elif i == 1:
            for j in range(3):
                figure(c, x - 70 + j * 70, 790, 0.8, k, lit=0.4)
        else:
            figure(c, x - 40, 790, 0.9, k, lit=0.5, arms="up")
            circle(c, x + 60, 700, 26, k, stroke=3, glow=0.8)
        c.restore()
        tag(c, ["DORMIR", "VOIR SES AMIS", "FAIRE DU SPORT"][i], x, 860, k * 0.85, 16, 5)


def s_better(c, T):
    k = T.pc(0, 0.8)
    light_bloom(c, 960, 640, 480, 0.6 * k)
    figure(c, 960, 860, 1.4, 1, lit=k, arms="up" if k > 0.6 else "down")
    for i in range(8):
        a = i * math.pi / 4 + T.t * 0.3
        star4(c, 960 + 300 * math.cos(a), 640 + 200 * math.sin(a), 10, k * 0.8)


def s_doubt(c, T):
    figure(c, 960, 880, 1.2, 1, lit=0.3)
    k1 = T.pc(0, 0.5, f=eback)
    if k1 > 0:
        pop(c, 600, 600, k1)
        coin(c, 600, 600, k1, 1.4)
        draw_text(c, "−", 690, 560, 60, TF_BOLD, a=k1, rgb=RED, glow=0.8)
        c.restore()
        tag(c, "MOINS D'ARGENT ?", 600, 720, k1 * 0.85, 17, 5)
    k2 = T.pc(1, 0.5, f=eback)
    if k2 > 0:
        pop(c, 1320, 600, k2)
        heart(c, 1320, 600, 1.4 + 0.08 * math.sin(T.t * 5), k2)
        c.restore()
        tag(c, "UN TRAVAIL QU'ON ADORE ?", 1320, 720, k2 * 0.85, 17, 5)


def s_question(c, T):
    k = T.pc(1, 0.6, f=eback)
    pop(c, 960, 600, k)
    draw_text(c, "?", 960, 680, 260, TF_ITAL, a=k, glow=1.0)
    c.restore()
    figure(c, 760, 900, 1.0, 1, dim=0.2)


def s_notions(c, T):
    k1 = T.pc(1, 0.5, f=eback); k2 = T.pc(2, 0.5, f=eback)
    if k1 > 0:
        pop(c, 620, 600, k1); boxed(c, "LE TRAVAIL", 620, 600, k1, 30, 6, 34); c.restore()
    if k2 > 0:
        pop(c, 1300, 600, k2); boxed(c, "LE BONHEUR", 1300, 600, k2, 30, 6, 34); c.restore()
    if k2 > 0:
        kk = T.pc(2, 0.8, delay=0.3)
        dashed(c, [(800, 600), (1120, 600)], 0.6 * kk, 2, progress=kk)
        draw_text(c, "?", 960, 590, 50, TF_ITAL, a=kk, glow=0.8)


# ------------------------------------------------------------------ 2 — les mots
def s_words(c, T):
    words = ["travail", "bonheur", "plaisir", "contrainte", "pénibilité", "épanouissement", "moyen", "fin", "loisir"]
    for i, w in enumerate(words):
        k = T.pc(1, 0.4, delay=i * 0.12)
        x = 420 + (i % 3) * 540; y = 440 + (i // 3) * 170
        draw_text(c, w, x, y, 56, TF_ITAL, a=k * 0.9, glow=0.6)


def s_travail(c, T):
    term(c, "travail", 960, 360, T.pc(0, 0.5))
    para(c, "Activité par laquelle l'être humain transforme son environnement.", 960, 440, 34,
         a=T.pc(1, 0.6), maxw=1200)
    grid = [("PHYSIQUE", 2), ("INTELLECTUEL", 2), ("RÉMUNÉRÉ", 3), ("NON RÉMUNÉRÉ", 3)]
    for i, (lab, ch) in enumerate(grid):
        k = T.pc(ch, 0.45, delay=(i % 2) * 0.35, f=eback)
        x = 760 + (i % 2) * 400; y = 600 + (i // 2) * 90
        if k > 0:
            pop(c, x, y, k); boxed(c, lab, x, y, k, 18, 5, 22); c.restore()
    k = T.pc(4, 0.5)
    example_tag(c, 960, 820, k)
    if k > 0:
        book_icon(c, 700, 925, k, 0.6)
        para(c, "Réviser, c'est aussi travailler.", 1100, 932, 30, a=T.pc(5, 0.5), maxw=600)


def s_bonheur(c, T):
    term(c, "bonheur", 520, 380, T.pc(0, 0.5))
    para(c, "Satisfaction globale et durable de sa vie.", 520, 450, 30, a=T.pc(1, 0.5), maxw=640)
    term(c, "plaisir", 1400, 380, T.pc(2, 0.5))
    para(c, "Expérience agréable, souvent momentanée.", 1400, 450, 30, a=T.pc(3, 0.5), maxw=640)
    # frise : le bonheur dure, le plaisir est un pic
    line(c, [(300, 860), (1620, 860)], 0.4, 2, 0)
    tag(c, "TEMPS →", 1560, 900, 0.5, 14, 4)
    kb = T.pc(1, 2.0, f=ease)
    curve(c, [(320, 800), (700, 720), (1100, 700), (1600, 690)], 0.9, kb, BLUE)
    kp = T.pc(3, 1.0, f=ease)
    curve(c, [(820, 855), (880, 845), (920, 620), (960, 845), (1020, 855)], 0.9, kp, GOLD)
    example_tag(c, 960, 960, T.pc(4, 0.5))
    if T.pc(4, 0.1) > 0:
        tag(c, "UN BON REPAS = PLAISIR", 960, 590, T.pc(4, 0.5), 15, 4)
        tag(c, "UNE VIE QUI TE SATISFAIT = BONHEUR", 1380, 650, T.pc(5, 0.5), 15, 4)


def s_contrainte(c, T):
    term(c, "contrainte", 560, 360, T.pc(0, 0.5))
    para(c, "Obligation qui limite notre liberté de choix.", 560, 430, 30, a=T.pc(1, 0.5), maxw=660)
    k = T.pc(1, 0.6)
    figure(c, 560, 820, 1.2, 1, lit=0.2)
    if k > 0:
        rrect(c, 560, 740, 300, 260, 16, k, stroke=3, glow=0.8)
        for i in range(5):
            line(c, [(440 + i * 60, 612), (440 + i * 60, 868)], k * 0.5, 2, 0)
    term(c, "pénibilité", 1360, 360, T.pc(2, 0.5))
    para(c, "Caractère fatigant ou douloureux d'une activité.", 1360, 430, 30, a=T.pc(3, 0.5), maxw=660)
    k2 = T.pc(3, 0.8, f=ease)
    figure(c, 1360, 860, 1.2, 1, dim=0.3 * k2)
    if k2 > 0:
        rrect(c, 1360, 640 + 40 * k2, 180, 70, 10, k2, stroke=3, glow=0.7, fill=(10, 12, 18))
        draw_text(c, "50 kg", 1360, 652 + 40 * k2, 26, TF_BOLD, a=k2, glow=0.3)
    example_tag(c, 960, 990, T.pc(4, 0.5))


def s_epanouissement(c, T):
    term(c, "épanouissement", 960, 360, T.pc(0, 0.5))
    para(c, "Sentiment de développer ses capacités et de se réaliser.", 960, 430, 32, a=T.pc(1, 0.5),
         maxw=1200)
    k = T.pc(1, 2.4, f=ease)
    light_bloom(c, 960, 720, 400 * k + 1, 0.6 * k)
    figure(c, 960, 860, 0.9 + 0.6 * k, 1, lit=k, arms="up" if k > 0.8 else "down")
    for i in range(10):
        a = i * math.pi / 5
        r0, r1 = 180, 180 + 90 * k
        line(c, [(960 + r0 * math.cos(a), 720 + r0 * math.sin(a)), (960 + r1 * math.cos(a), 720 + r1 * math.sin(a))],
             k * 0.6, 2.5, 0.6)


def s_moyen_fin(c, T):
    k1 = T.pc(0, 0.5, f=eback)
    if k1 > 0:
        pop(c, 600, 560, k1); boxed(c, "MOYEN", 600, 560, k1, 30, 6, 34); c.restore()
        pop(c, 1320, 560, k1); boxed(c, "FIN", 1320, 560, k1, 30, 6, 34); c.restore()
    arrow(c, (720, 560), (1210, 560), 0.9, T.pc(1, 0.8, f=ease))
    para(c, "permet d'atteindre un objectif", 600, 660, 26, a=T.pc(1, 0.5), maxw=420)
    para(c, "recherchée pour elle-même", 1320, 660, 26, a=T.pc(2, 0.5), maxw=420)
    k3 = T.pc(3, 0.5)
    example_tag(c, 960, 800, k3)
    if k3 > 0:
        coin(c, 600, 900, k3, 0.9)
        para(c, "l'argent", 700, 912, 30, a=k3, align="left", maxw=300)
    k4 = T.pc(4, 0.5)
    if k4 > 0:
        heart(c, 1260, 905, 0.6, k4, GOLD)
        para(c, "être heureux", 1310, 912, 30, a=k4, align="left", maxw=300)


def s_loisir(c, T):
    term(c, "loisir", 960, 360, T.pc(0, 0.5))
    para(c, "Temps libéré des tâches nécessaires.", 960, 430, 32, a=T.pc(1, 0.5), maxw=1200)
    k = T.pc(3, 0.5)
    if k > 0:
        tag(c, "PAS SEULEMENT SE DIVERTIR", 960, 540, k, 18, 6)
    items = [("RÉFLÉCHIR", 560), ("APPRENDRE", 960), ("SE CULTIVER", 1360)]
    for i, (lab, x) in enumerate(items):
        kk = T.pc(4, 0.5, delay=i * 0.4, f=eback)
        if kk <= 0:
            continue
        pop(c, x, 720, kk)
        if i == 0:
            bubble(c, x, 690, "…", kk, 30); figure(c, x, 820, 0.8, kk, lit=0.5)
        elif i == 1:
            book_icon(c, x, 740, kk)
        else:
            for j in range(3):
                star4(c, x - 50 + j * 50, 720 - 20 * (j % 2), 14, kk)
        c.restore()
        tag(c, lab, x, 880, kk * 0.85, 17, 5)


def s_distinction(c, T):
    tag(c, "À RETENIR", 960, 330, T.pc(0, 0.5), 20, 8)
    line(c, [(300, 760), (1620, 760)], 0.35, 2, 0)
    tag(c, "TEMPS →", 1560, 800, 0.5, 14, 4)
    k1 = T.pc(1, 1.4, f=ease)
    curve(c, [(340, 700), (600, 860), (860, 900)], 0.9, k1, RED)
    if k1 > 0:
        tag(c, "EFFORT, PEINE", 600, 950, k1 * 0.85, 16, 5)
    k2 = T.pc(2, 1.6, f=ease)
    curve(c, [(860, 900), (1150, 700), (1580, 470)], 0.9, k2, GREEN)
    if k2 > 0:
        tag(c, "BONHEUR", 1400, 470, k2 * 0.9, 18, 6)
    example_tag(c, 960, 420, T.pc(3, 0.5))
    if T.pc(3, 0.1) > 0:
        book_icon(c, 600, 640, T.pc(3, 0.5), 0.6)
    k5 = T.pc(5, 0.5, f=eback)
    if k5 > 0:
        figure(c, 1500, 470 + 90, 1.0, k5, lit=1, arms="up")


# ------------------------------------------------------------------ 3 — le travail comme peine
def s_sec1(c, T):
    section(c, T, 1, "Le travail peut être une peine")


def s_moins(c, T):
    figure(c, 560, 860, 1.3, 1, lit=0.4)
    items = [("MOINS DE FATIGUE", 2), ("MOINS DE CONTRAINTES", 3), ("PLUS DE TEMPS CHOISI", 4)]
    for i, (lab, ch) in enumerate(items):
        k = T.pc(ch, 0.5, f=eback)
        y = 520 + i * 130
        if k > 0:
            check(c, 900, y, 22 * k, k)
            draw_text(c, lab, 950, y + 12, 34, TF_BOLD, a=k, align="left", glow=0.4)


def s_genese(c, T):
    k = T.pc(1, 0.6, f=eback)
    if k > 0:
        pop(c, 560, 600, k)
        rrect(c, 560, 600, 260, 330, 12, k, stroke=3, glow=0.8, fill=(12, 12, 18))
        draw_text(c, "GENÈSE", 560, 560, 34, TF_BOLD, a=k, spacing=5, glow=0.5)
        tag(c, "RÉCIT BIBLIQUE", 560, 620, k * 0.7, 14, 4)
        c.restore()
    k2 = T.pc(2, 1.0)
    line(c, [(980, 880), (1600, 880)], 0.5 * k2, 2, 0.3)
    for i in range(6):
        line(c, [(1020 + i * 100, 880), (1060 + i * 100, 850)], k2 * 0.4, 2, 0)
    figure(c, 1200, 880, 1.2, k2, dim=0.3)
    for j in range(3):
        f = (T.t * 0.8 + j / 3) % 1
        c.drawCircle(1240 + j * 12, 760 + 50 * f, 5, paint(BLUE, k2 * (1 - f)))
    tag(c, "PEINE NÉCESSAIRE POUR SUBSISTER", 1290, 960, T.pc(3, 0.5) * 0.9, 16, 5)


def s_aristote(c, T):
    philo(c, "Aristote", 420, 560, T.pc(0, 0.5), eback(T.pc(0, 0.5)), sub="IVe SIÈCLE AV. J.-C.")
    k = T.pc(2, 0.5, f=eback)
    if k > 0:
        pop(c, 900, 600, k); boxed(c, "TRAVAIL", 900, 600, k, 26, 6, 30); c.restore()
        pop(c, 1500, 600, k); boxed(c, "LOISIR", 1500, 600, k, 26, 6, 30); c.restore()
        arrow(c, (1010, 600), (1390, 600), 0.9, T.pc(2, 0.8, f=ease, delay=0.2))
    km = T.pc(3, 0.5)
    if km > 0:
        draw_text(c, "moyen", 900, 700, 44, TF_ITAL, a=km, rgb=BLUE, glow=0.8)
    kf = T.pc(4, 0.5)
    if kf > 0:
        draw_text(c, "fin", 1500, 700, 44, TF_ITAL, a=kf, rgb=GOLD, glow=0.8)
    tag(c, "IDÉE DU COURS : ON TRAVAILLE POUR OBTENIR DU LOISIR", 1200, 400, T.pc(2, 0.5) * 0.75, 14, 4)


def s_piege(c, T):
    philo(c, "Aristote", 420, 560, 1, 1)
    tag(c, "ATTENTION AU PIÈGE", 1200, 380, T.pc(0, 0.5), 20, 7)
    k = T.pc(1, 0.5)
    if k > 0:
        draw_text(c, "le loisir, ce n'est pas seulement se divertir", 1200, 520, 44, TF_ITAL, a=k, glow=0.7)
    k2 = T.pc(3, 0.5, f=eback)
    if k2 > 0:
        pop(c, 1000, 760, k2); bubble(c, 1000, 730, "pensée", k2, 24); c.restore()
        pop(c, 1400, 760, k2); book_icon(c, 1400, 760, k2, 0.8); c.restore()
        tag(c, "LA PENSÉE", 1000, 860, k2 * 0.85, 16, 5)
        tag(c, "LA CULTURE", 1400, 860, k2 * 0.85, 16, 5)


def s_epuise(c, T):
    example_tag(c, 960, 340, T.pc(0, 0.5))
    k = T.pc(1, 0.6)
    figure(c, 760, 860, 1.3, k, dim=0.5 * (1 - T.pc(2, 1.5)), lit=T.pc(2, 1.5) * 0.8)
    lvl = lerp(0.12, 0.95, T.pc(2, 1.8, f=ease))
    battery(c, 1200, 680, lvl, k)
    tag(c, "REPOS", 1200, 760, T.pc(2, 0.5) * 0.8, 16, 5)
    k4 = T.pc(3, 0.6, f=eback)
    if k4 > 0:
        pop(c, 960, 480, k4)
        boxed(c, "ICI : TRAVAILLER MOINS = VIVRE MIEUX", 960, 480, k4, 20, 4, 26)
        c.restore()


# ------------------------------------------------------------------ 4 — contrainte bénéfique
def s_sec2(c, T):
    section(c, T, 2, "Une contrainte peut être bénéfique")


def s_kant(c, T):
    philo(c, "Kant", 420, 560, T.pc(0, 0.5), eback(T.pc(0, 0.5)), sub="XVIIIe SIÈCLE")
    items = [("SE DISCIPLINER", 1), ("POURSUIVRE UN BUT", 2), ("APPRÉCIER LE REPOS APRÈS L'EFFORT", 3)]
    for i, (lab, ch) in enumerate(items):
        k = T.pc(ch, 0.5, f=eback)
        y = 460 + i * 150
        if k > 0:
            check(c, 820, y, 22 * k, k)
            draw_text(c, lab, 870, y + 12, 34, TF_BOLD, a=k, align="left", glow=0.4)
    tag(c, "IDÉE DU COURS : LE TRAVAIL NOUS FORME", 1200, 900, T.pc(1, 0.5) * 0.7, 14, 4)


def s_sport(c, T):
    example_tag(c, 960, 340, T.pc(0, 0.5))
    k = T.pc(1, 1.0)
    pts = [(360, 880), (760, 860), (1100, 760), (1400, 600), (1600, 520)]
    p = make_path(pts, True)
    q = 0.15 + 0.7 * T.pc(1, T.dur - 1.0, f=ease)
    curve(c, pts, 0.5, k)
    x, y = point_on(p, q)
    tired = T.pc(2, 0.5) * (1 - T.pc(3, 0.6))
    figure(c, x, y, 1.0, k, lit=0.3 + 0.7 * T.pc(3, 0.8), dim=0.4 * tired)
    if tired > 0:
        tag(c, "FATIGUE", x, y - 140, tired, 16, 5)
    k4 = T.pc(4, 0.6, f=eback)
    if k4 > 0:
        star4(c, 1600, 440, 30 * k4, k4)
        tag(c, "SATISFACTION DURABLE", 1500, 380, k4, 16, 5)


def s_pas_plaisir(c, T):
    k = T.pc(0, 0.5)
    line(c, [(300, 860), (1620, 860)], 0.4, 2, 0)
    curve(c, [(820, 855), (880, 845), (920, 620), (960, 845), (1020, 855)], 0.8, k, GOLD)
    curve(c, [(320, 800), (700, 720), (1100, 700), (1600, 690)], 0.9, T.pc(0, 1.5, f=ease), BLUE)
    tag(c, "PLAISIR IMMÉDIAT", 920, 580, k * 0.9, 16, 5)
    tag(c, "BONHEUR", 1500, 650, T.pc(0, 0.5, delay=1.0) * 0.9, 16, 5)
    draw_text(c, "le bonheur ne se réduit pas au plaisir immédiat", 960, 460, 46, TF_ITAL, a=T.pc(0, 0.6, delay=0.6), glow=0.7)


def s_ressources(c, T):
    figure(c, 560, 860, 1.2, 1, lit=0.3)
    k = T.pc(1, 0.6)
    n = int(1 + 6 * T.pc(1, 1.2, f=lambda v: clamp(v)) - 3 * T.pc(3, 1.0, f=ease))
    for i in range(max(1, n)):
        coin(c, 900 + (i % 4) * 100, 820 - (i // 4) * 100, k, 0.8)
    tag(c, "RESSOURCES", 1050, 900, k * 0.85, 16, 5)
    k2 = T.pc(2, 0.5, f=eback)
    if k2 > 0:
        pop(c, 1450, 600, k2)
        rrect(c, 1450, 600, 160, 120, 12, k2, stroke=3, glow=0.7)
        line(c, [(1390, 610), (1440, 560), (1470, 600), (1510, 560)], k2, 3, 0.5)
        c.restore()
        tag(c, "PROJETS", 1450, 700, k2 * 0.85, 16, 5)
    k4 = T.pc(4, 0.6, f=eback)
    if k4 > 0:
        pop(c, 1100, 450, k4)
        boxed(c, "PAS AUTOMATIQUE : DÉPEND DE LA RÉMUNÉRATION", 1100, 450, k4, 18, 3, 24)
        c.restore()


# ------------------------------------------------------------------ 5 — le travail comme joie
def s_sec3(c, T):
    section(c, T, 3, "Le travail peut être une joie")


def s_nietzsche(c, T):
    philo(c, "Nietzsche", 420, 560, T.pc(0, 0.5), eback(T.pc(0, 0.5)), sub="XIXe SIÈCLE")
    k = T.pc(1, 0.5)
    coin(c, 900, 520, k * (1 - 0.6 * T.pc(2, 0.6)), 1.0)
    tag(c, "PAS SEULEMENT LE SALAIRE", 900, 620, k * 0.8, 15, 4)
    k2 = T.pc(2, 0.6, f=eback)
    if k2 > 0:
        pop(c, 1400, 520, k2)
        heart(c, 1400, 520, 1.3 + 0.08 * math.sin(T.t * 4), k2, GOLD)
        c.restore()
        tag(c, "AIMER L'ACTIVITÉ ELLE-MÊME", 1400, 620, k2 * 0.85, 15, 4)
    k3 = T.pc(3, 0.6)
    if k3 > 0:
        draw_text(c, "surtout quand elle est créatrice", 1150, 800, 44, TF_ITAL, a=k3, glow=0.7)


def s_artiste(c, T):
    example_tag(c, 960, 340, T.pc(0, 0.5))
    k = T.pc(1, 0.5)
    rrect(c, 1150, 640, 420, 300, 8, k, stroke=3, glow=0.7, fill=(10, 12, 18))
    line(c, [(1060, 790), (1150, 960)], k * 0.6, 3, 0); line(c, [(1240, 790), (1150, 960)], k * 0.6, 3, 0)
    ks = T.pc(1, T.dur - 1.5, f=ease)
    curve(c, [(990, 700), (1060, 560), (1150, 660), (1240, 540), (1310, 640)], 0.9, ks, GOLD, 5)
    curve(c, [(1000, 740), (1100, 700), (1200, 740), (1300, 690)], 0.8, clamp(ks * 1.4 - 0.4), BLUE, 4)
    figure(c, 700, 880, 1.3, 1, lit=0.4 + 0.5 * T.pc(2, 0.8))
    k4 = T.pc(3, 0.6, f=eback)
    if k4 > 0:
        pop(c, 960, 460, k4)
        boxed(c, "DIFFICILE ≠ DÉTESTÉ", 960, 460, k4, 22, 5, 26)
        c.restore()


def s_mieux(c, T):
    k1 = T.pc(1, 0.5, f=eback); k2 = T.pc(2, 0.5, f=eback)
    if k1 > 0:
        pop(c, 640, 600, k1); boxed(c, "TRAVAILLER MOINS", 640, 600, k1 * (1 - 0.4 * k2), 26, 5, 30); c.restore()
    if k2 > 0:
        pop(c, 1280, 600, k2)
        light_bloom(c, 1280, 600, 300, 0.5 * k2)
        boxed(c, "TRAVAILLER MIEUX", 1280, 600, k2, 26, 5, 30)
        c.restore()
        draw_text(c, "?", 960, 615, 70, TF_ITAL, a=k2, glow=0.8)


def s_nuance1(c, T):
    tag(c, "NUANCE", 960, 360, T.pc(0, 0.5), 22, 8)
    for i in range(5):
        lit = 0.9 if i == 2 else 0
        figure(c, 560 + i * 200, 800, 1.0, T.pc(1, 0.5, delay=i * 0.1), lit=lit, dim=0 if i == 2 else 0.45)
    if T.pc(1, 0.1) > 0:
        heart(c, 960, 590, 0.7, T.pc(1, 0.5), GOLD)
    k = T.pc(2, 0.6, f=eback)
    if k > 0:
        pop(c, 960, 480, k); boxed(c, "L'ORGANISATION DU TRAVAIL COMPTE", 960, 480, k, 20, 4, 26); c.restore()


# ------------------------------------------------------------------ 6 — Marx et l'aliénation
def s_marx(c, T):
    philo(c, "Marx", 960, 560, T.pc(0, 0.5), eback(T.pc(0, 0.5)), sub="XIXe SIÈCLE · CRITIQUE DU TRAVAIL ALIÉNÉ")


def s_fabrique(c, T):
    line(c, [(500, 860), (1500, 860)], 0.6, 3, 0.6)
    for i in range(8):
        x = 520 + ((i * 130 + T.t * 60) % 980)
        line(c, [(x, 860), (x + 20, 880)], 0.3, 2, 0)
    figure(c, 700, 840, 1.2, 1, dim=0.5 * T.pc(4, 1.2), lit=0.4 * (1 - T.pc(4, 1.0)))
    k = T.pc(1, 0.5)
    ox = lerp(800, 1450, T.pc(3, 1.6, f=ease))
    rrect(c, ox, 820, 70, 70, 10, k, stroke=3, glow=0.8, fill=(12, 14, 20))
    k2 = T.pc(2, 0.5)
    if k2 > 0:
        bubble(c, 1000, 560, "Fais comme ça.", k2, 22)
        check(c, 700, 630, 18, k2, ok=False)
        tag(c, "TU NE DÉCIDES PAS", 700, 700, k2 * 0.8, 14, 4)
    k3 = T.pc(3, 0.5)
    if k3 > 0:
        figure(c, 1550, 840, 1.0, k3, lit=0.3)
        tag(c, "LE RÉSULTAT NE T'APPARTIENT PAS", 1300, 960, k3 * 0.85, 15, 4)
    k4 = T.pc(4, 0.6)
    if k4 > 0:
        draw_text(c, "extérieur à toi", 700, 470, 48, TF_ITAL, a=k4, glow=0.7)


def s_defs(c, T):
    cards = [("salariat", "Travailler pour un employeur contre un salaire.", 1, 2),
             ("force de travail", "Capacités physiques et intellectuelles mises à disposition de l'employeur.", 3, 4),
             ("aliénation", "Devenir étranger à son activité et au produit de son travail, qui nous échappe.", 6, 7)]
    for i, (w, d, c0, c1) in enumerate(cards):
        x = 420 + i * 540
        k = T.pc(c0, 0.5, f=eback)
        if k <= 0:
            continue
        rrect(c, x, 650, 480, 440, 18, k, stroke=2.5, glow=0.6, fill=(12, 14, 20))
        draw_text(c, w, x, 520, 50 if len(w) < 12 else 42, TF_ITAL, a=k, glow=0.8,
                  rgb=GOLD if w == "aliénation" else WHITE)
        para(c, d, x, 600, 27, a=T.pc(c1, 0.6), maxw=400)


def s_nuance2(c, T):
    philo(c, "Marx", 420, 560, 1, 1)
    k = T.pc(1, 0.5)
    if k > 0:
        draw_text(c, "travail aliéné", 1200, 500, 60, TF_ITAL, a=k, rgb=GOLD, glow=0.8)
        tag(c, "= UNE CRITIQUE DE CERTAINES CONDITIONS", 1200, 570, k * 0.8, 15, 4)
    k2 = T.pc(2, 0.6, f=eback)
    if k2 > 0:
        pop(c, 1200, 760, k2)
        boxed(c, "PAS : « TOUT SALARIÉ EST MALHEUREUX »", 1200, 760, k2, 18, 3, 24)
        c.restore()


def s_taylor(c, T):
    k = T.pc(0, 0.6)
    line(c, [(320, 860), (1600, 860)], 0.6 * k, 3, 0.6)
    for i in range(5):
        x = 440 + i * 270
        figure(c, x, 840, 1.0, k, dim=0.4 * T.pc(5, 1.0), lit=0.3 * (1 - T.pc(5, 1.0)))
        kk = T.pc(2, 0.5, delay=i * 0.15)
        if kk > 0:
            tag(c, f"TÂCHE {i + 1}", x, 940, kk * 0.8, 14, 4)
    for j in range(4):
        x = 360 + ((j * 330 + T.t * 120) % 1240)
        rrect(c, x, 800, 50, 50, 8, k * 0.8, stroke=2.5, glow=0.6, fill=(12, 14, 20))
    tag(c, "DIVISION DU TRAVAIL", 760, 420, T.pc(0, 0.5), 18, 6)
    tag(c, "TAYLORISME", 1160, 420, T.pc(1, 0.5), 18, 6)
    if T.pc(3, 0.1) > 0:
        for r in range(3):
            ring(c, 960, 600, 30 + ((T.t * 60 + r * 40) % 120), 0.3 * T.pc(3, 0.5))
        tag(c, "RÉPÉTITIF", 960, 610, T.pc(3, 0.5), 16, 5)
    k4 = T.pc(4, 0.5)
    if k4 > 0:
        check(c, 520, 560, 18, k4); tag(c, "EFFICACITÉ", 520, 610, k4 * 0.85, 16, 5)
    k5 = T.pc(5, 0.5)
    if k5 > 0:
        check(c, 1400, 560, 18, k5, ok=False); tag(c, "AUTONOMIE ET SENS EN DANGER", 1400, 610, k5 * 0.85, 15, 4)


def s_artisan(c, T):
    tag(c, "L'ANECDOTE DU COURS", 960, 340, T.pc(0, 0.5), 18, 6)
    k = T.pc(1, 0.5)
    n = int(1 + 4 * T.pc(1, 1.4, f=lambda v: clamp(v)))
    for i in range(n):
        x = 500 + i * 230
        chair(c, x, 700, 1.1, k)
        price = 100 + 40 * i * (i + 1) // 2
        if T.pc(2, 0.1) > 0:
            draw_text(c, f"{price} €", x, 800, 26, TF_BOLD, a=T.pc(2, 0.5, delay=i * 0.15), rgb=GOLD, glow=0.5)
        mood = 1 - i / 4
        if T.pc(4, 0.1) > 0:
            heart(c, x, 560, 0.35 * (0.4 + mood), T.pc(4, 0.5) * (0.3 + 0.7 * mood), RED)
    tag(c, "PRIX PROPORTIONNELLEMENT PLUS ÉLEVÉ", 960, 870, T.pc(2, 0.5) * 0.8, 15, 4)
    k5 = T.pc(5, 0.6, f=eback)
    if k5 > 0:
        pop(c, 960, 460, k5)
        boxed(c, "L'ARGENT N'EST PAS LA SEULE CHOSE QUI COMPTE", 960, 460, k5, 18, 3, 24)
        c.restore()


# ------------------------------------------------------------------ 7 — récapitulatif et quiz
def s_recap_title(c, T):
    light_bloom(c, 960, 560, 480, 0.5 * T.pc(0, 0.8))
    draw_text(c, "Récapitulatif", 960, 590, 90, TF_ITAL, a=T.pc(0, 0.6), glow=0.9)


def s_recap(c, T):
    rows = [("ARISTOTE", "travailler pour accéder au loisir"),
            ("KANT", "l'effort forme et permet l'accomplissement"),
            ("NIETZSCHE", "une activité créatrice procure de la joie"),
            ("MARX", "certaines conditions de travail dépossèdent")]
    for i, (n, idea) in enumerate(rows):
        k = T.pc(i, 0.5, f=eback)
        y = 400 + i * 150
        if k <= 0:
            continue
        rrect(c, 960, y, 1300, 110, 16, k, stroke=2, glow=0.5, fill=(12, 14, 20))
        draw_text(c, n, 440, y + 13, 36, TF_BOLD, a=k, align="left", spacing=4, glow=0.5,
                  rgb=[BLUE, GREEN, GOLD, RED][i])
        draw_text(c, idea, 800, y + 14, 38, TF_ITAL, a=k, align="left", glow=0.4)


def s_conclusion(c, T):
    k1 = T.pc(1, 0.5)
    if k1 > 0:
        battery(c, 520, 460, 0.15, k1)
        tag(c, "TRAVAIL ÉPUISANT → MOINS = MIEUX", 520, 540, k1 * 0.85, 15, 4)
    k3 = T.pc(3, 0.5)
    if k3 > 0:
        coin(c, 1180, 460, k3, 0.8); star4(c, 1300, 460, 22, k3); heart(c, 1420, 470, 0.6, k3, GOLD)
        tag(c, "RESSOURCES · SATISFACTION · JOIE", 1300, 540, k3 * 0.85, 15, 4)
    gauges = [("QUANTITÉ", 5), ("QUALITÉ", 6), ("ORGANISATION", 7)]
    for i, (lab, ch) in enumerate(gauges):
        k = T.pc(ch, 0.5, f=eback)
        x = 560 + i * 400
        if k <= 0:
            continue
        pop(c, x, 780, k)
        circle(c, x, 760, 70, k, stroke=3, glow=0.8)
        p = skia.Path(); p.addArc(skia.Rect.MakeXYWH(x - 84, 676, 168, 168), -90, 300 * k)
        glowdraw(lambda q: c.drawPath(p, q), k, GOLD, 1.0, 6)
        c.restore()
        tag(c, lab, x, 880, k, 17, 5)


def quiz(c, T, n, q):
    tag(c, f"QUESTION {n}", 960, 380, T.pc(0, 0.5), 22, 8)
    para(c, q, 960, 520, 50, a=T.pc(1, 0.6), tf=TF_ITAL, maxw=1300)
    pause_timer(c, T)


def answer(c, T, text):
    tag(c, "RÉPONSE", 960, 380, T.pc(0, 0.5), 22, 8)
    check(c, 960, 460, 22, T.pc(0, 0.5))
    para(c, text, 960, 580, 40, a=T.pc(0, 0.8), maxw=1300)


def s_q1(c, T):
    quiz(c, T, 1, "Quelle différence entre plaisir et bonheur ?")


def s_a1(c, T):
    answer(c, T, "Le plaisir : une expérience agréable, souvent momentanée. "
                 "Le bonheur : une satisfaction globale et durable de sa vie.")


def s_q2(c, T):
    quiz(c, T, 2, "Que signifie l'aliénation chez Marx ?")


def s_a2(c, T):
    answer(c, T, "Devenir étranger à son activité et au produit de son travail, qui nous échappe.")


def s_q3(c, T):
    quiz(c, T, 3, "Pourquoi travailler moins ne garantit-il pas de vivre mieux ?")


def s_a3(c, T):
    answer(c, T, "Le travail peut aussi apporter des ressources, une satisfaction et une joie : "
                 "sa qualité et son organisation comptent autant que sa quantité.")


def s_end(c, T):
    light_bloom(c, 960, 560, 520, 0.6 * T.pc(0, 0.8))
    draw_text(c, "Bonne révision !", 960, 590, 90, TF_ITAL, a=T.pc(0, 0.6), glow=0.9)
    figure(c, 960, 860, 1.2, T.pc(0, 0.6), lit=1, arms="up")


Q_PAUSE = 4.0
Z = 1.0
SCENES = [
    dict(say=["Travailler moins, est-ce vivre mieux ?"], draw=s_title, zoom=Z),
    # 1. situation concrète
    dict(say=["Imagine.", "Demain matin, ton réveil sonne… et tu apprends que tu travailles deux heures de moins."], draw=s_imagine, zoom=Z),
    dict(say=["Deux heures rien qu'à toi. Tu pourrais dormir davantage,", "retrouver tes amis,", "ou pratiquer ton sport."], draw=s_free, zoom=Z),
    dict(say=["Franchement, ça ressemble à une vie meilleure, non ?"], draw=s_better, zoom=Z),
    dict(say=["Mais attends. Et si tu gagnais moins d'argent ?", "Et si ton travail était justement une activité que tu adores ?"],
         draw=s_doubt, zoom=Z),
    dict(say=["Alors, au fond,", "travailler moins suffit-il vraiment pour vivre mieux ?"], draw=s_question, zoom=Z),
    dict(say=["Pour répondre, ce chapitre fait se rencontrer deux notions :", "le *travail*,", "et le *bonheur*."],
         draw=s_notions, zoom=Z),
    # 2. les mots
    dict(say=["Mais avant de partir à la rencontre des philosophes,", "il nous faut quelques mots pour le voyage."], draw=s_words, zoom=Z),
    dict(say=["Le *travail*, c'est l'activité", "par laquelle l'être humain transforme son environnement.",
              "Il peut être physique ou intellectuel,", "rémunéré ou non.",
              "Donc quand tu révises,", "toi aussi, tu travailles."], draw=s_travail, zoom=Z),
    dict(say=["Le *bonheur*,", "c'est une satisfaction globale et durable de sa vie.",
              "À ne pas confondre avec le *plaisir* :", "une expérience agréable, souvent momentanée.",
              "Un bon repas, c'est un plaisir.", "Une vie qui te satisfait, c'est le bonheur."],
         draw=s_bonheur, zoom=Z),
    dict(say=["Une *contrainte*,", "c'est une obligation qui limite notre liberté de choix.",
              "La *pénibilité*,", "c'est le caractère fatigant ou douloureux d'une activité.",
              "Par exemple, porter des charges lourdes toute la journée."], draw=s_contrainte, zoom=Z),
    dict(say=["L'*épanouissement*,", "c'est le sentiment de développer ses capacités", "et de se réaliser."],
         draw=s_epanouissement, zoom=Z),
    dict(say=["Il faut aussi distinguer le *moyen* et la *fin*.", "Un moyen permet d'atteindre un objectif.",
              "Une fin est recherchée pour elle-même.", "Par exemple, l'argent est un moyen.",
              "Être heureux est une fin."], draw=s_moyen_fin, zoom=Z),
    dict(say=["Enfin, le *loisir*,", "c'est le temps libéré des tâches nécessaires.", "Attention :",
              "ce n'est pas seulement se divertir.",
              "C'est aussi du temps pour réfléchir, apprendre et se cultiver."], draw=s_loisir, zoom=Z),
    dict(say=["Retiens bien cette idée.", "Une activité peut être *pénible* sur le moment,",
              "et pourtant contribuer à notre *bonheur*.", "Par exemple, réviser demande un effort.",
              "Mais comprendre et progresser", "peut te rendre fier."], draw=s_distinction, zoom=Z),
    # 3. première idée
    dict(say=["Première étape de notre voyage :", "le travail peut être une *peine*."], draw=s_sec1, zoom=Z),
    dict(say=["Si le travail fatigue et contraint,", "travailler moins semble permettre de vivre mieux :",
              "moins de fatigue,", "moins de contraintes,", "et plus de temps pour des activités choisies."],
         draw=s_moins, zoom=Z),
    dict(say=["Cette idée vient de très loin.", ("Dans la *Genèse*, un récit de la Bible,", "Dans le livre de la Genèse, un récit de la Bible,"),
              "le travail est associé à une peine,", "nécessaire pour subsister."], draw=s_genese, zoom=Z),
    dict(say=["Il y a plus de deux mille ans, en Grèce, *Aristote* réfléchit à cette question.", "Dans la perspective que nous étudions,",
              "on travaille pour obtenir du *loisir*.", "Le travail est un *moyen*.", "Le loisir est une *fin*."],
         draw=s_aristote, zoom=Z),
    dict(say=["Attention au piège.", "Ici, le loisir ne désigne pas uniquement les divertissements.",
              "C'est aussi le temps consacré", "à la pensée et à la culture."], draw=s_piege, zoom=Z),
    dict(say=["Prenons un exemple.", "Une personne épuisée par son travail",
              "peut mieux vivre en disposant de davantage de repos.",
              "Dans ce cas, travailler moins, c'est bien vivre mieux."], draw=s_epuise, zoom=Z),
    # 4. deuxième idée
    dict(say=["Mais l'histoire ne s'arrête pas là.", "Deuxième étape :", "une contrainte peut être *bénéfique*."],
         draw=s_sec2, zoom=Z),
    dict(say=[("Au XVIIIe siècle, en Prusse, le philosophe *Kant* défend, selon l'idée du cours,", "Au dix-huitième siècle, en Prusse, le philosophe Kant défend, selon l'idée du cours,"), "que travailler apprend à se *discipliner*,",
              "à poursuivre un *but*,", "et à apprécier le *repos* après l'effort."], draw=s_kant, zoom=Z),
    dict(say=["Prenons un exemple.", "Lors d'un entraînement sportif,", "tu peux être fatigué et préférer arrêter.",
              "Pourtant, progresser et réussir un geste difficile",
              "peut t'apporter une satisfaction durable."], draw=s_sport, zoom=Z),
    dict(say=["Le bonheur ne se réduit donc pas au *plaisir* immédiat."], draw=s_pas_plaisir, zoom=Z),
    dict(say=["Il y a aussi un argument très concret.", "Le travail apporte des *ressources*,",
              "pour vivre et réaliser des projets.", "Travailler moins peut parfois réduire les revenus.",
              "Mais ce n'est pas automatique :", "cela dépend des conditions de rémunération."],
         draw=s_ressources, zoom=Z),
    # 5. troisième idée
    dict(say=["Troisième étape :", "le travail peut être une *joie*."], draw=s_sec3, zoom=Z),
    dict(say=[("Au XIXe siècle, *Nietzsche* fait une remarque étonnante :", "Au dix-neuvième siècle, Nitché fait une remarque étonnante :"),
              "certaines personnes ne travaillent pas seulement pour le salaire.",
              "Elles aiment l'activité elle-même,", "surtout quand elle est *créatrice*."],
         draw=s_nietzsche, zoom=Z),
    dict(say=["Par exemple,", "un artiste peut consacrer beaucoup d'efforts à son œuvre,", "parce qu'il aime créer.",
              "Un travail difficile n'est donc pas forcément un travail détesté."], draw=s_artiste, zoom=Z),
    dict(say=["Du coup, la question se déplace.", "Faut-il surtout travailler *moins*…",
              "ou travailler *mieux* ?"], draw=s_mieux, zoom=Z),
    dict(say=["Attention, nuance :", "tout le monde ne peut pas choisir une activité passionnante.",
              "L'*organisation* du travail compte aussi."], draw=s_nuance1, zoom=Z),
    # 6. Marx
    dict(say=["À la même époque, *Marx* observe le monde des usines… et il porte sur le travail un regard critique."], draw=s_marx, zoom=Z),
    dict(say=["Imagine.", "Tu fabriques quelque chose,", "mais tu ne décides pas de la manière de le produire.",
              "Et le résultat ne t'appartient pas.", "Ton travail peut finir par te sembler *extérieur* à toi."],
         draw=s_fabrique, zoom=Z),
    dict(say=["Trois mots pour comprendre.", "Le *salariat* :", "travailler pour un employeur contre un salaire.",
              "La *force de travail* :", "tes capacités physiques et intellectuelles,",
              "mises à disposition de l'employeur.", "Et l'*aliénation* :", "devenir étranger à son activité,",
              "et au produit de son travail, qui nous échappe."], draw=s_defs, zoom=Z),
    dict(say=["Attention :", "c'est la critique que fait Marx du travail *aliéné*.",
              "Cela ne veut pas dire que tout salarié est forcément malheureux."], draw=s_nuance2, zoom=Z),
    dict(say=["Pour bien comprendre, pense à la *division du travail*,",
              ("et au *taylorisme*.", "et au taïlorisme."), "Les tâches sont réparties, fragmentées,",
              "parfois répétitives.", "On cherche l'efficacité.",
              "Mais on risque de perdre son autonomie, et le sens de ce qu'on fait."], draw=s_taylor, zoom=Z),
    dict(say=["Le cours raconte une petite histoire, celle d'un artisan.", "Pour fabriquer plusieurs sièges identiques,",
              "il demande proportionnellement plus cher.", "Pourquoi ?",
              "Parce que la répétition lui retire du plaisir.",
              "L'argent n'est donc pas la seule chose qui compte dans le travail."], draw=s_artisan, zoom=Z),
    # 7. récapitulatif
    dict(say=["Notre voyage touche à sa fin. Récapitulons."], draw=s_recap_title, zoom=Z),
    dict(say=["*Aristote* : on travaille pour accéder au loisir.",
              ("*Kant* : l'effort peut former, et permettre l'accomplissement.", "Kant : l'effort peut former, et permettre l'accomplissement."),
              ("*Nietzsche* : une activité créatrice peut procurer de la joie.",
               "Nietzsche : une activité créatrice peut procurer de la joie."),
              "*Marx* : certaines conditions de travail entraînent une dépossession."], draw=s_recap, zoom=Z),
    dict(say=["Alors, travailler moins, est-ce vivre mieux ?", "Travailler moins peut améliorer la vie,",
              "quand le travail est épuisant.", "Mais le travail peut aussi apporter des ressources,",
              "une satisfaction, et une joie.", "Il faut donc réfléchir à sa *quantité*,",
              "mais aussi à sa *qualité*,", "et à son *organisation*."], draw=s_conclusion, zoom=Z),
    dict(say=["Petit test.", "Question un : quelle différence entre plaisir et bonheur ?"], draw=s_q1, zoom=Z,
         pause=Q_PAUSE),
    dict(say=["Le plaisir est une expérience agréable, souvent momentanée.",
              "Le bonheur est une satisfaction globale et durable de sa vie."], draw=s_a1, zoom=Z),
    dict(say=["Question deux.", "Que signifie l'aliénation chez Marx ?"], draw=s_q2, zoom=Z, pause=Q_PAUSE),
    dict(say=["C'est devenir étranger à son activité,", "et au produit de son travail, qui nous échappe."],
         draw=s_a2, zoom=Z),
    dict(say=["Question trois.", "Pourquoi travailler moins ne garantit-il pas de vivre mieux ?"], draw=s_q3,
         zoom=Z, pause=Q_PAUSE),
    dict(say=["Parce que le travail peut aussi apporter des ressources,", "de la satisfaction, et de la joie.",
              "Sa qualité et son organisation comptent, pas seulement sa quantité."], draw=s_a3, zoom=Z),
    dict(say=["Et maintenant, à toi de jouer. Bonne révision !"], draw=s_end, zoom=Z),
]
