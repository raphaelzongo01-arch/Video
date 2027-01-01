"""Petit moteur « cartoon 3D » au-dessus de Blender (bpy) : géométrie en numpy, ombrage en aplats + contour,
personnages articulés (bras/jambes en IK extensible) et visages dessinés par aplats sur la tête."""
import math
import bpy
import numpy as np
from mathutils import Matrix, Vector

V = lambda *a: np.array(a, dtype=float)
ENCRE = (.055, .03, .09)


def hexa(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)


# ------------------------------------------------------------------ courbes de temps
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def doux(x): x = clamp(x); return x * x * (3 - 2 * x)
def sortie(x): x = clamp(x); return 1 - (1 - x) ** 3
def entree(x): x = clamp(x); return x ** 3
def rebond(x, k=1.9): x = clamp(x); return 1 + (k + 1) * (x - 1) ** 3 + k * (x - 1) ** 2
def elastique(x):
    if x <= 0: return 0.
    if x >= 1: return 1.
    return 1 + 2 ** (-9 * x) * math.sin((x * 9 - .75) * 2 * math.pi / 3)
def mix(a, b, u): return a + (b - a) * u
def cle(t, pts, e=doux):
    """Interpolation entre images clés [(t, valeur)], valeurs scalaires ou vecteurs."""
    if t <= pts[0][0]: return np.asarray(pts[0][1], float) if np.ndim(pts[0][1]) else pts[0][1]
    for (a, x), (b, y) in zip(pts, pts[1:]):
        if t <= b:
            return np.asarray(x, float) + (np.asarray(y, float) - np.asarray(x, float)) * e((t - a) / max(1e-6, b - a))
    return np.asarray(pts[-1][1], float) if np.ndim(pts[-1][1]) else pts[-1][1]


# ------------------------------------------------------------------ matrices
def T(x, y=0, z=0):
    if np.ndim(x): x, y, z = x
    m = np.eye(4); m[:3, 3] = (x, y, z); return m
def S(x, y=None, z=None):
    if y is None: y = z = x
    return np.diag([x, y, z, 1.])
def R(rx=0, ry=0, rz=0):
    cx, sx, cy, sy, cz, sz = math.cos(rx), math.sin(rx), math.cos(ry), math.sin(ry), math.cos(rz), math.sin(rz)
    X = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]); Y = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    Z = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    m = np.eye(4); m[:3, :3] = Z @ Y @ X; return m
def norme(v): n = np.linalg.norm(v); return v / n if n > 1e-9 else V(0, 0, 1)
def base(z, ref):
    """Repère dont l'axe Z = z et l'axe Y au plus près de ref."""
    z = norme(z); y = ref - z * np.dot(ref, z)
    if np.linalg.norm(y) < 1e-4: y = V(1, 0, 0) - z * z[0]
    y = norme(y); x = np.cross(y, z); m = np.eye(4)
    m[:3, 0], m[:3, 1], m[:3, 2] = x, y, z; return m
def app(M, p): return M[:3, :3] @ np.asarray(p, float) + M[:3, 3]


# ------------------------------------------------------------------ primitives -> (sommets, faces)
def sphere(r=1., nu=24, nv=14, decal=0.):
    v = [(0, 0, r)]
    for j in range(1, nv):
        a = math.pi * j / nv
        for i in range(nu):
            b = 2 * math.pi * (i + decal) / nu
            v.append((r * math.sin(a) * math.cos(b), r * math.sin(a) * math.sin(b), r * math.cos(a)))
    v.append((0, 0, -r)); f = []
    for i in range(nu):
        k = (i + 1) % nu
        f.append((0, 1 + i, 1 + k))
        for j in range(nv - 2):
            a = 1 + j * nu; f.append((a + i, a + nu + i, a + nu + k, a + k))
        a = 1 + (nv - 2) * nu; f.append((a + i, len(v) - 1, a + k))
    return np.array(v, float), f
def rbox(sx, sy, sz, r=.03, n=2):
    """Boîte aux arêtes arrondies, centrée."""
    r = min(r, sx / 2.001, sy / 2.001, sz / 2.001)
    v, f = sphere(1, 8 if n > 1 else 4, 6 if n > 1 else 4, .5)
    nv = 6 if n > 1 else 4
    h = V(sx, sy, sz) / 2 - r
    if nv % 2 == 0:  # l'anneau de l'équateur serait ambigu : on l'écarte vers le haut/bas
        nv += 1; v, f = sphere(1, 8 if n > 1 else 4, nv, .5)
    return v * r + np.sign(np.where(abs(v) < 1e-9, 0, v)) * h, f
def tour(profil, nu=24, ferme=True):
    """Surface de révolution, profil [(rayon, z)] de bas en haut."""
    v, f = [], []
    for r, z in profil:
        for i in range(nu):
            b = 2 * math.pi * i / nu; v.append((r * math.cos(b), r * math.sin(b), z))
    for j in range(len(profil) - 1):
        for i in range(nu):
            k = (i + 1) % nu; f.append((j * nu + i, j * nu + k, (j + 1) * nu + k, (j + 1) * nu + i))
    if ferme:
        f.append(tuple(range(nu))[::-1]); f.append(tuple((len(profil) - 1) * nu + i for i in range(nu)))
    return np.array(v, float), f
def tube(pts, rays, nu=10):
    """Tube le long d'une courbe, bouts arrondis."""
    pts = np.array(pts, float); n = len(pts); rays = np.broadcast_to(rays, n).astype(float); v, f = [], []
    d = np.gradient(pts, axis=0); ref = V(0.123, 1, .05)
    P, Q, D = [], [], []
    for a, sgn in ((60, -1), (30, -1)): P.append(pts[0] + norme(d[0]) * sgn * rays[0] * math.sin(math.radians(a))); Q.append(rays[0] * math.cos(math.radians(a))); D.append(d[0])
    for p, r, dd in zip(pts, rays, d): P.append(p); Q.append(r); D.append(dd)
    for a in (30, 60): P.append(pts[-1] + norme(d[-1]) * rays[-1] * math.sin(math.radians(a))); Q.append(rays[-1] * math.cos(math.radians(a))); D.append(d[-1])
    for p, r, dd in zip(P, Q, D):
        b = base(dd, ref)
        for i in range(nu):
            a = 2 * math.pi * i / nu; v.append(p + r * (b[:3, 0] * math.cos(a) + b[:3, 1] * math.sin(a)))
    for j in range(len(P) - 1):
        for i in range(nu):
            k = (i + 1) % nu; f.append((j * nu + i, j * nu + k, (j + 1) * nu + k, (j + 1) * nu + i))
    f.append(tuple(range(nu))[::-1]); f.append(tuple((len(P) - 1) * nu + i for i in range(nu)))
    return np.array(v), f
def tore(R0, r, nu=36, nv=10, arc=1.):
    v, f = [], []; n = nu if arc >= 1 else nu + 1
    for i in range(n):
        a = 2 * math.pi * arc * i / nu
        for j in range(nv):
            b = 2 * math.pi * j / nv; v.append(((R0 + r * math.cos(b)) * math.cos(a), (R0 + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    for i in range(nu):
        k = (i + 1) % n
        for j in range(nv):
            l = (j + 1) % nv; f.append((i * nv + j, k * nv + j, k * nv + l, i * nv + l))
    return np.array(v, float), f
def plaque(pts, ep):
    """Polygone convexe (x,z) extrudé selon y de -ep/2 à ep/2 (face avant vers -y)."""
    n = len(pts); v = [(x, -ep / 2, z) for x, z in pts] + [(x, ep / 2, z) for x, z in pts]
    f = [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, n + i, n + (i + 1) % n, (i + 1) % n) for i in range(n)]
    return np.array(v, float), f
def etoile(n=5, a=1., b=.45, rot=math.pi / 2):
    return [((a if i % 2 == 0 else b) * math.cos(rot + math.pi * i / n), (a if i % 2 == 0 else b) * math.sin(rot + math.pi * i / n)) for i in range(2 * n)]


# ------------------------------------------------------------------ matériaux
MAT = {}
def materiaux(ombre=(.62, .5, .78), seuil=.32, liseré=.0, brume=None, encre=1.):
    """ombre : teinte multipliée dans l'ombre ; brume : (couleur, début, fin) ou None."""
    def neuf(nom):
        m = bpy.data.materials.new(nom); m.use_nodes = True; m.node_tree.nodes.clear(); return m, m.node_tree.nodes, m.node_tree.links
    def math_(n, l, op, a, b=0.):
        x = n.new("ShaderNodeMath"); x.operation = op
        for s, k in ((a, 0), (b, 1)):
            if isinstance(s, (int, float)): x.inputs[k].default_value = s
            else: l.new(s, x.inputs[k])
        return x.outputs[0]
    def melange(n, l, fac, a, b, mode="MIX"):
        x = n.new("ShaderNodeMixRGB"); x.blend_type = mode
        for s, k in ((fac, 0), (a, 1), (b, 2)):
            if isinstance(s, (int, float)): x.inputs[k].default_value = s
            elif isinstance(s, tuple): x.inputs[k].default_value = (*s, 1)
            else: l.new(s, x.inputs[k])
        return x.outputs[0]
    def brumer(n, l, col, alpha):
        if not brume: return col
        c, d0, d1 = brume; cd = n.new("ShaderNodeCameraData")
        f = math_(n, l, "DIVIDE", math_(n, l, "SUBTRACT", cd.outputs["View Distance"], d0), d1 - d0)
        f = math_(n, l, "MINIMUM", math_(n, l, "MAXIMUM", f, 0.), .85)
        f = math_(n, l, "MULTIPLY", f, math_(n, l, "LESS_THAN", alpha, 1.5))
        return melange(n, l, f, col, c)
    for nom, transp in (("toon", 0), ("sol", .42)):
        m, n, l = neuf(nom)
        at = n.new("ShaderNodeAttribute"); at.attribute_name = "Col"; oi = n.new("ShaderNodeObjectInfo")
        col = melange(n, l, 1., at.outputs["Color"], oi.outputs["Color"], "MULTIPLY"); al = at.outputs["Alpha"]
        df = n.new("ShaderNodeBsdfDiffuse"); df.inputs[0].default_value = (1, 1, 1, 1)
        s2 = n.new("ShaderNodeShaderToRGB"); l.new(df.outputs[0], s2.inputs[0])
        bw = n.new("ShaderNodeRGBToBW"); l.new(s2.outputs[0], bw.inputs[0])
        lum = math_(n, l, "MINIMUM", math_(n, l, "MAXIMUM", math_(n, l, "MULTIPLY", math_(n, l, "SUBTRACT", bw.outputs[0], seuil), 22.), 0.), 1.)
        lit = math_(n, l, "MAXIMUM", lum, math_(n, l, "GREATER_THAN", al, .5))
        res = melange(n, l, lit, melange(n, l, 1., col, tuple(ombre), "MULTIPLY"), col)
        if liseré:
            lw = n.new("ShaderNodeLayerWeight"); lw.inputs[0].default_value = .5
            b = math_(n, l, "MULTIPLY", math_(n, l, "GREATER_THAN", lw.outputs["Facing"], .72), math_(n, l, "LESS_THAN", al, .5))
            res = melange(n, l, math_(n, l, "MULTIPLY", b, liseré), res, (1, .75, .95), "SCREEN")
        res = brumer(n, l, res, al)
        em = n.new("ShaderNodeEmission"); l.new(res, em.inputs[0]); o = n.new("ShaderNodeOutputMaterial"); sh = em.outputs[0]
        if transp:
            tr = n.new("ShaderNodeBsdfTransparent"); mx = n.new("ShaderNodeMixShader"); mx.inputs[0].default_value = transp
            l.new(em.outputs[0], mx.inputs[1]); l.new(tr.outputs[0], mx.inputs[2]); sh = mx.outputs[0]; m.surface_render_method = "BLENDED"
        l.new(sh, o.inputs[0]); MAT[nom] = m
    m, n, l = neuf("encre")
    at = n.new("ShaderNodeAttribute"); at.attribute_name = "Col"
    em = n.new("ShaderNodeEmission"); l.new(brumer(n, l, at.outputs["Color"], at.outputs["Alpha"]), em.inputs[0])
    o = n.new("ShaderNodeOutputMaterial"); l.new(em.outputs[0], o.inputs[0]); m.use_backface_culling = True; m.use_backface_culling_shadow = True; MAT["encre"] = m


# ------------------------------------------------------------------ assemblage de maillages
class Forme:
    """Accumule des primitives colorées, puis crée un seul maillage Blender (avec sa coque de contour)."""
    def __init__(s): s.v, s.f, s.c, s.m, s.l, s.n = [], [], [], [], [], 0

    def add(s, prim, col, M=None, trait=.012, lisse=True, brut=0, couls=None):
        """brut : 0 = ombré, 1 = aplat sans ombre, 2 = aplat sans ombre ni brume. couls : couleur par face."""
        v, f = prim; v = np.asarray(v, float)
        if M is not None:
            v = v @ M[:3, :3].T + M[:3, 3]
            if np.linalg.det(M[:3, :3]) < 0: f = [q[::-1] for q in f]
        if isinstance(col, str): col = hexa(col)
        s._pose(v, f, [(*(hexa(c) if isinstance(c, str) else c), brut) for c in couls] if couls else [(*col, brut)] * len(f), 0, lisse)
        if trait:
            nrm = np.zeros_like(v)
            for q in f:
                k = np.cross(v[q[1]] - v[q[0]], v[q[2]] - v[q[0]])
                if len(q) > 4: k = k / (np.linalg.norm(k) + 1e-12) * .01
                for i in q: nrm[i] += k
            nrm /= np.linalg.norm(nrm, axis=1, keepdims=True) + 1e-12
            s._pose(v + nrm * trait, [q[::-1] for q in f], [(*ENCRE, 1)] * len(f), 1, True)
        return s

    def _pose(s, v, f, c, m, l):
        s.v.append(v); s.f += [tuple(i + s.n for i in q) for q in f]; s.c += c; s.m += [m] * len(f); s.l += [l] * len(f); s.n += len(v)

    def maille(s, nom="f", mat="toon"):
        me = bpy.data.meshes.new(nom); me.from_pydata(np.concatenate(s.v).tolist(), [], s.f)
        me.materials.append(MAT[mat]); me.materials.append(MAT["encre"])
        me.polygons.foreach_set("material_index", s.m); me.polygons.foreach_set("use_smooth", s.l)
        a = me.color_attributes.new("Col", "FLOAT_COLOR", "CORNER")
        nb = np.array([len(q) for q in s.f]); a.data.foreach_set("color", np.repeat(np.array(s.c, np.float32), nb, axis=0).ravel())
        me.update(); return me

    def objet(s, nom="f", mat="toon"): return objet(s.maille(nom, mat), nom)


DYN = []  # objets cachés au début de chaque image, montrés par les plans qui s'en servent
def objet(me, nom="o", fixe=False):
    o = bpy.data.objects.new(nom, me); bpy.context.scene.collection.objects.link(o); o.rotation_mode = "QUATERNION"
    if not fixe: DYN.append(o)
    return o
def place(o, M, vis=True, teinte=None):
    o.matrix_world = Matrix(M.tolist()); montre(o, vis)
    if teinte is not None: o.color = (*teinte, 1)
def montre(o, vis=True):
    if o.hide_render == vis: o.hide_render = not vis
def tout_cacher():
    for o in DYN: montre(o, False)
class Lot:
    """Réserve d'instances d'un même maillage."""
    def __init__(s, me, n): s.o = [objet(me) for _ in range(n)]; s.i = 0
    def zero(s): s.i = 0
    def pose(s, M, teinte=None):
        if s.i < len(s.o): place(s.o[s.i], M, True, teinte); s.i += 1


# ------------------------------------------------------------------ visage
NC, NL = 20, 8
class Visage:
    """Yeux, sourcils, bouche… : bandes (x0..x1, ybas(x)..yhaut(x)) plaquées sur l'ellipsoïde de la tête."""
    PIECES = ["joueG", "joueD"] + [p + c for c in "GD" for p in ("cerne", "blanc", "iris0", "iris", "pupille", "eclat", "eclat2", "cil")] + \
             ["levre", "gueule", "dents", "langue", "sourcilG", "sourcilD"]

    def __init__(s, rayons, iris, sourcil, peau_joue="#f08a7a", lat_yeux=.02, taille=1.):
        s.r = np.array(rayons); s.ty = taille; s.ly = lat_yeux
        cols = dict(cerne=ENCRE, blanc="#ffffff", iris0=tuple(x * .35 for x in hexa(iris)), iris=iris, pupille=ENCRE, eclat="#ffffff", eclat2="#ffffff",
                    cil=ENCRE, joue=peau_joue, levre=ENCRE, gueule="#7c1730", dents="#ffffff", langue="#f0697a", sourcil=sourcil)
        f, c, q = [], [], 0
        for p in s.PIECES:
            k = p.rstrip("GD") if p[:-1] in cols else p
            col = cols[k]; col = hexa(col) if isinstance(col, str) else col
            for i in range(NC):
                for j in range(NL):
                    a = q + i * (NL + 1) + j; f.append((a, a + NL + 1, a + NL + 2, a + 1)); c.append((*col, 1))
            q += (NC + 1) * (NL + 1)
        F = Forme(); F._pose(np.zeros((q, 3)), f, c, 0, True); s.me = F.maille("visage"); s.o = objet(s.me, "visage"); s.n = q

    def regle(s, e):
        """e : dict d'expression (voir EXPR)."""
        pts = np.zeros((s.n, 3)); q = [0]
        def bande(x0, x1, lo, hi, couche):
            x = np.linspace(x0, x1, NC + 1); a, b = lo(x), hi(x); b = np.maximum(a, b)
            X = np.repeat(x[:, None], NL + 1, 1); Y = a[:, None] + (b - a)[:, None] * np.linspace(0, 1, NL + 1)[None]
            k = 1 + .004 + couche * .0035
            P = np.stack([np.sin(X) * np.cos(Y), -np.cos(X) * np.cos(Y), np.sin(Y)], -1) * s.r * k
            n = (NC + 1) * (NL + 1); pts[q[0]:q[0] + n] = P.reshape(-1, 3); q[0] += n
        def ell(cx, cy, rx, ry, p=2.2):
            h = lambda x: ry * np.maximum(0, 1 - np.abs((x - cx) / rx) ** p) ** (1 / p)
            return (lambda x: cy - h(x)), (lambda x: cy + h(x))
        for c in (-1, 1):
            j = e["joue"]; lo, hi = ell(c * .68, -.27, .13 * j + 1e-4, .055 * j + 1e-4); bande(c * .68 - .13 * j - 1e-4, c * .68 + .13 * j + 1e-4, lo, hi, 0)
        for c in (-1, 1):
            cx, cy, rx, ry = c * .36, s.ly, .225 * s.ty * e["lx"], .29 * s.ty * e["ly"]
            o = e["oeil"] if np.ndim(e["oeil"]) == 0 else e["oeil"][0 if c < 0 else 1]
            b = .024; lo0, hi0 = ell(cx, cy, rx, ry); lo1, hi1 = ell(cx, cy, rx + b, ry + b)
            incl = e["incl"] * -c  # paupière inclinée (colère < 0 < tristesse)
            lid = lambda x: cy + ry * (2 * o - 1) * 1.02 + incl * (x - cx)
            bas = lambda x: cy - ry + 2 * ry * e["bas"] - .35 * e["bas"] * (x - cx) ** 2 / rx
            ferme = o < .12
            L = lambda x: np.maximum(lo0(x), bas(x)); H = lambda x: np.minimum(hi0(x), lid(x))
            if ferme: L = H = lambda x: np.full_like(x, cy - ry * .2)
            bande(cx - rx - b, cx + rx + b, (lambda x: np.maximum(lo1(x), bas(x) - b)) if not ferme else L, (lambda x: np.minimum(hi1(x), lid(x) + b)) if not ferme else H, 1)
            bande(cx - rx, cx + rx, L, H, 2)
            gx, gy = cx + e["rx"] * .09 - c * e["louche"] * .1, cy + e["ry"] * .11; ir = .145 * s.ty * e["iris"]
            for k, (r, dx, dy, yy) in enumerate(((ir, 0, 0, 1.15), (ir * .84, 0, -.01, 1.15), (ir * .5 * e["pupille"], 0, 0, 1.2), (ir * .3, -.35 * ir, .5 * ir, 1.1), (ir * .15, .4 * ir, -.5 * ir, 1.1))):
                lo, hi = ell(gx + dx, gy + dy, r, r * yy); x0, x1 = max(gx + dx - r, cx - rx), min(gx + dx + r, cx + rx)
                bande(x0, max(x0, x1), (lambda x, lo=lo: np.maximum(lo(x), L(x))) if not ferme else L, (lambda x, hi=hi: np.minimum(hi(x), H(x))) if not ferme else H, 3 + k)
            ep = .05 * s.ty
            if ferme:
                sgn = e["arc"]; arc = lambda x: cy - ry * .25 + sgn * .13 * s.ty * (1 - ((x - cx) / rx) ** 2)
                bande(cx - rx, cx + rx, lambda x: arc(x) - ep * .5, lambda x: arc(x) + ep * .5, 8)
            else:
                dr = rx + b * 1.4
                top = lambda x: np.minimum(ell(cx, cy, dr, ry + b)[1](x), lid(x) + b)
                bande(cx - dr, cx + dr, lambda x: top(x) - ep * .25 * (1 - ((x - cx) / dr) ** 2), lambda x: top(x) + ep * .75 * (1 - ((x - cx) / dr) ** 4), 8)
        w, op, sm = max(.03, e["bw"]), e["bo"], e["bs"]; my = -.50 + e["by"]; mx = e["bx"]
        u = lambda x: np.clip((x - mx) / w, -1, 1)
        cc = lambda x: my + sm * .16 * (u(x) ** 2 - .45) * (w / .25) + e["bt"] * (x - mx) + .012 * e["onde"] * np.sin(u(x) * 9)
        rond = lambda x: np.maximum(0, 1 - u(x) ** 2) ** .5
        hau = lambda x: cc(x) + op * .10 * rond(x) * (1 - max(0, min(1, sm))); ba = lambda x: cc(x) - op * .30 * rond(x)
        b = .017
        bande(mx - w - b, mx + w + b, lambda x: ba(x) - b * (.6 + .4 * rond(x)), lambda x: hau(x) + b * (.6 + .4 * rond(x)), 2)
        bande(mx - w, mx + w, ba, hau, 3)
        bande(mx - w * .86, mx + w * .86, lambda x: np.maximum(hau(x) - e["dents"] * .075, ba(x)), hau, 4)
        bande(mx - w * .6, mx + w * .6, ba, lambda x: np.minimum(ba(x) + op * .13 * np.maximum(0, 1 - ((x - mx) / (w * .62)) ** 2) ** .5, hau(x)), 5)
        for c in (-1, 1):
            cx = c * .37; rx = .2 * s.ty; cy = s.ly + .40 * s.ty + e["sy"] * .13; d = e["sd"] if c > 0 else -e["sd"]
            br = lambda x: cy + e["si"] * c * (x - cx) * 1. + d * .1 - .75 * (x - cx) ** 2
            bande(cx - rx, cx + rx, lambda x: br(x) - .035 * (1 - ((x - cx) / rx) ** 4), lambda x: br(x) + .035 * (1 - ((x - cx) / rx) ** 4), 9)
        s.me.vertices.foreach_set("co", pts.astype(np.float32).ravel()); s.me.update()


NEUTRE = dict(oeil=.9, lx=1, ly=1, bas=0, incl=0, rx=0, ry=0, louche=0, iris=1, pupille=1, arc=1, joue=1,
              bw=.16, bo=0, bs=.35, by=0, bx=0, bt=0, onde=0, dents=0, sy=0, si=0, sd=0)
def expr(**k): return {**NEUTRE, **k}
EXPR = dict(
    neutre=expr(),
    content=expr(oeil=1, bw=.3, bo=.62, bs=1, dents=1, sy=.5, bas=.1),
    rire=expr(oeil=0, arc=1, bw=.32, bo=.85, bs=1, dents=1, sy=.7),
    surpris=expr(oeil=1.1, ly=1.15, lx=1.05, iris=.72, bw=.1, bo=.75, bs=0, sy=1.25),
    peur=expr(oeil=1.1, ly=1.15, lx=1.08, iris=.55, bw=.25, bo=.45, bs=-.9, onde=1, dents=1, sy=.9, si=-.45, joue=.6),
    panique=expr(oeil=1.1, ly=1.2, lx=1.1, iris=.45, bw=.25, bo=1.25, bs=-.35, dents=1, sy=1.2, si=-.4, joue=.6),
    fier=expr(oeil=.6, bw=.2, bs=1.1, bt=.18, sy=.1, sd=.5, ry=.1),
    blase=expr(oeil=.48, bw=.13, bs=-.05, sy=-.35),
    fache=expr(oeil=.72, incl=-.42, bw=.17, bs=-1, sy=-.75, si=.55, iris=.9),
    gene=expr(oeil=.95, bw=.24, bo=.22, bs=.3, dents=1, sy=.7, si=-.35, onde=.6, iris=.8),
    doux=expr(oeil=0, arc=-1, bw=.15, bs=.9, sy=.2, joue=1.25),
    curieux=expr(oeil=1, bw=.1, bs=.2, sy=.5, sd=.8),
)
def melange_expr(a, b, u):
    u = clamp(u); return {k: a[k] + (np.asarray(b[k]) - np.asarray(a[k])) * u if k != "arc" else (b if u > .5 else a)[k] for k in a}
def cle_expr(t, pts):
    """[(t, expression)] : passage rapide (0,12 s) d'une expression à la suivante."""
    e = pts[0][1]
    for a, x in pts[1:]:
        if t >= a: e = melange_expr(e, x, doux((t - a) / .12))
    return e
def cligne(e, t, graine=0):
    """Clignement naturel toutes les ~2,6 s."""
    p = (t + graine * 1.37) % 2.6
    if p < .16 and np.ndim(e["oeil"]) == 0 and e["oeil"] > .3: e = {**e, "oeil": e["oeil"] * abs(p - .08) / .08, "arc": -1}
    return e


# ------------------------------------------------------------------ mains
def main_forme(pose, peau):
    """Doigts vers -Z, paume vers -Y, pouce vers +X."""
    F = Forme(); r = .030
    F.add(sphere(1, 14, 10), peau, T(0, 0, -.065) @ S(.074, .05, .076), .009)
    for i, x in enumerate((-.05, -.017, .017, .05)):
        plie = {"ouverte": .12, "poing": 1, "index": 0 if i == 3 else 1, "molle": .4}[pose]
        L = .095 if i in (1, 2) else .08
        if pose == "index" and i == 3: L = .15
        ev = (i - 1.5) * (.22 if pose == "ouverte" else .05) * (1 - plie)
        p = [V(x + (.012 if pose == "index" and i == 3 else 0), 0, -.11)]; a = 0
        for k in range(3):
            a += plie * 1.35; p.append(p[-1] + V(math.sin(ev), -math.sin(a), -math.cos(a) * math.cos(ev)) * L / 3 * (1.15 if plie > .8 else 1))
        F.add(tube(p, [r, r, r * .96, r * .9], 8), peau, None, .009)
    pouce = [V(.055, -.01, -.05), V(.095, -.025, -.085), V(.105, -.035, -.125)] if pose in ("ouverte", "molle") else [V(.05, 0, -.03), V(.11, 0, -.05), V(.16, 0, -.06)] if pose == "index" else [V(.055, -.02, -.05), V(.06, -.06, -.085), V(.01, -.075, -.1)]
    F.add(tube(pouce, [r, r, r * .9], 8), peau, None, .009)
    return F


# ------------------------------------------------------------------ personnage
RT = V(.52, .47, .47)  # rayons de la tête
def coque(k, garde, col, F, trait=.014, M=None, nu=36, nv=22):
    v, f = sphere(1, nu, nv); f = [q for q in f if garde(np.mean([v[i] for i in q], axis=0))]
    F.add((v * RT * k, f), col, M, trait)

def coiffure(F, style, col, col2="#ffffff"):
    if style == "boucles":  # le héros : grosse masse de boucles
        n = 120; g = math.pi * (3 - 5 ** .5); rng = np.random.RandomState(4)
        for i in range(n):
            z = 1 - 2 * (i + .5) / n; d = V(math.cos(g * i) * (1 - z * z) ** .5, math.sin(g * i) * (1 - z * z) ** .5, z)
            if d[2] < -.25 or (d[1] < .12 and d[2] < .40) or (d[1] < -.30 and d[2] < .66): continue
            r = .135 + .03 * rng.rand() + .03 * max(0, d[2])
            F.add(sphere(r, 12, 8), col, T(d * RT * 1.04), .013)
        for p, r in (((.10, -.36, .44), .135), ((-.10, -.38, .41), .12), ((.25, -.30, .42), .12), ((-.26, -.30, .40), .13), ((.02, -.24, .56), .15), ((.16, -.1, .62), .14), ((-.17, -.08, .60), .15)):
            F.add(sphere(r, 14, 9), col, T(p), .013)
    elif style == "casquette":
        coque(1.05, lambda p: p[2] > .32 and True, col2, F); F.add(rbox(.5, .34, .05, .02), col2, T(0, -.5, .2) @ R(.18), .012, False)
        coque(1.045, lambda p: p[1] > .15 and -.35 < p[2] <= .34, col, F)
    elif style == "chignon":
        coque(1.07, lambda p: p[2] > .45 - .6 * p[1] and p[2] > -.45 or (p[1] > .1 and p[2] > -.5), col, F); F.add(sphere(.2, 16, 10), col, T(0, .12, .6), .014)
    elif style == "carre":
        coque(1.1, lambda p: (p[1] > -.28 and p[2] > -.75) or p[2] > .55, col, F)
        for x in (-1, 1): F.add(sphere(1, 12, 8), col, T(x * .43, -.06, -.28) @ S(.14, .2, .2), .013)
    elif style == "pics":
        coque(1.05, lambda p: p[2] > .5 - .5 * p[1] and p[2] > -.4, col, F)
        for i in range(9):
            a = i * 2.4; d = norme(V(.55 * math.cos(a) * (i / 9) ** .5, .12 + .6 * math.sin(a) * (i / 9) ** .5, .8))
            F.add(tour([(.13, 0), (.07, .14), (.01, .28)], 10), col, T(d * RT * .96) @ base(d, V(0, 1, 0)), .013)
    elif style == "barbe":
        coque(1.05, lambda p: p[1] > .15 and -.3 < p[2] < .45, col, F); coque(1.06, lambda p: p[2] < -.52 - .0 * p[1] and p[1] < .2 and True, col, F)
        F.add(sphere(1, 14, 10), col, T(0, -.33, -.42) @ S(.22, .14, .2), .013)
    elif style == "bob":  # bob de plage
        F.add(tour([(.66, 0), (.55, .1), (.47, .16), (.42, .36), (.25, .42), (.01, .43)], 28), col2, T(0, .02, .15), .014)
        coque(1.045, lambda p: p[1] > .1 and -.35 < p[2] <= .34, col, F)
    elif style == "couettes":
        coque(1.06, lambda p: p[2] > .42 - .55 * p[1] and p[2] > -.4 or (p[1] > .15 and p[2] > -.45), col, F)
        for x in (-1, 1): F.add(sphere(1, 14, 10), col, T(x * .6, .1, .12) @ R(0, x * .4) @ S(.15, .15, .26), .014)

class Perso:
    def __init__(s, peau="#c98a5e", cheveux="#7b3fa0", style="boucles", haut="#14a098", bas="#26305e", chaussures="#ff6b57",
                 iris="#e08a1e", accent="#ffd23f", casquette="#ffffff", tablier=None, simple=False):
        s.peau = peau
        F = Forme(); F.add(sphere(1, 40, 26), peau, S(*RT), .014)
        for x in (-1, 1): F.add(sphere(1, 14, 10), peau, T(x * .51, .03, -.06) @ S(.07, .09, .11), .012)
        F.add(sphere(1, 14, 10), tuple(min(1, c * 1.12) for c in hexa(peau)), T(0, -.475, -.09) @ S(.062, .06, .052), .006)
        coiffure(F, style, cheveux, casquette); s.tete = F.objet("tete")
        sc = tuple(x * .55 for x in hexa(cheveux)); s.visage = Visage(RT, iris, sc)
        # buste (axe Z local : 0 = bassin, .5 = cou)
        F = Forme(); F.add(tour([(.02, -.05), (.17, -.04), (.215, .03), (.215, .14), (.2, .28), (.165, .40), (.10, .47), (.02, .49)], 22), haut, S(1, .82, 1), .012)
        F.add(tore(.205, .03, 22, 8), tuple(x * .8 for x in hexa(haut)), T(0, 0, .0) @ S(1, .84, 1), .009)
        if not simple:  # sweat à capuche : capuche, poche, cordons, éclair
            F.add(tore(.135, .062, 22, 10), haut, T(0, .03, .43) @ R(.25) @ S(1.1, 1.05, .9), .011)
            F.add(sphere(1, 14, 10), haut, T(0, .17, .36) @ S(.16, .09, .13), .011)
            F.add(tour([(.2, 0), (.2, .1), (.17, .12)], 22, False), tuple(x * .86 for x in hexa(haut)), T(0, -.0, .04) @ S(.8, .86, 1) @ T(0, -.02, 0), .0)
            for x in (-.05, .05): F.add(tube([(x, -.165, .40), (x * 1.1, -.19, .33), (x * 1.1, -.19, .27)], .011, 6), accent, None, .005, brut=1)
            ec = [(-.02, .09), (.035, .09), (.012, .03), (.04, .03), (-.025, -.08), (-.003, -.005), (-.035, -.005)]
            F.add((lambda p: (p[0], [(0, 1, 2), (0, 2, 5, 6), (2, 3, 4, 5)]))(plaque(ec, .01)), accent, T(0, -.184, .19), 0, False, 1)
        if tablier:
            F.add(rbox(.26, .03, .34, .01), tablier, T(0, -.175, .12), .009, False); F.add(rbox(.2, .03, .1, .01), tablier, T(0, -.155, .33) @ R(-.12), .009, False)
        s.buste = F.objet("buste")
        F = Forme(); F.add(sphere(1, 18, 10), bas, S(.19, .155, .13), .011); s.bassin = F.objet("bassin")
        fut = lambda r0, r1, c: Forme().add(tour([(r0, 0), (r0 * .5 + r1 * .5, .5), (r1, 1)], 14, False), c, None, .010).maille("fut")
        bou = lambda r, c: Forme().add(sphere(r, 14, 10), c, None, .010).maille("boule")
        mb, ma, mj = fut(.074, .068, haut), fut(.068, .078, haut), fut(.086, .08, bas); be, bg = bou(.071, haut), bou(.083, bas)
        s.bras = [[objet(mb), objet(ma), objet(be), objet(be)] for _ in "GD"]; s.jambe = [[objet(mj), objet(mj), objet(bg), objet(bg)] for _ in "GD"]
        mm = {p: main_forme(p, peau).add(tore(.062, .024, 16, 8), tuple(x * .8 for x in hexa(haut)), T(0, 0, .005), .008).maille("main") for p in (("ouverte",) if simple else ("ouverte", "poing", "index", "molle"))}
        if simple: mm = {p: mm["ouverte"] for p in ("ouverte", "poing", "index", "molle")}
        s.mains = [{p: objet(m) for p, m in mm.items()} for _ in "GD"]
        F = Forme(); F.add(sphere(1, 16, 10), chaussures, T(0, -.045, .005) @ S(.088, .15, .075), .011); F.add(rbox(.175, .30, .045, .02), "#ffffff", T(0, -.045, -.052), .010, False)
        m = F.maille("pied"); s.pied = [objet(m), objet(m)]

    @staticmethod
    def ik(a, b, l1, l2, coude):
        d = b - a; D = np.linalg.norm(d); k = max(1., D / (l1 + l2) * 1.002); l1, l2 = l1 * k, l2 * k; D = max(D, 1e-4, abs(l1 - l2) + 1e-4)
        u = norme(d); x = (l1 * l1 - l2 * l2 + D * D) / (2 * D); h = max(0, l1 * l1 - x * x) ** .5
        c = coude - u * np.dot(coude, u); return a + u * x + norme(c) * h

    def _os(s, o, M, a, b):
        m = base(b - a, V(0.01, 1, 0)); m[:3, 2] = b - a; m[:3, 3] = a; place(o, M @ m)

    def pose(s, M, e, bassin=(0, 0, .46), cou=None, tors=0., tete=(0, 0, 0), main=(None, None), forme=("molle", "molle"), vise=(None, None), paume=(None, None),
             pied=(None, None), pas=(0., 0.), coude=(None, None), dtete=(0, 0, 0), ecrase=1.):
        """Tout est dans le repère du personnage (face vers -Y, gauche de l'image = -X). tete = (tangage, roulis, lacet)."""
        M = M @ S(1 / ecrase ** .5, 1 / ecrase ** .5, ecrase)
        B = np.array(bassin, float); C = np.array(cou, float) if cou is not None else B + V(0, 0, .49)
        Rb = base(C - B, V(0, 1, 0)) @ R(0, 0, tors); axe = Rb[:3, 2]
        k = np.linalg.norm(C - B) / .49
        place(s.buste, M @ T(B) @ Rb @ S(1, 1, k)); place(s.bassin, M @ T(B + V(0, 0, -.02)))
        H = C + norme(axe + V(0, 0, 1)) * .40 + np.array(dtete)
        TT = M @ T(H) @ R(tete[0], tete[1], 0) @ R(0, 0, 0) if False else M @ T(H) @ R(0, 0, tete[2]) @ R(tete[0], tete[1], 0)
        place(s.tete, TT); s.visage.regle(e); place(s.visage.o, TT); s.M_tete = TT
        for c, sg in ((0, -1), (1, 1)):
            ep = B + Rb[:3, :3] @ V(sg * .185, 0, .385 * k)
            m = np.array(main[c], float) if main[c] is not None else ep + V(sg * .13, -.06, -.34)
            hint = np.array(coude[c], float) if coude[c] is not None else V(sg * .8, .55, -.6)
            co = s.ik(ep, m, .2, .19, hint); b = s.bras[c]
            s._os(b[0], M, ep, co); s._os(b[1], M, co, m); place(b[2], M @ T(co)); place(b[3], M @ T(ep))
            d = norme(np.array(vise[c], float)) if vise[c] is not None else norme(m - co)
            p = np.array(paume[c], float) if paume[c] is not None else V(-sg * .9, .2, -.3)
            G = base(-d, -p) @ S(-sg * 1.22, 1.22, 1.22)
            for n, o in s.mains[c].items(): montre(o, False)
            place(s.mains[c][forme[c]], M @ T(m) @ G)
            ha = B + V(sg * .095, 0, -.05); pi = np.array(pied[c], float) if pied[c] is not None else V(sg * .125, 0, .08)
            ge = s.ik(ha, pi + V(0, 0, .03), .19, .17, V(sg * .25, -1, 0)); j = s.jambe[c]
            s._os(j[0], M, ha, ge); s._os(j[1], M, ge, pi + V(0, 0, .03)); place(j[2], M @ T(ge)); place(j[3], M @ T(ha))
            place(s.pied[c], M @ T(pi) @ R(pas[c], 0, sg * .18))

    def nez(s): return app(s.M_tete, (0, -.54, -.09))


def course(t, f=3.2, amp=1.):
    """Cycle de course (jambes, bras, rebond) -> arguments pour pose()."""
    a = t * f * 2 * math.pi; z = .46 + .05 * abs(math.sin(a)); d = dict(bassin=(0, 0, z), cou=(0, -.13 * amp, z + .47), tors=.3 * math.sin(a))
    p, r = [], []
    for c in (0, 1):
        b = a + c * math.pi; p.append(V((-.11, .11)[c], -.26 * math.sin(b) * amp, .08 + .22 * max(0, math.cos(b)) * amp)); r.append(.7 * max(0, math.cos(b)) * amp - .2)
    d.update(pied=p, pas=r); return d


# ------------------------------------------------------------------ scène, caméra, rendu
CAM = {}
def scene(l=1920, h=1080, ech=4, soleil=(.75, .25, .5), force=4., ciel=(.1, .1, .2)):
    for o in list(bpy.data.objects): bpy.data.objects.remove(o)
    s = bpy.context.scene; s.render.engine = "BLENDER_EEVEE"; e = s.eevee
    e.taa_render_samples = ech; e.use_raytracing = False; e.use_shadows = True; e.shadow_ray_count = 1; e.shadow_step_count = 2; e.shadow_resolution_scale = .5
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = l, h, 100
    s.view_settings.view_transform = "Standard"; s.render.film_transparent = False; s.render.use_persistent_data = True
    s.render.image_settings.file_format = "PNG"; s.render.image_settings.compression = 15
    w = s.world or bpy.data.worlds.new("w"); s.world = w; w.use_nodes = True
    bg = next((n for n in w.node_tree.nodes if n.type == "BACKGROUND"), None)
    # le ciel est vu par la caméra mais n'éclaire pas (ombres franches)
    n, k = w.node_tree.nodes, w.node_tree.links; n.clear(); bg = n.new("ShaderNodeBackground"); bg.inputs[0].default_value = (*ciel, 1)
    nb = n.new("ShaderNodeBackground"); nb.inputs[0].default_value = (0, 0, 0, 1); lp = n.new("ShaderNodeLightPath"); mx = n.new("ShaderNodeMixShader"); ou = n.new("ShaderNodeOutputWorld")
    k.new(lp.outputs["Is Camera Ray"], mx.inputs[0]); k.new(nb.outputs[0], mx.inputs[1]); k.new(bg.outputs[0], mx.inputs[2]); k.new(mx.outputs[0], ou.inputs[0])
    L = bpy.data.lights.new("soleil", "SUN"); L.energy = force; L.angle = .01; L.shadow_maximum_resolution = .02; lo = bpy.data.objects.new("soleil", L); lo.rotation_euler = soleil; s.collection.objects.link(lo); CAM["soleil"] = lo
    c = bpy.data.cameras.new("cam"); o = bpy.data.objects.new("cam", c); s.collection.objects.link(o); s.camera = o; o.rotation_mode = "QUATERNION"; c.clip_start = .05; c.clip_end = 400; CAM["o"], CAM["c"] = o, c
def camera(pos, vers, focale=35, roulis=0., secousse=0., t=0.):
    pos, vers = np.array(pos, float), np.array(vers, float)
    if secousse:
        g = lambda k: math.sin(t * 31 * k + k * 9) * .6 + math.sin(t * 53 * k + k) * .4
        pos = pos + secousse * V(g(1.), 0, g(1.3)); vers = vers + secousse * .6 * V(g(.8), 0, g(1.1)); roulis += secousse * .15 * g(.9)
    M = base(pos - vers, V(0, 0, 1)) @ R(0, 0, roulis); M[:3, 3] = pos; CAM["o"].matrix_world = Matrix(M.tolist()); CAM["c"].lens = focale; CAM["M"] = M
def vers_camera(p, taille=1., tour_=0.):
    """Repère au point p, face (-Y) tournée vers la caméra."""
    Mc = CAM["M"]; d = norme(Mc[:3, 3] - np.array(p, float)); z = Mc[:3, 1]; y = -d; z = norme(z - y * np.dot(z, y)); x = np.cross(y, z)
    m = np.eye(4); m[:3, 0], m[:3, 1], m[:3, 2], m[:3, 3] = x, y, z, p; return m @ R(0, tour_, 0) @ S(taille)
def rendre(f): bpy.context.scene.render.filepath = f; bpy.ops.render.render(write_still=True)
