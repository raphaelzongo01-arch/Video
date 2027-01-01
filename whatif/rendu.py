"""Rendu image par image (reprend là où il s'est arrêté).
   python rendu.py facon1 DOSSIER [--taille 1920x1080] [--de 0] [--a 999] [--pas 1] [--images 12,40] [--ech 4]"""
import argparse, importlib, json, os, sys, time
from moteur import *
import moteur

p = argparse.ArgumentParser(); p.add_argument("film"); p.add_argument("dossier"); p.add_argument("--taille", default="1920x1080")
p.add_argument("--de", type=int, default=0); p.add_argument("--a", type=int, default=10 ** 6); p.add_argument("--pas", type=int, default=1)
p.add_argument("--images"); p.add_argument("--plans", action="store_true"); p.add_argument("--ech", type=int, default=4)
a = p.parse_args(); IPS = 30; ici = os.path.dirname(os.path.abspath(__file__))
chrono = json.load(open(f"{ici}/{a.film}/chrono.json")); os.makedirs(a.dossier, exist_ok=True)
l, h = map(int, a.taille.split("x"))
film = importlib.import_module(a.film + ".film").Film(chrono, l, h, a.ech)
n = int(chrono["total"] * IPS); liste = range(a.de, min(a.a, n), a.pas)
if a.images: liste = [int(x) for x in a.images.split(",")]
if a.plans: liste = [int((x + .62 * (y - x)) * IPS) for x, y, _ in film.plans]
t0 = time.time()
for i in liste:
    f = f"{a.dossier}/{i:05d}.png"
    if os.path.exists(f) and os.path.getsize(f) > 1000: continue
    t = i / IPS; tout_cacher(); film.fx.zero()
    k = next((j for j, (x, y, _) in enumerate(film.plans) if x <= t < y), len(film.plans) - 1)
    d, fin, fn = film.plans[k]; post = fn(t, (t - d) / (fin - d)) or {}
    rendre(f + ".tmp.png"); os.replace(f + ".tmp.png", f); json.dump({"t": t, "plan": k, **post}, open(f[:-4] + ".json", "w"))
print(f"{len(liste)} images en {time.time() - t0:.0f} s", flush=True)
