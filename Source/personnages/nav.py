"""Grille de marche de la rue et des pièces, tirée des maillages livrés. Une case est libre si le sol y est dallé et si rien ne dépasse entre 0,25 et 1,7 m."""
import sys, json, numpy as np
from pathlib import Path
from scipy import ndimage as nd
D = Path(__file__).resolve().parents[2] / 'Assets/_Project/Art/Decor'; sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'decor')); import lire
PIECES = ['chapelle', 'forge', 'herboristerie', 'maison', 'recensement', 'taverne', 'thermes']
def seme(V, T, pas):
    """Points assez serrés sur chaque triangle pour marquer toutes les cases qu'il traverse."""
    A, B, C = V[T[:, 0]], V[T[:, 1]], V[T[:, 2]]; l = np.maximum(np.linalg.norm(B-A, axis=1), np.linalg.norm(C-A, axis=1)); R = []
    for n, k in ((1, l < pas), (4, (l >= pas) & (l < 4*pas)), (16, (l >= 4*pas) & (l < 16*pas)), (60, l >= 16*pas)):
        if not k.any(): continue
        for u in np.linspace(0, 1, n+1):
            for v in np.linspace(0, 1-u, max(1, round((1-u)*n))+1): R.append(A[k]*(1-u-v)+B[k]*u+C[k]*v)
    return np.concatenate(R)
def grille(nom, p=.2):
    rue = nom == 'rue'
    if rue: x0, z0, nx, nz, sol = -21., -14.4, 172, 176, 0.
    else:
        r = json.loads((D/f'reperes_{nom}.json').read_text()); a, b = r['mini'], r['maxi']; f = (lambda q, i: q[i] if isinstance(q, list) else q['xyz'[i]]); x0, z0 = f(a, 0)-.2, f(a, 2)-.2; nx, nz = int((f(b, 0)+.2-x0)/p)+1, int((f(b, 2)+.2-z0)/p)+1; sol = f(a, 1)
    S, O = np.zeros((nz, nx), bool), np.zeros((nz, nx), bool)
    for fic in (('sol', 'rue', 'objets') if rue else (nom,)):
        for o in lire.charge(str(D/f'{fic}.vmsh')):
            n, m, V, T = o[0], o[1], np.asarray(o[2]), np.asarray(o[6]).reshape(-1, 3); est = (fic == 'sol' and m == 'pave') if rue else True
            c = V[T]; k = (c[..., 0].max(1) > x0) & (c[..., 0].min(1) < x0+nx*p) & (c[..., 2].max(1) > z0) & (c[..., 2].min(1) < z0+nz*p) & (c[..., 1].min(1) < sol+1.7)
            if fic == 'sol' and not est or not k.any(): continue
            P = seme(V, T[k], p*.8);
            if n.startswith('Lierre'): P = P[~((P[:, 0] > 7.65) & (P[:, 0] < 9.4) & (P[:, 2] > -2.6) & (P[:, 2] < -2.1))]  # rideau retiré dans Unity
            i, j = ((P[:, 0]-x0)/p).astype(int), ((P[:, 2]-z0)/p).astype(int); d = (i >= 0) & (i < nx) & (j >= 0) & (j < nz); h = P[:, 1]-sol
            s = d & (np.abs(h) < .2) if est else d & False; S[j[s], i[s]] = True
            if fic != 'sol' and m not in ('eau thermale', 'vapeur', 'lueur'): s = d & (h > .25) & (h < 1.7); O[j[s], i[s]] = True
    S = nd.binary_closing(S, iterations=2, border_value=0); L = S & ~O; e, n = nd.label(L); g = np.bincount(e.ravel())[1:].argmax()+1; return x0, z0, p, L, e == g
for nom in sys.argv[1:] or ['rue']+PIECES:
    x0, z0, p, L, G = grille(nom); (D/f'nav_{nom}.json').write_text(json.dumps(dict(x0=x0, z0=z0, pas=p, large=L.shape[1], haut=L.shape[0], cases=''.join('1' if v else '0' for v in G.ravel()))))
    print(nom, 'x0', round(x0, 1), 'z0', round(z0, 1), 'libre', round(G.sum()*p*p, 1), 'm2'); q = 3 if nom == 'rue' else 2
    for j in range(G.shape[0]//q-1, -1, -1): print(f"{z0+j*q*p:6.1f} "+''.join('.' if G[j*q:j*q+q, i*q:i*q+q].mean() > .6 else '#' for i in range(G.shape[1]//q)))
