"""Accessoires et décors (chambre de la façon 1, fête foraine de la façon 2)."""
from moteur import *

# ------------------------------------------------------------------ accessoires
def reveil():
    F = Forme(); y = R(math.pi / 2)
    F.add(tour([(.14, -.06), (.15, -.045), (.15, .045), (.14, .06)], 24), "#ff4d5e", T(0, 0, .18) @ y, .008)
    F.add(tour([(.122, 0), (.122, .006)], 24), "#fff6e0", T(0, -.06, .18) @ y, 0, brut=1)
    for k in range(12):
        a = k * math.pi / 6; F.add(rbox(.01, .004, .022, .002, 1), ENCRE, T(.1 * math.sin(a), -.068, .18 + .1 * math.cos(a)) @ R(0, a), 0, False, 1)
    F.add(rbox(.014, .006, .075, .003, 1), ENCRE, T(0, -.072, .21), 0, False, 1); F.add(rbox(.014, .006, .055, .003, 1), ENCRE, T(.022, -.072, .168) @ R(0, 2.1), 0, False, 1)
    F.add(sphere(.012, 8, 6), "#ff4d5e", T(0, -.074, .18), 0, brut=1)
    for x in (-1, 1):
        v, f = sphere(.075, 18, 12); f = [q for q in f if np.mean([v[i][2] for i in q]) > -.005]
        F.add((v, f), "#ffc933", T(x * .085, 0, .335) @ R(0, x * .5), .007)
        F.add(tube([(x * .07, 0, .07), (x * .11, 0, .015)], .016, 8), "#ffc933", None, .006)
    F.add(tube([(0, 0, .32), (0, 0, .39)], .01, 6), "#8a5a10", None, .005); F.add(sphere(.022, 8, 6), "#8a5a10", T(0, 0, .40), .005)
    return F.maille("reveil")

def pizza():
    F = Forme(); F.add(tour([(.30, 0), (.345, .012), (.345, .035), (.31, .052), (.28, .04)], 30), "#d98a3d", None, .010)
    F.add(tour([(.295, .03), (.285, .046)], 30), "#ffcf4a", None, 0)
    rng = np.random.RandomState(3)
    for a, r in ((0, .0), (.4, .17), (1.5, .19), (2.6, .17), (3.7, .2), (4.7, .17), (5.6, .2)):
        F.add(tour([(.048, .04), (.046, .056)], 14), "#d8362b", T(r * math.cos(a), r * math.sin(a), 0), .005)
    for k in range(12):
        a, r = rng.rand() * 6.28, .06 + .2 * rng.rand(); F.add(rbox(.035, .014, .012, .003, 1), "#3f9a3a", T(r * math.cos(a), r * math.sin(a), .052) @ R(0, 0, a * 3), 0, False)
    return F.maille("pizza")

def chat(content=False, poil="#f59a45", clair="#fff0d8", raye="#c96a22"):
    F = Forme()
    F.add(sphere(1, 20, 14), poil, T(0, .05, .22) @ S(.19, .21, .24), .012); F.add(sphere(1, 16, 10), clair, T(0, -.055, .22) @ S(.12, .13, .17), 0)
    for x in (-1, 1): F.add(sphere(1, 12, 8), clair, T(x * .085, -.15, .045) @ S(.06, .085, .05), .010)
    F.add(tube([(.1, .2, .06), (.28, .2, .07), (.36, .12, .16), (.32, .08, .28), (.38, .05, .36)], [.045, .045, .045, .042, .04], 9), poil, None, .010)
    H = T(0, -.03, .56); F.add(sphere(1, 26, 16), poil, H @ S(.265, .225, .215), .013)
    for x in (-1, 1):
        o = H @ T(x * .165, 0, .15) @ R(0, x * .38); F.add(tour([(.095, 0), (.06, .09), (.008, .17)], 12), poil, o @ S(1, .6, 1), .010)
        F.add(tour([(.055, 0), (.005, .11)], 10), "#ff9db0", o @ T(0, -.035, .02) @ S(1, .5, 1), 0)
        if content:
            F.add(tube([(x * .105 + .055 * math.cos(a), -.205 - .008 * math.sin(a), .045 * math.sin(a)) for a in np.linspace(0, math.pi, 7)], .011, 6), ENCRE, H, 0, brut=1)
        else:
            E = H @ R(0, 0, x * .48) @ T(0, -.214, .015)
            F.add(sphere(1, 18, 12), ENCRE, E @ S(.064, .02, .076), 0, brut=1); F.add(sphere(1, 16, 10), "#57d17c", E @ T(0, -.008, 0) @ S(.052, .018, .064), 0, brut=1)
            F.add(sphere(1, 14, 10), ENCRE, E @ T(0, -.014, 0) @ S(.032, .016, .05), 0, brut=1); F.add(sphere(1, 10, 8), "#ffffff", E @ T(-.014, -.025, .024) @ S(.015, .008, .018), 0, brut=1)
        F.add(sphere(1, 12, 8), clair, H @ T(x * .042, -.205, -.075) @ S(.055, .04, .042), .0)
        for k in (-1, 1): F.add(tube([(x * .1, -.215, -.07 + k * .012), (x * .30, -.19, -.06 + k * .04)], .004, 4), ENCRE, H, 0, brut=1)
        F.add(rbox(.07, .02, .018, .006, 1), raye, H @ T(x * .235, -.06, -.0) @ R(0, x * .2, x * 1.1), 0, False)
    F.add(sphere(1, 10, 8), "#ff6f8d", H @ T(0, -.238, -.045) @ S(.022, .014, .016), .004, brut=1)
    for k in (-1, 0, 1): F.add(tube([(k * .05, -.13 - .0 * abs(k), .185), (k * .045, -.175, .135 - .02 * abs(k))], .012, 6), raye, H, 0)
    return F.maille("chat")

def effets():
    """Anneau, éclat, étoile lumineuse, poussière."""
    a = Forme(); v, f = [], []
    for i in range(48):
        b = 2 * math.pi * i / 48; v += [(.945 * math.cos(b), 0, .945 * math.sin(b)), (math.cos(b), 0, math.sin(b))]
        k = (i + 1) % 48; f.append((2 * i, 2 * i + 1, 2 * k + 1, 2 * k))
    a.add((np.array(v, float), f), "#ffffff", None, 0, brut=2)
    e = Forme()
    for i in range(12):
        b = 2 * math.pi * i / 12 + .1; L = 1. if i % 2 == 0 else .72; u, w = V(math.cos(b), 0, math.sin(b)), V(-math.sin(b), 0, math.cos(b))
        e.add((np.array([u * .45, u * .62 + w * .035, u * L, u * .62 - w * .035]), [(0, 1, 2, 3)]), "#ffe45c" if i % 2 == 0 else "#ffffff", None, 0, brut=2)
    g = Forme(); g.add(plaque(etoile(4, 1, .16), .001), "#9ff4ff", None, 0, False, 2); g.add(plaque(etoile(4, .6, .16, 0.785), .001), "#ffffff", T(0, -.01, 0), 0, False, 2); g.add(sphere(.2, 14, 8), "#ffffff", S(1, .1, 1), 0, brut=2)
    p = Forme(); p.add(sphere(1, 14, 9), "#fff4e0", None, .03)
    G = Forme(); G.add((lambda q: (q[0], q[1]))(tour([(.001, 1.9), (.35, 1.2), (.72, .35), (.8, -.1), (.62, -.58), (.3, -.8), (.001, -.85)], 14, False)), "#8fe0ff", None, .05)
    return dict(anneau=Lot(a.maille(), 8), eclat=Lot(e.maille(), 8), lueur=Lot(g.maille(), 3), nuage=Lot(p.maille(), 46), goutte=Lot(G.maille(), 6))

class Effets:
    def __init__(s): s.l = effets()
    def zero(s):
        for l in s.l.values(): l.zero()
    def pop(s, p, t, t0, taille=1., couleur=(.55, .95, 1)):
        u = (t - t0) / .42
        if not 0 <= u < 1: return
        p = np.array(p, float); p = p + norme(CAM["M"][:3, 3] - p) * .45 * taille; taille = taille * .78
        s.l["anneau"].pose(vers_camera(p, taille * (.15 + 1.05 * sortie(u))) @ S(1, 1, 1), couleur)
        if u < .8: s.l["eclat"].pose(vers_camera(p, taille * (.25 + .85 * sortie(u / .8)), .25 * u))
    def lueur(s, p, t, taille=.16):
        p = np.array(p, float); p = p + norme(CAM["M"][:3, 3] - p) * .07
        s.l["lueur"].pose(vers_camera(p, taille * (1 + .16 * math.sin(t * 17)), t * .9))
    def poussiere(s, p, t, t0, n=10, taille=1., graine=0, duree=.9, teinte=(1, 1, 1)):
        u = (t - t0) / duree
        if not 0 <= u < 1: return
        rng = np.random.RandomState(graine)
        for i in range(n):
            a = rng.rand() * 6.28; d = (.35 + .8 * rng.rand()) * taille * sortie(u); r = (.12 + .16 * rng.rand()) * taille * (1 - u) ** .7
            s.l["nuage"].pose(T(p[0] + d * math.cos(a), p[1] + d * math.sin(a) * .6, p[2] + r * .8 + .35 * u * taille * rng.rand()) @ S(r), teinte)
    def goutte(s, M, taille=.05): s.l["goutte"].pose(M @ S(taille))

# ------------------------------------------------------------------ la chambre
LIT, CHEVET, BUREAU = V(-2.45, 1.3, 0), V(-.72, 2.45, .80), V(2.45, 2.2, .92)
def chambre():
    F = Forme(); rng = np.random.RandomState(7)
    for i in range(17):  # parquet
        x = -3.9 + i * .48; y = -6.5
        while y < 3.1:
            L = 1.6 + rng.rand() * 1.5; c = ["#e0a266", "#d8965a", "#e6ad74", "#dd9d62"][rng.randint(4)]
            F.add(rbox(.47, L - .012, .04, .006, 1), c, T(x, y + L / 2, -.02), 0, False); y += L
    F.add(rbox(9, 11, .02, .005, 1), "#8a5530", T(0, -1.5, -.045), 0, False)
    mur, mur2 = "#4f8fc9", "#477fb9"
    for x0 in range(-9, 9): F.add(rbox(.42, .1, 5.2, .005, 1), mur if x0 % 2 else mur2, T(x0 * .42 + .2, 3.08, 2.6), 0, False)
    for y0 in range(-20, 8): F.add(rbox(.1, .42, 5.2, .005, 1), mur if y0 % 2 else mur2, T(-3.68, y0 * .42 - .1, 2.6), 0, False); F.add(rbox(.1, .42, 5.2, .005, 1), mur if y0 % 2 else mur2, T(3.68, y0 * .42 - .1, 2.6), 0, False)
    for M in (T(0, 3.0, .11) @ S(7.4, 1, 1), T(-3.6, -1.5, .11) @ R(0, 0, math.pi / 2) @ S(9, 1, 1), T(3.6, -1.5, .11) @ R(0, 0, math.pi / 2) @ S(9, 1, 1)): F.add(rbox(1, .06, .22, .01), "#ffffff", M, .006, False)
    for k in range(34):  # étoiles et pastilles peintes sur les murs
        x, z = -3.3 + 6.6 * rng.rand(), 1.1 + 3.4 * rng.rand(); r = .05 + .05 * rng.rand(); col = ["#ffe08a", "#8fd0ff", "#ffffff"][k % 3]
        F.add(plaque(etoile(5, r, r * .45, rng.rand()), .01), col, T(x, 3.02, z), 0, False)
        F.add(plaque(etoile(5, r, r * .45, rng.rand()), .01), col, T(-3.61, -3.5 + 6.3 * rng.rand(), z) @ R(0, 0, math.pi / 2), 0, False)
    # fenêtre, matin
    W = T(.72, 2.99, 2.62)
    F.add(rbox(1.7, .05, 1.7, .01), "#9be3ff", W, 0, False, 1)
    for i, c in enumerate(("#c9f1ff", "#e8f9ff")): F.add(rbox(1.7, .05, .28, .01), c, W @ T(0, -.005 * (i + 1), -.18 - .28 * i), 0, False, 1)
    F.add(tour([(.2, 0), (.2, .01)], 24), "#fff3a6", W @ T(.42, -.04, .42) @ R(math.pi / 2), 0, brut=1)
    for x, z, r in ((-.45, .35, .15), (-.28, .38, .19), (-.1, .34, .13)): F.add(sphere(1, 14, 8), "#ffffff", W @ T(x, -.04, z) @ S(r, .01, r * .7), 0, brut=1)
    for x, z, r, c in ((-.5, -.95, .55, "#7ccf6b"), (.35, -1.02, .62, "#5cb85a")): F.add(plaque([(r * math.cos(a), .62 * r * math.sin(a)) for a in np.linspace(0, math.pi, 16)], .01), c, W @ T(x, -.03 - .01 * (x > 0), -.84), 0, False, 1)
    for x, h, c in ((-.2, .42, "#ff8a5c"), (.08, .32, "#ffd166"), (.62, .38, "#f76e8a")):
        F.add(rbox(.22, .01, h, .005, 1), c, W @ T(x, -.062, -.72 + h / 2), .0, False, 1); F.add(plaque([(-.15, 0), (.15, 0), (0, .15)], .01), "#a63d40", W @ T(x, -.063, -.72 + h), 0, False, 1)
        for q in (-.05, .05): F.add(rbox(.05, .01, .06, .004, 1), "#fff6c9", W @ T(x + q, -.07, -.6 + h * .4), 0, False, 1)
    for M in (T(0, -.08, .88) @ S(1.9, 1, .1), T(0, -.08, -.88) @ S(2.0, 1.8, .12), T(-.9, -.08, 0) @ S(.1, 1, 1.8), T(.9, -.08, 0) @ S(.1, 1, 1.8), T(0, -.08, 0) @ S(.06, .7, 1.7), T(0, -.08, .1) @ S(1.7, .7, .06)): F.add(rbox(1, .09, 1, .02), "#ffffff", W @ M, .008, False)
    F.add(tube([(-1.45, -.16, 1.12), (1.45, -.16, 1.12)], .03, 8), "#8a5530", W, .008)
    for c in (-1, 1):  # rideaux
        for i in range(5): F.add(tube([(c * (1.0 + i * .085), -.16 - .03 * (i % 2), 1.12), (c * (1.03 + i * .09), -.16 - .03 * (i % 2), .2), (c * (1.0 + i * .07), -.16 - .03 * (i % 2), -.95)], [.055, .06, .068], 8), "#ff9f45" if i % 2 else "#f78a2e", W, .010)
    # lit
    B = T(LIT)
    F.add(rbox(1.9, 3.1, .3, .05), "#a8623a", B @ T(0, 0, .28), .012, False); F.add(rbox(2.0, .16, 1.35, .08), "#a8623a", B @ T(0, 1.58, .68), .014, False); F.add(rbox(1.6, .05, .7, .05), "#c67c4c", B @ T(0, 1.49, .85), .008, False)
    F.add(rbox(1.82, 2.95, .3, .1), "#ffffff", B @ T(0, 0, .55), .012, False)
    for i in range(7): F.add(rbox(1.94, .315, .34, .08), ["#6a5acd", "#ffd166"][i % 2], B @ T(0, -1.35 + i * .3, .585), .0, False)
    F.add(rbox(1.98, 2.15, .30, .1), ENCRE, B @ T(0, -.45, .575), 0, False)
    F.add(rbox(1.96, .3, .37, .12), "#fff3d6", B @ T(0, .72, .60), .010, False)
    for x in (-.45, .45): F.add(sphere(1, 20, 12), "#fff3d6", B @ T(x, 1.15, .82) @ R(.35) @ S(.42, .27, .15), .012)
    for x in (-.85, .85): F.add(rbox(.14, .14, .2, .03), "#7d4526", B @ T(x, -1.42, .1), .008, False)
    # table de chevet
    C = T(CHEVET[0], CHEVET[1], 0); F.add(rbox(.82, .74, .74, .04), "#f2c14e", C @ T(0, 0, .4), .012, False); F.add(rbox(.9, .82, .07, .03), "#ffe08a", C @ T(0, 0, .765), .010, False)
    for z in (.24, .54): F.add(rbox(.66, .04, .24, .02), "#ffe08a", C @ T(0, -.37, z), .008, False); F.add(sphere(.035, 10, 8), "#a8623a", C @ T(0, -.41, z), .007)
    # bureau + ordinateur
    D = T(BUREAU[0], BUREAU[1], 0); F.add(rbox(2.1, 1.15, .08, .03), "#f7f1e3", D @ T(0, 0, .88), .012, False)
    for x in (-.95, .95):
        for y in (-.48, .48): F.add(tube([(x, y, .05), (x * .97, y, .85)], .045, 8), "#a8623a", D, .010)
    F.add(rbox(1.15, .07, .72, .04), "#2d2a4a", D @ T(.32, .32, 1.42), .012, False); F.add(rbox(1.03, .02, .60, .02), "#7c5cff", D @ T(.32, .275, 1.42), 0, False, 1)
    F.add(plaque(etoile(5, .17, .08), .01), "#ffe45c", D @ T(.14, .26, 1.44), 0, False, 1); F.add(rbox(.3, .01, .05, .01, 1), "#ffffff", D @ T(.56, .262, 1.5), 0, False, 1); F.add(rbox(.22, .01, .05, .01, 1), "#ffffff", D @ T(.52, .262, 1.38), 0, False, 1)
    F.add(rbox(.1, .08, .2, .02), "#2d2a4a", D @ T(.32, .34, 1.0), .008, False); F.add(rbox(.4, .26, .03, .01), "#2d2a4a", D @ T(.32, .3, .935), .008, False)
    for i, c in enumerate(("#ff6b57", "#3ec6c0", "#ffd23f")): F.add(tube([(.9 + .03 * i, .3 - .05 * i, .96), (.9 + .05 * (i - 1), .3 - .05 * i, 1.22)], .012, 6), c, D, .005)
    F.add(tour([(.07, .92), (.08, 1.08)], 16), "#3ec6c0", D @ T(.92, .25, 0), .008)
    # étagères
    for z, x0 in ((2.35, 2.5), (3.15, 2.5)):
        F.add(rbox(1.7, .36, .06, .015), "#a8623a", T(x0, 2.83, z), .010, False); x = x0 - .78
        while x < x0 + .1:
            w, h = .07 + .05 * rng.rand(), .34 + .16 * rng.rand(); c = ["#ff6b57", "#ffd23f", "#3ec6c0", "#8b5cf6", "#f7f1e3", "#f472b6", "#5cb85a"][rng.randint(7)]
            F.add(rbox(w, .26, h, .008, 1), c, T(x + w / 2, 2.83, z + .03 + h / 2), .007, False); F.add(rbox(w + .002, .262, .03, .004, 1), "#fff6e0", T(x + w / 2, 2.828, z + .03 + h * .78), 0, False); x += w + .008
    fus = T(3.08, 2.8, 3.18); F.add(tour([(.06, .06), (.12, .18), (.13, .36), (.07, .54), (.005, .64)], 18), "#f7f1e3", fus, .010); F.add(tour([(.085, .50), (.07, .54), (.004, .65)], 18), "#ff4d5e", fus, .0); F.add(sphere(.045, 10, 8), "#57c7ff", fus @ T(0, -.12, .36), .008)
    for a in (0, 2.1, 4.2): F.add(plaque([(.08, .0), (.24, -.03), (.12, .22)], .03), "#ff4d5e", fus @ R(0, 0, a) @ T(0, 0, .06), .008, False)
    glo = T(2.98, 2.8, 2.38); F.add(sphere(.19, 20, 14), "#4aa8ff", glo @ T(0, 0, .3), .010); F.add(tour([(.12, 0), (.03, .05), (.03, .12)], 14), "#8a5530", glo, .008)
    for p in ((-.06, -.15, .36), (.08, -.15, .25), (.02, -.12, .43)): F.add(sphere(1, 10, 8), "#6fd36a", glo @ T(p) @ S(.075, .05, .06), 0)
    # affiches
    P = T(-2.95, 2.99, 2.75); F.add(rbox(.95, .03, 1.25, .01), "#2b1b5a", P, .010, False); F.add(tour([(.3, 0), (.3, .01)], 28), "#ff9f45", P @ T(.02, -.03, .1) @ R(math.pi / 2), .0, brut=0)
    F.add((lambda q: (q[0] * np.array([1, 1, .02]), q[1]))(tore(.43, .05, 36, 6)), "#ffe08a", P @ T(.02, -.045, .1) @ R(.0, .3) @ R(math.pi / 2) @ S(1, .25, 1), 0)
    for k in range(8): F.add(plaque(etoile(4, .04, .012), .005), "#ffffff", P @ T(-.38 + .76 * rng.rand(), -.03, -.5 + rng.rand()), 0, False)
    P = T(-1.72, 2.99, 3.05); F.add(rbox(.8, .03, 1.0, .01), "#ff6b57", P, .010, False); F.add(plaque([(-.06, .36), (.14, .36), (.05, .07), (.19, .07), (-.13, -.38), (-.02, -.04), (-.17, -.04)], .01), "#ffd23f", P @ T(0, -.025, 0), .006, False)
    # tapis, pouf, ballon, jouets
    F.add(tour([(1.55, 0), (1.55, .025)], 44), "#ffffff", T(.15, -.5, .0), .010)
    for r, c, z in ((1.42, "#ff7aa2", .030), (1.05, "#ffffff", .034), (.9, "#ff7aa2", .038), (.45, "#ffd166", .042)): F.add(tour([(r, 0), (r, z)], 44), c, T(.15, -.5, 0), 0)
    F.add(sphere(1, 24, 14), "#8b5cf6", T(-2.75, -1.6, .34) @ S(.66, .6, .42), .014); F.add(sphere(1, 20, 12), "#a78bfa", T(-2.75, -1.55, .55) @ S(.5, .44, .2), 0)
    F.add(sphere(.24, 22, 14), "#ff8c42", T(2.75, -.1, .24), .011)
    for M in (R(), R(math.pi / 2), R(0, math.pi / 2)): F.add(tore(.236, .009, 30, 6), ENCRE, T(2.75, -.1, .24) @ R(.4, .3) @ M, 0, brut=1)
    for i, (x, y, c) in enumerate(((3.1, -1.0, "#3ec6c0"), (3.12, -1.42, "#ffd23f"), (3.1, -1.2, "#ff6b57"))):
        F.add(rbox(.36, .36, .36, .03), c, T(x, y, .18 if i < 2 else .54) @ R(0, 0, .2 * i), .010, False)
    # guirlande lumineuse
    pts = [V(-3.5 + 7 * i / 40, 2.9, 4.05 - .28 * abs(math.sin(i / 40 * math.pi * 4)) ** 1) for i in range(41)]; F.add(tube(pts, .012, 5), ENCRE, None, 0, brut=1)
    for i in range(1, 40, 2): F.add(sphere(.05, 10, 8), ["#ffe45c", "#ff7aa2", "#7cf5ff", "#b6ff7a"][i // 2 % 4], T(pts[i] - V(0, .02, .07)), .007, brut=1)
    # tache de soleil au sol
    F.add((np.array([(-.3, 1.4, .006), (1.1, 1.4, .006), (.75, .35, .006), (-.75, .35, .006)]), [(0, 3, 2, 1)]), "#f6c98e", None, 0, False)
    return objet(F.maille("chambre"), "chambre", fixe=True)
