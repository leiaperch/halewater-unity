"""ranger_piece.py nom dossier : pose l'interieur cuit et ses reperes, en axes Unity. Les lueurs proches du foyer sont reunies pour les reflets ; les lanternes de la rue suivent, les plus proches d'abord."""
import json, shutil, sys
import numpy as np
import lire
N, A = sys.argv[1:3]; F = json.load(open(f'sortie/{N}.json')); P = F['piece']; V = lambda p: dict(x=float(p[0]), y=float(p[2]), z=float(p[1])); g = np.random.default_rng(5)
feu = [f for f in F['feux'] if f.get('flamme') == 2]; L = [dict(p=np.mean([f['p'] for f in feu], 0), f=sum(f['f'] for f in feu))] if feu else []
rue = sorted(json.load(open('sortie/objets.json'))['feux'], key=lambda f: np.linalg.norm(np.subtract(f['p'], P['porte'])))
L += [f for f in F['feux'] if f.get('flamme') != 2]+rue; L = L[:12]
flammes, etincelles = [], []
for nom, m, p, n, uv, c, i in lire.charge(f'sortie/{N}.vmsh'):
    if nom != 'Braises': continue
    h = p[(c[:, 1] > .6) & (n[:, 1] > .2)]; k = h[g.permutation(len(h))]; pris = []
    for q in k:
        if all(np.hypot(*(q-r)[[0, 2]]) > .075 for r in pris): pris.append(q)
        if len(pris) == 12: break
    m0 = np.mean(pris, 0); R = max(np.hypot(*(q-m0)[[0, 2]]) for q in pris)
    flammes += [dict(x=float(q[0]), y=float(q[1])-.02, z=float(q[2]), force=float(1.15-.7*np.hypot(*(q-m0)[[0, 2]])/R)) for q in pris]; etincelles += [dict(x=float(q[0]), y=float(q[1])+.03, z=float(q[2]), force=1) for q in pris]
fu = [f for q in ('rue', 'loin') for f in json.load(open(f'sortie/{q}.json'))['fumees']]
json.dump(dict(soleil=V(P.get('soleil') or [0, 0, 0]), feux=[dict(**V(f['p']), force=float(f['f']), flamme=f.get('flamme') or 0) for f in L], fumees=[V(f) for f in fu], bougies=[V(b) for b in F.get('bougies', [])], flammes=flammes, etincelles=etincelles, vapeurs=[dict(**V(v[:3]), force=v[3]) for v in P.get('vapeurs', [])], **{k: V(P[k]) for k in ('mini', 'maxi', 'centre', 'porte', 'depart')}, **{k: P[k] for k in ('lacet', 'exposition', 'jour', 'lampes', 'facade')}), open(f'{A}/reperes_{N}.json', 'w'))
shutil.copy(f'sortie/{N}.cuit.vmsh', f'{A}/{N}.vmsh'); shutil.copy('../matieres.json', A); print(N, len(L), 'feux', len(flammes), 'flammes')
