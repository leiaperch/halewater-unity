"""Maisons a pans de bois de Halewater, baties piece par piece. Repere : x est, y nord, z haut, en metres."""
import numpy as np
from forme import Piece, UP, bruit, fbm, mur, rot
from maconnerie import assises, moellons


class Cadre:
    """Facade vue du dehors : u vers la droite, z vers le haut, d vers le dehors."""

    def __init__(s, o, U):
        s.o = np.asarray(o, float); s.U = np.asarray(U, float); s.I = np.cross(UP, s.U); s.R = np.stack([s.U, s.I, UP], 1)

    def P(s, u, z, d=0.):
        u, z, d = np.broadcast_arrays(np.asarray(u, float), z, d); return s.o+u[..., None]*s.U+z[..., None]*UP-d[..., None]*s.I

    def Pi(s, u, z, d): return s.P(u, z, -np.asarray(d, float))

    def va(s, u=0., z=0., d=0.): return Cadre(s.P(u, z, d), s.U)

    def cote(s, k, w, p):
        """0 facade, 1 pignon droit, 2 arriere, 3 pignon gauche d'une boite large de w et profonde de p."""
        return [s, Cadre(s.P(w, 0), s.I), Cadre(s.P(w, 0, -p), -s.U), Cadre(s.P(0, 0, -p), -s.I)][k]


def teinte(p, k, g=None, b=None):
    """Colore les quads poses depuis l'indice k : g nuance, b salissure."""
    for c in p.c[k:]:
        if g is not None: c[..., 1] = g
        if b is not None: c[..., 2] = b


def pose(p, C, u, z, d, t, g, b=.012, fil=2, R=None, use=.004, tuile=1.5):
    k = len(p.q); p.bloc(C.P(u, z, d), t, C.R if R is None else C.R@R, b, use, int(g.integers(1e4)), tuile, fil); teinte(p, k, g.random())


def bois(p, C, a, b, w, h, g, arc=0., use=.01, debout=False, sale=0.):
    """Piece de charpente entre deux points (u, z, d) du cadre. w dans l'epaisseur du mur si elle est couchee, le long de u si elle est debout."""
    k = len(p.q); p.poutre(C.P(*a), C.P(*b), w, h, arc, use, 1.5, None, int(g.integers(1e4)), haut=C.I if debout else UP); teinte(p, k, g.random(), sale)


def fenetre(L, grp, C, u0, u1, z0, z1, g, feu=0., volets=0., d=-.11, bat=2, traverse=False):
    """Croisee a vitraux de plomb. feu : lumiere du dedans ; volets : ouverture en radians, 0 sans volet."""
    f = L(grp+'Menuiserie', 'chene'); e = .055
    for a, b in ((u0+e/2, 1), (u1-e/2, 1)): bois(f, C, (a, z0, d+.03), (a, z1, d+.03), e, .08, g, use=.002, debout=True)
    for z in (z0+e/2, z1-e/2): bois(f, C, (u0, z, d+.03), (u1, z, d+.03), .08, e, g, use=.002)
    x = np.linspace(u0+e, u1-e, bat+1); zt = z0+(z1-z0)*.68; zb = [(z0+e, zt-.02), (zt+.02, z1-e)] if traverse else [(z0+e, z1-e)]
    for m in x[1:-1]: bois(f, C, (m, z0, d+.035), (m, z1, d+.035), .05, .085, g, use=.002, debout=True)
    if traverse: bois(f, C, (u0, zt, d+.036), (u1, zt, d+.036), .085, .045, g, use=.002)
    v = L(grp+'Vitres', 'vitre'); num = g.random()
    for i in range(bat):
        for za, zb_ in zb:
            a, b = x[i]+.02, x[i+1]-.02
            for q in ((a+.012, za, a+.012, zb_), (b-.012, za, b-.012, zb_)): bois(f, C, (q[0], q[1], d+.012), (q[2], q[3], d+.012), .026, .04, g, use=.001, debout=True)
            for z in (za+.012, zb_-.012): bois(f, C, (a, z, d+.012), (b, z, d+.012), .04, .026, g, use=.001)
            w = g.normal(0, .012, 4); q = np.stack([C.P(a, za, d+w[0]*.2), C.P(b, za, d+w[1]*.2), C.P(b, zb_, d+w[2]*.2), C.P(a, zb_, d+w[3]*.2)])
            v.quads(q[None], np.array([[[a-u0, za-z0], [b-u0, za-z0], [b-u0, zb_-z0], [a-u0, zb_-z0]]]), np.array([feu, num, (u1-u0)/3]))
    pose(L(grp+'Menuiserie', 'chene'), C, (u0+u1)/2, z0-.03, .035, (u1-u0+.16, .26, .05), g, fil=0)
    if volets:
        for s, u in ((-1, u0-.02), (1, u1+.02)):
            l = (u1-u0)/2; a = np.pi-volets*g.uniform(.4, 1.3); V = L(grp+'Volets', 'volet'); fe = L(grp+'Fers', 'fer')
            R = rot(UP, a if s < 0 else -a); O = np.array([u, 0, 0]); dirv = R@np.array([-s, 0., 0]); n = 3
            for k in range(n):
                m = O+dirv*(l*(k+.5)/n); pose(V, C, m[0], (z0+z1)/2, .05-m[1]*1, (l/n-.006, .026, z1-z0), g, .005, R=R)
            nn = R@np.array([0, 1., 0]); nn = nn*np.sign(-nn[1]) if abs(nn[1]) > .1 else nn
            for z in (z0+.14, z1-.14):
                m = O+dirv*l*.5+nn*.02; pose(V, C, m[0], z, .05-m[1], (l*.92, .022, .07), g, .005, 0, R); m = O+dirv*l*.42+nn*.034; pose(fe, C, m[0], z, .05-m[1], (l*.8, .007, .03), g, .002, 0, R)


def porte(L, grp, C, u0, u1, h, g, d=-.13, z0=.12, mat='porte', marche=True):
    w = u1-u0; p = L(grp+'Porte', mat); f = L(grp+'Fers', 'fer'); x = np.sort(g.uniform(-.03, .03, 6))+np.linspace(u0, u1, 6); x[[0, -1]] = u0, u1
    for a, b in zip(x[:-1], x[1:]): pose(p, C, (a+b)/2, z0+(h-z0)/2, d+g.normal(0, .002), (b-a-.007, .05, h-z0), g, .007)
    for z in (z0+.32, h-.36):
        pose(f, C, u0+w*.39, z, d+.031, (w*.74, .009, .05), g, .003, 0, tuile=.8); pose(f, C, u0+w*.78, z, d+.031, (.07, .009, .085), g, .02, 0, tuile=.8)
        for t in np.linspace(.08, .7, 6): pose(f, C, u0+w*t, z, d+.039, (.018, .014, .018), g, .006, tuile=.8)
    z = z0+(h-z0)*.46; pose(f, C, u1-.13, z, d+.03, (.085, .01, .17), g, .004, tuile=.8)
    a = np.linspace(0, 2*np.pi, 17); r = .055; f.balaye(C.P(u1-.13+r*np.sin(a), z-.03-r*np.cos(a), d+.05+.012*np.cos(a)), .008*np.stack([np.cos(np.linspace(0, 2*np.pi, 6, endpoint=False)), np.sin(np.linspace(0, 2*np.pi, 6, endpoint=False))], 1), tuile=.6, bouts=False, haut=C.I)
    c = L(grp+'Menuiserie', 'chene')
    for u in (u0-.075, u1+.075): bois(c, C, (u, .02, -.03), (u, h+.05, -.03), .15, .2, g, use=.004, debout=True, sale=.4)
    bois(c, C, (u0-.2, h+.1, -.02), (u1+.2, h+.1, -.02), .22, .2, g, use=.004)
    if marche: q = L(grp+'Seuil', 'dalle'); k = len(q.q); q.bloc(C.P((u0+u1)/2, .05, .14), (w+.42, .62, .15), C.R, .03, .012, 7, 1.6); teinte(q, k, .5, .4)


def colombage(L, grp, C, w, z0, z1, trous, g, pas=.98, e=.17, croix=True, det=2):
    """Sablieres, poteaux, decharges et traverses. trous : (u0, u1, z0, z1)."""
    b = L(grp+'Colombage', 'chene'); s = .035; d = s-e/2
    bois(b, C, (-.06, z0+.09, d+.012), (w+.06, z0+.09, d+.012), e+.03, .19, g); bois(b, C, (-.06, z1-.08, d+.006), (w+.06, z1-.08, d+.006), e+.01, .17, g)
    X = [e/2, w-e/2]
    for a, c, _, _ in trous: X += [a-e*.45, c+e*.45]
    X = sorted(X); X = [x for i, x in enumerate(X) if i == 0 or x-X[i-1] > e*.9]; Y = []
    for a, c in zip(X[:-1], X[1:]):
        dedans = any(t[0]-.1 < (a+c)/2 < t[1]+.1 for t in trous); n = 1 if dedans else max(1, int(round((c-a)/pas))); Y += [a+(c-a)*k/n for k in range(n)]
    Y += [X[-1]]
    for x in Y: bois(b, C, (x+g.normal(0, .012), z0+.16, d), (x+g.normal(0, .012), z1-.14, d), e*g.uniform(.86, 1.12), e, g, use=.008, debout=True)
    zm = z0+(z1-z0)*.47
    for i, (a, c) in enumerate(zip(Y[:-1], Y[1:])):
        t = [t for t in trous if t[0]-.1 < (a+c)/2 < t[1]+.1]
        if t:
            for z in (t[0][2]-.075, t[0][3]+.075): bois(b, C, (a+.05, z, d-.004), (c-.05, z, d-.004), e, .14, g, use=.004)
            continue
        bout = i == 0 or i == len(Y)-2
        if croix and bout and c-a > .5:
            m = 1 if i == 0 else -1; q = (a+.06, z1-.2, d-.01), (c-.06, z0+.2, d-.01); q = q if m < 0 else ((a+.06, z0+.2, d-.01), (c-.06, z1-.2, d-.01)); bois(b, C, *q, e, .15, g, arc=.05*m, use=.01)
        elif c-a > .34:
            z = zm+g.normal(0, .05); bois(b, C, (a+.05, z, d-.006), (c-.05, z, d-.006), e, .13, g, use=.006)
        if det > 1:
            for z in (z0+.1, z1-.09): pose(b, C, a, z, s+.012, (.022, .03, .022), g, .006)


def etage(L, grp, C, w, z0, z1, genre, baies, g, det=2, pignon=0., ep=.24):
    """Un niveau de facade. baies : dict(u, l, z, h, feu, volets, porte, bat, traverse)."""
    trous = [(b['u']-b['l']/2, b['u']+b['l']/2, 0. if b.get('porte') else z0+b['z'], (b['h'] if b.get('porte') else z0+b['z']+b['h'])) for b in baies]; pas = (.6, .3, .15)[det]
    H = z1+pignon; haut = None if not pignon else (lambda u: z1+pignon*np.maximum(0, 1-np.abs(np.asarray(u)-w/2)/(w/2)))
    us = np.linspace(0, w, max(3, int(w/pas)+1)); zs = np.linspace(z0, H, max(3, int((H-z0)/pas)+1))
    if genre == 'pierre':
        libre = lambda u, z: np.all([~((u > a-.02) & (u < b+.02) & (z > c-.02) & (z < d+.02)) for a, b, c, d in trous], 0) if trous else np.ones(np.shape(u), bool)
        mur(L(grp+'Mortier', 'mortier'), C.va(d=.028).Pi, us, zs, trous, ep, haut, 1.4, .02, int(g.integers(999)))
        p = L(grp+'Moellons', 'moellon'); k = len(p.q); Pz = lambda u, z, d: C.P(np.clip(u, -.03, w+.03), z, np.asarray(d)*1.); f = libre if not pignon else (lambda u, z: libre(u, z) & (z < haut(u)-.05))
        if det > 1: moellons(p, Pz, -.02, w+.02, z0, H, .21, .36, f, int(g.integers(999)))
        else:
            assises(p, Pz, -.02, w+.02, z0, H, .3, .5, f, .004, .02, .014, 1.3, int(g.integers(999)))
            t = None
            for c in p.c[k:]: t = g.random(len(c))[:, None] if t is None else t; c[..., 1] = t
    else: mur(L(grp+'Enduit', 'enduit'), C.Pi, us, zs, trous, ep, haut, 2.2, .022, int(g.integers(999)))
    if genre == 'pans':
        colombage(L, grp, C, w, z0, z1, trous, g, det=det)
        if pignon:
            b = L(grp+'Colombage', 'chene'); d = -.05
            for x in np.arange(.9, w-.6, .92):
                zh = z1+pignon*(1-abs(x-w/2)/(w/2))-.12
                if zh-z1 > .3: bois(b, C, (x, z1, d), (x, zh, d), .15, .17, g, debout=True)
            z = z1+pignon*.45; r = w/2*.55; bois(b, C, (w/2-r, z, d+.004), (w/2+r, z, d+.004), .17, .15, g)
    for b, t in zip(baies, trous):
        if b.get('porte'): porte(L, grp, C, t[0], t[1], t[3], g, marche=b.get('marche', True))
        else:
            fenetre(L, grp, C, t[0], t[1], t[2], t[3], g, b.get('feu', 0.), b.get('volets', 0.), bat=b.get('bat', 2), traverse=b.get('traverse', False))
            if genre == 'pierre': bois(L(grp+'Colombage', 'chene'), C, (t[0]-.22, t[3]+.09, -.02), (t[1]+.22, t[3]+.09, -.02), .22, .19, g)


def tuiles(p, a, b, c, d, pas=.15, large=.17, g=None, det=2):
    """Pan de tuiles plates, a-b egout, d-c faite : rangs qui se chevauchent, chacune un peu de travers."""
    a, b, c, d = (np.asarray(x, float) for x in (a, b, c, d)); L = np.linalg.norm(b-a); H = np.linalg.norm(d-a); n = np.cross(b-a, d-a); n /= np.linalg.norm(n); r = np.arange(int(H/pas)+1); m = int(L/large)+2
    R, K = np.meshgrid(r, np.arange(m), indexing='ij'); u0 = (K-.5*(R % 2)-.25)*large+g.normal(0, .006, R.shape); u1 = u0+large-.007; u0, u1 = np.clip(u0, 0, L)/L, np.clip(u1, 0, L)/L; ok = (u1-u0 > .02/L) & (g.random(R.shape) > .006); u0, u1, R = u0[ok], u1[ok], R[ok]; N = len(u0)
    z = g.normal(0, .009, (N, 2)); v0 = (R*pas)[:, None]+z; v1 = (R*pas+pas*1.6)[:, None]; e = .026+g.uniform(0, .014, (N, 2))
    f = lambda x, v: (a+(b-a)*x[:, None])*(1-v[:, None]/H)+(d+(c-d)*x[:, None])*v[:, None]/H
    A, B = f(u0, v0[:, 0])+n*e[:, :1], f(u1, v0[:, 1])+n*e[:, 1:]; vv = np.minimum(v1[:, 0], H*1.01); Cc, D = f(u1, vv)+n*.004, f(u0, vv)+n*.004; t = g.random((N, 1, 2))*5
    q = np.stack([A, B, Cc, D], 1); uv = np.array([[0, 0], [large, 0], [large, pas*1.6], [0, pas*1.6]])/1.1+t; col = np.zeros((N, 4, 3)); col[..., 0] = 1; tache = bruit(q.mean(1), .8, 3)*.35; col[..., 1] = np.clip(g.normal(.5, .24, N)+tache, 0, 1)[:, None]; col[..., 2] = np.clip(.45-R*pas/H*.5+bruit(q.mean(1), 1.1, 8)*.5, 0, 1)[:, None]
    p.quads(q, uv, col); bas = np.stack([A-n*.018, B-n*.018, B, A], 1); p.quads(bas, uv, col)
    if det > 1: p.quads(np.stack([B-n*.018, Cc-n*.01, Cc, B], 1), uv, col); p.quads(np.stack([D-n*.01, A-n*.018, A, D], 1), uv, col)


def toit(L, grp, C, w, p, z, pente, g, det=2, avant=.42, rive=.24):
    """Deux pans dont l'egout court le long du cadre."""
    t = np.tan(np.radians(pente)); h = p/2*t; T = L(grp+'Tuiles', 'tuile'); V = L(grp+'Voliges', 'volige'); b = L(grp+'Colombage', 'chene'); e = .13; pas, large = ((.3, .34), (.19, .22), (.15, .17))[det]
    for k in (0, 2):
        c = C.cote(k, w, p); q = [c.P(-rive, z-avant*t+e, avant), c.P(w+rive, z-avant*t+e, avant), c.P(w+rive, z+h+e, -p/2), c.P(-rive, z+h+e, -p/2)]; tuiles(T, *q, pas, large, g, det)
        i, j = np.meshgrid(np.linspace(0, 1, int(w/.5)+3), np.linspace(0, 1, int(p/.9)+3), indexing='ij'); G = (np.array(q[0])*(1-i[..., None])+np.array(q[1])*i[..., None])*(1-j[..., None])+(np.array(q[3])*(1-i[..., None])+np.array(q[2])*i[..., None])*j[..., None]
        V.grille(G-UP*.012, np.stack([i*w, j*p*.7], -1)/1.6); V.grille(G-UP*.045, np.stack([i*w, j*p*.7], -1)/1.6, envers=True)
        if det:
            for u in np.arange(.12, w, .52): bois(b, c, (u, z-avant*t+.02, avant-.05), (u, z+.12, -.12), .1, .12, g, use=.004)
            bois(b, c, (-rive, z-avant*t+.075, avant-.012), (w+rive, z-avant*t+.075, avant-.012), .03, .13, g, use=.006)
        for u in (-rive+.02, w+rive-.02): bois(b, c, (u, z-avant*t+.045, avant), (u, z+h+.05, -p/2), .045, .19, g, use=.004)
    f = np.linspace(-rive, w+rive, int((w+2*rive)/.33)+1); a = np.linspace(-1.05, 1.05, 6)
    for x0, x1 in zip(f[:-1], f[1:]):
        k = len(T.q); r = .115; G = np.stack([C.P(x+np.zeros(6), z+h+e-.05+r*np.cos(a)*(1.12 if i else .96), -p/2-r*1.2*np.sin(a)) for i, x in enumerate((x0-.03, x1))]); T.grille(G, tuile=1.1); T.quads(np.stack([G[0, :-1]*0+C.P((x0-.03), z+h+e-.08, -p/2), G[0, :-1]*0+C.P((x0-.03), z+h+e-.08, -p/2), G[0, 1:], G[0, :-1]], 1), tuile=1.1); teinte(T, k, g.random(), .5)
    return h


def cheminee(L, grp, c, z0, z1, g, t=(.62, .5)):
    """Souche de brique : assises, couronne et mitre."""
    p = L(grp+'Souche', 'brique'); C = Cadre((c[0]-t[0]/2, c[1]-t[1]/2, 0), (1., 0, 0)); K = len(p.q)
    for k in range(4): w = t[k % 2]; c_ = C.cote(k, *t); mur(L(grp+'Mortier', 'mortier'), c_.Pi, np.linspace(0, w, 3), np.linspace(z0, z1, int((z1-z0)/.3)+2), [], .06, None, 1.4, .004); assises(p, lambda u, z, d, c_=c_: c_.P(u, z, np.asarray(d)*.32), 0, w, z0, z1, .07, .2, None, .012, .02, .01, .9, int(g.integers(999)))
    for q in p.c[K:]: q[..., 1] = g.random(len(q))[:, None]
    d = L(grp+'Seuil', 'dalle'); d.bloc((c[0], c[1], z1+.04), (t[0]+.16, t[1]+.16, .1), None, .02, .01, 5); m = L(grp+'Tuiles', 'tuile')
    for s in (-1, 1): m.tourne((c[0]+s*t[0]*.24, c[1], z1+.08), [(.1, 0), (.09, .2), (.11, .24), (.09, .25), (.075, .1)], 12, 1.)


def maison(L, grp, o, U, w, p, niveaux, baies, g, sens='goutte', pente=48, det=2, chem=None, cotes=None, avant=.42):
    """niveaux : (hauteur, genre, encorbellement) ; baies[k] : ouvertures de la facade au niveau k ; cotes[(cote, k)] : ouvertures des autres murs."""
    C = Cadre(o, U); z = 0.; cotes = cotes or {}; n = len(niveaux)
    for k, (h, genre, jet) in enumerate(niveaux):
        if jet:
            b = L(grp+'Colombage', 'chene')
            if det:
                for u in np.arange(.1, w, .43): bois(b, C, (u, z-.1, -.3), (u, z-.1, jet+.05), .13, .16, g, use=.003)
            i, j = np.meshgrid(np.linspace(0, w, 8), [-.05, jet], indexing='ij'); L(grp+'Voliges', 'volige').grille(C.P(i, z-.012, j), np.stack([i, j], -1)/1.6)
            C = C.va(d=jet); p += jet
        haut = k == n-1; ht = p/2*np.tan(np.radians(pente)) if sens == 'goutte' else w/2*np.tan(np.radians(pente))
        for f in range(4):
            c = C.cote(f, w, p); l = w if f % 2 == 0 else p; pg = ht if haut and ((f % 2 == 1) == (sens == 'goutte')) else 0.
            ge = genre if f == 0 or genre == 'pierre' or (f, k) in cotes else 'enduit'; etage(L, grp, c, l, z, z+h, ge, baies.get(k, []) if f == 0 else cotes.get((f, k), []), g, det if f == 0 or (f, k) in cotes else min(det, 1), pg)
        z += h
    for m, q in (('Enduit', 'enduit'), ('Volets', 'volet')):
        if (grp+m, q) in L.o: teinte(L(grp+m, q), 0, g.random())
    if sens == 'goutte': toit(L, grp, C, w, p, z, pente, g, det, avant)
    else: toit(L, grp, C.cote(1, w, p), p, w, z, pente, g, det, avant)
    if chem:
        q = C.P(chem[0]*w, 0, -chem[1]*p); a = chem[1] if sens == 'goutte' else chem[0]; l = p if sens == 'goutte' else w; zt = z+(.5-abs(a-.5))*l*np.tan(np.radians(pente)); cheminee(L, grp, q[:2], zt-.5, z+ht+.75, g); return np.array([q[0], q[1], z+ht+1.1])


def tasse(L, debut=0, amp=.045):
    """Tassement commun a toute la rue : le meme champ de deplacement pour toutes les pieces, donc sans fissure."""
    from forme import lisse
    for (nom, mat), p in L.o.items():
        for q in p.q: k = lisse(.3, 3.5, q[..., 2])[..., None]; q += np.stack([bruit(q, .3, s) for s in (21, 22, 23)], -1)*np.array([amp, amp, amp*.8])*k
