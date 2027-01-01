"""Façon 2 (façon « kit » refaite maison) : même idée, même héros, mais ouverture dans l'action, foule, fête foraine de nuit, lumières."""
from moteur import *
import decors as D, foire as A
E = EXPR
HAUT2 = dict(forme=("ouverte", "ouverte"), vise=((-.25, 0, 1), (.25, 0, 1)), paume=((0, -1, 0), (0, -1, 0)))

class Film:
    def __init__(s, ch, l, h, ech):
        scene(l, h, ech, soleil=(.95, 0, -.6), ciel=(.01, .005, .05)); materiaux(ombre=(.40, .34, .78), brume=((.20, .05, .33), 14, 75))
        s.ch = ch; s.anime = A.foire(); s.fx = D.Effets()
        s.leo = Perso(); s.foule = [Perso(simple=True, **k) for k in A.FOULE]; s.mar = [Perso(simple=True, **A.MARCHANDE) for _ in range(2)]
        s.past = Lot(A.pasteque(), 64); s.cam = Lot(A.camion(), 2); s.lune = Lot(A.lune(), 2)
        s.chats = [Lot(D.chat(c, "#f3f0fb", "#ffffff", "#8b7fb8"), 6) for c in (False, True)]
        F = Forme(); F.add(rbox(1.5, .8, .62, .04), "#a8623a", T(0, 0, .31), .014, False)
        for z in (.16, .46): F.add(rbox(1.52, .82, .05, .01), "#7a4528", T(0, 0, z), .006, False)
        s.caisse = objet(F.maille("caisse"))
        F = Forme(); F.add(tour([(.30, 0), (.38, .2), (.40, .38), (.38, .56), (.30, .76)], 20), "#a8623a", None, .014)
        for z in (.16, .58): F.add(tour([(.375, z), (.385, z + .08)], 20), "#c9d3e6", None, .008)
        s.tonneau = objet(F.maille("tonneau"))
        m = s.mot; L = s.L = [x["t"] for x in ch["lignes"]]; fin = ch["total"]
        s.tp = dict(bonk=m(0, "faute") + .12, past=m(1, "dédouble") - .12, chat=m(2, "Deux") + .25, cam=m(3, "Deux") + .05, crash=m(3, "camions") + .10, mar=m(4, "Deux") + .05, lune=m(5, "lune") + .28)
        s.plans = [(0, m(0, "C'est") - .06, s.p1), (m(0, "C'est") - .06, L[1] - .05, s.p2), (L[1] - .05, s.tp["past"] - .16, s.p3), (s.tp["past"] - .16, L[2] - .05, s.p4),
                   (L[2] - .05, m(2, "Adorable") - .12, s.p5), (m(2, "Adorable") - .12, L[3] - .05, s.p6), (L[3] - .05, s.tp["cam"] + .22, s.p7), (s.tp["cam"] + .22, m(3, "Moins") - .05, s.p8),
                   (m(3, "Moins") - .05, L[4] - .05, s.p9), (L[4] - .05, m(4, "fois") - .05, s.p10), (m(4, "fois") - .05, L[5] - .05, s.p11), (L[5] - .05, m(5, "ne") - .05, s.p12),
                   (m(5, "ne") - .05, s.tp["lune"] + .12, s.p13), (s.tp["lune"] + .12, L[6] + .95, s.p14), (L[6] + .95, fin + 1, s.p15)]

    def mot(s, l, w, n=0): return [x for x in s.ch["lignes"][l]["mots"] if x[0] == w][n][1]
    def debut(s, t, lune=True, dx=22., dz=42., r=17.):
        for l in (s.past, s.cam, s.lune, *s.chats): l.zero()
        s.anime(t + 3)
        if lune: s.lune.pose(T(dx, 165, dz) @ R(.1, 0, .1) @ S(r))
    def gens(s, t, lieux, e="panique", geste="haut"):
        """lieux : [(numéro, x, y, lacet)]"""
        for i, x, y, lc in lieux:
            p = s.foule[i]; a = t * (9 + i % 3) + i * 1.7; z = .10 * abs(math.sin(a)) if geste == "haut" else .012 * math.sin(a * .4); q = .08 * math.sin(a)
            k = {}
            if geste == "haut": k = dict(main=((-.46, -.1, 1.28 + q), (.46, -.1, 1.28 - q)), **HAUT2)
            elif geste == "doigt": c = 0 if x > 0 else 1; m = [None, None]; m[c] = V((-.5, .5)[c], -.35, .86 + q * .2); v = [None, None]; v[c] = ((-1, 1)[c], -.35, .05); k = dict(main=m, vise=v, paume=(None, None))
            elif geste == "joues": k = dict(main=((-.33, -.40, 1.05 + q * .2), (.33, -.40, 1.05 + q * .2)), forme=("ouverte",) * 2, vise=((.05, .1, 1), (-.05, .1, 1)), paume=((.6, .6, 0), (-.6, .6, 0)))
            x_ = E[e] if isinstance(e, str) else e
            p.pose(T(x, y, z) @ R(0, 0, lc), cligne(x_, t, i), tete=(.02, q * .6, 0) if geste != "ciel" else (-.35, q * .2, 0), **k)
    def riviere(s, t, yl, n=46, vit=2.4, graine=0, devant=False):
        """Torrent de pastèques qui dévale l'allée vers la caméra."""
        rng = np.random.RandomState(graine)
        for i in range(n):
            x, d, g, k = rng.uniform(-2.5, 2.5), rng.uniform(.0, 9.) , rng.rand() * 6, rng.uniform(.85, 1.25); y = yl + (1.35 if abs(x) < .75 and not devant else .55) + d * (1 if not devant else .6)
            h = abs(math.sin(t * (5.2 + g * .25) + g)); z = .3 * k + (.75 + .5 * (d > 4)) * h * (1 if i % 3 else .35) + (.45 if d > 5 and i % 2 else 0)
            s.past.pose(T(x + .12 * math.sin(t * 3 + g), y, z) @ R(t * 8 + g, 0, 0) @ R(g, g * 2) @ S(k))
    def chat(s, p, lacet=0., t=0., g=0., content=False, t0=None, k=1.1):
        y = .018 * math.sin(t * 5 + g * 20); M = T(p) @ R(0, .05 * math.sin(t * 3 + g * 30), lacet) @ S(1 - y, 1 - y, 1 + y) @ S(k)
        if t0 is not None:
            if t < t0: return
            M = M @ S(max(.02, elastique((t - t0) / .7)))
        s.chats[int(content)].pose(M)

    # ---------------------------------------------------------------- plans
    def p1(s, t, u):  # il fuit l'avalanche
        s.debut(t); y = 3.4 - 2.5 * t; camera(V(.25 + .3 * u, y - 3.5 - .5 * u, .95 + .35 * u), (0, y + .8, 1.42), 27, roulis=.05 * math.sin(t * 5), secousse=.035, t=t)
        c = course(t, 2.9); a = math.sin(t * 2.9 * 2 * math.pi)
        s.leo.pose(T(.12 * math.sin(t * 3), y, 0), E["panique"], **c, main=((-.50, -.25, 1.18 + .16 * a), (.50, -.25, 1.18 - .16 * a)), **HAUT2, tete=(-.04, .07 * a, 0))
        s.riviere(t, y); s.gens(t, [(0, -2.25, y + .3, .7), (1, 2.3, y + .9, -.7), (2, -2.75, y + 2.6, .6), (3, 2.7, y + 3.1, -.6), (4, -2.4, y + 5.2, .5), (5, 2.5, y + 5.6, -.5)])
        for i in range(4): s.fx.poussiere((-1.5 + i, y + 1.2, 0), t, t - (t * 2.2 + i * .25) % 1 * .8, 5, .7, i + int(t * 2.2 + i * .25) * 7, .8, (.75, .62, 1))
        return dict(rayons=.5)
    def p2(s, t, u):  # c'est ta faute : tous les doigts sur lui
        s.debut(t); tb = s.tp["bonk"]; camera(mix(V(.1, -4.3, 1.6), V(0, -3.6, 1.55), sortie(u)), (0, 0, 1.55), 32, secousse=.05 * max(0, 1 - abs(t - tb) / .25), t=t)
        k = max(0, 1 - abs(t - tb - .05) / .13); d = doux((t - s.plans[1][0] - .1) / .2)
        e = cle_expr(t, [(0, {**E["gene"], "rx": -.8}), (s.plans[1][0] + .35, {**E["gene"], "rx": .8}), (tb, {**E["surpris"], "oeil": .15, "ry": .5}), (tb + .2, {**E["blase"], "ry": .8})])
        s.leo.pose(T(0, 0, 0), e, main=((-.34, -.25, .56), mix(V(.35, -.2, .6), V(.12, -.33, .76), d)), forme=("molle", "index"), vise=(None, mix(V(0, 0, -1), V(-.9, .35, .15), d)), paume=(None, (.1, .9, -.3)), ecrase=1 - .22 * k, tete=(.1 * k, .06, 0))
        s.gens(t, [(0, -1.25, .55, .75), (2, -2.05, -.1, .95), (1, 1.3, .6, -.75), (3, 2.05, -.05, -.95), (6, -1.7, 1.5, .5), (5, 1.75, 1.6, -.5)], "fache", "doigt")
        q = (t - tb) / .5; z = 1.98 + (3.2 * (tb - t) / .25 if t < tb else .55 * math.sin(min(1, q) * math.pi) * (q < 1) + .0) - .0
        if t > tb - .25: s.past.pose(T(.02 + .0 * q, -.02, z + .28 - .22 * k) @ R(.3 + 2 * max(0, min(q, 1)), 0, .4) @ S(1.05))
        for i, (x, y) in enumerate(((-.9, -.75), (1.0, -.9), (-1.7, -1.1), (.55, .95), (-.6, 1.1))): s.past.pose(T(x, y, .3) @ R(i, i * 2.) )
        s.fx.pop((0, -.3, 2.05), t, tb, .7); return {}
    def etal(s): place(s.caisse, T(.55, .15, 0) @ S(1.15))
    PILE = [(.10, .1, 0), (.72, .1, 0), (1.0, .2, 0), (.4, .15, 1)]
    def p3(s, t, u):  # flashback : le doigt touche la pastèque
        s.debut(t); s.etal(); P = V(.55, .0, 1.03); camera(mix(V(-.15, -2.5, 1.5), V(.12, -1.75, 1.28), doux(u)), (.22, 0, 1.12), 38)
        ec = max(0, 1 - abs(u - .8) / .16); s.past.pose(T(P) @ R(.15, .2, .5) @ S(1 + .07 * ec, 1 + .07 * ec, 1 - .1 * ec))
        M = T(-.72, -.1, 0) @ R(0, 0, .95); inv = np.linalg.inv(M); bout = V(P[0] - .30, P[1] - .10, P[2] + .06); d = norme(V(1, .15, -.10)); k = doux(u / .78)
        m = app(inv, mix(bout - d * .36 + V(-.28, -.1, .12), bout - d * .36, k))
        s.leo.pose(M, {**E["curieux"], "ry": -.5, "rx": .3}, main=(None, m), forme=("molle", "index"), vise=(None, inv[:3, :3] @ d), paume=(None, (0, .2, -1)), tete=(.10, .05, .0), cou=(.05, -.08, .94))
        s.gens(t, [(5, 2.3, 2.6, -.6), (6, -2.3, 3.2, .4)], "neutre", "rien")
        s.fx.lueur(mix(bout + V(-.28, -.1, .12), bout, k) - d * .02, t, .11 + .10 * doux((u - .75) / .2)); return dict(eclair=.5 * doux((u - .9) / .1))
    def p4(s, t, u):  # 1 -> 2 -> 4 -> …
        s.debut(t); s.etal(); tp = s.tp["past"]; camera(mix(V(.25, -3.0, 1.45), V(.1, -4.6, 1.75), sortie(u)), (.15, 0, 1.25), 32, secousse=.04 * (t > tp + .3), t=t)
        rng = np.random.RandomState(1); n = int(2 ** (1 + max(0, t - tp) * 6.0)) if t > tp else 1
        for i in range(min(n, 60)):
            a = tp + (math.log2(i + 1) / 6.0 if i else -9); v = (t - a); ang = rng.rand() * 6.28; vx, vy, vz = 1.9 * math.cos(ang) * rng.uniform(.4, 1.2), -abs(1.3 * math.sin(ang)) * rng.uniform(.1, 1.), rng.uniform(2.2, 4.6)
            p = V(.55, 0, 1.03)
            if i: vt = max(0, v); z = 1.05 + vz * vt - 4.9 * vt * vt; p = V(.55 + vx * vt, .05 + vy * vt, max(.3, z) if abs(.55 + vx * vt - .55) > .9 or vy * vt < -.5 else max(1.0, z))
            s.past.pose(T(p) @ R(v * 5 * (i > 0), i, 0) @ S(elastique(min(1, v / .5)) if i else 1))
        s.leo.pose(T(-.85, -.1, 0) @ R(0, 0, .55), cle_expr(t, [(0, E["surpris"]), (tp + .25, E["content"]), (tp + .62, {**E["peur"], "rx": .5})]), main=((-.42, -.2, 1.05), (.42, -.3, 1.05)), **HAUT2, tete=(-.05, .06 * math.sin(t * 15), .1))
        s.gens(t, [(5, 2.3, 2.6, -.6), (6, -2.3, 3.2, .4)], "surpris", "haut")
        s.fx.pop((.55, -.2, 1.05), t, tp, 1.35); s.fx.pop((.55, -.2, 1.2), t, tp + .2, 1.0, (1, .6, .8)); s.fx.pop((.55, -.2, 1.3), t, tp + .38, 1.3, (1, .95, .5))
        return dict(eclair=.6 * max(0, 1 - abs(t - tp) / .1), rayons=.4 * (t > tp + .2))
    def p5(s, t, u):  # un chat ? deux chats
        s.debut(t); tp = s.tp["chat"]; place(s.tonneau, T(.5, 0, 0)); camera(mix(V(.15, -3.3, 1.5), V(.2, -2.7, 1.42), doux(u)), (.18, 0, 1.18), 36)
        M = T(-.55, -.05, 0) @ R(0, 0, .8); inv = np.linalg.inv(M); k = math.sin(t * 9); C = V(.5, 0, .77); top = C + V(-.03 + .07 * k, -.03, .88)
        m = app(inv, top) if t < tp else mix(app(inv, top), V(.42, -.3, 1.1), doux((t - tp) / .2))
        s.leo.pose(M, cle_expr(t, [(0, E["doux"]), (tp, {**E["surpris"], "rx": .5}), (tp + .5, {**E["content"], "rx": .5})]), main=(None, m), forme=("molle", "ouverte"), vise=(None, (.3, -.85, -.2) if t < tp else (.2, -.2, 1)), paume=(None, (0, -.1, -1) if t < tp else (0, -1, 0)), tete=(.08, .07, 0))
        d = .31 * rebond((t - tp) / .3) if t > tp else 0
        s.chat(C - V(d, 0, 0), -.15, t, .1, t < tp, None); 
        if t > tp: s.chat(C + V(d + .12, .02, 0), -.3, t, .45, False, tp)
        s.gens(t, [(6, -2.0, 2.6, .4), (3, 2.1, 2.4, -.5), (4, 2.6, 4.5, -.4)], "content", "rien"); s.fx.pop((.6, -.15, 1.2), t, tp, .85); return dict(eclair=.35 * max(0, 1 - abs(t - tp) / .08))
    def p6(s, t, u):  # adorable
        s.debut(t); camera(mix(V(0, -2.5, 1.42), V(0, -2.05, 1.40), doux(u)), (0, 0, 1.33), 36, roulis=.04 * math.sin(t * 4)); b = .03 * math.sin(t * 8)
        s.leo.pose(T(0, 0, 0), {**E["doux"], "oeil": 0, "bw": .2, "bs": 1.1, "joue": 1.4}, tete=(0, b * 1.5, 0), main=((-.40, -.38, .74), (.40, -.38, .74)), forme=("ouverte", "ouverte"), vise=((-.5, -.5, .1), (.5, -.5, .1)), paume=((0, 0, 1), (0, 0, 1)))
        for c in (-1, 1): s.chat((c * .60, -.24, .80 + b * c * .5), -c * .25, t, .3 + c * .2, True, None, .92)
        for i in range(5): a = t * 1.1 + i * 1.256; s.fx.lueur((1.05 * math.cos(a), .35, 1.5 + .62 * math.sin(a)), t + i, .07 + .03 * math.sin(t * 9 + i * 2))
        s.gens(t, [(1, -1.9, 2.3, .4), (5, 1.9, 2.3, -.4)], "content", "rien")
    def p7(s, t, u):  # un camion fonce sur lui
        s.debut(t, dx=34); tp = s.tp["cam"]; d0 = s.plans[6][0]; y = cle(t, [(d0, 17.), (tp, 2.95)], lambda x: x ** 1.15) if t < tp else 2.95
        camera(mix(V(2.15, -3.7, 2.15), V(1.95, -3.3, 1.95), u), (.25, 2.2, 1.35), 27, secousse=.03 + .05 * (t > tp), t=t); z = .05 * abs(math.sin(t * 24))
        fr = max(0, 1 - abs(t - tp - .05) / .15); s.cam.pose(T(0, y, z) @ R(.05 * fr) @ S(1 + .06 * fr, 1 - .12 * fr, 1 + .05 * fr))
        M = T(-.25, .15, 0) @ R(0, 0, math.pi - .25); k = doux((t - d0 - .15) / .25)
        s.leo.pose(M, E["peur"], main=(mix(V(-.3, -.1, .6), V(-.18, -.62, 1.0), k), mix(V(.3, -.1, .6), V(.18, -.62, 1.0), k)), forme=("ouverte", "ouverte"), vise=((0, -.25, 1), (0, -.25, 1)), paume=((0, -1, 0), (0, -1, 0)), pied=((-.16, -.14, .08), (.16, .16, .08)), cou=(0, .03, .94), tete=(0, .03 * math.sin(t * 40), 0))
        s.gens(t, [(0, -2.5, 2.6, .9), (2, -2.8, 5.0, .7), (3, 2.7, 3.4, -.7), (4, 2.75, 6.2, -.6)])
        for i in range(3): s.fx.poussiere(((-1, 1, 0)[i], y + 2.2, 0), t, t - ((t * 3 + i * .33) % 1) * .5, 6, 1., i + int(t * 3) * 5, .6, (.8, .68, 1))
        s.fx.pop((.0, .9, 1.1), t, tp, 1.5); return dict(rayons=.55 if t < tp else .2, eclair=.7 * max(0, 1 - abs(t - tp) / .09))
    def deux_camions(s, t, tc):
        """Le deuxième tombe du ciel sur le premier, puis tout vacille."""
        v = .035 * math.sin((t - tc) * 7) * math.exp(-max(0, t - tc) * .5) if t > tc else 0; h = 3.55
        ec = max(0, 1 - abs(t - tc - .06) / .14); z = h + (26 * max(0, tc - t) if t < tc else .45 * math.sin(clamp((t - tc) / .32) * math.pi))
        s.cam.pose(T(0, 3.0, 0) @ S(1 + .07 * ec, 1 + .05 * ec, 1 - .15 * ec)); s.cam.pose(T(.08, 3.05, z * (1 - .1 * ec)) @ R(.0, .07 + v * 2, .28) @ S(.98))
    def p8(s, t, u):  # deux camions !
        s.debut(t, dx=48, dz=50); tc = s.tp["crash"]; camera(mix(V(-3.0, -4.6, .75), V(-2.6, -4.2, .85), u), (.15, 1.6, 2.35), 24, secousse=.02 + .16 * max(0, 1 - (t - tc) / .4) * (t >= tc), t=t); s.deux_camions(t, tc)
        k = doux((t - tc) / .12)
        s.leo.pose(T(1.45, -.35, .25 * math.sin(clamp((t - tc) / .3) * math.pi)) @ R(0, 0, math.pi * (1 - .0) - 2.45 * k - .35), cle_expr(t, [(0, {**E["surpris"], "ry": 1}), (tc, E["panique"])]), main=((-.45, -.1, 1.2), (.45, -.1, 1.2)), **HAUT2, tete=(-.3 * (1 - k), 0, 0))
        s.gens(t, [(0, -2.6, 2.4, .9), (3, 2.5, 2.0, -.7), (5, 2.75, 4.4, -.6)]); s.fx.pop((.1, .7, 3.4), t, tc, 2.2); s.fx.poussiere((0, 2.2, 0), t, tc, 16, 2.4, 3, 1.0, (.8, .68, 1)); s.fx.poussiere((0, 2.0, 3.2), t, tc, 8, 1.6, 4, .7, (.9, .8, 1))
        return dict(eclair=.55 * max(0, 1 - abs(t - tc) / .08), rayons=.45 * (t < tc))
    def p9(s, t, u):  # moins adorable
        s.debut(t, dx=48, dz=50); d = s.plans[8][0]; camera(mix(V(.75, -5.9, .8), V(.6, -5.2, .85), doux(u)), (-.05, .6, 2.55), 24, roulis=-.06, secousse=.03, t=t)
        v = .10 * math.sin((t - d) * 6.5); s.cam.pose(T(0, 2.9, 0) @ R(0, v * .25)); s.cam.pose(T(.1 + v * .8, 2.7 - .35 * u, 3.55) @ R(.08 + .16 * u, .05 + v, .25) @ S(.98))
        q = math.sin(t * 24) * .04
        s.leo.pose(T(-1.15, -1.1, 0) @ R(0, 0, .25), cle_expr(t, [(0, {**E["gene"], "ry": 0}), (s.mot(3, "adorable"), {**E["peur"], "ry": 1, "rx": .2})]), main=((-.36, -.34, .98 + q), (.36, -.34, .98 - q)), **HAUT2, tete=(-.08 - .1 * u, q, 0), pied=((-.13 + q * .3, 0, .08), (.13 + q * .3, 0, .08)))
        s.gens(t, [(0, -2.7, 1.9, .6), (3, 2.3, .6, -.6)], "panique", "joues")
    BRAS = dict(main=((.07, -.25, .70), (-.07, -.29, .77)), vise=((1, -.1, .1), (-1, -.1, .1)), paume=((0, 1, 0), (0, 1, 0)))
    def p10(s, t, u):  # il recule dans la marchande
        s.debut(t); tp = s.tp["mar"]; d = s.plans[9][0]; camera(mix(V(.45, -4.3, 1.45), V(.45, -3.6, 1.45), doux(u)), (.25, 0, 1.22), 33, secousse=.05 * max(0, 1 - abs(t - tp) / .2), t=t); k = clamp((t - d) / (tp - d)); x = mix(-1.5, .12, k ** .9)
        a = t * 3.0 * 2 * math.pi; mv = 1 if t < tp else 0
        s.leo.pose(T(x, -.1, .03 * abs(math.sin(a)) * mv) @ R(0, 0, -1.0), cle_expr(t, [(0, {**E["peur"], "rx": -.4}), (tp, {**E["surpris"], "rx": 1}), (tp + .2, {**E["gene"], "rx": 1})]), pied=((-.12, .2 * math.sin(a) * mv, .08 + .08 * max(0, math.cos(a)) * mv), (.12, -.2 * math.sin(a) * mv, .08 + .08 * max(0, -math.cos(a)) * mv)), main=((-.38, -.36, .95), (.38, -.36, .95)), **HAUT2, cou=(0, .07, .94), tete=(0, .05 * math.sin(a), .35 * doux((t - tp) / .15)))
        kk = max(0, 1 - abs(t - tp - .04) / .12); o = .40 * rebond((t - tp) / .3) if t > tp else 0
        s.mar[0].pose(T(1.02 + o * .2, .15 - o * .2, 0) @ R(0, 0, -.35), cle_expr(t, [(0, {**E["blase"], "rx": -.6}), (tp + .08, {**E["fache"], "rx": -.8})]), ecrase=1 - .1 * kk, **s.BRAS)
        if t > tp: s.mar[1].pose(T(1.1 + o * 2.0, .25, 0) @ R(0, 0, -.45), {**E["fache"], "rx": -.8}, ecrase=1 + .3 * (elastique((t - tp) / .5 + .1) - 1), **s.BRAS)
        for i, (px, y) in enumerate(((-2.0, 1.2), (-1.3, 1.9), (2.1, 1.7), (.2, 2.3))): s.past.pose(T(px, y, .3) @ R(i, i * 2.))
        s.gens(t, [(1, -2.4, 2.8, .4), (4, 2.7, 3.0, -.5)], "surpris", "rien"); s.fx.pop((.75, -.4, 1.2), t, tp, 1.0); return dict(eclair=.35 * max(0, 1 - abs(t - tp) / .08))
    def p11(s, t, u):  # deux fois plus fâchée
        s.debut(t); camera(mix(V(0, -3.5, 1.15), V(0, -2.75, 1.10), doux(u)), (0, 0, 1.22), 31, secousse=.012, t=t); r = .05 * math.sin(t * 11)
        for c in (0, 1):
            sg = (-1, 1)[c]; e = {**E["fache"], "rx": -sg * .9, "ry": -.3, "bo": .55 + .5 * math.sin(t * 19 + c * 2), "bw": .22, "bs": -.7, "dents": 1}
            s.mar[c].pose(T(sg * 1.02, -.02, .12) @ R(0, 0, -sg * .55), e, tete=(.14, r * sg, 0), cou=(-sg * .05, -.14, .94), main=((-.3, -.1, .52), (.3, -.1, .52)), coude=((-1, 0, 0), (1, 0, 0)))
            for i in range(3): k = (t * 1.6 + i / 3 + c * .2) % 1; s.fx.l["nuage"].pose(T(sg * (1.0 + .55 * (1 if i % 2 else -.6) * (.8 + k * .5)), .1, 1.95 + .55 * k) @ S(.11 * math.sin(k * math.pi) + .01), (1, .85, .9))
        s.leo.pose(T(0, -.15, -.0), {**E["gene"], "rx": .9 * math.copysign(1, math.sin(t * 5.5)), "bw": .2}, bassin=(0, 0, .40), cou=(0, 0, .85), ecrase=.93, main=((-.20, -.34, .80), (.20, -.34, .80)), forme=("ouverte", "ouverte"), vise=((.25, 0, 1), (-.25, 0, 1)), paume=((0, -1, 0), (0, -1, 0)), tete=(.02, .03 * math.sin(t * 30), 0))
        H = s.leo.M_tete; k = (t * .9) % 1; s.fx.goutte(H @ T(.40, -.34, .22 - .22 * k) @ R(.2), .04); s.gens(t, [(0, -2.5, 2.6, .4), (5, 2.5, 2.7, -.4)], "peur", "joues")
    def p12(s, t, u):  # et surtout…
        s.debut(t, dx=26, dz=52, r=21); camera(mix(V(-.25, -2.6, 1.28), V(-.1, -2.15, 1.30), doux(u)), (.22, 0, 1.55), 34)
        e = {**E["curieux"], "rx": -.1 + .9 * doux((u - .45) / .15), "ry": .5 * doux((u - .45) / .15), "bw": .09, "bo": .25 + .25 * abs(math.sin(t * 12)), "sd": .6, "oeil": .85}
        s.leo.pose(T(-.12, 0, 0) @ R(0, 0, .15), e, tete=(.03, -.08, .25 * doux((u - .45) / .2)), main=(None, (.36, -.50, 1.02)), forme=("molle", "ouverte"), vise=(None, (.12, .05, 1)), paume=(None, (-1, .1, 0)), cou=(-.02, -.08, .94))
        s.fx.lueur((1.15, 6, 4.4), t, .0001)
    def p13(s, t, u):  # …ne montre jamais la lune
        tp = s.tp["lune"]; s.debut(t, dx=20, dz=58, r=21); camera(mix(V(.42, -1.95, 1.50), V(.47, -1.60, 1.47), doux(u)), (.95, 6, 3.1), 30, secousse=.01 * u, t=t)
        O = CAM["M"][:3, 3]; d = norme(V(20, 165, 58) - O); cible = O + d * 2.25  # point de l'image où se trouve la lune
        bord = O + norme(V(20 - 14, 165, 58 - 13) - O) * 2.2; loin = bord + V(-.12, 0, -.45); k = doux((t - s.plans[12][0] - .15) / (tp - s.plans[12][0] - .15)); tip = mix(loin, mix(bord, cible, .35), k)
        M = T(-.30, .10, 0) @ R(0, 0, math.pi - .25); inv = np.linalg.inv(M); dd = norme(V(.30, .35, .9))
        s.leo.pose(M, E["curieux"], main=(app(inv, tip - dd * .37), None), forme=("index", "molle"), vise=(inv[:3, :3] @ dd, None), paume=(inv[:3, :3] @ V(.6, .8, -.3), None), tete=(-.25, 0, -.1)); s.fx.lueur(tip, t, .09 + .16 * doux((t - tp + .12) / .15))
        s.gens(t, [(1, 2.6, 5.5, math.pi), (4, -2.2, 5.0, math.pi)], "neutre", "ciel")
        return dict(eclair=doux((t - tp + .02) / .12))
    def deux_lunes(s, t, k, g=1.):
        s.lune.zero(); s.lune.pose(T(-64 * k + 4, 165, 64) @ R(.1, 0, .1) @ S(19)); s.lune.pose(T(60 * k + 4, 165, 66) @ R(.3, .6, .3) @ S(19 * g))
    def p14(s, t, u):  # oups
        s.debut(t, False); tp = s.plans[13][0]; camera(mix(V(0, -3.5, .85), V(0, -3.2, .85), doux(u)), (0, .6, 1.78), 25); s.deux_lunes(t, rebond((t - tp) / .4))
        e = cle_expr(t, [(0, {**E["peur"], "ry": 1}), (s.L[6] - .1, {**E["gene"], "rx": .0, "joue": 1.5}), (s.L[6] + .45, {**E["gene"], "rx": .8, "joue": 1.5})]); k = doux((t - s.L[6] + .05) / .2)
        s.leo.pose(T(0, 0, 0), e, main=(mix(V(-.34, -.1, .55), V(-.50, -.3, .82), k), mix(V(.34, -.1, .55), V(.50, -.3, .82), k)), forme=("ouverte", "ouverte"), vise=((-.9, -.3, .25), (.9, -.3, .25)), paume=((0, -.3, 1), (0, -.3, 1)), cou=(0, .02, .95 - .03 * k), tete=(0, .13 * k, 0))
        s.gens(t, [(0, -1.55, 1.3, .25), (1, 1.6, 1.3, -.25), (2, -2.4, 2.4, .2), (3, 2.45, 2.4, -.2), (5, -1.0, 3.4, .1), (6, 1.1, 3.4, -.1)], {**E["surpris"], "ry": 1}, "joues")
        return dict(eclair=max(0, 1 - (t - tp) / .3))
    def p15(s, t, u):  # la deuxième lune… tombe
        s.debut(t, False); d = s.plans[14][0]; fin = s.ch["total"]; k = clamp((t - d) / (fin - d)); g = 1 + 5.0 * entree(k); camera(mix(V(.1, -3.3, .8), V(0, -2.6, .9), k), (0, .6, 1.72), 25, roulis=.03 * k, secousse=.015 + .09 * k * k, t=t)
        s.lune.pose(T(-60, 165, 64) @ R(.1, 0, .1) @ S(19)); s.lune.pose(T(mix(64, 8, doux(k)), 160, mix(66, 62, k)) @ R(.3 + k * .6, .6, .3) @ S(19 * g, 19, 19 * g))
        e = cle_expr(t, [(0, {**E["gene"], "rx": .8, "ry": .5}), (d + .45, {**E["surpris"], "rx": .5, "ry": 1}), (d + 1.05, E["panique"])]); q = math.sin(t * 22) * .05; h = doux((t - d - 1.0) / .15)
        s.leo.pose(T(0, 0, .0), e, tete=(-.10, q * .8, .45 * doux((t - d - .1) / .2) * (1 - h)), main=(mix(V(-.50, -.3, .82), V(-.46, -.15, 1.25 + q), h), mix(V(.50, -.3, .82), V(.46, -.15, 1.25 - q), h)), **HAUT2)
        s.gens(t, [(0, -1.55, 1.3, .25), (1, 1.6, 1.3, -.25), (2, -2.4, 2.4, .2), (3, 2.45, 2.4, -.2), (5, -1.0, 3.4, .1), (6, 1.1, 3.4, -.1)], "panique", "haut" if t > d + .7 else "joues")
        return dict(rayons=.5 * k, noir=doux((t - fin + .1) / .08))
