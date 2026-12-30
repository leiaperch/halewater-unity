"""La rue de la forge et ce qu'on en voit : maisons, paves, place du marche, chapelle, thermes et toits. Plan repris de demo/public/rue.js (z de la demo = y nord d'ici)."""
import sys
import numpy as np
from forme import Lot, Piece, UP, bruit, fbm, lisse, mur, rot, vers
from maconnerie import assises, ecoincon, claveaux, arc
from bati import Cadre, bois, cheminee, etage, maison, pose, tasse, teinte, toit, tuiles
import objets

E, O, N, S = (1., 0, 0), (-1., 0, 0), (0, 1., 0), (0, -1., 0)
AXE = -4.3                      # milieu de la rue, ou court le caniveau
RUE = (-9.5, 11.2, -6.35, -2.15)   # x0, x1, y0, y1
FUMEES = []


def B(u, l=.62, z=.85, h=1.05, **k): return dict(u=u, l=l, z=z, h=h, **k)
def P(u, l=1., h=2.15, **k): return dict(u=u, l=l, z=0, h=h, porte=True, **k)


def relief(x, y):
    """Hauteur du dessus des paves : rue bombee vers un caniveau, place presque plate, creux ou l'eau reste."""
    x, y = np.asarray(x, float), np.asarray(y, float); q = np.stack(np.broadcast_arrays(x, y, 0*x), -1); d = np.abs(y-AXE)
    rue = lisse(-11, -9, x)*lisse(-6.8, -6.3, y)*lisse(-1.6, -2.1, y); h = -.035*(1-rue)+rue*(-.052+.026*np.minimum(d, 2.1)-.035*np.exp(-(d/.17)**2))
    return h+.022*bruit(q, .75, 2)+.012*bruit(q, 1.9, 4)


def eau(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float); q = np.stack(np.broadcast_arrays(x, y, 0*x), -1); d = np.abs(y-AXE)
    rue = lisse(-11, -9, x)*lisse(-6.8, -6.3, y)*lisse(-1.6, -2.1, y); return -.035*(1-rue)+rue*(-.052+.026*np.minimum(d, 2.1))-.0105+.011*bruit(q, .22, 6)


def paves(L, grp, x0, x1, y0, y1, tx, ty, g, depuis=None, mat='pave'):
    """Paves poses un a un, rangs en travers de la rue ; chacun a sa taille, son devers et sa nuance."""
    a = np.arange(x0, x1, tx); m = int((y1-y0)/ty)+2; R, K = np.meshgrid(np.arange(len(a)), np.arange(m), indexing='ij')
    lx = tx*(1+g.normal(0, .05, len(a)))[R]; cy = y0+(K-.5*(R % 2))*ty+g.normal(0, .012, R.shape); demi = np.ones(R.shape)
    if depuis is not None: b, s = depuis; imp = R % 2 == 1; cy = b+s*np.where(imp, np.where(K == 0, .25, K), K+.5)*ty+g.normal(0, .004, R.shape); demi = np.where(imp & (K == 0), .5, 1.)
    cx = a[R]+tx/2+g.normal(0, .008, R.shape)+.035*bruit(np.stack([a[R]*0+cy, a[R], 0*cy], -1), .9, 5)
    ly = ty*g.uniform(.92, 1.0, R.shape)*demi; cx, cy, lx, ly = (q.ravel() for q in (cx, cy, lx, ly)); ok = (cy > y0) & (cy < y1)
    cx, cy, lx, ly = cx[ok], cy[ok], lx[ok]-.007, ly[ok]-.004; n = len(cx)
    s = np.array([-1, -.9, 0, .9, 1]); u, v = np.meshgrid(s, s, indexing='ij'); r = np.maximum(np.abs(u), np.abs(v)); coin = (np.abs(u) > .8) & (np.abs(v) > .8); k = np.where(coin, .94, 1.)
    z = np.where(r > .95, -.05, np.where(r > .8, -.009, .005)); c = np.cos(q := g.normal(0, .035, n)); w = np.sin(q); X = u*k*lx[:, None, None]/2; Y = v*k*ly[:, None, None]/2; pente = g.normal(0, .028, (n, 2))
    bosse = g.normal(0, .0028, (n, 5, 5)); H = relief(cx, cy)+g.normal(0, .0045, n)-.012*(g.random(n) < .04)
    G = np.stack([cx[:, None, None]+X*c[:, None, None]-Y*w[:, None, None], cy[:, None, None]+X*w[:, None, None]+Y*c[:, None, None], H[:, None, None]+z+X*pente[:, :1, None]+Y*pente[:, 1:, None]+bosse*(r < .95)], -1)
    g4 = lambda A: np.stack([A[:, :-1, :-1], A[:, 1:, :-1], A[:, 1:, 1:], A[:, :-1, 1:]], 3).reshape(-1, 4, A.shape[-1])
    uv = np.stack([X, Y], -1)/.9+g.random((n, 1, 1, 2))*4; col = np.zeros((n, 5, 5, 3)); col[..., 0] = 1; col[..., 1] = np.clip(g.normal(.5, .22, n), 0, 1)[:, None, None]; col[..., 2] = np.where(r > .8, .7, .1)
    p = L(grp, mat); p.angle = 85; p.quads(g4(G), g4(uv), g4(col))


def sols(L, g):

    for i, (a, b) in enumerate(((RUE[0], -3), (-3, 4), (4, RUE[1]+.1))): paves(L, f'Rue {i}', a, b, RUE[2], AXE, .168, .2, g, (AXE-.15, -1)); paves(L, f'Rue {i}', a, b, AXE, RUE[3], .168, .2, g, (AXE+.15, 1))
    paves(L, 'Caniveau', RUE[0], RUE[1], AXE-.15, AXE+.15, .36, .15, g, mat='pave')
    for i, (a, b, c, d) in enumerate(((-15.5, RUE[0], -4.5, 4), (-21, -15.5, -5, 4), (-15.5, -8.4, 4, 13.5), (-21, -15.5, 4, 13.5), (RUE[0], -8.45, RUE[3], 4))): paves(L, f'Place {i}', a, b, c, d, .24, .29, g)
    paves(L, 'Montee', 7.7, 12.6, RUE[3], 20.4, .26, .3, g); paves(L, 'Ruelle', -6, -3.5, -14, RUE[2], .26, .3, g); paves(L, 'Route', -34, -21, -5.4, -1.2, .34, .4, g)
    # Terre et sable des joints, puis la nappe d'eau qui affleure dans les creux
    for nom, a, b, c, d, pas in (('Joints rue', RUE[0]-.1, RUE[1]+.2, RUE[2]-.2, RUE[3]+.2, .085), ('Joints place', -21, RUE[0], -5.4, 13.5, .22), ('Joints angle', RUE[0]-.05, -8.35, RUE[3]+.1, 13.5, .2), ('Joints montee', 7.6, 12.7, RUE[3], 20.4, .25), ('Joints ruelle', -6.1, -3.4, -14, RUE[2], .25), ('Joints route', -34, -21, -5.4, -1.2, .3)):
        x, y = np.meshgrid(np.linspace(a, b, int((b-a)/pas)+1), np.linspace(c, d, int((d-c)/pas)+1), indexing='ij'); q = np.stack([x, y, relief(x, y)-.0165], -1); q[..., 2] += .005*fbm(q, 6, 2, 3); L(nom, 'joint').grille(q, q[..., :2]/.8, np.stack([0*x+1, .5+.5*bruit(q, 1.3, 7), 0*x+.6], -1))
    for nom, a, b, c, d in (('Flaques rue', RUE[0], RUE[1], RUE[2], RUE[3]), ('Flaques place', -20, RUE[0], -4.4, 12)):
        x, y = np.meshgrid(np.linspace(a, b, int((b-a)/.4)+1), np.linspace(c, d, int((d-c)/.4)+1), indexing='ij'); L(nom, 'flaque').grille(np.stack([x, y, eau(x, y)], -1), np.stack([x, y], -1))
    x, y = np.meshgrid(np.r_[-420, -200, -120, -80, np.arange(-60, 61, 6), 80, 120, 200, 420], np.r_[-420, -200, -120, -80, np.arange(-60, 61, 6), 80, 120, 200, 420], indexing='ij'); L('Terrain', 'terre').grille(np.stack([x, y, 0*x-.14], -1), np.stack([x, y], -1)/3)


def rangee(L, g):
    """Les maisons de la rue elle-meme, au plus fin."""
    F = FUMEES.append
    # La forge : rez-de-chaussee de moellons, large baie d'atelier, etage a pans de bois
    F(maison(L, 'Forge ', (-4., -2.2, 0), E, 7.6, 5.4, [(2.95, 'pierre', 0), (2.5, 'pans', .42)], {0: [P(2.5, 1.2, 2.25), B(5., 1.75, 1.0, 1.15, feu=1.7, bat=3), B(.85, .55, 1.15, .8, feu=.9, bat=1)], 1: [B(1.35, .8, .85, 1.05, feu=.25, volets=.5), B(3.8, .8, .85, 1.05, feu=1.1, volets=.35), B(6.25, .8, .85, 1.05, feu=.0, volets=.6)]}, g, chem=(.84, .55)))
    F(maison(L, 'Nord-est ', (3.66, -2.24, 0), E, 3.95, 6.2, [(2.7, 'pans', 0), (2.45, 'pans', .38)], {0: [P(.95, .95), B(2.65, 1.15, .95, 1.05, feu=1.2, bat=3, volets=.4)], 1: [B(1.2, .7, .8, 1.05, feu=.9, volets=.45), B(2.8, .7, .8, 1.05, feu=.1)]}, g, 'pignon', 52, chem=(.2, .5), cotes={(1, 1): [B(3.2, .7, .8, 1., feu=.8)], (1, 0): [B(2.2, .6, 1., .9, feu=.6)]}))
    F(maison(L, 'Nord-ouest ', (-8.55, -2.24, 0), E, 4.5, 6.4, [(2.75, 'pierre', 0), (2.5, 'pans', .34)], {0: [P(3.55, .95), B(1.5, 1.2, .95, 1.05, feu=.9, bat=3, volets=.5)], 1: [B(1.3, .75, .8, 1.1, feu=.7, volets=.5), B(3.2, .75, .8, 1.1, feu=.0, volets=.5)]}, g, 'pignon', 54, chem=(.78, .4), cotes={(3, 1): [B(2., .7, .8, 1.05, feu=.5, volets=.5), B(4.6, .7, .8, 1.05, feu=.0, volets=.5)], (3, 0): [P(4.8, .95), B(2.4, 1., .95, 1., feu=.6, bat=2)]}))
    F(maison(L, 'Sud 1 ', (1.2, -6.3, 0), O, 4.65, 5.6, [(2.7, 'pans', 0), (2.45, 'pans', .4)], {0: [P(3.7, .95), B(1.55, 1.3, .9, 1.1, feu=1.1, bat=3, volets=.4)], 1: [B(1.2, .75, .8, 1.05, feu=.0, volets=.5), B(3.4, .75, .8, 1.05, feu=1., volets=.5)]}, g, chem=(.3, .6)))
    F(maison(L, 'Sud 2 ', (5.62, -6.36, 0), O, 4.36, 6.2, [(2.8, 'pierre', 0), (2.4, 'pans', .36), (2.1, 'pans', .22)], {0: [P(1.05, 1.), B(3.05, 1.2, .95, 1.1, feu=.8, bat=3)], 1: [B(1.15, .7, .8, 1.05, feu=.9, volets=.5), B(3.1, .7, .8, 1.05, feu=.3, volets=.5)], 2: [B(2.18, .9, .6, 1., feu=.6, bat=2)]}, g, 'pignon', 55, chem=(.8, .45), cotes={(1, 2): [B(2.6, .6, .7, .9, feu=.4)]}))
    F(maison(L, 'Sud 3 ', (10.45, -6.42, 0), O, 4.78, 5.4, [(2.65, 'pans', 0), (2.4, 'pans', .38)], {0: [P(2.4, .95), B(.95, .8, .9, 1., feu=.5, volets=.5), B(3.8, .9, .9, 1., feu=1., volets=.5)], 1: [B(1.3, .75, .75, 1.05, feu=.8, volets=.5), B(3.4, .75, .75, 1.05, feu=.0, volets=.5)]}, g, chem=(.62, .55)))
    F(maison(L, 'Sud 0 ', (-6.03, -6.3, 0), O, 3.4, 5.6, [(2.7, 'pierre', 0), (2.4, 'pans', .36)], {0: [P(2.4, .95), B(.95, .8, 1., .95, feu=.7, volets=.4)], 1: [B(1.7, .9, .8, 1.05, feu=.9, volets=.5)]}, g, 'pignon', 52, cotes={(3, 1): [B(1.6, .65, .8, 1., feu=.6)]}))
    F(maison(L, 'Herboristerie ', (-9.55, -4.62, 0), O, 6.5, 5.2, [(2.7, 'pierre', 0), (2.3, 'pans', .3)], {0: [P(3.4, 1.), B(1.3, 1.2, .95, 1.05, feu=.9, bat=3), B(5.2, 1.2, .95, 1.05, feu=.9, bat=3)], 1: [B(1.4, .75, .75, 1., feu=.0, volets=.5), B(3.3, .75, .75, 1., feu=.7, volets=.5), B(5.2, .75, .75, 1., feu=.0, volets=.5)]}, g, det=1, chem=(.7, .5), cotes={(3, 1): [B(3.4, .7, .8, 1., feu=.7)], (3, 0): [B(3.6, .7, 1., .9, feu=.6)]}))
    # La taverne ferme la rue a l'est, facade au couchant
    F(maison(L, 'Taverne ', (11.15, -.95, 0), S, 7.6, 8.2, [(3.1, 'pierre', 0), (2.6, 'pans', .45), (2.2, 'pans', .25)], {0: [P(3.2, 1.35, 2.35), B(1.35, 1.6, .95, 1.35, feu=1.5, bat=3, traverse=True), B(5.6, 2.2, .95, 1.35, feu=1.6, bat=4, traverse=True)], 1: [B(1.3, .85, .8, 1.15, feu=1., volets=.5), B(3.7, 1.3, .8, 1.15, feu=1.2, bat=3), B(6.1, .85, .8, 1.15, feu=.7, volets=.5)], 2: [B(2.4, .8, .55, 1.05, feu=.7), B(5., .8, .55, 1.05, feu=.0)]}, g, 'pignon', 50, chem=(.22, .35), cotes={(3, 1): [B(2., .8, .8, 1.1, feu=.8), B(5.4, .8, .8, 1.1, feu=.6)], (3, 0): [B(3., 1.1, 1., 1.2, feu=1., bat=3)]}))


def lointain(L, g):
    """Ilots autour : assez justes pour les toits et les rues qu'on devine."""
    def simple(nom, o, U, w, p, hs, sens, pente, chem=None, det=1):
        nv = [(h, 'pierre' if i == 0 and g.random() < .6 else 'pans', .3 if i else 0) for i, h in enumerate(hs)]; b = {}
        for i, h in enumerate(hs):
            n = max(1, int(w/1.9)); b[i] = [B((k+.5)*w/n, .75, .85, 1., feu=g.choice([0, .5, .9, 1.1]), volets=.5 if i and det else 0) for k in range(n)]
        if len(b[0]) > 1: b[0][-1] = P(b[0][-1]['u'], .95)
        f = maison(L, nom, o, U, w, p, nv, b, g, sens, pente, det, chem)
        if f is not None: FUMEES.append(f)
    simple('Montee 1 ', (7.62, 3.55, 0), N, 4.6, 5., (2.7, 2.4), 'pignon', 52, (.3, .5)); simple('Montee 2 ', (7.62, 8.2, 0), N, 4.8, 5., (2.7, 2.4, 2.1), 'goutte', 48, (.7, .5))
    simple('Marche 1 ', (-8.6, 8.6, 0), S, 4.5, 4.8, (2.7, 2.4), 'goutte', 48, (.3, .5)); simple('Marche 2 ', (-8.6, 13.4, 0), S, 4.7, 4.8, (2.7, 2.5), 'pignon', 52)
    simple('Ouest 1 ', (-21.2, -.9, 0), N, 4.6, 5., (2.7, 2.3), 'pignon', 52, (.3, .5)); simple('Ouest 2 ', (-21.2, 3.8, 0), N, 5., 5., (2.7, 2.4), 'goutte', 46, (.7, .5)); simple('Ouest 3 ', (-21.2, 8.9, 0), N, 4.8, 5., (2.7, 2.4), 'pignon', 52)
    simple('Recensement ', (-18.2, 13.6, 0), E, 7.4, 6., (3.2, 2.7), 'goutte', 50, (.2, .5)); simple('Sud-ouest ', (-16.4, -6.2, 0), O, 4.6, 5., (2.6, 2.3), 'pignon', 52); simple('Route sud ', (-21.4, -6.2, 0), O, 6., 5., (2.5,), 'goutte', 46, (.4, .5)); simple('Route nord ', (-27.4, -.6, 0), E, 5.6, 5., (2.5, 2.1), 'goutte', 48, (.6, .5))
    for i, (x0, y0, x1, y1, h) in enumerate([(-3.3, 3.6, 1.9, 13.3, 5.5), (-2.6, -15.6, 1.4, -12.3, 4.2), (1.6, -15.6, 6, -12.4, 5), (6.2, -16.5, 10.5, -12.2, 4.6), (-9, 13.8, -3, 19, 5), (-9, 19.2, -3, 26, 6), (-2.8, 14, 2.4, 19.5, 5), (19.6, -9, 25, -1.6, 5.5), (19.6, 1, 24, 6, 5), (19.6, 6.4, 24, 12.5, 6), (-18.4, 20.5, -10.6, 27, 5.5), (-33, 3.5, -27, 9, 5), (-40, -.2, -34, 5, 4), (-37, -11, -30, -6.4, 4.2), (24.3, 3, 30, 9, 5)]):
        a = x1-x0 > y1-y0; o, U, w, p = ((x0, y0, 0), E, x1-x0, y1-y0) if a else ((x1, y0, 0), N, y1-y0, x1-x0); simple(f'Ilot {i} ', o, U, w, p, (h*.52, h*.48), 'goutte', 48, (.4, .5) if i % 2 else None, det=0)


def monuments(L, g):
    clair = 'pierre claire'
    def taille(nom, C, w, z0, z1, h=.36, l=.68, libre=None, trous=(), haut=None, ep=.4):
        mur(L(nom+'Parement', clair), C.Pi, np.linspace(0, w, int(w/.6)+2), np.linspace(z0, z1, int((z1-z0)/.6)+2), list(trous), ep, haut, 2., .004, 3); k = len(L(nom+'Pierres', clair).q); p = L(nom+'Pierres', clair)
        assises(p, lambda u, z, d: C.P(u, z, np.asarray(d)*.6), 0, w, z0, z1, h, l, libre, .012, .012, .008, 2., int(g.integers(999)))
        for c in p.c[k:]: c[..., 1] = g.random(len(c))[:, None]
    # Thermes : cinq arcades, corniche, coupole de cuivre sur tambour
    x0, x1, y0, y1, H = 3., 15.5, 20.5, 28., 6.5; C = Cadre((x0, y0, 0), E); w = x1-x0; c = np.linspace(0, w, 11)[1::2]; tr = [(a-.8, a+.8, .3, 3.75) for a in c]
    lib = lambda u, z: np.all([~((np.abs(u-a) < 1.12) & (z < 4.05)) for a in c], 0); taille('Thermes ', C, w, 0, H, libre=lib, trous=tr)
    for a in c:
        ecoincon(L('Thermes Parement', clair), C.Pi, a-.8, a+.8, 2.36, 3.75, .4, .92); claveaux(L('Thermes Pierres', clair), C.Pi, a-.8, a+.8, 2.36, .3, .3, .07, .92, s=int(a*9)); L('Thermes Lueur', 'lueur').quads([C.P([a-1, a+1, a+1, a-1], [0, 0, 4, 4], -1.6)], np.array([[[0, 0], [1, 0], [1, 1], [0, 1]]]))
    for k in (1, 2, 3): taille('Thermes ', C.cote(k, w, y1-y0), (w, y1-y0)[k % 2], 0, H)
    for z, s, h in ((H-.05, .28, .22), (H-.3, .16, .16), (4.45, .12, .16)):
        for k in range(4): l = (w, y1-y0)[k % 2]; pose(L('Thermes Pierres', clair), C.cote(k, w, y1-y0), l/2, z, s/2-.05, (l+2*s, s+.3, h), g, .04, 0)
    L('Thermes Toit', 'cuivre').quads([[(x0-.2, y0-.2, H+.05), (x1+.2, y0-.2, H+.05), (x1+.2, y1+.2, H+.05), (x0-.2, y1+.2, H+.05)]])
    r = 3.; cd = np.array([9.25, 24.25, H]); d = L('Thermes Coupole', 'cuivre'); t = np.linspace(0, np.pi/2, 15); nerf = lambda Q: Q*np.where(np.abs((np.arctan2(Q[..., 1], Q[..., 0])/(2*np.pi)*16) % 1-.5) < .06, 1.022, 1.)[..., None]**np.array([1, 1, 0]); d.tourne(cd, [(r+.02, 1.2)]+[(r*np.cos(a), 1.35+r*1.06*np.sin(a)) for a in t[:-1]]+[(.42, 1.35+r*1.05), (.42, 1.35+r*1.05+.7), (.55, 1.35+r*1.05+.74), (.3, 1.35+r*1.05+1.1), (.05, 1.35+r*1.05+1.5), (.03, 1.35+r*1.05+2.3)], 96, 2., bosse=nerf)
    L('Thermes Tambour', clair).tourne(cd, [(r+.1, 0), (r+.1, 1.05), (r+.28, 1.1), (r+.28, 1.24), (r, 1.26)], 48, 2.)
    # Chapelle : nef sous un grand toit, facade au couchant, clocheton
    C = Cadre((12.6, 10.7, 0), S); w, p = 9.4, 6.6; h = w/2*np.tan(np.radians(56)); haut = lambda u: 5.+h*np.maximum(0, 1-np.abs(np.asarray(u)-w/2)/(w/2)); por = [(w/2-.85, w/2+.85, 0, 3.3), (w/2-.8, w/2+.8, 4.6, 7.2)]
    taille('Chapelle ', C, w, 0, 5+h, libre=lambda u, z: (z < haut(u)-.1) & ~((np.abs(u-w/2) < 1.15) & ((z < 3.6) | ((z > 4.4) & (z < 7.5)))), trous=por, haut=haut)
    ecoincon(L('Chapelle Parement', clair), C.Pi, w/2-.85, w/2+.85, 1.85, 3.3, .4); claveaux(L('Chapelle Pierres', clair), C.Pi, w/2-.85, w/2+.85, 1.85, 0, .3, .1); ecoincon(L('Chapelle Parement', clair), C.Pi, w/2-.8, w/2+.8, 5.8, 7.2, .4); claveaux(L('Chapelle Pierres', clair), C.Pi, w/2-.8, w/2+.8, 5.8, 4.6, .26, .09)
    L('Chapelle Vitres', 'vitre').quads([C.P([w/2-.8, w/2+.8, w/2+.8, w/2-.8], [4.6, 4.6, 7.2, 7.2], -.3)], np.array([[[0, 0], [1.6, 0], [1.6, 2.6], [0, 2.6]]]), np.array([.9, .3, .53])); pose(L('Chapelle Porte', 'porte'), C, w/2, 1.6, -.32, (1.7, .08, 3.2), g)
    for k in (1, 3): c_ = C.cote(k, w, p); taille('Chapelle ', c_, p, 0, 5.)
    toit(L, 'Chapelle ', C.cote(1, w, p), p, w, 5., 56, g, 1, .35, .12)
    q = C.P(w/2, 5+h+.2, -1.1)
    for a in (-.45, .45):
        for b in (-.45, .45): L('Chapelle Clocher', 'chene').poutre(q+[a, b, -1.2], q+[a, b, 1.9], .16, use=.004)
    for z in (.2, 1.8):
        for a in (-.45, .45): L('Chapelle Clocher', 'chene').poutre(q+[a, -.55, z], q+[a, .55, z], .14, use=.004).poutre(q+[-.55, a, z], q+[.55, a, z], .14, use=.004)
    s = [q+np.array([a, b, 1.95]) for a, b in ((-.75, -.75), (.75, -.75), (.75, .75), (-.75, .75))]; som = q+[0, 0, 4.4]
    for i in range(4): tuiles(L('Chapelle Tuiles', 'tuile'), s[i], s[(i+1) % 4], som, som, .19, .2, g, 1)
    a = np.linspace(0, np.pi/2, 8); L('Chapelle Cloche', 'laiton').tourne(q+[0, 0, .75], [(.31, 0), (.27, .07), (.22, .3), (.17, .48), (.03, .55)], 20)
    # Residence : masse haute et tour a l'arriere
    C = Cadre((19., 14.5, 0), E); taille('Residence ', C, 8, 0, 9, .4, .8)
    for k in (1, 2, 3): taille('Residence ', C.cote(k, 8, 11), (8, 11)[k % 2], 0, 9, .45, .9)
    toit(L, 'Residence ', C.cote(1, 8, 11), 11, 8, 9, 52, g, 0); L('Residence Tour', clair).tourne((19., 14.5, 0), [(1.7, 0), (1.6, 11.6), (1.85, 11.9), (1.85, 12.6)], 28, 2.); T = L('Residence Tuiles', 'tuile'); a = np.linspace(0, 2*np.pi, 13)
    for i in range(12): tuiles(T, *[np.array([19+2.1*np.cos(b), 14.5+2.1*np.sin(b), 12.5]) for b in a[i:i+2]], (19., 14.5, 17.), (19., 14.5, 17.), .25, .25, g, 0)


def collines(L):
    """Trois cretes boisees autour de la vallee."""
    a = np.linspace(0, 2*np.pi, 721)
    for i, (r, h, mat) in enumerate(((95, 9, 'bois proche'), (190, 30, 'bois loin'), (380, 85, 'bois loin'))):
        D = np.stack([np.cos(a), np.sin(a), 0*a], 1); creux = 1-.62*np.exp(-((np.angle(np.exp(1j*(a-np.radians(174)))))/.3)**2); z = h*(.62+.45*fbm(D*3+i*9, 1, 3, i))*creux; dent = (np.abs(bruit(D*r, .22 if i else .4, 5))+.6*np.abs(bruit(D*r, .5, 6)))*(2.6 if i < 2 else 5)
        t = np.array([0, .35, .7, .93, 1.]); P_ = np.stack([D*(r+t_*r*.16)+UP*(-1+z*t_**.8+dent*(t_ > .9))[:, None] for t_ in t], 1); L(f'Collines {i}', mat).grille(P_, np.stack(np.broadcast_arrays(a[:, None]*r/12, t[None]*z[:, None]/12), -1), envers=True)


def fait(quoi):
    import json
    if quoi == 'sol': L = Lot(); sols(L, np.random.default_rng(41)); L.ecrit('sortie/sol.vmsh'); return
    L = Lot(); R = {}
    if quoi == 'rue': rangee(L, np.random.default_rng(7)); tasse(L)
    if quoi == 'loin': g = np.random.default_rng(12); lointain(L, g); tasse(L); monuments(L, g); collines(L)
    if quoi == 'objets': R['feux'] = objets.rue(L, np.random.default_rng(3), relief)
    L.ecrit(f'sortie/{quoi}.vmsh', 40); R['fumees'] = [[float(v) for v in f] for f in FUMEES if f is not None]; json.dump(R, open(f'sortie/{quoi}.json', 'w'))


if __name__ == '__main__': import os; os.makedirs('sortie', exist_ok=True); fait(sys.argv[1])
