#!/bin/bash
# ranger.sh : copie dans le projet Unity les decors cuits, les reperes, le ciel et les matieres.
cd "$(dirname "$0")"; A=../../Assets/_Project/Art/Decor; mkdir -p $A
for q in sol rue objets loin; do cmp -s sortie/$q.cuit.vmsh $A/$q.vmsh || cp sortie/$q.cuit.vmsh $A/$q.vmsh; done
python ranger.py $A; cp ciel.json ../matieres.json $A/
