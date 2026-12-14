"""Billes qui se multiplient UNIQUEMENT quand elles sont piégées entre les barres.

Conteneur hexagonal. Au centre, un engrenage porte deux bras articulés (deux
demi-hexagones). Le tout tourne ; les bras s'ouvrent puis se referment en une
cage hexagonale. Les billes enfermées au moment où la cage se ferme sont
écrasées (flash) puis remplacées par un groupe plus grand d'une nouvelle couleur,
libéré quand la cage se rouvre. Rien d'autre ne crée de billes.

usage : python3 sim_cage.py sortie.mp4      (DUR=6 pour un essai court)
"""
import sys, os, math, subprocess, wave
import numpy as np
import skia
from scipy.spatial import cKDTree

W, H, FPS = 1080, 1920, 30
DUR = float(os.environ.get("DUR", 36.0))
NF = int(DUR * FPS)
SUB = 3
DT = 1.0 / (FPS * SUB)
CX, CY = W / 2, H / 2
HEX_R = 500.0
APO = HEX_R * math.cos(math.pi / 6)
BR = 12.0
CAP = 980
MULT = 3                      # une bille piégée → 3 billes
rng = np.random.default_rng(int(os.environ.get("SEED", 3)))

PALETTE = [
    (255, 40, 120), (130, 255, 40), (40, 90, 255), (255, 150, 20), (150, 60, 255),
    (40, 220, 255), (255, 230, 40), (240, 30, 30), (20, 230, 160), (255, 90, 220),
]

HEX_ANG0 = -math.pi / 2
HEX_PTS = [(CX + HEX_R * math.cos(HEX_ANG0 + k * math.pi / 3),
            CY + HEX_R * math.sin(HEX_ANG0 + k * math.pi / 3)) for k in range(6)]
NORMALS = np.array([[math.cos(HEX_ANG0 + (k + .5) * math.pi / 3),
                     math.sin(HEX_ANG0 + (k + .5) * math.pi / 3)] for k in range(6)])

# --- Cage articulée ----------------------------------------------------------
S = 185.0                      # rayon de la cage hexagonale fermée
BW = 11.0                      # demi-épaisseur des barres
GEAR_R = 36.0
# demi-hexagones dans le repère local (charnière à l'origine, cage centrée en (S,0))
_low = [(S + S * math.cos(math.radians(a)), S * math.sin(math.radians(a))) for a in (180, 240, 300, 360)]
_up = [(S + S * math.cos(math.radians(a)), S * math.sin(math.radians(a))) for a in (180, 120, 60, 0)]

CYCLE0, CYCLE1 = 3.0, 1.9      # durée d'un cycle ouverture/fermeture (accélère)
def cycle_phase(t):
    """renvoie (n° de cycle, phase 0..1) ; la période raccourcit avec le temps."""
    # intégrale d'une fréquence qui croît linéairement
    f0, f1 = 1 / CYCLE0, 1 / CYCLE1
    k = (f1 - f0) / 30.0
    tc = min(t, 30.0)
    u = f0 * tc + .5 * k * tc * tc + (t - tc) * f1 + 0.35
    return int(u), u - int(u)

def hinge(t):
    """angle d'ouverture des bras (0 = cage fermée)."""
    _, ph = cycle_phase(t)
    if ph < 0.22:                       # reste fermée
        return 0.0
    x = (ph - 0.22) / 0.78
    return math.radians(64) * math.sin(math.pi * x) ** 1.4

def rot_angle(t):
    return 0.75 * t + 0.9 * math.sin(2 * math.pi * t / 11.0)

def arms(t):
    a, th = rot_angle(t), hinge(t)
    out = []
    for pts, sgn in ((_low, -1), (_up, 1)):
        b = a + sgn * th
        cb, sb = math.cos(b), math.sin(b)
        out.append(np.array([(CX + x * cb - y * sb, CY + x * sb + y * cb) for x, y in pts]))
    return out

def cage_center(t):
    a = rot_angle(t)
    return np.array([CX + S * math.cos(a), CY + S * math.sin(a)])

def inside_cage(p, t):
    a = rot_angle(t)
    c = cage_center(t)
    d = p - c
    # repère de la cage
    x = d[:, 0] * math.cos(a) + d[:, 1] * math.sin(a)
    y = -d[:, 0] * math.sin(a) + d[:, 1] * math.cos(a)
    ap = S * math.cos(math.pi / 6) - BW
    ok = np.ones(len(p), bool)
    for k in range(6):            # hexagone à sommets sur l'axe x
        ang = math.pi / 6 + k * math.pi / 3
        ok &= x * math.cos(ang) + y * math.sin(ang) < ap
    return ok

# --- Billes --------------------------------------------------------------------
pos = np.zeros((0, 2)); vel = np.zeros((0, 2)); col = np.zeros(0, int)

def add(p, v, c):
    global pos, vel, col
    pos = np.vstack([pos, p]); vel = np.vstack([vel, v]); col = np.concatenate([col, c])

def rand_dir(n, speed):
    a = rng.uniform(0, 2 * math.pi, n)
    return np.stack([np.cos(a), np.sin(a)], 1) * speed[..., None] if np.ndim(speed) else \
        np.stack([np.cos(a), np.sin(a)], 1) * speed

def hex_pack(center, n, rad_max):
    pts = []
    k = 0
    while len(pts) < n and k < 40:
        if k == 0:
            pts.append((0.0, 0.0))
        else:
            for side in range(6):
                for j in range(k):
                    a0 = side * math.pi / 3; a1 = (side + 1) * math.pi / 3
                    x = k * math.cos(a0) * (1 - j / k) + k * math.cos(a1) * (j / k)
                    y = k * math.sin(a0) * (1 - j / k) + k * math.sin(a1) * (j / k)
                    pts.append((x, y))
        k += 1
    pts = np.array(pts[:n]) * (2 * BR + 0.6)
    return center + pts

# départ : un petit groupe roses + quelques billes isolées
_c0 = np.array([CX + S * math.cos(rot_angle(0)) * 1.1, CY + S * math.sin(rot_angle(0)) * 1.1])
add(hex_pack(_c0, 12, S), rand_dir(12, 140.0), np.zeros(12, int))

events = []        # (t, type, couleur, intensité)
flashes = []       # (t, x, y, rgb)
pending = None     # groupe à libérer à l'ouverture
next_color = 1
last_cycle = -1

def collide_world(prev_arms, cur_arms):
    global pos, vel
    # paroi
    for nrm in NORMALS:
        d = (pos[:, 0] - CX) * nrm[0] + (pos[:, 1] - CY) * nrm[1] - (APO - BR)
        m = d > 0
        if m.any():
            pos[m] -= np.outer(d[m], nrm)
            vn = vel[m] @ nrm
            vel[m] -= np.outer(np.maximum(vn, 0) * 1.9, nrm)
    # barres (capsules mobiles)
    for P0, P1 in zip(prev_arms, cur_arms):
        for s in range(len(P1) - 1):
            a, b = P1[s], P1[s + 1]
            va, vb = (P1[s] - P0[s]) / DT, (P1[s + 1] - P0[s + 1]) / DT
            ab = b - a; L2 = ab @ ab
            u = np.clip(((pos - a) @ ab) / L2, 0, 1)
            q = a + u[:, None] * ab
            dv = pos - q
            dist = np.hypot(dv[:, 0], dv[:, 1])
            m = dist < BW + BR
            if m.any():
                nr = dv[m] / np.maximum(dist[m], 1e-6)[:, None]
                pos[m] += nr * (BW + BR - dist[m])[:, None]
                vs = va + u[m, None] * (vb - va)
                rv = vel[m] - vs
                vn = (rv * nr).sum(1)
                rv -= (np.minimum(vn, 0) * 1.85)[:, None] * nr
                vel[m] = rv + vs
    # engrenage
    dc = np.hypot(pos[:, 0] - CX, pos[:, 1] - CY)
    m = dc < GEAR_R + BR
    if m.any():
        nr = (pos[m] - [CX, CY]) / np.maximum(dc[m], 1e-6)[:, None]
        pos[m] = np.array([CX, CY]) + nr * (GEAR_R + BR)
        vn = (vel[m] * nr).sum(1)
        vel[m] -= (np.minimum(vn, 0) * 1.8)[:, None] * nr

def step(t, prev_arms, cur_arms):
    global pos, vel
    pos += vel * DT
    n = len(pos)
    if n > 1:
        tree = cKDTree(pos)
        pr = tree.query_pairs(2 * BR * 1.7, output_type='ndarray')
        if len(pr):
            i, j = pr[:, 0], pr[:, 1]
            d = pos[j] - pos[i]
            dist = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-6)
            nr = d / dist[:, None]
            same = col[i] == col[j]
            f = np.where(same & (dist > 2 * BR), 70.0, 0.0)          # même couleur : se regroupent
            fv = nr * f[:, None] * DT
            np.add.at(vel, i, fv); np.add.at(vel, j, -fv)
            o = dist < 2 * BR
            if o.any():
                i2, j2, nr2, d2 = i[o], j[o], nr[o], dist[o]
                pen = (2 * BR - d2) * 0.5
                np.add.at(pos, i2, -nr2 * pen[:, None]); np.add.at(pos, j2, nr2 * pen[:, None])
                rv = ((vel[j2] - vel[i2]) * nr2).sum(1)
                imp = np.where(rv < 0, -0.92 * rv, 0.0)
                np.add.at(vel, i2, -nr2 * imp[:, None]); np.add.at(vel, j2, nr2 * imp[:, None])
    collide_world(prev_arms, cur_arms)
    sp = np.maximum(np.hypot(vel[:, 0], vel[:, 1]), 1e-6)
    slow = sp < 70
    if slow.any() and n < 500:
        vel[slow] += rng.normal(0, 20, (slow.sum(), 2))
    vel *= (np.clip(sp, 0, 600) / sp)[:, None]

def update_trap(t):
    """fermeture de la cage → absorption ; réouverture → libération du nouveau groupe."""
    global pos, vel, col, pending, next_color, last_cycle
    cyc, ph = cycle_phase(t)
    if cyc != last_cycle and ph < 0.22:            # la cage vient de se fermer
        last_cycle = cyc
        if len(pos):
            m = inside_cage(pos, t)
            k = int(m.sum())
            if k:
                c0 = cage_center(t)
                newc = next_color % len(PALETTE)
                next_color += 1
                fit = 380
                room = CAP - (len(pos) - k)
                nn = int(min(max(k * MULT, 3), fit, max(room, k)))
                pending = (nn, newc, cyc)
                flashes.append((t, c0[0], c0[1], PALETTE[col[m][0]]))
                events.append((t, 'crush', int(col[m][0]), min(1.0, .4 + k / 30)))
                pos, vel, col = pos[~m], vel[~m], col[~m]
    if pending and (cyc != pending[2] or ph >= 0.30):
        nn, newc, _ = pending
        c0 = cage_center(t)
        p = hex_pack(c0, nn, S)
        add(p, rng.normal(0, 30, (nn, 2)), np.full(nn, newc))
        events.append((t, 'spawn', newc, min(1.0, .5 + nn / 150)))
        flashes.append((t, c0[0], c0[1], PALETTE[newc]))
        pending = None

# --- Rendu ---------------------------------------------------------------------
def ball_sprite(rgb, r=BR):
    s = int(math.ceil(r * 4)) + 4
    surf = skia.Surface(s, s); c = surf.getCanvas(); c.clear(skia.ColorTRANSPARENT)
    R = r * 2; o = s / 2
    cr, cg, cb = rgb
    p = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (o - R * .35, o - R * .38), R * 1.35,
        [skia.Color(min(255, cr + 120), min(255, cg + 120), min(255, cb + 120)),
         skia.Color(cr, cg, cb), skia.Color(int(cr * .3), int(cg * .3), int(cb * .3))], [0, .45, 1]))
    c.drawCircle(o, o, R, p)
    c.drawCircle(o - R * .33, o - R * .36, R * .22,
                 skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 200),
                            MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, R * .12)))
    return surf.makeImageSnapshot(), s / 2
SPRITES = [ball_sprite(c) for c in PALETTE]

def gear_path(r, teeth=14):
    p = skia.Path(); N = teeth * 4
    for k in range(N):
        a = 2 * math.pi * k / N
        rr = r if (k % 4) in (0, 1) else r * .78
        (p.moveTo if k == 0 else p.lineTo)(rr * math.cos(a), rr * math.sin(a))
    p.close(); p.addCircle(0, 0, r * .28); p.setFillType(skia.PathFillType.kEvenOdd)
    return p
GEAR = gear_path(GEAR_R)
SAMP = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)

def draw(c, t, cur_arms, zoom, focus):
    c.clear(skia.ColorBLACK)
    c.save()
    c.translate(CX, CY); c.scale(zoom, zoom); c.translate(-focus[0], -focus[1])
    hp = skia.Path(); hp.addPoly(HEX_PTS, True)
    c.drawPath(hp, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5,
                              Color=skia.ColorWHITE, StrokeJoin=skia.Paint.kRound_Join))
    for k in range(len(pos)):
        img, hs = SPRITES[col[k]]
        x, y = pos[k]
        c.drawImageRect(img, skia.Rect.MakeXYWH(x - hs / 2, y - hs / 2, hs, hs), SAMP)
    # flashs + ondes
    for (tf, x, y, rgb) in flashes:
        a = t - tf
        if 0 <= a < 0.7:
            e = 1 - a / 0.7
            c.drawCircle(x, y, 60 + 140 * a, skia.Paint(AntiAlias=True,
                Color=skia.Color(*rgb, int(200 * e * e)),
                MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 40)))
            for rr in (0, .12, .24):
                b = a - rr
                if b > 0:
                    c.drawCircle(x, y, 40 + 420 * b, skia.Paint(AntiAlias=True,
                        Style=skia.Paint.kStroke_Style, StrokeWidth=3,
                        Color=skia.Color(255, 255, 255, int(150 * max(0, 1 - b / .55)))))
    for P in cur_arms:
        bp = skia.Path(); bp.moveTo(*P[0])
        for q in P[1:]: bp.lineTo(*q)
        for w_, colr in ((BW * 2 + 4, skia.Color(70, 70, 76)), (BW * 2 - 2, skia.Color(170, 170, 178))):
            c.drawPath(bp, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=w_,
                       Color=colr, StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))
        c.drawPath(bp, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=3,
                   Color=skia.Color(220, 220, 228, 190), PathEffect=skia.DashPathEffect.Make([3, 7], 0),
                   StrokeCap=skia.Paint.kRound_Cap))
    c.save(); c.translate(CX, CY); c.rotate(math.degrees(rot_angle(t)) * 2)
    c.drawPath(GEAR, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (-9, -11), GEAR_R * 1.3, [skia.Color(250, 250, 255), skia.Color(150, 150, 160)])))
    c.drawPath(GEAR, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2,
                                Color=skia.Color(90, 90, 100)))
    c.restore(); c.restore()

# --- Audio ---------------------------------------------------------------------
SR = 44100
def make_audio(path, clicks):
    out = np.zeros(int(SR * (DUR + 2)))
    def put(t, sig, g):
        i = int(t * SR); seg = sig[:len(out) - i]; out[i:i + len(seg)] += seg * g
    # petits « tic » des rebonds contre les barres/paroi
    L = int(SR * .05); tt = np.arange(L) / SR
    tick = np.sin(2 * np.pi * 1800 * tt) * np.exp(-tt * 160)
    for (t, g) in clicks:
        put(t, tick, g)
    for (t, kind, c, g) in events:
        if kind == 'crush':
            L = int(SR * .35); tt = np.arange(L) / SR
            nz = rng.normal(0, 1, L); nz = np.convolve(nz, np.ones(18) / 18, 'same')
            sig = nz * np.exp(-tt * 14) * 1.6 + np.sin(2 * np.pi * (180 - 120 * tt) * tt) * np.exp(-tt * 10)
            put(t, sig, g)
        else:
            base = 392 * 2 ** ((c % 7) * 2 / 12)
            for k, iv in enumerate((0, 4, 7, 12)):
                L = int(SR * .6); tt = np.arange(L) / SR
                f = base * 2 ** (iv / 12)
                sig = (np.sin(2 * np.pi * f * tt) + .25 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 7) * (1 - np.exp(-tt * 2000))
                put(t + k * .045, sig, g * .45)
    d = int(SR * .12); out[d:] += out[:-d] * .28
    out = np.tanh(out * .7) * .85
    pcm = (out * 32767).astype(np.int16)
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes(np.repeat(pcm[:, None], 2, 1).tobytes())

# --- Boucle --------------------------------------------------------------------
def main(out):
    tmpv, tmpa = out + '.video.mp4', out + '.wav'
    nodraw = bool(os.environ.get("NODRAW"))
    ff = None
    if not nodraw:
        ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba',
                               '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                               '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', tmpv],
                              stdin=subprocess.PIPE)
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    prev = arms(0.0)
    clicks = []
    for f in range(NF):
        t = f / FPS
        for s in range(SUB):
            ts = t + (s + 1) * DT
            cur = arms(ts)
            step(ts, prev, cur)
            update_trap(ts)
            prev = cur
        if len(pos) and f % 2 == 0:
            clicks.append((t + rng.uniform(0, .06), .12))
        zt = max(0.0, min(1.0, (t - (DUR - 5)) / 3.0)); zt = zt * zt * (3 - 2 * zt)
        zoom = 1 + 1.3 * zt
        cc = cage_center(t)
        focus = (CX + (cc[0] - CX) * .5 * zt, CY + (cc[1] - CY) * .5 * zt)
        if ff:
            draw(surf.getCanvas(), t, prev, zoom, focus)
            ff.stdin.write(surf.makeImageSnapshot().tobytes())
        if f % 30 == 0:
            cnt = np.bincount(col, minlength=10) if len(col) else []
            print(f'{t:5.1f}s billes={len(pos)} couleurs={[int(x) for x in cnt]}', flush=True)
    if ff:
        ff.stdin.close(); ff.wait()
        make_audio(tmpa, clicks)
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmpv, '-i', tmpa, '-c:v', 'copy', '-c:a', 'aac',
                        '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
        os.remove(tmpv); os.remove(tmpa)

if __name__ == '__main__':
    main(sys.argv[1])
