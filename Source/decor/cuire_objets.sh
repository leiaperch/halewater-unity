#!/bin/bash
# cuire_objets.sh [echantillons] : cuit les objets a poser dans la maison, couche par couche, la maison leur servant de decor.
cd "$(dirname "$0")"; B="${BLENDER:-/c/Program Files/Blender Foundation/Blender 5.1/blender.exe}"; mkdir -p sortie
for n in maison_a maison_b; do
  nice -n 10 "$B" -b --factory-startup -P cuisson.py -- sortie $n ${1:-64} sol,rue,maison maison,objets Herboristerie,"Sud 0" 2>&1 | grep --line-buffered -E "CUIT|Error|^ *File" | tee sortie/cuisson_$n.log
  cp sortie/$n.cuit.vmsh ../../Assets/_Project/Art/Decor/$n.vmsh
done
