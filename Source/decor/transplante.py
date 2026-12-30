"""Reporte la lumiere cuite d'un decor sur le meme decor regenere, quand seules les couleurs et les coordonnees de texture ont change.
python transplante.py ancien.cuit.vmsh[,autre.cuit.vmsh] neuf.vmsh sortie.cuit.vmsh"""
import json
import sys
import numpy as np
from scipy.spatial import cKDTree
from transplante_lit import ouvre, sommets
A, N, S = sys.argv[1:4]
Hn, b = ouvre(N); pos, plus, pire = len(b), [], 0; V, M, Y, Q = [], [], [], []; b = bytearray(b)
for a, o in [(a, o) for H, a in map(ouvre, A.split(',')) for o in H['objets']]:
    if 'lumiere' in o: v, n = sommets(a, o); V.append(v); M.append(n); Y.append(np.frombuffer(a, '<f4', o['sommets']*5, o['lumiere']).reshape(-1, 5)); Q.append(np.frombuffer(a, '<f4', o['sommets']*3, o['debut']+o['sommets']*32).reshape(-1, 3)[:, 0])
V, M, Y, Q = map(np.concatenate, (V, M, Y, Q)); arbre = cKDTree(np.c_[V, M*.02]); loin = 0
for o in Hn['objets']:
    v, n = sommets(b, o); d, k = arbre.query(np.c_[v, n*.02]); loin += int((d > .012).sum()); pire = max(pire, float(d.max())); y = Y[k].astype('<f4').tobytes(); o['lumiere'] = pos; plus.append(y); pos += len(y); z = o['debut']+o['sommets']*32; c = np.frombuffer(bytes(b[z:z+o['sommets']*12]), '<f4').reshape(-1, 3).copy(); c[:, 0] = Q[k]; b[z:z+o['sommets']*12] = c.tobytes()
h = json.dumps(Hn).encode(); open(S, 'wb').write(np.array([len(h)], '<i4').tobytes()+h+bytes(b)+b''.join(plus)); print('REPORT', sum(o['sommets'] for o in Hn['objets']), 'sommets', loin, 'eloignes, pire ecart', round(pire, 4), 'm')
