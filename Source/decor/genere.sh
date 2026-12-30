#!/bin/bash
# genere.sh [parties] : fabrique les decors demandes, chacun dans son programme.
cd "$(dirname "$0")"; export PYTHONIOENCODING=utf-8 OMP_NUM_THREADS=1; for q in ${@:-sol rue loin objets}; do nice -n 10 python rue.py $q & done; wait
