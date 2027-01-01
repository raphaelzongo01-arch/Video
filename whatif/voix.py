"""Étape 4 : la voix (ElevenLabs v3, une prise par vidéo et par langue), découpée ligne par ligne."""
import base64, json, os, re, subprocess, sys, urllib.request
import numpy as np, soundfile as sf
from scripts import SCRIPTS

ICI = os.path.dirname(os.path.abspath(__file__))
SR = 48000
VOICE = "TX3LPaxmHKxFdv7VOQHJ"  # Liam


def prise(nom, lang):
    f = f"{ICI}/cache/{nom}_{lang}.json"
    txt = "\n".join(SCRIPTS[nom][lang])
    if not os.path.exists(f):
        corps = json.dumps(dict(text=txt, model_id="eleven_v3", language_code=lang,
                                voice_settings=dict(stability=0.5, similarity_boost=0.8))).encode()
        r = urllib.request.Request(
            f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE}/with-timestamps?output_format=mp3_44100_128",
            data=corps, headers={"xi-api-key": "injectee-par-le-proxy", "Content-Type": "application/json"})
        open(f, "wb").write(urllib.request.urlopen(r, timeout=120).read())
    d = json.load(open(f))
    mp3, wav = f[:-5] + ".mp3", f[:-5] + ".wav"
    open(mp3, "wb").write(base64.b64decode(d["audio_base64"]))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-ac", "1", "-ar", str(SR), wav], check=True)
    a = d["alignment"]
    return sf.read(wav, dtype="float32")[0], a["characters"], a["character_start_times_seconds"], a["character_end_times_seconds"]


def lignes(nom, lang):
    """-> [(audio, [(mot, début, fin) relatifs au début de la ligne])] avec silences coupés."""
    wav, ch, s, e = prise(nom, lang)
    txt = "".join(ch)
    out, pos = [], 0
    for L in SCRIPTS[nom][lang]:
        i = txt.index(L, pos); pos = i + len(L)
        masque = [True] * len(L)
        for m in re.finditer(r"\[.*?\]", L):
            for k in range(*m.span()): masque[k] = False
        mots = []
        for m in re.finditer(r"[\w'’]+", L):
            if masque[m.start()]:
                mots.append([m.group(), s[i + m.start()], e[i + m.end() - 1]])
        a, b = mots[0][1] - .04, mots[-1][2] + .22
        seg = wav[max(0, int(a * SR)):int(b * SR)].copy()
        n = int(.02 * SR); seg[:n] *= np.linspace(0, 1, n); seg[-3*n:] *= np.linspace(1, 0, 3*n)
        out.append((seg, [(w, x - a, y - a) for w, x, y in mots]))
    return out


TEMPO = 1.06   # léger coup de nerf, identique pour toutes les langues
FIN = {"facon1": 2.6, "facon2": 2.6}   # gag final sans voix


def accelere(x):
    import tempfile
    with tempfile.TemporaryDirectory() as d:
        sf.write(d + "/a.wav", x, SR); subprocess.run(["ffmpeg", "-v", "error", "-i", d + "/a.wav", "-af", f"atempo={TEMPO}", d + "/b.wav"], check=True)
        return sf.read(d + "/b.wav", dtype="float32")[0]


def chrono(nom, debut=.15, ecart=.10):
    """Une seule chronologie pour toutes les langues : chaque ligne démarre au même instant."""
    L = {k: lignes(nom, k) for k in SCRIPTS[nom]}; t = debut; out = []
    for i in range(len(L["fr"])):
        out.append(dict(t=round(t, 3), mots=[[w, round(t + x / TEMPO, 3), round(t + y / TEMPO, 3)] for w, x, y in L["fr"][i][1]]))
        t += max(len(L[k][i][0]) / SR / TEMPO for k in L) + ecart
    d = dict(lignes=out, fin=round(t, 3), total=round(t + FIN[nom], 3))
    json.dump(d, open(f"{ICI}/{nom}/chrono.json", "w"), ensure_ascii=False, indent=1); return d, L


if __name__ == "__main__":
    for nom in SCRIPTS:
        d, _ = chrono(nom); print(nom, "total", d["total"])
        for l in d["lignes"]: print("  ", l["t"], " ".join(f"{w}@{x}" for w, x, _ in l["mots"]))
