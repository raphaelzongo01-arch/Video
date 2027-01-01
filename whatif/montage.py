"""Étape 6 : effets 2D (flash, lignes de vitesse, halo lumineux), voix + bruitages, export MP4.
   python montage.py facon1 DOSSIER sortie.mp4 [--lang fr] [--pas 1]
   Autre langue sans refaire l'image : --video film_FR.mp4 (copie l'image, ne change que le son ; sortie .mp4 ou .m4a)"""
import argparse, glob, importlib, json, os, re, subprocess, sys
import cv2, numpy as np, soundfile as sf
import voix
ICI = os.path.dirname(os.path.abspath(__file__)); SR = voix.SR

def son(n, _c={}):
    if n not in _c:
        w = f"{ICI}/cache/son_{n}.wav"
        if not os.path.exists(w): subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", w[:-4] + ".mp3", "-ac", "1", "-ar", str(SR), w], check=True)
        x = sf.read(w, dtype="float32")[0]; x = x / (abs(x).max() + 1e-6); x = x[max(0, np.argmax(abs(x) > .06) - 200):]; _c[n] = x
    return _c[n]

def bande_son(film, lang):
    ch, L = voix.chrono(film); n = int(ch["total"] * SR); v, b = np.zeros(n, np.float32), np.zeros(n, np.float32)
    for l, (a, _) in zip(ch["lignes"], L[lang]):
        x = voix.accelere(a); i = int(l["t"] * SR); x = x[:n - i]; v[i:i + len(x)] += x
    for e in importlib.import_module(film + ".sons").sons(ch):
        x = son(e[1]) * e[2]; i = int(e[0] * SR)
        if len(e) > 3: k = max(0, int((e[3] - e[0]) * SR)); x = x[:k].copy(); q = min(len(x), 900); x[-q:] *= np.linspace(1, 0, q)
        x = x[:max(0, n - i)]; b[i:i + len(x)] += x
    env = np.convolve(abs(v), np.ones(4800) / 4800, "same"); env = np.clip(env / (np.percentile(env[env > .005], 60) + 1e-6), 0, 1)
    v = v / (abs(v).max() + 1e-6) * .9; mix = v + np.tanh(b) * (.62 - .34 * env)  # les bruitages s'effacent sous la voix
    return mix / max(1, abs(mix).max() / .97)

def rayons(h, w, t, f, teinte):
    rng = np.random.RandomState(int(t * 15)); m = np.zeros((h, w), np.uint8); c = np.array([w / 2, h / 2])
    for _ in range(70):
        a = rng.rand() * 2 * np.pi; d = np.array([np.cos(a), np.sin(a)]); q = np.array([-d[1], d[0]]); e = (.004 + .010 * rng.rand()) * w; r = (.40 + .18 * rng.rand()) * w
        p = c + d * r * np.array([1, .72]); z = c + d * w; cv2.fillConvexPoly(m, np.array([p, z + q * e, z - q * e], np.int32), 255, cv2.LINE_AA)
    return (m[..., None].astype(np.float32) / 255) * f

def effets(I, p, halo, vign):
    h, w = I.shape[:2]; J = I.astype(np.float32) / 255
    if halo:
        k = (w // 4, h // 4); q = cv2.resize(J, k, interpolation=cv2.INTER_AREA); M = q.max(2, keepdims=True)
        q = q * np.clip((M - .80) / .2, 0, 1) * np.clip((M - q.min(2, keepdims=True)) * 2.2 + .25, 0, 1)
        g = sum(a * cv2.GaussianBlur(q, (0, 0), s * w / 1920) for s, a in ((5, .55), (16, .5), (42, .45))); J = 1 - (1 - J) * (1 - np.clip(cv2.resize(g, (w, h)) * halo, 0, 1))
    J = J * vign
    if p.get("rayons"): a = rayons(h, w, p["t"], p["rayons"], 1); J = J * (1 - a) + a
    if p.get("eclair"): J = 1 - (1 - J) * (1 - min(1, p["eclair"]))
    if p.get("noir"): J = J * (1 - p["noir"])
    return (np.clip(J, 0, 1) * 255 + .5).astype(np.uint8)

def volume(wav, cible=-14.0):
    """Compression douce, puis gain mesuré et limiteur : même volume pour tous les films. Renvoie la chaîne de filtres ffmpeg."""
    base = "acompressor=threshold=-20dB:ratio=3:attack=4:release=90"; g = 0.0
    def chaine(g): return f"{base},volume={g:.2f}dB,alimiter=limit=-2dB:level=false:attack=2:release=60:latency=true"
    for _ in range(4):
        r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", chaine(g) + ",ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
        g += cible - float(re.findall(r"I:\s+(-?[\d.]+) LUFS", r)[-1])
    return chaine(g)

def vignette(h, w, f):
    y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; return (1 - f * np.clip((x * x + y * y) / 2, 0, 1) ** 1.6).astype(np.float32)[..., None]

if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("film"); a.add_argument("dossier"); a.add_argument("sortie"); a.add_argument("--lang", default="fr"); a.add_argument("--pas", type=int, default=1); a.add_argument("--crf", default="17"); a.add_argument("--video"); a = a.parse_args()
    S = bande_son(a.film, a.lang); wav = a.sortie + ".wav"; sf.write(wav, S, SR); af = volume(wav)
    if a.video:
        image = [] if a.sortie.endswith(".m4a") else ["-i", a.video, "-map", "1:v", "-c:v", "copy"]
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav, *image, "-map", "0:a", "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", a.sortie], check=True); os.remove(wav); sys.exit(print(a.sortie))
    F = sorted(glob.glob(a.dossier + "/[0-9]*.png")); F = [f for f in F if ".tmp" not in os.path.basename(f)]; h, w = cv2.imread(F[0]).shape[:2]
    halo = {"facon1": .18, "facon2": .95}[a.film]; V = vignette(h, w, {"facon1": .22, "facon2": .45}[a.film])
    P = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{w}x{h}", "-r", str(30 / a.pas), "-i", "-", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", a.crf, "-pix_fmt", "yuv420p", "-r", "30",
                          "-af", af, "-ar", "48000", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", a.sortie], stdin=subprocess.PIPE)
    from concurrent.futures import ThreadPoolExecutor
    def une(f): return effets(cv2.imread(f), json.load(open(f[:-4] + ".json")), halo, V).tobytes()
    with ThreadPoolExecutor(4) as ex:
        for k in range(0, len(F), 16):
            for x in ex.map(une, F[k:k + 16]): P.stdin.write(x)
    P.stdin.close(); P.wait(); os.remove(wav); print(a.sortie, len(F), "images", round(len(F) * a.pas / 30, 2), "s")
