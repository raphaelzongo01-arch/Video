#!/bin/bash
# bash tout_rendre.sh PYTHON_BPY DOSSIER film…  : rend chaque film en entier, relance Blender s'il s'arrête
py=$1; d=$2; shift 2; cd "$(dirname "$0")"
for f in "$@"; do
  n=$(python3 -c "import json;print(int(json.load(open('$f/chrono.json'))['total']*30))")
  for essai in $(seq 30); do
    k=$(ls "$d/$f" 2>/dev/null | grep -cE '^[0-9]+\.png$'); echo "$(date +%T) $f $k/$n (essai $essai)"; [ "$k" -ge "$n" ] && break
    "$py" rendu.py "$f" "$d/$f" --ech 3 > "$d/$f.log" 2>&1; echo "code $?"
  done
done
