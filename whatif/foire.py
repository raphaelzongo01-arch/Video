"""Décor de la façon 2 : fête foraine de nuit, foule, camion de glaces, pastèques, lune."""
from moteur import *

def pasteque():
    v, f = sphere(.3, 44, 20); c = []
    for q in f:
        m = np.mean([v[i] for i in q], axis=0); a = (math.atan2(m[1], m[0]) / (2 * math.pi) * 9 + .12 * math.sin(m[2] * 24)) % 1; c.append("#1e7a3c" if a < .42 else "#58c94f")
    F = Forme(); F.add((v * np.array([1, 1, 1.06]), f), "#58c94f", None, .012, couls=c); F.add(tube([(0, 0, .31), (.02, 0, .36), (.06, 0, .39)], .014, 6), "#8a5a2a", None, .006); return F.maille("pasteque")

def camion():
    """Camion de glaces, avant vers -Y, posé au sol."""
    F = Forme(); cr, ro, tu = "#fff1d6", "#ff6f9c", "#35c9c0"
    F.add(rbox(2.0, 3.3, 1.75, .18), cr, T(0, .55, 1.42), .022, False); F.add(rbox(2.04, 3.34, .34, .06), ro, T(0, .55, .82), .012, False); F.add(rbox(2.04, 3.34, .1, .03), tu, T(0, .55, 1.08), 0, False)
    F.add(rbox(1.96, 1.1, .85, .16), cr, T(0, -1.45, .95), .020, False); F.add(rbox(2.0, 1.12, .24, .06), ro, T(0, -1.45, .72), .010, False)
    F.add(rbox(1.72, .1, .72, .08), "#7fe3ff", T(0, -1.12, 1.74) @ R(-.12), .018, False, 1); F.add(plaque([(-.7, -.3), (-.45, -.3), (-.1, .3), (-.35, .3)], .01), "#d9f8ff", T(.1, -1.185, 1.74) @ R(-.12), 0, False, 1)
    F.add(rbox(1.15, .08, .42, .04), "#c9d3e6", T(0, -2.0, .92), .012, False)
    for i in range(6): F.add(rbox(.07, .05, .34, .015), ENCRE, T(-.42 + i * .168, -2.045, .92), 0, False)
    F.add(rbox(2.1, .22, .2, .06), "#c9d3e6", T(0, -2.02, .55), .014, False)
    for x in (-1, 1):
        F.add(tour([(.19, 0), (.19, .07)], 20), "#fffbd1", T(x * .76, -1.98, .98) @ R(math.pi / 2), .016, brut=1); F.add(tour([(.12, .07), (.12, .08)], 20), "#ffffff", T(x * .76, -1.98, .98) @ R(math.pi / 2), 0, brut=1)
        for y in (-1.25, 1.35):
            F.add(tour([(.36, -.13), (.40, -.09), (.40, .09), (.36, .13)], 22), "#2a2440", T(x * .92, y, .40) @ R(0, math.pi / 2), .014); F.add(tour([(.2, 0), (.2, .15)], 16), "#ffd23f", T(x * .92, y, .40) @ R(0, x * math.pi / 2), .0)
        F.add(rbox(.05, 1.6, .7, .03), "#4b2a7a", T(x * 1.0, .7, 1.62), .010, False); F.add(rbox(.5, 1.75, .05, .02), ro, T(x * 1.2, .7, 2.05) @ R(0, x * .35), .010, False)
        for i in range(0, 5, 2): F.add(rbox(.505, .3, .055, .01), "#ffffff", T(x * 1.2, .05 + i * .33, 2.052) @ R(0, x * .35), 0, False)
        F.add(tube([(x * 1.0, -1.25, 1.45), (x * 1.2, -1.35, 1.55)], .025, 6), ENCRE, None, 0); F.add(rbox(.1, .06, .22, .03), "#c9d3e6", T(x * 1.24, -1.36, 1.6), .008, False)
    F.add(tour([(.05, 0), (.30, .75)], 16), "#e0a04e", T(0, -.2, 2.25), .018); F.add(sphere(.36, 20, 14), "#ffd9e6", T(0, -.2, 3.1), .018); F.add(sphere(.29, 20, 14), "#8fe3d0", T(0, -.2, 3.48), .016); F.add(sphere(.1, 12, 8), "#ff3b5c", T(.03, -.2, 3.80), .010)
    for k in range(13): F.add(sphere(.055, 8, 6), ["#ffe45c", "#ff8fb3", "#8ff5ff"][k % 3], T(-.96 + k * .16, -1.15, 2.33), .008, brut=1)
    return F.maille("camion")

def lune():
    F = Forme(); F.add(sphere(1, 48, 28), "#ffeaa0", None, 0, brut=2)
    for x, z, r in ((-.35, .3, .2), (.25, .45, .12), (.4, -.1, .24), (-.15, -.35, .16), (-.55, -.15, .1), (.1, .1, .09), (.2, -.55, .12)):
        d = norme(V(x, -math.sqrt(max(0, 1 - x * x - z * z)), z)); F.add(tour([(r, 0), (r, .004)], 24), "#f5cf78", T(d * 1.0) @ base(d, V(0, 0, 1)), 0, brut=2)
    return F.maille("lune")

def stand(F, M, c1, c2, rng, quoi):
    """Étal de 3 m, comptoir vers -Y local."""
    F.add(rbox(2.9, .8, .95, .04), "#7a4528", M @ T(0, 0, .48), .014, False)
    for i in range(7): F.add(rbox(.03, .02, .8, .005, 1), "#4f2a1c", M @ T(-1.2 + i * .4, -.41, .46), 0, False)
    F.add(rbox(3.05, .95, .08, .03), "#a8623a", M @ T(0, 0, .98), .012, False)
    for x in (-1.45, 1.45):
        for y in (-.4, .9): F.add(tube([(x, y, 0), (x, y, 2.55)], .05, 8), "#5b3324", M, .010)
    F.add(rbox(2.9, .06, 1.6, .02), "#3b2160", M @ T(0, .95, 1.75), .010, False)
    n = 10
    for i in range(n):
        w = 3.3 / n; x = -1.65 + w * (i + .5); c = c1 if i % 2 else c2
        F.add(rbox(w, 1.9, .05, .01, 1), c, M @ T(x, .1, 2.62) @ R(.28), .0, False); F.add(tour([(w / 2, 0), (w / 2, .03)], 14), c, M @ T(x, -.82, 2.34) @ R(math.pi / 2), .010); F.add(rbox(w, .03, .14, .004, 1), c, M @ T(x, -.82, 2.40), 0, False)
    F.add(rbox(3.34, 1.92, .03, .01, 1), ENCRE, M @ T(0, .1, 2.60) @ R(.28), .012, False)
    for i in range(8): F.add(sphere(.06, 8, 6), ["#ffe45c", "#ffb35c"][i % 2], M @ T(-1.45 + i * .415, -.86, 2.16), .010, brut=1)
    for i in range(9):
        x = -1.25 + i * .31
        for k in range(2):
            c = quoi[rng.randint(len(quoi))]; F.add(sphere(.115 + .03 * rng.rand(), 10, 8), c, M @ T(x + .05 * rng.rand(), -.25 + .28 * k, 1.13 + .05 * k), .009)

def foire():
    rng = np.random.RandomState(2); F = Forme()
    cols = [("#ff4d6d", "#fff1d6"), ("#14b8a6", "#fff1d6"), ("#ffb703", "#fff1d6"), ("#8b5cf6", "#ffe3f1"), ("#3b82f6", "#fff1d6"), ("#f472b6", "#fff1d6")]
    fr = [("#ff5d5d", "#ffd23f", "#8ee35a"), ("#ffa33b", "#ff6f9c", "#fff1d6"), ("#8b5cf6", "#35c9c0", "#ffe45c")]
    for k in range(9):
        y = -3.2 + k * 3.75
        stand(F, T(-4.55, y, 0) @ R(0, 0, math.pi / 2), *cols[k % 6], rng, fr[k % 3]); stand(F, T(4.55, y + .6, 0) @ R(0, 0, -math.pi / 2), *cols[(k + 3) % 6], rng, fr[(k + 1) % 3])
    for i, (x, y, r, h, c) in enumerate(((-10, 9, 3.6, 5.6, 0), (10.5, 6, 3.8, 6, 1), (-11, 21, 4, 7, 3), (11, 19, 4.2, 6.6, 2), (-12, 34, 5, 8, 4), (13, 33, 5, 8.4, 0), (-10, -4, 3.6, 5.6, 2), (10, -6, 3.6, 5.6, 4))):  # chapiteaux
        n = 20; v1 = [(r, 0), (r * 1.0, h * .45)]; v2 = [(r * 1.12, h * .45), (r * .5, h * .72), (.06, h)]; c1, c2 = cols[c]
        for p in (v1, v2): F.add(tour(p, n), c1, T(x, y, 0), .03, False, couls=[(c1 if j % 2 else c2) for _ in range(len(p) - 1) for j in range(n)] + [c1, c1])
        F.add(tube([(x, y, h - .1), (x, y, h + .9)], .04, 6), ENCRE, None, 0); F.add(plaque([(0, 0), (.9, -.22), (0, -.45)], .03), "#ffd23f", T(x, y, h + .9), .012, False)
        for j in range(18): a = j * 2 * math.pi / 18; F.add(sphere(.1, 7, 5), ["#ffe45c", "#ff8fb3"][j % 2], T(x + r * 1.13 * math.cos(a), y + r * 1.13 * math.sin(a), h * .44), 0, brut=1)
    for k in range(8):  # guirlandes en travers de l'allée
        y = -1.5 + k * 3.9; z = 3.9 + .35 * (k % 2)
        pts = [V(-4.3 + 8.6 * i / 20, y + .5 * math.sin(i / 20 * math.pi), z - .85 * math.sin(i / 20 * math.pi)) for i in range(21)]; F.add(tube(pts, .013, 4), ENCRE, None, 0, brut=1)
        for i in range(1, 20):
            if k % 2 == 0: F.add(sphere(.085, 9, 7), ["#ffe45c", "#ff7aa2", "#7cf5ff", "#ffb35c"][i % 4], T(pts[i] - V(0, 0, .12)), .012, brut=1)
            else: F.add(plaque([(-.15, 0), (.15, 0), (0, -.32)], .01), ["#ff4d6d", "#ffd23f", "#35c9c0", "#fff1d6", "#8b5cf6"][i % 5], T(pts[i]), .008, False)
    for k in range(6):  # lampadaires
        for s in (-1, 1):
            x, y = s * 3.15, -4.2 + k * 7.5; F.add(tube([(x, y, 0), (x, y, 3.0)], .055, 8), "#3b2160", None, .012); F.add(sphere(.24, 16, 10), "#fff0a8", T(x, y, 3.2), .02, brut=1); F.add(tour([(.15, 0), (.08, .12)], 12), "#3b2160", T(x, y, 3.42), .008)
    deco = objet(F.maille("foire"), "foire", fixe=True)
    deco.visible_shadow = False  # les ombres du décor fixe coûtent cher et se voient peu
    G = Forme()
    for i in range(-6, 7):  # pavés
        for j in range(-10, 36):
            x, y = i * .95 + (.47 if j % 2 else 0), j * 1.1; c = [(.085, .05, .22), (.10, .06, .26), (.075, .045, .20)][rng.randint(3)]; G.add(rbox(.90, 1.05, .02, .003, 1), c, T(x, y, -.01), 0, False)
    def flaque(x, y, rx, ry, c, z):  # lumière des lampes sur le pavé mouillé, bords en gouttes
        n = 40; k = [1 + .07 * math.sin(5 * q * 2 * math.pi / n + x) + .05 * math.sin(9 * q * 2 * math.pi / n + y) for q in range(n)]
        G.add((np.array([(x + rx * k[q] * math.cos(2 * math.pi * q / n), y + ry * k[q] * math.sin(2 * math.pi * q / n), z) for q in range(n)]), [tuple(range(n))]), c, None, 0, False)
    for k in range(6):
        for sg in (-1, 1):
            x, y = sg * 2.95, -4.2 + k * 7.5; flaque(x, y - .3, 1.15, 1.9, (.20, .085, .30), .004); flaque(x, y - .2, .72, 1.25, (.42, .17, .27), .007); flaque(x, y - .1, .36, .66, (.85, .48, .28), .010)
    for k in range(4):  # reflets des guirlandes : traits de couleur étirés
        for i in range(1, 20):
            c = hexa(["#ffe45c", "#ff7aa2", "#7cf5ff", "#ffb35c"][i % 4]); flaque(-4.3 + 8.6 * i / 20, -2.4 + k * 7.8 + .5 * math.sin(i * 2.1), .055, .34 + .12 * math.sin(i * 1.7), tuple(.38 * q + .05 for q in c), .013)
    flaque(.9, 16, .9, 9, (.20, .11, .24), .003); flaque(1.0, 22, .5, 9, (.36, .22, .26), .005)  # traînée de lune
    sol = objet(G.maille("sol"), "sol", fixe=True)
    H = Forme(); H.add(rbox(160, 160, .02, .01, 1), "#1a1040", T(0, 50, -14), 0, False, 2)
    for s in (-1, 1): H.add(rbox(60, 160, .02, .005, 1), "#2a1758", T(s * 36.6, 50, -.03), 0, False)
    H.add(rbox(14, 40, .02, .005, 1), "#2a1758", T(0, -32, -.03), 0, False); H.add(rbox(14, 90, .02, .005, 1), "#2a1758", T(0, 85, -.03), 0, False)
    ciel = [("#150b3f", 90), ("#1d0f52", 62), ("#2b1470", 48), ("#43198a", 36), ("#6a2299", 25), ("#9c2f9c", 16), ("#d5488f", 8), ("#ff7d7a", 0)]
    for (c, z1), (_, z0) in zip(ciel[:-1], ciel[1:]): H.add(tour([(190, z0), (190, z1)], 40, False), c, None, 0, False, 2)
    H.add(tour([(190, -40), (190, 0)], 40, False), "#2a1758", None, 0, False, 2); H.add(tour([(190, 90), (1, 170)], 40, False), "#150b3f", None, 0, False, 2)
    for i in range(150):
        a, e = rng.uniform(.15, math.pi - .15), rng.uniform(.18, .85); r = .18 + .4 * rng.rand() ** 3; H.add(sphere(r, 5, 4), "#fff6d8", T(180 * math.cos(a) * math.cos(e), 180 * math.sin(a) * math.cos(e), 180 * math.sin(e)), 0, brut=2)
    for x, z, l in ((-70, 34, 22), (48, 26, 26), (-30, 20, 18), (95, 48, 24), (-110, 52, 26)):
        for d, q in ((0, 1), (.55, .7), (-.6, .62)): H.add(sphere(1, 18, 10), "#5a2aa0", T(x + d * l, 165, z + (q - 1) * 2) @ S(l * q * .6, 2, 3.2 * q), 0, brut=2)
    objet(H.maille("ciel"), "ciel", fixe=True).visible_shadow = False
    # grande roue
    W = Forme(); y9 = R(math.pi / 2)
    for d in (-.5, .5):
        for r in (8.5, 7.6): W.add(tore(r, .11, 56, 6), "#ff6f9c" if r > 8 else "#35c9c0", T(0, d, 0) @ y9, .03)
        for i in range(12): a = i * math.pi / 6; W.add(tube([(0, d, 0), (8.5 * math.cos(a), d, 8.5 * math.sin(a))], .07, 6), "#fff1d6", None, .02)
    for i in range(48): a = i * math.pi / 24; W.add(sphere(.19, 8, 6), ["#ffe45c", "#ff8fb3", "#8ff5ff"][i % 3], T(8.5 * math.cos(a), -.68, 8.5 * math.sin(a)), 0, brut=1)
    W.add(sphere(.8, 16, 10), "#ffd23f", S(1, 1.2, 1), .03, brut=1)
    roue = objet(W.maille("roue"), "roue", fixe=True)
    K = Forme(); K.add(tour([(.55, -.95), (.95, -.8), (1.0, -.3), (.95, -.25)], 16), "#ffffff", None, .03); K.add(tour([(1.15, .45), (.6, .85), (.05, 1.0)], 16), "#ffffff", None, .03)
    for x in (-.8, .8): K.add(tube([(x, 0, -.3), (x, 0, .5)], .05, 6), "#ffffff", None, .015)
    cab = [objet(K.maille("cab") if i == 0 else None, f"cab{i}", fixe=True) if i == 0 else None for i in range(12)]
    for i in range(1, 12): cab[i] = objet(cab[0].data, f"cab{i}", fixe=True)
    P = Forme()
    for s in (-1, 1): P.add(tube([(0, s * 1.0, 9.6), (-4.2, s * 1.4, 0)], .2, 8), "#4b2a7a", None, .03); P.add(tube([(0, s * 1.0, 9.6), (4.2, s * 1.4, 0)], .2, 8), "#4b2a7a", None, .03)
    O = T(-6.5, 42, 0); pied = objet(P.maille("pied_roue"), fixe=True); pied.matrix_world = Matrix(O.tolist())
    tc = [hexa(c) for c in ("#ff4d6d", "#ffd23f", "#35c9c0", "#8b5cf6", "#ff9f45", "#3b82f6")]
    def anime(t):
        place(roue, O @ T(0, 0, 9.6) @ R(0, t * .22))
        for i, c in enumerate(cab): a = i * math.pi / 6 - t * .22; place(c, O @ T(8.5 * math.cos(a), 0, 9.6 + 8.5 * math.sin(a) - .9) @ S(.95), True, tc[i % 6])
    return anime

FOULE = [dict(peau="#f2c29b", cheveux="#3a2418", style="casquette", haut="#ffb703", bas="#5b3324", iris="#3b82f6", casquette="#ef4444"), dict(peau="#8d5a3b", cheveux="#1f1430", style="carre", haut="#f472b6", bas="#3b2160", iris="#8a5a2a"),
         dict(peau="#f6d2b0", cheveux="#f1f1f1", style="barbe", haut="#3b82f6", bas="#3a2a4a", iris="#3f9a6a"), dict(peau="#d99a6c", cheveux="#c2410c", style="couettes", haut="#8ee35a", bas="#1d4ed8", iris="#7c3aed"),
         dict(peau="#6f4630", cheveux="#20122e", style="pics", haut="#fff1d6", bas="#b91c1c", iris="#8a5a2a"), dict(peau="#f2c29b", cheveux="#f5c542", style="bob", haut="#8b5cf6", bas="#26305e", iris="#0ea5e9", casquette="#35c9c0"),
         dict(peau="#b97a50", cheveux="#2b1a3a", style="chignon", haut="#14b8a6", bas="#f4f1e8", iris="#3b2a1a"), dict(peau="#f6d2b0", cheveux="#7c2d12", style="pics", haut="#ef4444", bas="#1f2937", iris="#16a34a")]
MARCHANDE = dict(peau="#eab38a", cheveux="#9f1d35", style="chignon", haut="#ffd23f", bas="#3b2160", iris="#16803c", chaussures="#35c9c0", tablier="#ffffff")
