"""Thermes, au plan du jeu : bassin d'eau chaude sous une coupole de cuivre ouverte, arcades, mosaique et vasques de bronze."""
import os
import numpy as np
from forme import Lot, UP, fbm, rot
from bati import Cadre, pose
from maconnerie import assises, claveaux, decoupe, ecoincon
from forme import mur
from auberge import drap, tonneau, vaisselle
from objets import ROND, cage, caisse, seau
from forge import chaine, dalles
from salle import EP, Salle

H, NAIS, COL = 5.6, 3.2, .24
S = Salle(11.5, 6.5, H, dict(sud=[(0., 1.6, 0., 3.75), (-2.5, 1.6, 1.25, 3.75), (2.5, 1.6, 1.25, 3.75)]), pans=False)
BX, BY, BC = 2.7, 1.4, .929
FOND, EAU = -1.12, -.09
DA, DB, DC, DZ = 2.9, 1.4, .905, H+.12


def boite(p, F, G, tuile=1.5, dec=0.):
    """Solide a six faces entre deux quadrilateres en regard."""
    c = (np.mean(F, 0)+np.mean(G, 0))/2
    for q in [F, G]+[np.stack([F[i], F[(i+1) % 4], G[(i+1) % 4], G[i]]) for i in range(4)]:
        q = np.asarray(q, float); e = 1 if np.cross(q[1]-q[0], q[2]-q[0])@(q.mean(0)-c) > 0 else -1; a = np.linalg.norm(q[1]-q[0]); b = np.linalg.norm(q[2]-q[1])
        p.quads(q[None, ::e], (np.array([[[0, 0], [a, 0], [a, b], [0, b]]])/tuile+dec)[:, ::e])


def arcade(L, g, o, U, l, fl, ep=.46):
    """Mur perce d'un arc en anse de panier, de l'axe d'une colonne a l'axe de la suivante."""
    o, U = np.asarray(o, float), np.asarray(U, float); C = Cadre(o, U); a, b = COL, l-COL; m, r = (a+b)/2, (b-a)/2; t = np.linspace(0, np.pi, 33); u, z = m-r*np.cos(t), NAIS+fl*np.sin(t)
    k = np.linspace(0, 1, 6)[None]; Uu = np.repeat(u[:, None], 6, 1); Z = z[:, None]+(H-z[:, None])*k; uv = np.stack([Uu, Z], -1)/2
    libre = lambda x, y: (((x-m)/(r+.27))**2+((y-NAIS)/(fl+.27))**2 > 1)
    for s in (1, -1):
        p = L('Arcs Fond', 'mortier suie'); p.grille(C.P(Uu, Z, s*(ep/2-.03)), uv, envers=s < 0)
        Q = (lambda x, y, d, C=C: C.P(x, y, ep/2-.03+np.asarray(d)*.5)) if s > 0 else (lambda x, y, d, C=C: C.P(l-np.asarray(x), y, -(ep/2-.03)-np.asarray(d)*.5))
        q = L('Arcs Pierres', 'pierre thermes'); i = len(q.c); assises(q, Q, a, b, NAIS, H, .3, .52, libre, .01, .01, .008, 2., int(g.integers(999)))
        for c in q.c[i:]: c[..., 1] = g.random(len(c))[:, None]
    n = max(9, int(np.pi*(r+fl)/2/.27)) | 1; ts = np.linspace(0, np.pi, n+1); v = L('Arcs Claveaux', 'pierre thermes')
    for i, (p0, p1) in enumerate(zip(ts[:-1], ts[1:])):
        e = .27+(.07 if i == n//2 else 0)+g.normal(0, .006); h = ep/2+.03+(.03 if i == n//2 else 0)+g.normal(0, .004); q = [(p0+.006, 0), (p1-.006, 0), (p1-.006, e), (p0+.006, e)]; j = len(v.c)
        X = np.array([[m-(r+d)*np.cos(w), NAIS+(fl+d)*np.sin(w)] for w, d in q]); boite(v, C.P(X[:, 0], X[:, 1], h), C.P(X[:, 0], X[:, 1], -h), 1.6, g.random(2)*5)
        for c in v.c[j:]: c[..., 1] = g.random()


def colonne(L, g, x, y):
    c = np.array([x, y, 0.]); p = L('Colonnes', 'pierre thermes'); p.bloc(c+[0, 0, .11], (.66, .66, .24), None, .02, .006, 3, 1.4, 0)
    p.tourne(c+[0, 0, .23], [(.31, 0), (.33, .03), (.33, .07), (.3, .1), (.265, .12), (.26, .16), (.285, .18), (.285, .22), (.25, .25), (.24, .28)], 40, 1.2)
    z = [.51, 1.18, 1.9, 2.62]
    for a, b in zip(z[:-1], z[1:]):
        k = len(p.c); s = int(g.integers(99)); w = np.linspace(a+.006, b-.006, 12); r = .24-.026*((w-.51)/2.1)**1.7; r[[0, -1]] -= .01
        p.tourne(c, list(zip(r, w)), 40, 1.3, bosse=lambda P, s=s: P*np.concatenate([np.repeat(1+.016*fbm(P, 3., 3, s)[..., None], 2, -1), np.ones((*P.shape[:2], 1))], -1))
        for q in p.c[k:]: q[..., 1] = g.random()
    f = lambda P: P*np.concatenate([np.repeat((1+.10*np.clip((P[..., 2]-.1)/.2, 0, 1)*np.maximum(0, np.cos(8*np.arctan2(P[..., 1], P[..., 0])))**.6)[..., None], 2, -1), np.ones((*P.shape[:2], 1))], -1)
    p.tourne(c+[0, 0, 2.62], [(.214, 0), (.235, .015), (.235, .045), (.214, .06), (.216, .1), (.225, .17), (.25, .25), (.29, .32), (.315, .36), (.29, .385), (.25, .39)], 64, .9, bosse=f); p.bloc(c+[0, 0, 3.105], (.62, .62, .17), None, .018, .004, 5, 1.4, 0)
    p.bloc(c+[0, 0, (NAIS+H)/2], (2*COL, 2*COL, H-NAIS), None, .012, .004, 6, 1.6, 2)


HAUT = 3.72   # dessus des claveaux du mur d'entree


def murs(L, g):
    for k, (nom, C) in enumerate(S.C.items()):
        w, trous = S.w[nom], S.trous[nom]; us, zs = np.linspace(0, w, int(w/.3)+1), np.linspace(-.05, H+.02, 20); mur(L('Mortier', 'mortier suie'), C.Pi, us, zs, trous, EP, None, 1.6, .01, k)
        entre = [(x[1], y[0]) for x, y in zip(sorted(trous)[:-1], sorted(trous)[1:])]; lib = lambda u, z, trous=trous, entre=entre: np.all([~((u > a) & (u < b) & (z < HAUT)) for a, b in entre] or [np.ones(np.shape(u), bool)], 0) & (np.all([~((u > a-.3) & (u < b+.3) & (z > (c-.02 if c > .1 else -1)) & (z < e+.32)) for a, b, c, e in trous], 0) if trous else True)
        p = L('Murs Pierres', 'pierre thermes'); A = decoupe(g, 0, w, 0, H, .37, .72, lib)+np.array([.004, -.004, .004, -.004]); dalles(p, C.P, A, .03+g.normal(0, .004, (len(A), 1))+g.normal(0, .0015, (len(A), 4)), .011, g, .0025, 2., -.03)
        for a, b in zip(sorted(t[1] for t in trous)[:-1], sorted(t[0] for t in trous)[1:]):
            z = 0.
            while z < HAUT-.1: h = min(g.uniform(.3, .4), HAUT-z); i = len(p.c); pose(p, C, (a+b)/2, z+h/2, -.01, (b-a-.65 if z < 2.4 else b-a-.72, .1, h-.012), g, .016, 0, tuile=2.); z += h
        for a, b, c, e in trous:
            ecoincon(L('Murs Mortier', 'mortier suie'), C.Pi, a, b, 2.36, e, EP, .92); claveaux(p, C.Pi, a, b, 2.36, max(c, 0), .3, .06, .92, s=int(a*9)); f = L('Grilles', 'fer')
            if c < .1: continue
            pose(p, C, (a+b)/2, c-.05, -EP/2+.06, (b-a+.24, EP+.2, .11), g, .015, 0)
            for u in np.linspace(a, b, 9)[1:-1]: f.balaye(C.P([u, u], [c, 3.7-.9*abs(u-(a+b)/2)], [-.28, -.28]), ROND*.012, tuile=.6)
            for z in (1.7, 2.5): f.poutre(C.P(a, z, -.28), C.P(b, z, -.28), .035, .012, use=.001)
        pose(p, C, w/2, H-.12, .06, (w, .16, .2), g, .03, 0)


def coupole(L, g):
    p = L('Coupole Pierre', 'pierre thermes'); k = DB/DA; c = np.array([0, DC, 0.])
    # Plafond de la travee : du rectangle des arcs a l'ellipse du tambour
    x0, x1, y0, y1 = -3.35, 3.35, -.789-DC, 2.6-DC; a = np.sort(np.r_[np.linspace(0, 2*np.pi, 65), [np.arctan2(y/DB, x/DA) % (2*np.pi) for x in (x0, x1) for y in (y0, y1)]]); sur = lambda v: np.copysign(np.maximum(np.abs(v), 1e-6), v); d = np.stack([np.cos(a)*DA, np.sin(a)*DB], 1); m = np.minimum(np.where(np.signbit(d[:, 0]), x0, x1)/sur(d[:, 0]), np.where(np.signbit(d[:, 1]), y0, y1)/sur(d[:, 1]))[:, None]
    t = np.linspace(0, 1, 4)[None, :, None]; Q = d[:, None]*(1-t)+(d*m)[:, None]*t; p.grille(np.concatenate([Q+c[:2], np.full((*Q.shape[:2], 1), H+.01)], -1), Q/1.6)
    p.tourne(c, [(DA+.02, H-.1), (DA+.16, H-.1), (DA+.16, H), (DA+.02, DZ)][::1], 64, 1.4, k); p.tourne(c, [(DA+.0, H-.1), (DA-.05, H-.05), (DA-.05, H+.02), (DA+.02, H+.05), (DA+.02, H+.3)][::-1], 64, 1.4, k)
    # Tambour ajoure de huit baies
    z0, z1 = H+.3, H+.88; b = np.arange(64); vide = (b % 8 >= 3) & (b % 8 <= 5); th = 2*np.pi*b/64
    R = lambda i, r, z: c+np.array([r*np.cos(th[i % 64]), r*np.sin(th[i % 64])*k, z])
    for r, e in ((DA+.02, True), (DA+.42, False)):
        P = np.array([[R(i, r, z) for i in b] for z in np.linspace(z0, z1, 4)]); uv = np.stack(np.broadcast_arrays(np.arange(65)[None]*.28, np.linspace(z0, z1, 4)[:, None]), -1)/1.6; p.grille(P, uv, fv=True, masque=np.broadcast_to(~vide, (3, 64)), envers=not e)
    for i in b[(b % 8) == 3]:
        for q in ([R(i, DA+.02, z0), R(i, DA+.42, z0), R(i, DA+.42, z1), R(i, DA+.02, z1)], [R(i+3, DA+.42, z0), R(i+3, DA+.02, z0), R(i+3, DA+.02, z1), R(i+3, DA+.42, z1)]): p.quads([q], tuile=1.)
        for z, s in ((z0, 1), (z1, -1)):
            for j in range(3): p.quads([[R(i+j, DA+.02, z), R(i+j, DA+.42, z), R(i+j+1, DA+.42, z), R(i+j+1, DA+.02, z)][::s]], tuile=1.)
    zc = z1+.16; p.tourne(c, [(DA+.02, z1), (DA-.07, z1+.05), (DA-.07, z1+.12), (DA+.02, zc)][::-1], 64, 1.4, k)
    w = np.linspace(0, np.arccos(.17), 18); f, ro = L('Coupole Cuivre', 'cuivre'), 1.72; pr = [(DA*np.cos(v), zc+ro*np.sin(v)) for v in w]; f.tourne(c, pr[::-1], 64, 1.2, k); L('Coupole Dehors', 'suie').tourne(c, [(r+.12, z+.1) for r, z in pr], 48, 1., k)
    for i in range(16):
        q = 2*np.pi*(i+.5)/16; f.balaye([c+np.array([(r-.02)*np.cos(q), (r-.02)*np.sin(q)*k, z-.01]) for r, z in pr], ROND*(.035 if i % 2 else .05), tuile=.8, bouts=False, haut=np.array([-np.sin(q), np.cos(q), 0.]))
    r, z = pr[-1]; f.tourne(c, [(r+.05, z-.06), (r-.05, z-.05), (r-.05, z+.14), (r+.08, z+.16)][::-1], 48, 1., k)
    for j in (6, 12): r, z = pr[j]; n = np.linspace(0, 2*np.pi, 65); f.balaye([c+np.array([(r-.02)*np.cos(v), (r-.02)*np.sin(v)*k, z-.01]) for v in n], ROND*.03, tuile=.8, bouts=False)


def plafonds(L, g):
    b, v = L('Charpente', 'chene suie'), L('Voliges', 'volige suie')
    for x in np.arange(-5.5, 5.6, .5):
        if abs(abs(x)-3.35) > .24: b.poutre((x, -3.3, H-.17), (x, -.9, H-.17), .13, .16, use=.008, n=7, s=int(g.integers(999)))
    for s in (-1, 1):
        for y in np.arange(-.3, 3.2, .5):
            if abs(y-2.6) > .22: b.poutre((s*3.45, y, H-.17), (s*5.8, y, H-.17), .13, .16, use=.008, n=7, s=int(g.integers(999)))
    def planches(x0, x1, y0, y1):
        x = x0
        while x < x1: l = min(g.uniform(.17, .25), x1-x+.02); v.poutre((x+l/2, y0, H-.075+g.normal(0, .003)), (x+l/2, y1, H-.075+g.normal(0, .003)), l-.007, .03, use=.002, n=int((y1-y0)/.3)+3, s=int(g.integers(999))); x += l
    planches(-5.85, 5.85, -3.35, -.8); planches(-5.85, -3.4, -.8, 3.35); planches(3.4, 5.85, -.8, 3.35); planches(-3.4, 3.4, 2.6, 3.35)
    f = L('Coque', 'suie')
    for x0, x1, y0, y1 in ((-6.4, 6.4, -3.9, -.6), (-6.4, -3.1, -.6, 3.9), (3.1, 6.4, -.6, 3.9), (-3.1, 3.1, 2.35, 3.9)): f.quads([[(x0, y1, H+.03), (x1, y1, H+.03), (x1, y0, H+.03), (x0, y0, H+.03)]])


def bassin(L, g):
    A, B, y0, y1 = BX+.32, 3.6, -1.17, 3.0; j = lambda x, y: (np.abs(x) < B) & (y > y0) & (y < y1); cop = lambda x, y: (np.abs(x) < A-.1) & (np.abs(y-BC) < BY+.22)
    x, y = np.arange(-5.8, 5.81, .2), np.arange(-3.7, 3.31, .2); X, Y = np.meshgrid(x, y, indexing='ij'); P = np.stack([X, Y, .0115+.003*fbm(np.stack([X, Y, 0*X], -1), .3, 3, 5)], -1); m = ~cop(X, Y); L('Joints', 'joint').grille(P, np.stack([X, Y], -1)/1.6, masque=m[:-1, :-1] | m[1:, :-1] | m[:-1, 1:] | m[1:, 1:])
    R = np.concatenate([decoupe(g, *q, .5, .62, None) for q in ((-5.75, -B, -3.7, 3.25), (B, 5.75, -3.7, 3.25), (-B, B, -3.7, y0), (-B, B, y1, 3.25))]); e = .0045; R = R+np.array([e, -e, e, -e]); n = len(R); sol = lambda u, v, d: np.stack(np.broadcast_arrays(u, v, d), -1)
    dalles(L('Dalles', 'dalle thermes'), sol, R, .019+g.normal(0, .0012, (n, 1))+g.normal(0, .001, (n, 4)), .006, g, .004, 1.5, -.03)
    # Mosaique : une vague bleue entre deux filets de brique
    pas = .046; gx, gy = np.meshgrid(np.arange(-B+pas/2, B, pas), np.arange(y0+pas/2, y1, pas), indexing='ij'); dx, dy = np.abs(gx)-A, np.abs(gy-BC)-(BY+.32); k = ((dx > 0) | (dy > 0)) & (g.random(gx.shape) > .025); gx, gy, dx, dy = gx[k], gy[k], dx[k], dy[k]
    cote = dx > dy; v = np.where(cote, dx/(B-A), np.where(gy > BC, dy/(y1-BC-BY-.32), dy/(BC-BY-.32-y0))); u = np.where(cote, gy, gx); onde = np.abs(v-.5-.2*np.sin(u*2*np.pi/.55)) < .13; filet = (v < .12) | (v > .88); c = np.where(filet, 2, np.where(onde, 1, 0))
    a = g.normal(0, .05, len(gx)); r = pas/2-.0035+g.normal(0, .0012, len(gx)); z = .0195+g.normal(0, .0007, (len(gx), 4)); q = np.stack([np.stack([gx+r*(np.cos(a)*s-np.sin(a)*t), gy+r*(np.sin(a)*s+np.cos(a)*t), z[:, i]], -1) for i, (s, t) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)))], 1)
    for i, nom in enumerate(('tesselle claire', 'tesselle bleue', 'tesselle brique')): p = L('Mosaique', nom); w = c == i; h = len(p.c); p.quads(q[w], tuile=.5); p.c[h][..., 1] = g.random(w.sum())[:, None]
    # Margelle, parois, fond et emmarchement
    p = L('Margelle', 'pierre thermes')
    for s in (-1, 1):
        for x in np.arange(-A+.32, A-.33, .5333)+.2667: i = len(p.c); p.bloc((x, BC+s*(BY+.15), .03), (.527, .34, .13), None, .022, .004, int(g.integers(999)), 1.4, 0); [w.__setitem__((..., 1), g.random()) for w in p.c[i:]]
        for y in np.linspace(BC-BY-.3, BC+BY+.3, 7)[:-1]+.283: i = len(p.c); p.bloc((s*(BX+.15), y, .03), (.34, .56, .13), None, .022, .004, int(g.integers(999)), 1.4, 0); [w.__setitem__((..., 1), g.random()) for w in p.c[i:]]
    q = L('Bassin', 'pierre thermes'); coins = [(-BX, BC-BY), (BX, BC-BY), (BX, BC+BY), (-BX, BC+BY)]
    for i in range(4):
        a, b = np.array([*coins[(i+1) % 4], 0.]), np.array([*coins[i], 0.]); l = np.linalg.norm(b-a); C = Cadre(a, (b-a)/l); t = np.linspace(-.06, l+.06, int(l/.3)+1); Z = np.linspace(FOND-.05, .02, 5); T, Zz = np.meshgrid(t, Z, indexing='ij'); L('Bassin Mortier', 'mortier suie').grille(C.P(T, Zz, -.03), np.stack([T, Zz], -1)); h = len(q.c); assises(q, lambda u, z, d, C=C: C.P(u, z, np.asarray(d)*.3-.03), 0, l, FOND, -.03, .26, .5, None, .003, .006, 0, 1.6, i)
        for w in q.c[h:]: w[..., 1] = g.random(len(w))[:, None]
    F = decoupe(g, -BX, BX, BC-BY, BC+BY, .4, .5, None)+np.array([.004, -.004, .004, -.004]); n = len(F); dalles(q, sol, F, FOND+g.normal(0, .002, (n, 4)), .006, g, .003, 1.6, FOND-.03)
    for i in range(3): h = -.36-.25*i; q.bloc((-BX+.17+.34*i, BC, (h+FOND)/2), (.34, 2*BY-.02, h-FOND), None, .02, .005, i, 1.5, 0)
    X, Y = np.meshgrid(np.linspace(-BX-.02, BX+.02, 37), np.linspace(BC-BY-.02, BC+BY+.02, 21), indexing='ij'); L('Eau du bassin', 'eau thermale').grille(np.stack([X, Y, 0*X+EAU], -1), np.stack([X, Y], -1))


def vasque(L, g, x, y):
    c = np.array([x, y, .02]); p = L('Vasques Pieds', 'pierre thermes'); p.bloc(c+[0, 0, .05], (.46, .46, .12), None, .015, .004, 2, 1.2, 0); p.tourne(c+[0, 0, .11], [(.2, 0), (.2, .04), (.15, .08), (.11, .16), (.1, .32), (.12, .46), (.17, .52), (.17, .56), (0, .56)], 32, 1.)
    b = L('Vasques', 'bronze'); b.tourne(c+[0, 0, .66], [(0, 0), (.13, .0), (.15, .02), (.25, .05), (.36, .12), (.43, .21), (.455, .27), (.475, .275), (.48, .295), (.465, .305), (.44, .295), (.415, .215), (.345, .13), (.24, .075), (0, .06)], 56, .8, bosse=lambda P: P*(1+.006*fbm(P, 4., 3, int(x*9)))[..., None])
    L('Vasques Eau', 'eau seau').tourne(c+[0, 0, .66], [(.432, .255), (.2, .255), (0, .255)], 40)


def banc(L, g, x, y, l, a=0.):
    p = L('Bancs', 'pierre thermes'); R = rot(UP, a); c = np.array([x, y, .02]); p.bloc(c+[0, 0, .42], (l, .42, .1), R, .02, .006, int(abs(x)*9), 1.4, 0)
    for s in (-1, 1): p.bloc(c+R@np.array([s*(l/2-.22), 0, .185]), (.2, .34, .37), R, .02, .006, 5+s, 1.2, 2)


def linge(L, g, c, n, a, mat='toile claire'):
    """Pile de draps de bain plies en quatre."""
    z = 0.
    for k in range(n):
        h = g.uniform(.032, .045); t = np.linspace(-1, 1, 15); X, Y = np.meshgrid(t, t, indexing='ij'); r = np.maximum(np.abs(X), np.abs(Y)); w = np.sqrt(np.clip(1-r**7, 0, 1)); q = np.stack([X*.2, Y*.14, 0*X], -1); f = .004*fbm(q+k, 14., 3, k); R = rot(UP, a+g.normal(0, .06)).T; o = np.array(c, float)+[*g.normal(0, .006, 2), z]
        for s in (1, -1): P = q.copy(); P[..., 2] = h/2+s*(h/2*w+f*w); L('Linge', mat).grille(P@R+o, np.stack([X*.2, Y*.14], -1)/.6+k*.3, envers=s < 0)
        z += h*.94


def fait():
    L, g, feux = Lot(), np.random.default_rng(31), []; murs(L, g); coupole(L, g); plafonds(L, g); bassin(L, g); y0, y1 = -.789, 2.6; X, Y = np.array([1., 0, 0]), np.array([0, 1., 0])
    for x in (-3.35, 3.35):
        colonne(L, g, x, y0); colonne(L, g, x, y1); arcade(L, g, (x, y0, 0), Y, y1-y0, 1.7); arcade(L, g, (x, -3.25-COL, 0), Y, y0+3.25+COL, 1.2)
    for y in (y0, y1): arcade(L, g, (-3.35, y, 0), X, 6.7, 1.85); arcade(L, g, (-5.75-COL, y, 0), X, 2.4+COL, 1.2); arcade(L, g, (3.35, y, 0), X, 2.4+COL, 1.2)
    for x, y in ((-5.1, -2.136), (5.1, -2.136), (-5.1, 1.486)): vasque(L, g, x, y)
    banc(L, g, -2.875, -2.96, 1.6); banc(L, g, 2.875, -2.96, 1.6); banc(L, g, 5.44, 1.486, 1.8, np.pi/2)
    linge(L, g, (-3.35, -2.96, .492), 5, .1); linge(L, g, (-2.86, -2.94, .492), 3, -.06, 'toile bleue'); linge(L, g, (5.42, 2.05, .492), 4, 1.5)
    drap(L, (5.36, 1.3, .505), (.5, .8), .06, 4, 'toile claire', .03, 'Drap de bain')
    vaisselle(L, (-2.35, -2.95, .492), 'cruche', 3); vaisselle(L, (3.3, -2.98, .492), 'bol', 4); vaisselle(L, (3.52, -2.9, .492), 'cruche', 8)
    for k in range(3): L('Savons', 'cire').bloc((2.95+.1*k, -2.9+.03*(k % 2), .51), (.08, .055, .035), rot(UP, .3*k), .012, .003, k, .3)
    tonneau(L('Tonneaux', 'bois gris'), L('Tonneaux Fers', 'fer'), (5.15, -.55, .02), .29, .82, None, 3); caisse(L, g, (5.2, -1.25, .02), -.17); seau(L, (4.35, -2.75, .02), g=g); seau(L, (-3.95, .35, .02), g=g); seau(L, (4.55, -.95, .02), .14, .25, False, g=g)
    f = L('Lanternes', 'fer')
    for x, y, z in ((-4.55, -2.05, 3.05), (4.55, -2.05, 3.05), (-4.55, .95, 3.05), (4.55, .95, 3.05)):
        b = np.array([x, y, z]); chaine(f, np.array([x, y, H-.25]), b, .045); u = np.array([1., .3*np.sign(x), 0]); u /= np.linalg.norm(u); cage(L, f, feux, u, np.stack([u, np.cross(UP, u), UP], 1), b, 2.6)
    v = [(x, y, EAU+.05, 5) for x in (-1.9, -.6, .7, 2.) for y in (.35, 1.5)]
    from fontaine import fontaine; v += fontaine(L, g, feux, S, banc, linge)
    x, y = np.meshgrid(np.linspace(-40, 40, 41), np.linspace(-45, -3.75, 21), indexing='ij'); L('Parvis', 'terre').grille(np.stack([x, y, 0*x-.2], -1), tuile=2.)
    S.salit(L, [], .35); T = np.array([9.25, 24.25, .1])
    S.ecrit(L, 'thermes', feux, T, tour=False, vapeurs=[[*(np.array(q[:3])+T).tolist(), q[3]] for q in v], centre=(0., -.4, 1.9), porte=(0., -3.3, 1.8), depart=(0., -2.7, .02), lacet=0., faite=8.6, exposition=.7, jour=1.7, lampes=2.4, soleil=[-.981, .103, .164], facade=['Thermes', 'Terrain'])


if __name__ == '__main__': os.makedirs('sortie', exist_ok=True); fait()
