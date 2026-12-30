"""Separe un decor regenere : objets changes a recuire (etals.vmsh) et objets identiques a l'ancien decor cuit (reste.vmsh).
python separe.py ancien.cuit.vmsh neuf.vmsh dossier"""
import json
import sys
import numpy as np
from scipy.spatial import cKDTree
from transplante_lit import ouvre, sommets
(Ha, a), (Hn, b) = ouvre(sys.argv[1]), ouvre(sys.argv[2]); T = cKDTree(np.concatenate([np.c_[tuple(sommets(a, o))]*[1, 1, 1, .02, .02, .02] for o in Ha['objets']]))
def range_(nom, L):
    p, c, t = 0, [], []
    for o in L: n = o['sommets']*44+o['triangles']*12; t.append(dict(o, debut=p)); c.append(b[o['debut']:o['debut']+n]); p += n
    h = json.dumps(dict(objets=t)).encode(); open(f'{sys.argv[3]}/{nom}.vmsh', 'wb').write(np.array([len(h)], '<i4').tobytes()+h+b''.join(c)); print(nom, len(L), 'objets', sum(o['triangles'] for o in L), 'triangles')
neufs = [bool((T.query(np.c_[tuple(sommets(b, o))]*[1, 1, 1, .02, .02, .02])[0] > .002).any()) for o in Hn['objets']]
range_('etals', [o for o, n in zip(Hn['objets'], neufs) if n]); range_('reste', [o for o, n in zip(Hn['objets'], neufs) if not n]); print([o['nom'] for o, n in zip(Hn['objets'], neufs) if n])
