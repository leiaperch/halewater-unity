#!/bin/bash
# cuire.sh [echantillons] [rue|loin] : cuit la rue, les lointains ou les deux, puis range le resultat dans le projet Unity.
cd "$(dirname "$0")"; B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.1/blender.exe}"; mkdir -p sortie; N=${1:-96}; P=${2:-tout}
V="CUIT|Error|^ *File|charge|^[a-z]* [0-9]*s"
[[ $P != loin ]] && nice -n 10 "$B" -b --factory-startup -P cuisson.py -- sortie sol,rue,objets $N loin 2>&1 | grep --line-buffered -E "$V"
[[ $P != rue ]] && nice -n 10 "$B" -b --factory-startup -P cuisson.py -- sortie loin $((N/3+1)) sol,rue 2>&1 | grep --line-buffered -E "$V"
bash ranger.sh
