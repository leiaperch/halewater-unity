"""Range chaque sommet de Bran dans une matiere, par sa couleur d'origine, sa place et ses voisins. Ecrit sortie/matieres.npz.
0 peau, 1 poil, 2 chemise, 3 tablier, 4 gants, 5 pantalon, 6 bottes, 7 interieur"""
import numpy as np
import scipy.sparse as sp
from PIL import Image
d = np.load('sortie/bran.npz'); V, T, U, Q, W, OS = d['bran_V'], d['bran_T'], d['bran_U'], d['bran_Q'], d['bran_W'], list(d['os']); n = len(V)
def lin(f): i = np.asarray(Image.open(f).convert('RGB'))/255.; return np.where(i < .04045, i/12.92, ((i+.055)/1.055)**2.4)
IM = [lin('sortie/src_bran_corps_raccord.png'), lin('sortie/src_bran_couleur_raccord.png')]
b = np.random.default_rng(1).dirichlet([1, 1, 1], 24); C = np.zeros((len(T), 3))
for q in (0, 1):
    k = Q == q; uv = np.einsum('sj,tjc->tsc', b, U[k]) % 1; h = IM[q].shape[0]; C[k] = IM[q][((1-uv[..., 1])*h).astype(int) % h, (uv[..., 0]*h).astype(int) % h].mean(1)
def om(j): return W[:, [i for i, o in enumerate(OS) if any(o.endswith(x) for x in j)]].sum(1)[T].mean(1)
P = V[T].mean(1); x, y, z = P.T; s = C.sum(1)+1e-4; r, g, bl = (C/s[:, None]).T; L = s/3
bras = om(['Arm', 'ForeArm', 'Hand', 'HandIndex1', 'HandIndex2', 'HandIndex3', 'HandIndex4']); main = om(['Hand', 'HandIndex1', 'HandIndex2', 'HandIndex3', 'HandIndex4']); tete = om(['Head', 'HeadTop_End', 'Neck'])
def G(v, m, e): return -((v-m)/e)**2
E = np.full((len(T), 8), -9.); vert = (g-r)*8; roux = r-g
E[:, 0] = G(roux, .37, .10)+G(np.log(L), np.log(.12), .8)
E[:, 1] = G(roux, .05, .06)+G(np.log(L), np.log(.05), .8)-6*(tete < .3)
E[:, 2] = G(roux, .07, .055)+G(np.log(L), np.log(.03), .8)
E[:, 3] = G(roux, .29, .10)+G(np.log(L), np.log(.05), .9)-4*(tete > .8)
E[:, 4] = E[:, 3]+0; E[:, 5] = G(roux, .08, .08)+G(np.log(L), np.log(.012), .9); E[:, 6] = E[:, 3]+0
bas = z < .52; E[~(z < .85), 5] = -9; E[~bas, 6] = -9; E[(z < .44), 3] = -9; E[z < .9, 2] = -9; E[:, 4] = np.where(bras > .6, E[:, 4], -9); E[bras > .6, 3] = -9; E[main > .5, 4] = 0
E[main > .5, 0] = -9; E[(z < 1.0) & (bras < .5), 0] = -9; E[(bras < .5) & (tete < .2) & (abs(y) > .13), 0] = -9; E[bras > .6, 5] = -9; E[z > 1.66, 2:7] = -9; E[(tete > .75) & (z > 1.56), 2:7] = -9; E[Q == 2] = -9; E[Q == 2, 7] = 0
# Bras : la manche, puis la peau, puis le gant, le long de l'avant-bras.
for c in ('Left', 'Right'):
    a, b_ = (d['repos'][OS.index('mixamorig:'+c+k)][:3, 3] for k in ('ForeArm', 'Hand')); u = (b_-a)/np.linalg.norm(b_-a); t = (P-a)@u; k = om([c+j for j in ('Arm', 'ForeArm', 'Hand', 'HandIndex1', 'HandIndex2', 'HandIndex3', 'HandIndex4')]) > .6
    E[k & (t < -.01)] = [-9, -9, 0, -9, -9, -9, -9, -9]; E[k & (t > .03) & (t < .125)] = [0, -9, -9, -9, -9, -9, -9, -9]; E[k & (t > .15)] = [-9, -9, -9, -9, 0, -9, -9, -9]
torse = (bras < .6) & (tete < .75) & (z > .9); E[torse & (z < 1.362), 0] = -9; E[torse & (x < -.03), 0] = -9; E[torse, 1] = -9; E[(bras < .6) & (z < 1.02), 2] = -9
E[(tete > .5) & (z > 1.52) & (x > .02), 2:7] = -9; E[(z > .45) & (z < .56) & (np.hypot(x, abs(y)-.13) > .135), 3] = 0; E[(z > .535), 6] = -9
E = np.maximum(E, -9)
a = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); a.sort(1); f = np.tile(np.arange(len(T)), 3); o = np.lexsort((a[:, 1], a[:, 0])); a, f = a[o], f[o]; m = (a[1:] == a[:-1]).all(1); p = np.stack([f[1:][m], f[:-1][m]], 1)
nf = np.cross(V[T[:, 1]]-V[T[:, 0]], V[T[:, 2]]-V[T[:, 0]]); nf /= np.linalg.norm(nf, axis=1, keepdims=True)+1e-12; w = np.exp(-np.sum((nf[p[:, 0]]-nf[p[:, 1]])**2, 1)*3-np.sum((C[p[:, 0]]-C[p[:, 1]])**2, 1)*30)
A = sp.coo_matrix((np.r_[w, w], (np.r_[p[:, 0], p[:, 1]], np.r_[p[:, 1], p[:, 0]])), (len(T),)*2).tocsr(); S = np.exp(E); S /= S.sum(1, keepdims=True); X = S.copy()
for _ in range(60): X = S*np.exp(1.6*(A@X)); X /= X.sum(1, keepdims=True)
M = X.argmax(1)
import scipy.sparse.csgraph as cg
for tour in range(3):
    k = M[p[:, 0]] == M[p[:, 1]]; nb, c = cg.connected_components(sp.coo_matrix((np.ones(k.sum()), (p[k, 0], p[k, 1])), (len(T),)*2), False); t = np.bincount(c); petit = t[c] < 90
    if not petit.any(): break
    for _ in range(40):
        vote = np.zeros((len(T), 8)); ok = ~petit; q = ok[p[:, 0]]; np.add.at(vote, (p[q, 1], M[p[q, 0]]), 1); q = ok[p[:, 1]]; np.add.at(vote, (p[q, 0], M[p[q, 1]]), 1); j = petit & (vote.sum(1) > 0)
        if not j.any(): break
        M[j] = vote[j].argmax(1); petit = petit & ~j
ta = tete; cou = np.abs(y) < .085
M[(M == 2) & (z > 1.49) & (x > .035) & cou] = 1; M[(M == 1) & (z < 1.53) & ((x < .0) | (abs(y) > .09))] = 2; M[(M == 0) & (z < 1.48) & (z > 1.2) & (bras < .5) & ~cou] = 2; M[(M == 1) & (x < .0) & (z < 1.50)] = 0
M[(M == 5) & (z < .30)] = 6; M[(M == 5) & (z > .56)] = 3; M[(M == 6) & (z > .335)] = 5
M[(M == 1) & (x > .06) & (z > 1.665) & (z < 1.715)] = 0; M[np.isin(M, (0, 1, 7)) & (z > 1.36) & (z < 1.525) & (np.hypot(x+.03, y) > np.where(x > .02, .105, .088)) & (bras < .5)] = 2; M[(M == 7) & (x < .05)] = 0
np.savez('sortie/matieres.npz', M=M, C=C); print(np.bincount(M, minlength=8))
