"""Façon 1 (méthode gratuite, 6 prompts) : « Et si tout ce que tu touches se dédoublait ? » — tout se passe dans la chambre."""
from moteur import *
import decors as D
E = EXPR

class Film:
    def __init__(s, ch, l, h, ech):
        scene(l, h, ech, soleil=(.95, 0, -.5)); materiaux(ombre=(.66, .55, .85))
        s.ch = ch; D.chambre(); s.fx = D.Effets()
        s.leo = [Perso() for _ in range(4)]
        s.rev, s.piz = Lot(D.reveil(), 26), Lot(D.pizza(), 22); s.chats = [Lot(D.chat(False), 90), Lot(D.chat(True), 50)]
        L = [x["t"] for x in ch["lignes"]]; m = s.mot
        s.tp = dict(rev=m(1, "deux") + .22, piz=m(2, "deux") + .22, chat=m(3, "deux") + .30, quatre=m(3, "quatre") + .05, cent=m(3, "cent") + .0, nez=m(5, "nez") + .33, gifle=ch["total"] - 1.15)
        s.L = L; fin = ch["total"]
        s.plans = [(0, m(0, "ce") - .05, s.p1), (m(0, "ce") - .05, L[1] - .04, s.p2), (L[1] - .04, L[2] - .05, s.p3), (L[2] - .05, m(2, "Génial") - .08, s.p4),
                   (m(2, "Génial") - .08, L[3] - .05, s.p5), (L[3] - .05, m(3, "Puis") - .1, s.p6), (m(3, "Puis") - .1, m(3, "Puis", 1) - .03, s.p7),
                   (m(3, "Puis", 1) - .03, L[4] - .05, s.p8), (L[4] - .05, L[5] - .03, s.p9), (L[5] - .03, m(5, "ne") - .05, s.p10), (m(5, "ne") - .05, s.tp["nez"] + .10, s.p11),
                   (s.tp["nez"] + .10, fin + 1, s.p12)]
        # le tas de chats : positions tirées une fois pour toutes, de plus en plus haut
        rng = np.random.RandomState(11); s.tas = []
        while len(s.tas) < 120:
            x, y = rng.uniform(-3.2, 3.2), rng.uniform(-3.0, 2.3); k = len(s.tas)
            if math.hypot(x, y + .3) < .75 or (x < -1.35 and y > -.3) and k < 60 or (x > 1.3 and y > 1.5) or (y < -1.5 and abs(x) < 1.1): continue
            z = .04 if k < 46 else .55 if k < 86 else 1.05
            if (x < -1.5 and y > -.2): z = .78 + (.45 if k > 90 else 0)
            if any(abs(z - q[2]) < .3 and math.hypot(x - q[0], y - q[1]) < (.46 if k < 46 else .4) for q in s.tas) and rng.rand() < .97: continue
            s.tas.append((x, y, z, rng.uniform(-.7, .7), rng.rand(), rng.uniform(.9, 1.12)))

    def mot(s, l, w, n=0): return [x for x in s.ch["lignes"][l]["mots"] if x[0] == w][n][1]
    def un(s, lot, M, t=None, t0=None, **k):
        """Objet qui apparaît en « pop » à t0."""
        if t0 is not None:
            if t < t0: return
            M = M @ S(max(.02, elastique((t - t0) / .7)))
        lot.pose(M, **k)
    def debut(s):
        for l in (s.rev, s.piz, *s.chats): l.zero()
    def chat(s, p, lacet=0, t=0, g=0., content=None, t0=None, taille=1.):
        y = .018 * math.sin(t * 5 + g * 20); c = (content if content is not None else (t * .7 + g * 7) % 3 < .9)
        M = T(p) @ R(0, .05 * math.sin(t * 3 + g * 30), lacet) @ S(1 - y, 1 - y, 1 + y) @ S(taille)
        s.un(s.chats[1 if c else 0], M, t, t0)
    def doublons(s, piz=True):
        """Ce qui a déjà été dédoublé reste à sa place."""
        for dx in (-.24, .24): s.rev.pose(T(D.CHEVET + V(dx, 0, 0)))
    def vrac(s, t, t0, couloir=(1.15, .1, -2.6)):
        """couloir = (demi-largeur, hauteur max des chats, y min) gardé libre devant Léo pour la caméra."""
        w, zm, ym = couloir
        for i, (x, y, z, lc, g, k) in enumerate(s.tas):
            if y < .45 and abs(x) < w and (z > zm or y < ym): continue
            if y < -1.6 and z > .1: continue
            a = t0 + .9 * (i / len(s.tas)) ** .55
            if t > a: s.chat((x, y, z + 1.1 * max(0, 1 - (t - a) / .25) ** 2), lc, t, g, None, a, k)
        rng = np.random.RandomState(5)
        for i in range(16):
            x, y = rng.uniform(-3, 3), rng.uniform(-2.2, 2.2); a = t0 + .2 + i * .04
            if math.hypot(x, y) < .9 or (y < .4 and abs(x) < w): continue
            M = T(x, y, .62 + .5 * rng.rand()) @ R(rng.uniform(-.5, .5), rng.uniform(-.5, .5), rng.uniform(-1, 1))
            s.un(s.rev if i % 2 else s.piz, M @ S(1.15), t, a)

    # ---------------------------------------------------------------- plans
    def p1(s, t, u):  # il découvre son doigt qui brille
        s.debut(); s.rev.pose(T(D.CHEVET)); s.piz.pose(T(D.BUREAU + V(-.62, -.2, 0))); s.chat((1.15, .1, .04), -.3, t, .4)
        camera(mix(V(.9, -5.9, 2.2), V(.45, -4.3, 1.75), doux(u)), (.1, .2, 1.35), 31)
        k = rebond(u / .45); r = .03 * math.sin(t * 6)
        s.leo[0].pose(T(0, -.3, .04), cligne(cle_expr(t, [(0, E["neutre"]), (.35, {**E["surpris"], "rx": 1, "ry": .3})]), t), tete=(-.02, .06 * k, .28 * k), tors=.15 * k,
                      main=(V(-.3, -.1, .5 + r), cle(u, [(0, (.34, -.1, .5)), (.4, (.44, -.34, 1.12))], sortie)), forme=("ouverte", "index"), vise=(None, mix(V(0, 0, -1), V(-.12, -.15, 1), k)), paume=(None, (.3, -1, .1)), cou=(0, .02, .95 + r * .5))
        if t > .3: s.fx.lueur((.44 - .06, -.3 - .42, 1.47), t, .17 * sortie((t - .3) / .2)); s.fx.pop((.38, -.72, 1.45), t, .3, .35)
    def p2(s, t, u):  # gros plan
        s.debut(); camera(mix(V(.15, -2.75, 1.55), V(.05, -2.35, 1.5), doux(u)), (.1, 0, 1.46), 38)
        puls = math.exp(-((t - s.mot(0, "dédoublait") - .15) / .18) ** 2); w = .03 * math.sin(t * 7)
        e = cle_expr(t, [(0, {**E["surpris"], "rx": .9, "louche": .5, "ry": -.2}), (s.mot(0, "dédoublait"), {**E["content"], "rx": .5, "sd": .5})])
        s.leo[0].pose(T(0, -.3, .04), e, tete=(0, .07 + w * .5, .1), main=(None, (.36 + w, -.62, 1.10 + .02 * puls)), forme=("molle", "index"), vise=(None, (-.12, -.05, 1)), paume=(None, (.35, -1, .1)))
        s.fx.lueur((.30 + w, -.99, 1.50 + .02 * puls), t, .12 + .10 * puls); s.fx.pop((.30, -.99, 1.5), t, s.mot(0, "dédoublait") + .05, .28)
        return dict(eclair=.18 * puls)
    def p3(s, t, u):  # le réveil
        s.debut(); tp = s.tp["rev"]; d = s.L[1]; tape = s.mot(1, "réveil") + .2; C = D.CHEVET
        camera(mix(V(.35, -1.15, 1.75), V(.1, -.55, 1.62), doux(u)), (-.42, 2.2, 1.18), 34, secousse=.03 * (t > tp) + .012, t=t)
        sonne = lambda g, f=1.: T(0, 0, .05 * abs(math.sin(t * 38 + g)) * f) @ R(0, .13 * math.sin(t * 60 + g) * f)
        s.piz.pose(T(D.BUREAU + V(-.62, -.2, 0)))
        calme = tape + .05 < t < tp
        if t < tp: s.rev.pose(T(C) @ (sonne(0) if not calme else S(1.06, 1.06, .9)) @ S(1.35))
        else:
            o = .27 * rebond((t - tp) / .3)
            for c in (-1, 1): s.rev.pose(T(C + V(c * o, 0, 0)) @ sonne(c * 2, 1.3) @ S(1.35 * elastique((t - tp) / .6 + .12)))
        M = T(.42, 2.15, .0) @ R(0, 0, -.95); inv = np.linalg.inv(M)
        haut = app(inv, C + V(.1, -.1, .95)); bas = app(inv, C + V(.06, -.06, .62)); h1 = cle(t, [(d, haut), (d + .12, haut), (tape, bas), (tp, bas), (tp + .2, bas + V(0, .22, .45))], entree if t < tape else sortie)
        e = cle_expr(t, [(0, {**E["fache"], "oeil": .5, "ry": -.6}), (tape, {**E["fier"], "ry": -.5}), (tp, {**E["surpris"], "ry": -.7})])
        s.leo[0].pose(M, e, main=(None, h1), forme=("molle", "ouverte"), vise=(None, norme(app(inv, C + V(-.1, 0, .5)) - haut)), paume=(None, (0, -.3, -1)), tete=(.1 - .22 * (t > tp) * sortie((t - tp) / .2), .05, -.15), cou=(0, -.07 + .14 * sortie((t - tp) / .2) * (t > tp), .94))
        s.fx.pop(C + V(0, -.1, .25), t, tp, 1.0); s.fx.poussiere(C + V(0, 0, 0), t, tp, 8, .5, 1)
        return dict(eclair=.25 * max(0, 1 - abs(t - tp) / .08))
    def p4(s, t, u):  # la pizza
        s.debut(); s.doublons(); tp = s.tp["piz"]; P = D.BUREAU + V(-.62, -.2, 0); touche = s.mot(2, "pizza") + .25
        camera(mix(V(2.15, -1.9, 2.05), V(2.1, -1.35, 1.95), doux(u)), (1.62, 1.95, 1.2), 33, secousse=.02 * (t > tp) * max(0, 1 - (t - tp) / .5), t=t)
        M = T(.80, 1.95, 0) @ R(0, 0, 1.0); inv = np.linalg.inv(M); h0 = app(inv, P + V(-.40, -.12, .24))
        m = cle(t, [(s.L[2], (-.35, -.2, .7)), (touche, h0), (tp, h0), (tp + .25, h0 + V(-.05, .1, .4))])
        e = cle_expr(t, [(0, {**E["curieux"], "ry": -.7}), (tp, E["surpris"]), (tp + .45, E["content"])])
        s.leo[0].pose(M, e, main=(m, None), forme=("index", "molle"), vise=(norme(app(inv, P + V(0, 0, .02)) - h0), None), paume=((0, .2, -1), None), tete=(.16 - .2 * (t > tp) * sortie((t - tp) / .2), 0, .12), cou=(0, -.10, .93))
        ec = max(0, 1 - abs(t - touche) / .12); s.piz.pose(T(P) @ S(1 + .08 * ec, 1 + .08 * ec, 1 - .3 * ec))
        if t < tp: s.fx.lueur(app(M, h0 + norme(app(inv, P + V(0, 0, .02)) - h0) * .36), t, .11)
        else:
            k = (t - tp) / .55; z = 4 * .75 * k * (1 - k) if k < 1 else .0
            s.piz.pose(T(P + V(.76 * min(k, 1), -.10 * min(k, 1), .01 + max(0, z))) @ R(2 * math.pi * min(1, k)) @ R(0, 0, .6) @ S(elastique(k * .8 + .15)))
        s.fx.pop(P + V(0, 0, .15), t, tp, .95)
        return dict(eclair=.22 * max(0, 1 - abs(t - tp) / .08))
    def p5(s, t, u):  # génial !
        s.debut(); s.doublons(); camera(mix(V(.35, -3.0, 1.25), V(.3, -2.7, 1.3), sortie(u)), (.1, 0, 1.32), 33, roulis=.05 * math.sin(t * 9))
        b = abs(math.sin((t - s.L[2]) * 11)) * .10
        for c in (-1, 1): s.piz.pose(T(c * .62 + 0, -.42, 1.17 + b) @ R(.55, c * -.12) @ R(0, 0, t * 3 * c) @ S(.95))
        s.leo[0].pose(T(0, 0, b + .04), cle_expr(t, [(0, E["content"]), (s.mot(2, "Génial") + .25, E["rire"])]), main=((-.58, -.34, 1.08), (.58, -.34, 1.08)), forme=("ouverte", "ouverte"), vise=((-.2, -.25, 1), (.2, -.25, 1)), paume=((0, 1, 0), (0, 1, 0)),
                      tete=(-.08, .12 * math.sin(t * 9), 0), pied=((-.15, 0, .08 - b * .0), (.15, 0, .08)), pas=(-.3 * b * 6, -.3 * b * 6), coude=((-1, .2, -.4), (1, .2, -.4)))
        return dict(rayons=.55)
    def accroupi(s, M, e, main, tete=(0, 0, 0), penche=0.):
        s.leo[0].pose(M, e, bassin=(0, .05, .27), cou=(0, -.10 - penche, .72), pied=((-.17, -.06, .08), (.17, -.06, .08)), main=main, forme=("molle", "ouverte"), paume=(None, (0, -.1, -1)), vise=(None, (.35, -.8, -.25)), tete=tete)
    def p6(s, t, u):  # il caresse le chat
        s.debut(); s.doublons(); tp = s.tp["chat"]
        camera(mix(V(.1, -3.9, 1.2), V(.15, -3.3, 1.05), doux(u)), (.18, -.3, .72), 36)
        A, M = V(.42, -.62, .04), T(-.42, -.35, .04) @ R(0, 0, .75); inv = np.linalg.inv(M); k = math.sin(t * 9)
        fin = s.mot(3, "chat") + .35; top = A + V(-.02 + .07 * k, -.02, .90 + .015 * math.cos(t * 9))
        m = cle(t, [(s.L[3], (.3, -.3, .9)), (s.mot(3, "caresses"), app(inv, top)), (tp, app(inv, top)), (tp + .3, app(inv, top + V(-.3, 0, .25)))])
        if s.mot(3, "caresses") < t < tp: m = app(inv, top)
        s.accroupi(M, cle_expr(t, [(0, E["doux"]), (tp, {**E["surpris"], "rx": .6, "ry": -.4}), (s.mot(3, "chats") + .3, {**E["content"], "rx": .5, "ry": -.3})]), (None, m), (.12, .06, .05), .05)
        ec = .03 * k if t < tp else 0
        s.chat(A, -.1, t, .1, t < tp or t > s.mot(3, "chats") + .3, None, 1.12)
        if t >= tp: s.chat(A + V(.72 * rebond((t - tp) / .35), .03, .45 * max(0, math.sin(min(1, (t - tp) / .35) * math.pi))), -.25, t, .35, t > s.mot(3, "chats") + .3, tp, 1.12)
        s.fx.pop(A + V(.35, -.1, .5), t, tp, 1.0); return dict(eclair=.2 * max(0, 1 - abs(t - tp) / .08))
    def p7(s, t, u):  # puis quatre
        s.debut(); s.doublons(); tp = s.tp["quatre"]
        camera(mix(V(.2, -4.2, 1.35), V(.2, -4.5, 1.45), doux(u)), (.2, -.2, .85), 33)
        for i, (x, y) in enumerate(((.42, -.62), (1.14, -.59))): s.chat((x, y, .04), -.15, t, .1 + .25 * i, False, None, 1.12)
        for i, (x, y) in enumerate(((.05, -1.25), (.80, -1.28))): s.chat((x, y, .04), -.05, t, .6 + .2 * i, False, tp + .06 * i, 1.12)
        m = (.5, -.35, 1.0)
        s.leo[0].pose(T(-.42, -.3, .04) @ R(0, 0, .5), cle_expr(t, [(0, {**E["content"], "rx": .5}), (tp, {**E["gene"], "rx": .6, "ry": -.4})]), bassin=(0, .05, mix(.30, .46, doux((t - tp) / .3))), main=((-.4, -.2, .8), (.38, -.25, .95)), forme=("ouverte", "ouverte"), vise=((-.3, -.3, .8), (.3, -.3, .8)), paume=((0, -1, 0), (0, -1, 0)), tete=(.1, -.06, .05))
        s.fx.pop((.45, -1.3, .5), t, tp, 1.1)
    def p8(s, t, u):  # puis cent !
        s.debut(); s.doublons(); tp = s.tp["cent"] - .12
        camera(mix(V(.2, -5.2, 2.0), V(.1, -6.0, 2.5), sortie(u)), (0, 0, 1.15), 30, secousse=.05 * (t > tp), t=t)
        s.vrac(t, tp)
        for i, (x, y) in enumerate(((.42, -.62), (1.14, -.59), (.05, -1.25), (.80, -1.28))): s.chat((x, y, .04), -.1, t, .1 + .25 * i, False, None, 1.12)
        a = math.sin(t * 20) * .08
        s.leo[0].pose(T(-.1, .15, .04), cle_expr(t, [(0, E["gene"]), (tp, E["peur"]), (tp + .45, E["panique"])]), main=((-.5, -.1, 1.25 + a), (.5, -.1, 1.25 - a)), forme=("ouverte", "ouverte"), vise=((-.3, 0, 1), (.3, 0, 1)), paume=((0, -1, 0), (0, -1, 0)), tete=(-.05, a, 0))
        for i in range(5): x, y, z = s.tas[i * 7 + 2][:3]; s.fx.pop((x, y, z + .4), t, tp + .09 * i, .9)
        return dict(eclair=.3 * max(0, 1 - abs(t - tp) / .09))
    def p9(s, t, u):  # la chambre déborde
        s.debut(); s.doublons(); q = math.sin(t * 13)
        camera(mix(V(-.9, -3.7, 2.5), V(-.5, -3.1, 2.2), doux(u)), (0, .1, 1.35), 30, roulis=-.06, secousse=.045, t=t)
        s.vrac(t, -9, (1.3, .1, -1.9))
        for i in range(15):  # une marée autour de lui
            a = i * 2.4; r = .62 + .05 * i; s.chat((r * math.cos(a), .15 + r * math.sin(a) * .8 - .15, (.20 if math.sin(a) < .15 else .85) + .10 * math.sin(t * 6 + i)), a * .1 - .3, t, i * .13, i % 4 == 0)
        s.chat((-.02, .22, 2.28 + .03 * q), .2, t, .3, False, None, .8)
        s.piz.pose(T(.75, -.35, 1.5 + .05 * q) @ R(.5, .3, t)); s.rev.pose(T(-.85, -.2, 1.35) @ R(0, .3 + .1 * math.sin(t * 50), .3) @ S(1.2))
        s.leo[0].pose(T(0, .1, .25 + .04 * q), E["panique"], main=((-.55, -.15, 1.3 + .12 * q), (.55, -.15, 1.3 - .12 * q)), forme=("ouverte", "ouverte"), vise=((-.3, 0, 1), (.3, 0, 1)), paume=((0, -1, 0), (0, -1, 0)), tete=(-.1, .1 * q, .15 * math.sin(t * 7)))
        return dict(rayons=.35)
    def entoure(s, t, z=0., recul=0.):
        for x, y, zz, lc, g, k in ((-1.25, .25, .55, .3, .1, 1), (1.28, .3, .6, -.3, .5, 1), (-.62, .75, 1.05, .1, .8, 1), (.6, .8, 1.1, -.1, .3, 1), (0, .95, 1.3, 0, .6, 1), (-1.55, .5, .95, .3, .9, 1), (1.6, .55, .95, -.3, .2, 1), (-1.15, 1.1, 1.35, .2, .45, 1), (1.2, 1.15, 1.35, -.2, .7, 1)):
            s.chat((x * (1 + .35 * recul), y + recul, zz + z), lc, t, g, (t * .5 + g * 7) % 3 < .6, None, k)
    def p10(s, t, u):  # surtout…
        s.debut(); s.vrac(t, -9, (2.2, -1, 9)); s.entoure(t); camera(mix(V(.1, -3.2, 1.62), V(.05, -2.5, 1.55), doux(u)), (0, 0, 1.47), 38)
        e = cle_expr(t, [(0, {**E["gene"], "rx": .7}), (s.L[5] + .38, {**E["gene"], "rx": -.7}), (s.L[5] + .75, {**E["neutre"], "louche": 1.1, "ry": -.9, "sy": .5, "si": -.3})])
        gr = .05 * math.sin(t * 40) * (t > s.L[5] + .75)
        s.leo[0].pose(T(0, 0, .04), e, tete=(0, gr * .6, .02 * math.sin(t * 5)), main=((-.25, -.3, .7), (.25, -.3, .7)))
    def p11(s, t, u):  # ne te gratte pas le nez
        s.debut(); s.vrac(t, -9, (2.2, -1, 9)); s.entoure(t); tp = s.tp["nez"]; camera(mix(V(-.1, -2.45, 1.52), V(-.02, -1.75, 1.45), doux(u)), (0, 0, 1.43), 38, secousse=.006 * u, t=t)
        tr = .012 * math.sin(t * 34) * (1 - u); loin, pres = V(.50, -.74, .72), V(.160, -.635, .935)
        m = cle(t, [(s.mot(5, "ne") - .05, loin), (s.mot(5, "pas"), mix(loin, pres, .62)), (s.mot(5, "nez") + .05, mix(loin, pres, .72)), (tp, pres)], doux) + V(tr, 0, tr)
        e = {**E["peur"], "louche": 1.15 * doux(u * 2), "ry": -.55, "iris": .7, "bo": .25, "bw": .2}
        s.leo[0].pose(T(0, 0, .04), e, tete=(-.03 * u, tr, 0), main=(None, m), forme=("molle", "index"), vise=(None, (-.42, .16, .85)), paume=(None, (.5, -1, .1)))
        H = s.leo[0].M_tete
        for i, (x, v) in enumerate(((-.30, .0), (.33, .45))):
            k = (u * 1.3 + v) % 1; s.fx.goutte(H @ T(x, -.40 - .02 * k, .24 - .25 * k) @ R(.2), .035)
        s.fx.lueur(app(s.leo[0].pose and T(0, 0, .04), m + norme(V(-.42, .16, .85)) * .36), t, .09)
        return dict(eclair=1. * doux((t - tp) / .1))
    def p12(s, t, u):  # trop tard
        s.debut(); s.vrac(t, -9, (2.3, .1, -2.3)); tp = s.tp["nez"] + .10; g = s.tp["gifle"]; fin = s.ch["total"]
        rec = doux((t - g + .05) / .25); camera(mix(mix(V(0, -3.5, 1.55), V(0, -3.15, 1.5), doux((t - tp) / 2)), V(0, -4.9, 1.7), rec), (0, 0, 1.28), 35, secousse=.05 * max(0, 1 - abs(t - g) / .25), t=t)
        s.entoure(t, .1, 1.1); reg = tp + .95; sal = reg + .75; o = .56 * rebond((t - tp) / .35)
        for c in (0, 1):
            sg = (-1, 1)[c]
            e = cle_expr(t, [(0, {**E["blase"], "louche": .0}), (reg, {**E["surpris"], "rx": -sg * 1.}), (sal, {**(E["content"] if c else E["blase"]), "rx": -sg * .6}), (g - .22, {**E["blase"], "oeil": 0., "arc": -1} if c == 0 else {**E["peur"], "rx": -1}), (g + .05, E["panique"])])
            tour_ = sg * -.55 * doux((t - reg) / .18) * (1 - doux((t - g) / .15)); main = [None, None]; forme = ["molle", "molle"]; vise = [None, None]; pau = [None, None]
            if c == 1 and sal < t < g: main[0] = (-.42, -.28, 1.05 + .0); vise[0] = (.35 * math.sin(t * 16), -.1, 1); pau[0] = (0, -1, 0); forme[0] = "ouverte"
            if c == 0 and t > g - .3: k = doux((t - g + .3) / .3); main[0] = mix(V(-.35, -.3, .7), V(-.14, -.60, 1.22), k); vise[0] = (.3, .15, 1); pau[0] = (0, 1, .1); forme[0] = "ouverte"
            if t > g + .02: main = [(-.4, -.3, 1.1), (.4, -.3, 1.1)]; vise = [(-.2, 0, 1), (.2, 0, 1)]; pau = [(0, -1, 0)] * 2; forme = ["ouverte"] * 2
            s.leo[c].pose(T(sg * o, 0, .04), cligne(e, t, c) if t < g - .3 else e, tete=(.03, 0, tour_), main=main, forme=forme, vise=vise, paume=pau, ecrase=elastique((t - tp) / .6 + .15))
        if t > g:
            k = elastique((t - g) / .6 + .1)
            for c, x in ((2, -1.62), (3, 1.62)):
                s.leo[c].pose(T(mix(np.sign(x) * .6, x, rebond((t - g) / .35)), .05, .04), E["panique"], main=((-.4, -.3, 1.1), (.4, -.3, 1.1)), forme=("ouverte", "ouverte"), vise=((-.2, 0, 1), (.2, 0, 1)), paume=((0, -1, 0), (0, -1, 0)), ecrase=k)
        s.fx.pop((0, -.5, 1.4), t, tp - .05, 1.6); s.fx.pop((-1.1, -.5, 1.3), t, g, 1.3); s.fx.pop((1.1, -.5, 1.3), t, g, 1.3)
        return dict(eclair=max(0, 1 - (t - tp) / .22, .6 * (1 - abs(t - g) / .09)), noir=doux((t - fin + .12) / .1))
