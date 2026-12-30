"""Marteau, pince et fer chaud que Bran tient en main. Repère de la main : x le long de l'outil, y vers le haut de la tête."""
import sys; sys.path.insert(0, '../decor')
import numpy as np
from forge import marteau, pince, carre, teinte
from forme import Lot
R = np.array([[-1., 0, 0], [0, 0, 1], [0, 1, 0]])
L = Lot(); marteau(L, np.array([.29, 0, 0]), R, 1.25); L.ecrit('../../Assets/_Project/Art/Personnages/marteau.vmsh', 40)
L = Lot(); Q = np.array([[0, -1., 0], [1, 0, 0], [0, 0, 1]]); pince(L('Pince', 'fer'), np.array([.29, 0, 0]), Q, .46)
p = L('Fer chaud', 'braise')
for t in range(5): k = len(p.q); p.balaye([np.array([.52-.03*t, 0, 0]), np.array([.49-.03*t, 0, 0])], carre(.03, .012), tuile=.5, bouts=t == 0); teinte(p, k, .92-.2*t)
L('Fer', 'fer').balaye([np.array([.37, 0, 0]), np.array([.31, 0, 0])], carre(.026, .012), tuile=.5)
L.ecrit('../../Assets/_Project/Art/Personnages/pince.vmsh', 40)
import lire
for f in ('marteau', 'pince'):
    for o in lire.charge(f'../../Assets/_Project/Art/Personnages/{f}.vmsh'): V = np.asarray(o[2]); print(f, o[0], V.min(0).round(3), V.max(0).round(3))
