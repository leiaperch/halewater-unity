#!/bin/bash
# cuire_piece.sh piece echantillons : cuit un interieur, la rue lui servant de decor, puis le range dans le projet Unity.
cd "$(dirname "$0")"; B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.1/blender.exe}"; mkdir -p sortie
F=$(python -c "import json,sys; print(','.join(json.load(open('sortie/$1.json'))['piece']['facade']))")
nice -n 10 "$B" -b --factory-startup -P cuisson.py -- sortie $1 ${2:-24} sol,rue,objets $1,objets "$F" 2>&1 | grep --line-buffered -E "CUIT|Error|^ *File|charge|^[a-z]* [0-9]*s" | tee sortie/cuisson_$1.log
python ranger_piece.py $1 ../../Assets/_Project/Art/Decor
