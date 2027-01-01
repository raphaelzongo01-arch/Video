"""Planche-contact : python planche.py DOSSIER sortie.jpg [colonnes]"""
import sys, glob, cv2, numpy as np
f = sorted(glob.glob(sys.argv[1] + "/*.png")); c = int(sys.argv[3]) if len(sys.argv) > 3 else 4
I = [cv2.resize(cv2.imread(x), (480, 270), interpolation=cv2.INTER_AREA) for x in f]
for x, i in zip(f, I): cv2.putText(i, x[-9:-4], (6, 20), 0, .55, (255, 255, 255), 3); cv2.putText(i, x[-9:-4], (6, 20), 0, .55, (0, 0, 0), 1)
while len(I) % c: I.append(np.zeros_like(I[0]))
cv2.imwrite(sys.argv[2], np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]))
