# « Et si tout ce que tu touches se dédoublait ? » — deux façons

D'après le tuto *Make VIRAL 3D "What If" Videos With Claude (Like TOI & Miko)* (Saidox AI Flow, https://youtu.be/fbTZ6a1TbUQ).

| | Façon 1 : méthode gratuite | Façon 2 : niveau « kit » |
|---|---|---|
| Source | les 6 prompts publiés sur https://saidoxai.com/what-if-3d-prompts/ | **refaite maison** : le *What-If Stories Kit* est payant et n'a pas été utilisé. Référence : ses 3 extraits publics |
| Lieu | la chambre du héros | fête foraine de nuit, foule, flaques de lumière, halo lumineux |
| Début | la question « Et si… ? » | en pleine action, puis explication |
| Plans | 12 | 15 |

## Refaire une vidéo
```
pip install soundfile numpy opencv-python-headless pillow ; apt-get install libegl1 libegl-mesa0 libgl1-mesa-dri
uv venv --python 3.13 bl && uv pip install --python bl/bin/python bpy      # Blender en module Python
python bruits.py ; python voix.py                                          # bruitages, voix, chronologie (ElevenLabs, mis en cache)
bl/bin/python rendu.py facon1 images/ --plans --taille 960x540 --ech 1     # une image par plan
python planche.py images/ planche.jpg                                      # la planche à relire
bash tout_rendre.sh $PWD/bl/bin/python $PWD/finales facon1 facon2             # rendu 1080p, reprend où il s'est arrêté
python montage.py facon1 finales/facon1 facon1_fr.mp4 --lang fr                  # effets, voix, bruitages (--lang en pour l'anglais)
```

- `scripts.py` : textes FR/EN · `voix.py` : voix et minutage au mot · `bruits.py` : bruitages
- `moteur.py` : ombrage cartoon, contours, personnage, visages · `decors.py` / `foire.py` : décors et objets
- `facon*/film.py` : les plans · `facon*/sons.py` : quel bruit à quel moment
- Le même rendu sert aux deux langues : chaque ligne démarre au même instant.
