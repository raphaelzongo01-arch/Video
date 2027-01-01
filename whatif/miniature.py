"""Miniatures 1280x720 : une image du film + 2 à 4 gros mots. python miniature.py image.png "TEXTE" sortie.jpg [haut|bas] [teinte]"""
import os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
img, txt, out = sys.argv[1:4]; pos = sys.argv[4] if len(sys.argv) > 4 else "bas"; col = sys.argv[5] if len(sys.argv) > 5 else "#ffe11a"
I = Image.open(img).convert("RGB").resize((1280, 720), Image.LANCZOS); police = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../assets/fonts/LilitaOne-Regular.ttf")
k = 190
while ImageFont.truetype(police, k).getbbox(txt, stroke_width=k // 9)[2] > 1200: k -= 4
f = ImageFont.truetype(police, k); b = f.getbbox(txt, stroke_width=k // 9); C = Image.new("RGBA", (1280, 720)); d = ImageDraw.Draw(C)
x = (1280 - b[2] + b[0]) // 2 - b[0]; y = 720 - b[3] - 22 if pos == "bas" else 18 - b[1]
d.text((x + 7, y + 9), txt, font=f, fill="#1a0b33", stroke_width=k // 9, stroke_fill="#1a0b33"); d.text((x, y), txt, font=f, fill=col, stroke_width=k // 11, stroke_fill="#1a0b33")
I.paste(C.rotate(1.5, resample=Image.BICUBIC), (0, 0), C.rotate(1.5, resample=Image.BICUBIC)); I.save(out, quality=93)
