"""Creuse la masse sculptee des cheveux et de la barbe, puis y plante des meches en rubans. Ecrit sortie/tete.npz (sommets corriges) et sortie/poils.npz.
Repere du modele : x devant, y vers sa gauche, z en haut, en metres."""
import sys
import numpy as np
import scipy.sparse as sp
from scipy.spatial import cKDTree
sys.path.insert(0, '../decor')
from forme import fbm
d = np.load('sortie/bran.npz'); V, T, M = d['bran_V'].copy(), d['bran_T'], np.load('sortie/matieres.npz')['M']; g = np.random.default_rng(36); n = len(V)
OEIL = np.array([.071, -.007, 1.673])
def lisse(a, b, x): x = np.clip((x-a)/(b-a), 0, 1); return x*x*(3-2*x)
def unit(v): return v/np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
# Les couleurs coupent les sommets en double : on raisonne sur les points confondus.
cle, inv = np.unique(np.round(V, 5), axis=0, return_inverse=True); inv = inv.ravel(); nb = len(cle); Tk = inv[T]
e = np.concatenate([Tk[:, [0, 1]], Tk[:, [1, 2]], Tk[:, [2, 0]]]); e = e[e[:, 0] != e[:, 1]]; A = sp.coo_matrix((np.ones(len(e)*2), (np.r_[e[:, 0], e[:, 1]], np.r_[e[:, 1], e[:, 0]])), (nb, nb)).tocsr(); A.data[:] = 1; deg = np.maximum(A.sum(1).A1 if hasattr(A.sum(1), 'A1') else np.asarray(A.sum(1)).ravel(), 1)
def normales(P): N = np.zeros((nb, 3)); f = np.cross(P[Tk[:, 1]]-P[Tk[:, 0]], P[Tk[:, 2]]-P[Tk[:, 0]]); [np.add.at(N, Tk[:, j], f) for j in range(3)]; return unit(N)
P0 = cle.copy(); poil = np.zeros(nb); vu = np.zeros(nb); [np.add.at(poil, Tk[:, j], (M == 1)*1.) for j in range(3)]; [np.add.at(vu, Tk[:, j], 1.) for j in range(3)]; k = poil/np.maximum(vu, 1); bord = (k > 0) & (k < .99); H = k > .99
N0 = normales(P0); Ns = N0.copy()
for _ in range(12): Ns = unit(Ns+(A@Ns)/deg[:, None])
dist = cKDTree(P0[(k < .99) & (P0[:, 2] > 1.4)]).query(P0)[0]*H
x, y, z = P0.T; q = P0-OEIL
barbe = H & (z < 1.645) & (x > -.005-.0*z); sourcil = H & (x > .06) & (z > 1.665) & (z < 1.715); haut = H & ~barbe & ~sourcil
menton = lisse(1.60, 1.53, z)*lisse(.03, .075, x); prof = np.where(barbe, .004+.017*menton+.006*lisse(.09, .115, x), 0)+np.where(haut, .003+.013*lisse(1.735, 1.775, z)+.010*lisse(.04, .10, x)*lisse(1.70, 1.74, z), 0)
P = P0-Ns*np.minimum(prof, dist*1.1)[:, None]
for i in range(60):
    m = (A@P)/deg[:, None]; P = np.where((barbe | haut)[:, None], P+(m-P)*(.55 if i % 2 == 0 else -.4 if i < 40 else .3), P)
N1 = normales(P); Nd = N1.copy()
for _ in range(6): Nd = unit(Nd+(A@Nd)/deg[:, None])
V = P[inv]; print('creuse', (np.linalg.norm(P-P0, axis=1)[barbe]*1000).max().round(1), 'mm barbe', (np.linalg.norm(P-P0, axis=1)[haut]*1000).max().round(1), 'mm cheveux', barbe.sum(), haut.sum(), sourcil.sum())
np.savez('sortie/tete.npz', V=V, poil=(k*(barbe | haut | sourcil))[inv], barbe=barbe[inv], sourcil=sourcil[inv], prof=np.linalg.norm(P-P0, axis=1)[inv])
F = Tk[k[Tk].any(1) & (P0[Tk][:, :, 2].min(1) > 1.49)]; surf = np.linalg.norm(np.cross(P[F[:, 1]]-P[F[:, 0]], P[F[:, 2]]-P[F[:, 0]]), axis=1)/2; Fb = barbe[F].sum(1) > 1; Fs = sourcil[F].sum(1) > 1; Fh = ~Fb & ~Fs
arbre0, arbre1 = cKDTree(P0), cKDTree(P)
def surface(X, arbre, PP, NN, kv=6):
    """Hauteur signee au-dessus d'une surface et sa normale, par les points voisins."""
    dd, i = arbre.query(X, kv); w = 1/(dd+.0015)**2; w /= w.sum(1, keepdims=True); nn = unit((NN[i]*w[..., None]).sum(1)); return ((X-PP[i])*NN[i]).sum(-1)@np.ones(kv)*0+(((X[:, None]-PP[i])*NN[i]).sum(-1)*w).sum(1) if X.ndim == 2 and False else (((X[:, None]-PP[i])*NN[i]).sum(-1)*w).sum(1), nn
def tirer(fa, s, nombre):
    j = g.choice(len(fa), nombre, p=s/s.sum()); b = g.dirichlet([1, 1, 1], nombre); f = fa[j]; return (P[f]*b[..., None]).sum(1), unit((Nd[f]*b[..., None]).sum(1)), (k[f]*b).sum(1)
def sens(X, N, genre):
    x, y, z = X.T; s = np.sign(y+.007)*lisse(0, .02, np.abs(y+.007)); u = np.zeros_like(X)
    if genre == 'barbe':
        me = lisse(.085, .115, x)*lisse(1.575, 1.55, z); mo = lisse(.095, .11, x)*lisse(1.592, 1.6, z)
        u[:] = np.stack([.30+.25*me, -.10*s-.35*s*me, -1+0*x], 1); u = u*(1-mo)[:, None]+np.stack([.15+0*x, .95*s, -.75+0*x], 1)*mo[:, None]
    elif genre == 'cheveux':
        dessus = lisse(1.735, 1.765, z); nuque = lisse(1.70, 1.62, z)*lisse(.0, -.04, x); av = lisse(.05, .10, x)*dessus
        cote = np.stack([-.85+0*x, 0*x, -.50+0*x], 1); des = np.stack([-1+0*x, -.62+0*x, .05+.12*av], 1); nu = np.stack([-.2+0*x, -.12*s, -1+0*x], 1)
        u = cote*(1-dessus)[:, None]+des*dessus[:, None]; u = u*(1-nuque)[:, None]+nu*nuque[:, None]
    else: u = np.stack([-.15+0*x, .95*s, .38-.75*lisse(.035, .06, np.abs(y+.007))], 1)
    t = unit(u-N*(u*N).sum(1, keepdims=True)); e = np.cross(N, t); a = .34*fbm(X*np.array([30, 30, 30.]), 1., 3, 3)+g.normal(0, .08, len(X)); a = a*(1.0 if genre != 'sourcil' else .5); return t*np.cos(a)[:, None]+e*np.sin(a)[:, None]
R = {c: [] for c in ('p', 'n', 't', 'uv', 'c', 'i', 'corps')}; tot = 0
def planter(fa, genre, nombre, pas, longueur, largeur, dessus, tuiles):
    """dessus(X, couche) : hauteur visee au-dessus de la peau creusee, bornee par la forme d'origine."""
    global tot
    s = np.linalg.norm(np.cross(P[fa[:, 1]]-P[fa[:, 0]], P[fa[:, 2]]-P[fa[:, 0]]), axis=1); X, N, dens = tirer(fa, s, nombre); dens = dens+.35*fbm(X*160, 1., 2, 9); garde = g.random(nombre) < lisse(.12, .75, dens); X, N, dens = X[garde], N[garde], lisse(.2, 1., dens[garde]); m = len(X)
    couche = g.random(m); L = longueur(X)*g.uniform(.72, 1.15, m)*(.45+.55*dens); D = sens(X, N, genre); pts, nor, tan = [X-N*.0012], [N], [D]; Y = X.copy(); plein = np.maximum(surface(X, arbre0, P0, Ns)[0]*-1, .0)
    for i in range(pas):
        f = (i+1)/pas; h1, n1 = surface(Y, arbre1, P, Nd); D2 = sens(Y, n1, genre) if i % 2 == 1 else D; D = unit(D*.55+D2*.45)
        vise = dessus(Y, couche, f, plein); leve = np.clip((vise-h1)/(L/pas), -.75, .85); Y = Y+(D+n1*leve[:, None])/np.sqrt(1+leve**2)[:, None]*(L/pas)[:, None]
        if genre == 'barbe': Y = Y+np.array([0, 0, -1.])*(.0009*f)
        pts.append(Y.copy()); nor.append(n1); tan.append(D)
    pts = np.stack(pts, 1); nor = np.stack(nor, 1); t = np.gradient(pts, axis=1); t = unit(t); roul = g.normal(0, .30, m); c = np.cross(nor, t); c = unit(c); nn = unit(np.cross(t, c)); c = c*np.cos(roul)[:, None, None]+nn*np.sin(roul)[:, None, None]
    w = largeur*g.uniform(.7, 1.25, m)*(.5+.5*dens); W_ = w[:, None]*np.array([1-.35*(i/pas)**2 for i in range(pas+1)])[None]; a, b = pts-c*W_[..., None]/2, pts+c*W_[..., None]/2; q = np.stack([a, b], 2).reshape(m, -1, 3)
    tu = g.choice(tuiles, m); mir = g.random(m) < .5; v = np.broadcast_to(np.linspace(0, 1, pas+1), (m, pas+1)); uu = np.stack([np.where(mir, 1, 0)[:, None]+0*v, np.where(mir, 0, 1)[:, None]+0*v], 2); uv = np.stack([(tu[:, None, None]+.03+.94*uu)/8, np.repeat(v[..., None], 2, 2)], -1).reshape(m, -1, 2)
    base = np.repeat(nor, 2, 1); lar = np.stack([-c, c], 2).reshape(m, -1, 3); base = unit(base+lar*.35); f = np.repeat(v, 2, 1); gris = np.repeat(gris_de(X, genre)[:, None], 2*(pas+1), 1)
    R['p'].append(q.reshape(-1, 3)); R['n'].append(base.reshape(-1, 3)); R['t'].append(np.repeat(t, 2, 1).reshape(-1, 3)); R['uv'].append(uv.reshape(-1, 2)); R['c'].append(np.stack([f, np.repeat(g.random(m)[:, None], f.shape[1], 1), np.repeat(couche[:, None], f.shape[1], 1), gris], -1).reshape(-1, 4)); R['corps'].append(np.repeat(arbre1.query(X)[1], 2*(pas+1)))
    j = np.arange(m)[:, None]*(2*(pas+1))+np.arange(pas)[None]*2; j = j.reshape(-1)+tot; R['i'].append(np.concatenate([np.stack([j, j+2, j+1], 1), np.stack([j+1, j+2, j+3], 1)])); tot += m*2*(pas+1); print(genre, m, 'meches', m*pas*2, 'triangles')
def gris_de(X, genre):
    x, y, z = X.T
    if genre == 'cheveux': return np.clip(.34*lisse(1.735, 1.69, z)*lisse(-.06, .03, x)+.06+g.normal(0, .10, len(X)), 0, 1)
    if genre == 'barbe': return np.clip(.07+.50*lisse(1.57, 1.54, z)*lisse(.016, .004, np.abs(np.abs(y+.007)-.017))+.12*lisse(1.60, 1.63, z)+g.normal(0, .11, len(X)), 0, 1)
    return np.clip(g.normal(.08, .06, len(X)), 0, 1)
hb = lambda X, c, f, pl: (.0015+(pl*1.08+.0015)*(.25+.75*c)*np.minimum(1, f*1.7))
planter(F[Fb], 'barbe', 7000, 4, lambda X: .010+.009*lisse(1.60, 1.55, X[:, 2])*lisse(.03, .085, X[:, 0])-.004*lisse(1.53, 1.515, X[:, 2])+.007*lisse(.095, .11, X[:, 0])*lisse(1.59, 1.60, X[:, 2]), .0046, hb, [4, 5, 6])
planter(F[Fh], 'cheveux', 7600, 5, lambda X: .016+.046*lisse(1.735, 1.765, X[:, 2])+.012*lisse(1.68, 1.735, X[:, 2])-.006*lisse(1.66, 1.63, X[:, 2]), .0056, lambda X, c, f, pl: (.0008+(np.minimum(pl, .021)*(1-.35*f)+.0008)*(.15+.85*c)*np.minimum(1, f*2.6)), [0, 1, 2, 3])
def ruban(X, N, D, L, larg, pas, monte, tuiles, gris, courbe=0.):
    """Brins poses un a un : sourcils, cils, avant-bras, meches folles."""
    global tot
    m = len(X); D = unit(D-N*(D*N).sum(1, keepdims=True)); f = np.linspace(0, 1, pas+1); pts = X[:, None]+D[:, None]*(L[:, None]*f)[..., None]+N[:, None]*(monte[:, None]*L[:, None]*(f-courbe*f*f))[..., None]; t = unit(np.gradient(pts, axis=1)); nor = np.repeat(N[:, None], pas+1, 1); c = unit(np.cross(nor, t)); r = g.normal(0, .35, m)[:, None, None]; c = c*np.cos(r)+unit(np.cross(t, c))*np.sin(r); W_ = (larg*g.uniform(.7, 1.3, m))[:, None, None]
    q = np.stack([pts-c*W_/2, pts+c*W_/2], 2).reshape(-1, 3); tu = g.choice(tuiles, m)[:, None, None]; v = np.broadcast_to(f[None, :, None], (m, pas+1, 2)); uu = np.broadcast_to(np.array([0., 1]), v.shape); R['p'].append(q); R['n'].append(np.repeat(nor, 2, 1).reshape(-1, 3)); R['t'].append(np.repeat(t, 2, 1).reshape(-1, 3)); R['uv'].append(np.stack([(tu+.03+.94*uu)/8, v], -1).reshape(-1, 2))
    s = 2*(pas+1); R['c'].append(np.stack([v.reshape(m, -1), np.repeat(g.random(m)[:, None], s, 1), np.ones((m, s)), np.repeat(np.broadcast_to(gris, m)[:, None], s, 1)], -1).reshape(-1, 4)); R['corps'].append(np.repeat(arbre1.query(X)[1], s)); j = (np.arange(m)[:, None]*s+np.arange(pas)[None]*2).reshape(-1)+tot; R['i'].append(np.concatenate([np.stack([j, j+2, j+1], 1), np.stack([j+1, j+2, j+3], 1)])); tot += m*s
def poser(Y, Z):
    """Point du visage vu de face a (y, z)."""
    a = P[(P[:, 0] > .05) & (P[:, 2] > 1.60) & (P[:, 2] < 1.75)]; b = Nd[(P[:, 0] > .05) & (P[:, 2] > 1.60) & (P[:, 2] < 1.75)]; dd, i = cKDTree(a[:, 1:]).query(np.stack([Y, Z], 1), 5); w = 1/(dd+1e-4); w /= w.sum(1, keepdims=True); return np.stack([(a[i, 0]*w).sum(1), Y, Z], 1), unit((b[i]*w[..., None]).sum(1))
for s in (-1, 1):
    m = 330; t = g.random(m)**.9; h = g.uniform(-1, 1, m); Y = -.007+s*(.0165+.047*t); Z = 1.6885+.0135*np.sin(np.clip(t/.72, 0, 1)*1.57)-.0165*np.clip((t-.62)/.38, 0, 1)**1.5+h*(.0052-.0032*t); X, N = poser(Y, Z); pente = .55-1.15*lisse(.25, .95, t)-.35*h
    ruban(X-N*.0005, N, np.stack([0*t, s*np.ones(m), pente+g.normal(0, .15, m)], 1), g.uniform(.0085, .013, m)*(1-.3*t), .0034, 3, np.full(m, .33), [3, 6, 7], .05, .8)
vi = np.zeros(nb, bool); vi[Tk[M == 7]] = True; vp = np.zeros(nb, bool); vp[Tk[M == 0]] = True; L_ = vi & vp
for o, s in (('oeil_d', 1), ('oeil_g', -1)):
    c = d[o+'_V'].mean(0); q = P[L_ & (np.linalg.norm(P-c, axis=1) < .03) & (P[:, 2] > c[2]+.0015)]; q = q[np.argsort(q[:, 1])]; m = 46; X = np.stack([np.interp(np.linspace(q[0, 1], q[-1, 1], m), q[:, 1], q[:, j]) for j in range(3)], 1) if len(q) > 3 else X[:0]; print(o, len(q), 'points de paupiere')
    if len(X): e = (X[:, 1]-c[1])/.016; ruban(X, np.tile([0, 0, 1.], (len(X), 1)), np.stack([1+0*e, .75*e, 0*e], 1), np.full(len(X), .0062)*(1-.25*np.abs(e)), .0026, 3, np.full(len(X), .15), [7], 0., -2.2)
bras = np.array([o.endswith('ForeArm') for o in d['os']]); wb = np.zeros(nb); wb[inv] = d['bran_W'][:, bras].sum(1); fa = Tk[(M == 0) & (wb[Tk].min(1) > .3)]
s = np.linalg.norm(np.cross(P[fa[:, 1]]-P[fa[:, 0]], P[fa[:, 2]]-P[fa[:, 0]]), axis=1); X, N, _ = tirer(fa, s, 1500); garde = (N[:, 0] > -.55) & (fbm(X*40, 1., 2, 4)+g.normal(0, .3, len(X)) > -.25); X, N = X[garde], N[garde]; m = len(X); ruban(X-N*.0004, N, np.stack([.25+g.normal(0, .2, m), np.sign(X[:, 1])*.45, -1+0*X[:, 0]], 1), g.uniform(.010, .017, m), .0052, 3, np.full(m, .30), [7], .0, .75)
for fa, genre, nb_, lo in ((F[Fh], 'cheveux', 260, .030), (F[Fb], 'barbe', 260, .015)):
    s = np.linalg.norm(np.cross(P[fa[:, 1]]-P[fa[:, 0]], P[fa[:, 2]]-P[fa[:, 0]]), axis=1); X, N, _ = tirer(fa, s, nb_); X = X-N*(surface(X, arbre0, P0, Ns)[0]*.75)[:, None]; m = len(X); ruban(X, N, sens(X, N, genre)+g.normal(0, .25, (m, 3)), g.uniform(.7, 1.2, m)*lo, .005, 4, g.uniform(.15, .45, m), [7], .1, .7)
print(tot, 'sommets de poils', sum(len(q) for q in R['i']), 'triangles')
np.savez('sortie/poils.npz', **{c: np.concatenate(v) for c, v in R.items()}, cle=cle, inv=inv)
