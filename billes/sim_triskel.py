"""Simulation « billes qui se multiplient » — conteneur hexagonal + rotor triskèle.

Inspiré du format des vidéos de billes satisfaisantes : des billes colorées
rebondissent, se multiplient à chaque choc contre la paroi, se regroupent par
couleur, et un rotor à engrenage les brasse. Forme différente : hexagone + 3 pales
en spirale qui se déforment.

usage : python3 sim_triskel.py sortie.mp4
"""
import sys, math, subprocess, wave
import numpy as np
import skia
from scipy.spatial import cKDTree

W, H, FPS = 1080, 1920, 30
DUR = float(__import__("os").environ.get("DUR", 34.0))
NF = int(DUR * FPS)
SUB = 3
DT = 1.0 / (FPS * SUB)
CX, CY = W / 2, H / 2
HEX_R = 500.0                      # rayon circonscrit de l'hexagone
APO = HEX_R * math.cos(math.pi / 6)
BR = 12.0                          # rayon des billes
CAP = 1020
SEED = 7
rng = np.random.default_rng(SEED)

PALETTE = [
    (255, 40, 120), (40, 200, 255), (130, 255, 40), (255, 150, 20),
    (150, 60, 255), (255, 230, 40), (20, 230, 160), (240, 30, 30),
    (40, 80, 255), (255, 90, 220),
]

# --- Paroi hexagonale (sommet en haut) -------------------------------------
HEX_ANG0 = -math.pi / 2
HEX_PTS = [(CX + HEX_R * math.cos(HEX_ANG0 + k * math.pi / 3),
            CY + HEX_R * math.sin(HEX_ANG0 + k * math.pi / 3)) for k in range(6)]
NORMALS = np.array([[math.cos(HEX_ANG0 + (k + .5) * math.pi / 3),
                     math.sin(HEX_ANG0 + (k + .5) * math.pi / 3)] for k in range(6)])

# --- Rotor -----------------------------------------------------------------
BLADE_W = 13.0                     # demi-épaisseur des pales
GEAR_R = 40.0
NSEG = 14

def rotor_state(t):
    """angle, vitesse angulaire, courbure des pales, longueur."""
    # vitesse : accélère, s'inverse deux fois
    w = 1.6 * math.sin(2 * math.pi * t / 17.0 + 0.6) + 0.5 * math.sin(2 * math.pi * t / 5.3)
    return w

ANG = [0.0]
def blade_polylines(ang, t):
    curl = 1.9 * math.sin(2 * math.pi * t / 9.0)          # les pales s'enroulent / se déroulent
    L = 250 + 70 * math.sin(2 * math.pi * t / 13.0 + 1.0)
    lines = []
    for b in range(3):
        a0 = ang + b * 2 * math.pi / 3
        pts = []
        for i in range(NSEG + 1):
            s = i / NSEG
            th = a0 + curl * s * s
            r = 30 + L * s
            pts.append((CX + r * math.cos(th), CY + r * math.sin(th)))
        lines.append(pts)
    return lines

# --- État des billes -------------------------------------------------------
pos = np.zeros((0, 2)); vel = np.zeros((0, 2)); col = np.zeros(0, int); cool = np.zeros(0)

def add(p, v, c):
    global pos, vel, col, cool
    pos = np.vstack([pos, p]); vel = np.vstack([vel, v])
    col = np.concatenate([col, c]); cool = np.concatenate([cool, np.full(len(c), 0.25)])

def rand_dir(n, speed):
    a = rng.uniform(0, 2 * math.pi, n)
    return np.stack([np.cos(a), np.sin(a)], 1) * speed

add(np.array([[CX - 260, CY - 40]]), rand_dir(1, 380), np.array([0]))

def target_count(t):
    # croissance lente puis explosion, plein vers 26 s
    x = min(t / 26.0, 1.0)
    return 1 + (CAP - 1) * (x ** 2.6)

NEW_COLORS = {1.5: 1, 3.0: 2, 4.5: 3, 6.0: 4, 7.5: 5, 9.0: 6, 10.5: 7, 12.0: 8, 13.5: 9}
events = []          # (temps, couleur) pour l'audio

def step(t, ang, w, lines):
    global pos, vel, col, cool
    n = len(pos)
    pos += vel * DT
    cool -= DT
    # --- parois
    hits = np.zeros(n, bool)
    for nrm in NORMALS:
        d = (pos[:, 0] - CX) * nrm[0] + (pos[:, 1] - CY) * nrm[1] - (APO - BR)
        m = d > 0
        if m.any():
            pos[m] -= np.outer(d[m], nrm)
            vn = vel[m] @ nrm
            out = vn > 0
            vv = vel[m]
            vv[out] -= np.outer(1.9 * vn[out], nrm)
            vel[m] = vv
            hits |= m
    # --- pales (capsules) + engrenage
    rel_x, rel_y = pos[:, 0] - CX, pos[:, 1] - CY
    for pts in lines:
        P = np.array(pts)
        A, B = P[:-1], P[1:]
        for a, b in zip(A, B):
            ab = b - a; L2 = ab @ ab
            ap = pos - a
            s = np.clip((ap @ ab) / L2, 0, 1)
            q = a + s[:, None] * ab
            dv = pos - q
            dist = np.hypot(dv[:, 0], dv[:, 1])
            m = dist < BLADE_W + BR
            if m.any():
                nr = dv[m] / np.maximum(dist[m], 1e-6)[:, None]
                pen = BLADE_W + BR - dist[m]
                pos[m] += nr * pen[:, None]
                qx, qy = q[m, 0] - CX, q[m, 1] - CY
                vs = np.stack([-w * qy, w * qx], 1)
                rv = vel[m] - vs
                vn = (rv * nr).sum(1)
                inn = vn < 0
                rv[inn] -= (1.8 * vn[inn])[:, None] * nr[inn]
                vel[m] = rv + vs
    dc = np.hypot(pos[:, 0] - CX, pos[:, 1] - CY)
    m = dc < GEAR_R + BR
    if m.any():
        nr = (pos[m] - [CX, CY]) / np.maximum(dc[m], 1e-6)[:, None]
        pos[m] = np.array([CX, CY]) + nr * (GEAR_R + BR)
        vn = (vel[m] * nr).sum(1)
        vel[m] -= (np.minimum(vn, 0) * 1.8)[:, None] * nr
    # --- billes entre elles
    if n > 1:
        tree = cKDTree(pos)
        pr = tree.query_pairs(2 * BR * 1.9, output_type='ndarray')
        if len(pr):
            i, j = pr[:, 0], pr[:, 1]
            d = pos[j] - pos[i]
            dist = np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-6)
            nr = d / dist[:, None]
            same = col[i] == col[j]
            # cohésion : même couleur s'attire légèrement
            f = np.where(same & (dist > 2 * BR), 90.0, 0.0)
            fv = nr * f[:, None] * DT
            np.add.at(vel, i, fv); np.add.at(vel, j, -fv)
            o = dist < 2 * BR
            if o.any():
                i2, j2, nr2, d2 = i[o], j[o], nr[o], dist[o]
                pen = (2 * BR - d2) * 0.5
                np.add.at(pos, i2, -nr2 * pen[:, None])
                np.add.at(pos, j2, nr2 * pen[:, None])
                rv = ((vel[j2] - vel[i2]) * nr2).sum(1)
                imp = np.where(rv < 0, -0.9 * rv, 0.0)
                np.add.at(vel, i2, -nr2 * imp[:, None])
                np.add.at(vel, j2, nr2 * imp[:, None])
    # paroi rigide (après les poussées entre billes) : rien ne sort de l'hexagone
    for nrm in NORMALS:
        d = (pos[:, 0] - CX) * nrm[0] + (pos[:, 1] - CY) * nrm[1] - (APO - BR)
        m = d > 0
        if m.any():
            pos[m] -= np.outer(d[m], nrm)
            vn = vel[m] @ nrm
            vel[m] -= np.outer(np.maximum(vn, 0) * 1.9, nrm)
    # amortissement + vitesse minimale d'agitation
    sp = np.hypot(vel[:, 0], vel[:, 1])
    vel *= np.where(sp > 520, 0.985, 0.9995)[:, None]
    # petite agitation tant que la boîte n'est pas pleine, et vitesse plafonnée
    slow = sp < 60
    if slow.any() and n < 700:
        vel[slow] += rng.normal(0, 25, (slow.sum(), 2))
    sp = np.maximum(np.hypot(vel[:, 0], vel[:, 1]), 1e-6)
    vel *= (np.minimum(sp, 650) / sp)[:, None]
    return hits

# --- Rendu -----------------------------------------------------------------
def ball_sprite(rgb, r=BR):
    s = int(math.ceil(r * 2 * 2)) + 4
    surf = skia.Surface(s, s); c = surf.getCanvas(); c.clear(skia.ColorTRANSPARENT)
    R = r * 2; o = s / 2
    cr, cg, cb = rgb
    dark = skia.Color(int(cr * .35), int(cg * .35), int(cb * .35))
    mid = skia.Color(cr, cg, cb)
    lite = skia.Color(min(255, cr + 120), min(255, cg + 120), min(255, cb + 120))
    p = skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (o - R * .35, o - R * .38), R * 1.35, [lite, mid, dark], [0, .45, 1]))
    c.drawCircle(o, o, R, p)
    c.drawCircle(o - R * .33, o - R * .36, R * .22,
                 skia.Paint(AntiAlias=True, Color=skia.Color(255, 255, 255, 200),
                            MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, R * .12)))
    return surf.makeImageSnapshot(), s / 2   # rendu à 2x, dessiné à 1x

SPRITES = [ball_sprite(c) for c in PALETTE]

def gear_path(r, teeth=14):
    p = skia.Path(); N = teeth * 4
    for k in range(N):
        a = 2 * math.pi * k / N
        rr = r if (k % 4) in (0, 1) else r * .78
        x, y = rr * math.cos(a), rr * math.sin(a)
        (p.moveTo if k == 0 else p.lineTo)(x, y)
    p.close(); p.addCircle(0, 0, r * .28); p.setFillType(skia.PathFillType.kEvenOdd)
    return p
GEAR = gear_path(GEAR_R)

def draw(c, t, lines, ang, zoom):
    if __import__("os").environ.get("NODRAW"): return
    c.clear(skia.ColorBLACK)
    c.save()
    k = (zoom - 1) / 1.2                        # 0 → 1 pendant le zoom
    fx, fy = CX - 170 * k, CY + 230 * k           # on glisse vers un coin bien rempli
    c.translate(CX, CY); c.scale(zoom, zoom); c.translate(-fx, -fy)
    # paroi
    hp = skia.Path(); hp.addPoly(HEX_PTS, True)
    c.drawPath(hp, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=5,
                              Color=skia.ColorWHITE, StrokeJoin=skia.Paint.kRound_Join))
    # billes
    sp = skia.SamplingOptions(skia.FilterMode.kLinear, skia.MipmapMode.kLinear)
    for k in range(len(pos)):
        img, hs = SPRITES[col[k]]
        x, y = pos[k]
        c.drawImageRect(img, skia.Rect.MakeXYWH(x - hs / 2, y - hs / 2, hs, hs), sp)
    # pales
    for pts in lines:
        bp = skia.Path(); bp.moveTo(*pts[0])
        for q in pts[1:]: bp.lineTo(*q)
        c.drawPath(bp, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                   StrokeWidth=BLADE_W * 2 + 4, Color=skia.Color(70, 70, 75),
                   StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))
        c.drawPath(bp, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                   StrokeWidth=BLADE_W * 2 - 2, Color=skia.Color(165, 165, 172),
                   StrokeCap=skia.Paint.kRound_Cap, StrokeJoin=skia.Paint.kRound_Join))
        c.drawPath(bp, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style,
                   StrokeWidth=3, Color=skia.Color(215, 215, 222, 200),
                   PathEffect=skia.DashPathEffect.Make([3, 7], t * 40),
                   StrokeCap=skia.Paint.kRound_Cap))
    # engrenage
    c.save(); c.translate(CX, CY); c.rotate(math.degrees(ang) * 1.5)
    c.drawPath(GEAR, skia.Paint(AntiAlias=True, Shader=skia.GradientShader.MakeRadial(
        (-10, -12), GEAR_R * 1.3, [skia.Color(250, 250, 255), skia.Color(150, 150, 160)])))
    c.drawPath(GEAR, skia.Paint(AntiAlias=True, Style=skia.Paint.kStroke_Style, StrokeWidth=2,
                                Color=skia.Color(90, 90, 100)))
    c.restore()
    c.restore()

# --- Audio -----------------------------------------------------------------
SR = 44100
SCALE = [0, 2, 4, 7, 9, 12, 14, 16, 19, 21]
def make_audio(events, path):
    out = np.zeros(int(SR * (DUR + 1)))
    L = int(SR * 0.18); tt = np.arange(L) / SR
    env = np.exp(-tt * 38) * (1 - np.exp(-tt * 3000))
    cache = {}
    for (t, c, g) in events:
        if c not in cache:
            f = 523.25 * 2 ** (SCALE[c % len(SCALE)] / 12)
            cache[c] = (np.sin(2 * np.pi * f * tt) + .3 * np.sin(4 * np.pi * f * tt)) * env
        i = int(t * SR); seg = cache[c][:len(out) - i]
        out[i:i + len(seg)] += seg * g
    # léger écho
    d = int(SR * .11); out[d:] += out[:-d] * .25
    out = np.tanh(out * 0.6) * 0.8
    pcm = (out * 32767).astype(np.int16)
    st = np.repeat(pcm[:, None], 2, 1)
    with wave.open(path, 'wb') as wf:
        wf.setnchannels(2); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes(st.tobytes())

# --- Boucle principale -----------------------------------------------------
def main(out):
    global pos, vel, col, cool
    tmpv = out + '.video.mp4'; tmpa = out + '.wav'
    ff = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgba',
                           '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264',
                           '-preset', 'slow', '-crf', '17', '-pix_fmt', 'yuv420p', tmpv],
                          stdin=subprocess.PIPE)
    surf = skia.Surface.MakeRaster(skia.ImageInfo.Make(W, H, skia.kRGBA_8888_ColorType, skia.kPremul_AlphaType))
    ang = 0.0
    done_colors = set()
    for f in range(NF):
        t = f / FPS
        for s in range(SUB):
            ts = t + s * DT
            w = rotor_state(ts)
            ang += w * DT
            lines = blade_polylines(ang, ts)
            hits = step(ts, ang, w, lines)
            # nouvelles couleurs : petit groupe qui apparaît
            for tc, cidx in NEW_COLORS.items():
                if ts >= tc and cidx not in done_colors:
                    done_colors.add(cidx)
                    a = rng.uniform(0, 2 * math.pi); rr = rng.uniform(200, 380)
                    ctr = np.array([CX + rr * math.cos(a), CY + rr * math.sin(a)])
                    k = 5
                    add(ctr + rng.normal(0, 14, (k, 2)), rand_dir(k, 300), np.full(k, cidx))
                    events.append((ts, cidx, 0.9))
            # multiplication au choc contre la paroi
            need = int(target_count(ts) - len(pos))
            if need > 0:
                cand = np.where(hits & (cool[:len(hits)] <= 0))[0]
                if len(cand) == 0 and len(pos) < 40:
                    cand = rng.choice(len(pos), min(len(pos), need))
                if len(cand):
                    cnt = np.bincount(col, minlength=len(PALETTE)).astype(float)
                    wgt = 1.0 / np.maximum(cnt[col[cand]], 1) ** 1.6
                    k = min(need, len(cand))
                    cand = rng.choice(cand, k, replace=False, p=wgt / wgt.sum())
                    p = pos[cand] * .97 + np.array([CX, CY]) * .03
                    v = rand_dir(len(cand), 330)
                    cool[cand] = 0.35
                    add(p, v, col[cand].copy())
                    for ci in cand[:2]:
                        events.append((ts, int(col[ci]), 0.5 if len(pos) > 300 else 0.8))
        # zoom final
        zt = max(0.0, min(1.0, (t - 29.0) / 3.0))
        zoom = 1 + 1.2 * (zt * zt * (3 - 2 * zt))
        draw(surf.getCanvas(), t, lines, ang, zoom)
        ff.stdin.write(surf.makeImageSnapshot().tobytes())
        if f % 60 == 0:
            print(f'{t:5.1f}s  billes={len(pos)} v={np.hypot(*vel.T).mean():.0f} rmed={np.median(np.hypot(pos[:,0]-CX,pos[:,1]-CY)):.0f}', flush=True)
    ff.stdin.close(); ff.wait()
    make_audio(events, tmpa)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', tmpv, '-i', tmpa, '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', out], check=True)
    import os; os.remove(tmpv); os.remove(tmpa)

if __name__ == '__main__':
    main(sys.argv[1])
