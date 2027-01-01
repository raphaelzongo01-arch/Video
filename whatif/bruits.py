"""Bruitages : générés une fois par ElevenLabs (sound-generation) puis gardés dans cache/."""
import json, os, subprocess, urllib.request, sys
from concurrent.futures import ThreadPoolExecutor
ICI = os.path.dirname(os.path.abspath(__file__))
SONS = {  # nom: (durée, description)
    "pop": (.6, "single cartoon magic pop with a tiny sparkle, clean, dry"),
    "brille": (1.0, "short soft magical shimmer sparkle chime, cartoon"),
    "reveil": (1.6, "old twin bell alarm clock ringing loudly, close"),
    "tape": (.5, "hand slaps top of an alarm clock, single dull clack"),
    "miaou": (.9, "single cute small kitten meow, clean"),
    "chats": (2.6, "dozens of kittens meowing together, chaotic, cartoon"),
    "whoosh": (.6, "quick cartoon whoosh swish"),
    "cri": (1.3, "funny cartoon kid scream, short, aaah"),
    "roule": (3.0, "many heavy watermelons rolling and bouncing down a street, rumbling, cartoon"),
    "foule": (2.5, "small crowd screaming and panicking at a fair, cartoon"),
    "klaxon": (1.1, "ice cream truck horn honking twice, cartoon"),
    "crash": (1.3, "heavy truck lands on the ground with a big thud and metal rattle, cartoon"),
    "grogne": (1.0, "angry woman grumbling hmpf, short, cartoon"),
    "lune": (1.6, "huge deep cosmic magical boom with reverb"),
    "oh": (1.3, "crowd gasping in surprise, oooh, short"),
}
def fait(n):
    f = f"{ICI}/cache/son_{n}.mp3"
    if not os.path.exists(f):
        d, txt = SONS[n]; r = urllib.request.Request("https://api.elevenlabs.io/v1/sound-generation?output_format=mp3_44100_128", data=json.dumps(dict(text=txt, duration_seconds=max(.5, d), prompt_influence=.5)).encode(),
                                                    headers={"xi-api-key": "injectee-par-le-proxy", "Content-Type": "application/json"})
        try: open(f, "wb").write(urllib.request.urlopen(r, timeout=90).read())
        except urllib.error.HTTPError as e: return n, e.code, e.read()[:200]
    return n, os.path.getsize(f)
if __name__ == "__main__":
    with ThreadPoolExecutor(2) as ex:
        for x in ex.map(fait, SONS): print(*x)
