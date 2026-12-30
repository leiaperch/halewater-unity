"""Interieur de la forge, au plan du jeu. Repere de la piece : x est, y vers la rue, z haut ; pose() la remet derriere sa facade."""
import json, os
import numpy as np
from forme import Lot, Piece, UP, bruit, fbm, lisse, mur, rocher, rot, vers
from maconnerie import decoupe, moellons
from bati import Cadre, bois, colombage, pose, porte, teinte
from auberge import chandelle, tonneau, vaisselle
from objets import ROND, cage, roue, tige

X0, X1, Y0, Y1, H = -3., 3., -2.6, 2., 3.2
SOCLE, EP, PORTE = 1.02, .3, (.9, 2.1, 2.2)
NORD, EST, SUD, OUEST = Cadre((X0, Y1, 0), (1, 0, 0)), Cadre((X1, Y1, 0), (0, -1, 0)), Cadre((X1, Y0, 0), (-1, 0, 0)), Cadre((X0, Y0, 0), (0, 1, 0))
# Pied du foyer : un pan coupe qui remplit l'angle nord-est
PIED = np.array([(1.14, 2.), (1.14, 1.36), (2.24, .06), (3., .06)]); AXE = np.array([-.766, -.643, 0]); COTE = np.array([-.643, .766, 0]); COEUR = np.array([2.2, 1.16, .86]); DALLE = .86


def pan(a, b):
    """Cadre d'un pan de maconnerie qui va de a vers b, vu de la piece."""
    d = np.array([*(np.asarray(b)-a), 0.]); return Cadre((*a, 0.), d/np.linalg.norm(d)), np.linalg.norm(d)


def dalles(p, P, A, d, b, g, coin, tuile=1., bas=-.06):
    """Blocs chanfreines sur les rectangles A (u0, u1, v0, v1) ; d(n, 4) donne la saillie de chaque coin."""
    n = len(A); b = np.minimum(b, .25*np.minimum(A[:, 1]-A[:, 0], A[:, 3]-A[:, 2])); U = np.stack([A[:, 0], A[:, 0]+b, A[:, 1]-b, A[:, 1]], 1); V = np.stack([A[:, 2], A[:, 2]+b, A[:, 3]-b, A[:, 3]], 1); jc = g.normal(0, coin, (n, 4, 2)); o = g.random((n, 2))*7; k0 = len(p.q)
    def q(i, k, prof, cs):
        x = np.stack([U[:, a] for a in i], 1)+jc[:, cs, 0]; y = np.stack([V[:, a] for a in k], 1)+jc[:, cs, 1]; D = np.stack([np.where(f == 2, d[:, c], np.where(f == 1, d[:, c]-b*.8, bas)) for f, c in zip(prof, cs)], 1); p.quads(P(x, y, D), np.stack([x, y+D*(np.array(prof) < 2)], -1)/tuile+o[:, None])
    q((1, 2, 2, 1), (1, 1, 2, 2), (2, 2, 2, 2), [0, 1, 2, 3])
    for a, c, (i0, k0_), (i1, k1), (j0, l0), (j1, l1) in ((0, 1, (0, 0), (3, 0), (2, 1), (1, 1)), (1, 2, (3, 0), (3, 3), (2, 2), (2, 1)), (2, 3, (3, 3), (0, 3), (1, 2), (2, 2)), (3, 0, (0, 3), (0, 0), (1, 1), (1, 2))): q((i0, i1, j0, j1), (k0_, k1, l0, l1), (1, 1, 2, 2), [a, c, c, a]); q((i0, i1, i1, i0), (k0_, k1, k1, k0_), (0, 0, 1, 1), [a, c, c, a])
    t = g.random(n)
    for c in p.c[k0:]: c[..., 1] = t[:, None]


def briques(p, P, u0, u1, z0, z1, trous=(), s=0, h=.075, l=.235, j=.012):
    """Assises regulieres en panneresses, joints croises, quelques aretes mangees."""
    g = np.random.default_rng(s); A = []; n = max(1, round((z1-z0)/h)); h = (z1-z0)/n
    for k in range(n):
        a, b = z0+k*h+j/2, z0+(k+1)*h-j/2; u = u0-(l/2 if k % 2 else g.uniform(0, .02))
        while u < u1:
            S = [(max(u, u0)+j/2, min(u+l, u1)-j/2)]
            for x0, x1, y0, y1 in trous:
                if b > y0 and a < y1: S = [r for v, w in S for r in ((v, min(w, x0)), (max(v, x1), w))]
            A += [(v, w, a, b) for v, w in S if w-v > .03]; u += l
    A = np.array(A); d = .022+g.normal(0, .0035, len(A))[:, None]+g.normal(0, .0015, (len(A), 4))-.012*(g.random((len(A), 4)) < .05); dalles(p, P, A, d, .007, g, .0018, .9, -.03)


def carre(l, h): return np.array([[-l/2, -h/2], [l/2, -h/2], [l/2, h/2], [-l/2, h/2]])


def murs(L, g):
    for k, (C, w, trous) in enumerate(((NORD, 6., [(PORTE[0], PORTE[1], 0., PORTE[2])]), (EST, 4.6, []), (SUD, 6., []), (OUEST, 4.6, []))):
        us = np.linspace(0, w, int(w/.12)+1); bas = [(a, b, 0., SOCLE) for a, b, _, _ in trous]; s = 20+k
        mur(L('Mortier', 'mortier suie'), C.va(d=.02).Pi, us, np.linspace(-.05, SOCLE, 9), bas, EP, None, 1.4, .02, s)
        libre = lambda u, z, bas=bas: np.all([~((u > a-.02) & (u < b+.02)) for a, b, _, _ in bas], 0) if bas else np.ones(np.shape(u), bool)
        moellons(L('Moellons', 'moellon suie'), lambda u, z, d, C=C, w=w: C.P(np.clip(u, 0, w), z, d), 0, w, -.02, SOCLE, .2, .33, libre, s)
        haut = [(a, b, SOCLE, d) for a, b, _, d in trous]; mur(L('Enduit', 'enduit suie'), C.Pi, us, np.linspace(SOCLE, H+.1, 19), haut, EP, None, 2.2, .02, s)
        if not trous: colombage(L, '', C, w, SOCLE, H, [], g, .92)
        else:
            colombage(L, '', C, PORTE[0]-.12, SOCLE, H, [], g, .7); colombage(L, '', C.va(PORTE[1]+.12), w-PORTE[1]-.12, SOCLE, H, [], g, .92); b = L('Huisserie', 'chene')
            for u in (PORTE[0]-.07, PORTE[1]+.07): bois(b, C, (u, 0, -.06), (u, PORTE[2]+.02, -.06), .16, .3, g, use=.005, debout=True, sale=.3)
            bois(b, C, (PORTE[0]-.3, PORTE[2]+.1, -.05), (PORTE[1]+.3, PORTE[2]+.1, -.05), .3, .22, g, arc=.012); bois(b, C, (PORTE[0], .03, -.12), (PORTE[1], .03, -.12), .36, .09, g)
            bois(b, C, (PORTE[0], H-.1, -.02), (PORTE[1], H-.1, -.02), .2, .2, g)


def vantail(L, g):
    """Porte ouverte contre le mur ouest, vue par son dos : planches, barres et pentures."""
    T = Lot(); a = np.radians(97); C = Cadre((X0+PORTE[0]+.02, Y1-.02, .05), (np.cos(a), -np.sin(a), 0)); porte(T, '', C, 0, PORTE[1]-PORTE[0]-.04, PORTE[2]-.06, g, 0., 0., marche=False)
    for (n, m), p in T.o.items():
        if n in ('Porte', 'Fers'): L(n, m).plus(p)
    for z in (.3, 1.1, 1.8): pose(L('Porte', 'porte'), C, .57, z, -.045, (1.02, .035, .13), g, .006, 0)


def plafond(L, g):
    b = L('Charpente', 'chene suie'); v = L('Voliges', 'volige suie')
    for y in (-1.75, .62): b.poutre((X0-.1, y, 2.93), (X1+.1, y, 2.93), .24, .27, arc=.035, use=.012, n=26, s=int(g.integers(999)))
    for y in (-1.75, .62):
        for x, s in ((X0, 1), (X1, -1)):
            if x > 0 and y > 0: continue
            b.poutre((x+s*.03, y, 2.05), (x+s*.72, y, 2.82), .13, .15, arc=-.04, use=.006, n=8, s=3); b.poutre((x+s*.02, y, 1.05), (x+s*.02, y, 2.95), .17, .2, use=.008, n=12, s=4, haut=(0, 1, 0))
    for x in np.arange(X0+.28, X1, .6): b.poutre((x+g.normal(0, .02), Y0-.1, 3.13), (x+g.normal(0, .02), Y1+.1, 3.13), .13, .16, use=.01, n=20, s=int(g.integers(999)))
    y = Y0-.1
    while y < Y1+.1:
        l = g.uniform(.17, .25); x = X0-.1; k = g.uniform(1.5, 3.4)
        while x < X1+.1: e = min(x+k, X1+.12); v.poutre((x, y+l/2, 3.235+g.normal(0, .003)), (e-.006, y+l/2, 3.235+g.normal(0, .003)), l-.008, .035, use=.002, n=int((e-x)/.16)+3, s=int(g.integers(999))); x = e; k = g.uniform(1.8, 3.)
        y += l
    f = L('Quincaille', 'fer')   # etriers des solives
    for x in np.arange(X0+.28, X1, 1.2):
        for y in (-1.75, .62): f.bloc((x, y-.126, 2.97), (.16, .008, .035), None, .002, .001, 1, .8)


def terre(x, y): P = np.stack(np.broadcast_arrays(x, y, 0*x), -1); return .012+.018*fbm(P, 1.7, 4, 5)-.03*np.exp(-((x+1.2)**2+(y+.1)**2)/.5)+.02*np.exp(-((x-1.3)**2+(y-.7)**2)/.3)


def sol(L, g):
    x, y = np.arange(X0-.05, X1+.1, .07), np.arange(Y0-.05, Y1+.45, .07); X, Y = np.meshgrid(x, y, indexing='ij'); L('Terre', 'sol forge').grille(np.stack([X, Y, terre(X, Y)], -1), np.stack([X, Y], -1)/1.6)
    def dalle(u, v):
        P = np.stack(np.broadcast_arrays(u, v, 0*u), -1); feu = np.hypot(u-1.5, v-.3); r = .55*bruit(P, .55, 4); encl = np.hypot((u+1.55)*.9, v-.35)
        return (np.minimum(feu/1.5, encl/1.15)+r*.55 > 1.) & ~((u > 1.) & (v > -.1))
    A = decoupe(g, X0, X1, Y0, Y1+.3, .46, .56, None); A = A[dalle((A[:, 0]+A[:, 1])/2, (A[:, 2]+A[:, 3])/2)]; j = .011; m = np.stack([A[:, 0]+A[:, 1], A[:, 2]+A[:, 3]], 1)/2; A = A[(np.linalg.norm(m[:, None]-m[None], axis=-1) < .75).sum(1) > 4]; A = A+np.array([j, -j, j, -j]); n = len(A)
    dalles(L('Dalles', 'dalle suie'), lambda u, v, d: np.stack(np.broadcast_arrays(u, v, d), -1), A, .021+g.normal(0, .0016, (n, 1))+g.normal(0, .0012, (n, 4)), .007, g, .005, 1.5, -.03)


def caillou(g, r, plat=1.):
    """Morceau de charbon de bois : casse a facettes, plus long que large."""
    return rocher(g, r, 3).pose(rot(g.standard_normal(3), g.uniform(0, 6))*np.array([[1.35], [.85], [.8*plat]]))


def tas(L, g, nom, mat, n, tire, r, chaud=None):
    p = L(nom, mat)
    for _ in range(n):
        c = np.asarray(tire(), float); k = len(p.q); p.plus(caillou(g, g.uniform(*r)).pose(None, c)); teinte(p, k, g.random() if chaud is None else float(np.clip(chaud(c), 0, 1)))


def foyer(L, g, feux):
    br = L('Foyer', 'brique suie'); dl = L('Foyer Dalles', 'dalle suie'); f = L('Foyer Fers', 'fer')
    for i in range(3):
        C, w = pan(PIED[i], PIED[i+1]); trou = [(w/2-.33, w/2+.33, .06, .5)] if i == 1 else []
        mur(L('Foyer Mortier', 'mortier suie'), C.va(d=-.01).Pi, np.linspace(0, w, 16), np.linspace(-.05, .76, 10), trou, .16, None, 1.4, .01, i)
        briques(br, C.P, 0, w, .0, .762, trou, 40+i)
        n = max(2, int(w/.42)); x = np.linspace(-.06 if i else 0, w+(.06 if i < 2 else 0), n+1)
        for a, b in zip(x[:-1], x[1:]): pose(dl, C, (a+b)/2, .815, -.1, (b-a-.008, .36, .105), g, .018, None, use=.005)
        if trou:
            u = w/2; pose(dl, C, u, .56, -.03, (.86, .2, .12), g, .02, 0, use=.006); q = C.P(np.array([u-.33, u+.33, u+.33, u-.33]), np.array([.02, .02, .5, .5]), -.16); r = C.P(np.array([u-.33, u+.33, u+.33, u-.33]), np.array([.02, .02, .5, .5]), -.62)
            N_ = np.array([r, [q[0], r[0], r[3], q[3]], [r[1], q[1], q[2], r[2]], [q[3], r[3], r[2], q[2]]]); L('Foyer Niche', 'suie').quads(np.r_[N_, N_[:, ::-1]], tuile=1.)
            for k in range(7): a = C.P(u+g.uniform(-.24, .24), .07+.055*(k//3)+g.uniform(0, .02), -.12-g.uniform(0, .1)); L('Foyer Buches', 'buche').balaye([a, a+C.I*.2, a+C.I*.42+C.U*g.normal(0, .02)], ROND*g.uniform(.026, .038), tuile=.8)
    # Contre-coeur en brique au dos du feu, sur les deux murs
    for C, a, b in ((NORD, 4.14, 6.), (EST, 0., 1.94)):
        briques(br, C.va(d=.09).P, a, b, .8, 2.05, (), 60+int(b)); mur(L('Foyer Mortier', 'mortier suie'), C.va(d=.085).Pi, np.linspace(a, b, 16), np.linspace(.78, 2.05, 12), [], .07, None, 1.4, .008, 5)
    # Sole et cuvette
    u = np.linspace(-1, 1, 41); A, B = np.meshgrid(u, u, indexing='ij'); R = np.hypot(A, B); z = .85+.075*lisse(.25, .62, R)-.06*lisse(.8, 1.2, R)+.018*fbm(np.stack([A, B, 0*A], -1), 3.5, 4, 2); Q = COEUR*[1, 1, 0]+A[..., None]*AXE*.62+B[..., None]*COTE*.8+z[..., None]*UP
    Q[..., 0] = np.minimum(Q[..., 0], 2.9); Q[..., 1] = np.minimum(Q[..., 1], 1.9); L('Sole', 'cendre').grille(Q, tuile=.8, envers=True); fond = np.array([(X1, Y1, .8), (1.2, Y1, .8), (1.2, 1.4, .8), (2.2, .15, .8), (X1, .15, .8)]); L('Sole', 'cendre').quads([[fond[0], fond[1], fond[2], fond[3]], [fond[0], fond[3], fond[4], fond[4]]], tuile=.8)
    def coeur():
        a, r = g.uniform(0, 6.28), .27*np.sqrt(g.random()); return COEUR+AXE*r*np.cos(a)+COTE*r*1.15*np.sin(a)+UP*(.035+.075*(1-(r/.27)**2)*g.uniform(.5, 1.2))
    tas(L, g, 'Braises', 'braise', 420, coeur, (.012, .029), lambda c: 1.12-np.linalg.norm((c-COEUR)[:2])/.27*1.02+g.normal(0, .13))
    def bord(): a, r = g.uniform(0, 6.28), g.uniform(.2, .58); return COEUR+AXE*r*np.cos(a)*.9+COTE*r*1.2*np.sin(a)+UP*(.02+.05*lisse(.2, .34, r)*g.random())
    tas(L, g, 'Charbon du foyer', 'charbon', 520, bord, (.01, .03))
    for k in range(5): a = 2*np.pi*k/5; feux.append(dict(p=[*(COEUR+AXE*(.05+.13*np.cos(a))+COTE*.15*np.sin(a)+UP*.34)], f=2.3, r=.09, flamme=2))
    # Barre en chauffe : le bout blanc dans les braises, l'autre repose sur le bord
    a, b = COEUR+UP*.1+COTE*.05, COEUR+AXE*.86+COTE*.2+UP*.12; p = L('Fer chaud', 'braise')
    for t in np.linspace(0, .34, 9)[:-1]: k = len(p.q); p.balaye([a+(b-a)*t, a+(b-a)*(t+.043)], carre(.021, .021), tuile=.5, bouts=t == 0); teinte(p, k, float(1.25-t*3.))
    f.balaye([a+(b-a)*t for t in np.linspace(.34, 1, 6)], carre(.021, .021), tuile=.5)
    # Hotte
    base = np.array([(1.02, 2.), (1.02, 1.32), (2.2, -.06), (3., -.06)]); som = np.array([(1.95, 2.), (1.95, 1.72), (2.5, 1.02), (3., 1.02)]); s = np.linspace(0, 3, 40); t = np.linspace(0, 1, 16); f_ = lambda K: np.stack([np.interp(s, range(4), K[:, i]) for i in (0, 1)], -1)
    B_, S_ = f_(base), f_(som); e = lisse(0, 1, t)*.55+t*.45; P = np.concatenate([B_[:, None]*(1-e[None, :, None])+S_[:, None]*e[None, :, None], np.broadcast_to((1.86+t*(H-1.8))[None, :, None], (40, 16, 1))], -1); P += (fbm(P, 1.8, 3, 6)*.022)[..., None]*np.array([.7, .7, .1])
    U = np.stack(np.broadcast_arrays(s[:, None]*.62, t[None]*.75), -1); L('Hotte', 'enduit suie').grille(P, U); L('Hotte Dedans', 'suie').grille(P+np.array([.07, .07, 0]), U, envers=True)
    lt = L('Hotte Linteau', 'chene suie'); z = 1.79
    for i in range(3): d = (base[i+1]-base[i])/np.linalg.norm(base[i+1]-base[i]); a = np.array([*(base[i]-d*(.1 if i == 1 else 0)), z]); b = np.array([*(base[i+1]+d*(.1 if i == 1 else 0)), z]); lt.poutre(a, b, .17, .19, arc=.012 if i == 1 else 0, use=.008, n=14, s=i)
    for q in base[1:3]:
        a = np.array([*q, 1.68]); o = np.array([*(q-base.mean(0)), 0]); o /= np.linalg.norm(o); f.balaye([a+o*.1, a+o*.105+UP*.2, a+o*.1+UP*(H-1.72)], carre(.04, .009), tuile=.6, haut=o); f.bloc(a+o*.1+UP*.02, (.03, .03, .03), None, .008, .001, 1, .8)
    c = PIED[1:3].mean(0); tige(f, [np.array([*(c+COTE[:2]*t), .77])+AXE*.17+UP*.0 for t in (-.62, .62)], .009)   # barre a pinces devant la sole
    for t in (-.6, 0, .6): q = np.array([*(c+COTE[:2]*t), .77]); tige(f, [q+AXE*.02, q+AXE*.17], .008)
    for t, l in ((-.42, .5), (-.27, .44), (.33, .52), (.47, .46)): pince(f, np.array([*(c+COTE[:2]*t), .775])+AXE*.182, np.stack([COTE, -UP, AXE], 1), l)
    tige(f, [COEUR+AXE*.5+COTE*-.5+UP*.09, COEUR+AXE*.1+COTE*-.36+UP*.08, COEUR+COTE*-.2+UP*.1], .008)   # tisonnier


def pince(p, c, R, l=.5):
    """Pince de forge pendue par la charniere : deux branches qui se croisent au rivet. Repere : x ouverture, y longueur (branches vers +y)."""
    q = Piece()
    for s in (-1, 1): q.balaye(np.array([(s*.006, -.1*l*2, 0), (s*.017, -.07*l*2, 0), (s*.02, -.035*l*2, 0), (0, 0, s*.004), (-s*.02, .05, s*.002), (-s*.026, l*.3, 0), (-s*.036, l*.62, 0), (-s*.03, l*.72, 0)]), np.array([[-.007, -.004], [.007, -.004], [.007, .004], [-.007, .004]]), tuile=.5, haut=(0, 0, 1))
    q.tourne((0, 0, -.009), [(0, 0), (.011, 0), (.011, .018), (0, .018)][::-1], 10, .5); p.plus(q.pose(R, c))


def marteau(L, c, R, k=1., genre=0):
    """Tete forgee, manche de frene bute. Repere : x manche, y tete, z epaisseur."""
    t, m = Piece(), Piece(); a = .055*k; e = .021*k
    if genre == 0: S = [(-1.05, .78, .78), (-1., 1., 1.), (-.55, 1.05, 1.05), (-.35, .82, .95), (.35, .82, .95), (.6, .95, .9), (1.02, 1.05, .22), (1.08, .9, .1)]
    else: S = [(-1.05, .8, .8), (-1., 1., 1.), (-.5, 1., 1.), (-.3, .8, .9), (.3, .8, .9), (.5, .78, .78), (.85, .72, .72), (1.05, .4, .4)]
    b = np.linspace(0, 2*np.pi, 16, endpoint=False); s = lambda v: np.sign(v)*np.abs(v)**.5; P = np.array([[(s(np.cos(u))*e*w*1.05, y*a, s(np.sin(u))*e*h) for u in b] for y, w, h in S]); t.grille(P, fv=True, tuile=.4)
    for i in (0, -1): n = np.roll(P[i], -1, 0); o = np.broadcast_to(P[i].mean(0), (16, 3)); t.quads(np.stack([o, P[i], n, n] if i else [o, n, P[i], P[i]], 1), tuile=.4)
    x = np.linspace(-.02, .33*k**.5, 9); m.balaye(np.stack([x, 0*x, 0*x], 1), ROND*[.0095*k**.4, .0145*k**.4], 1+.22*np.sin(np.linspace(-.4, 4.4, 9)), tuile=.5); L('Outils', 'acier').plus(t.pose(R, c)); L('Manches', 'bois gris').plus(m.pose(R, c))


def fer_a_cheval(p, c, R, r=.062):
    a = np.linspace(-2.45, 2.45, 19); w = np.where(np.abs(a) > 1.7, .9, 1.); ch = np.stack([r*np.sin(a)*w, r*1.12*np.cos(a), 0*a], 1); p.balaye(ch, np.array([[-.004, -.012], [.004, -.012], [.004, .012], [-.004, .012]])[:, ::-1], 1.15-.25*np.abs(a)/2.45, tuile=.5, haut=(0, 0, 1)); q = p.q[-3:]
    for k in range(len(p.q)-3, len(p.q)): p.q[k] = p.q[k]@np.asarray(R).T+c


def enclume(L, g):
    c = np.array([-1.6, .4, 0]); R = rot(UP, np.radians(35)); s = Piece(); n = 36; a = np.linspace(0, 2*np.pi, n, endpoint=False); k = 1+.06*np.sin(3*a+1)+.035*np.sin(7*a)
    z = np.array([-.03, .03, .12, .25, .38, .47, .5]); r = np.array([.335, .318, .3, .292, .29, .288, .276]); P = np.stack([r[:, None]*k*np.cos(a), r[:, None]*k*np.sin(a), np.broadcast_to(z[:, None], (7, n))], -1); P += fbm(P*[1, 1, .3], 9, 2)[..., None]*.012*np.array([1, 1, 0]); s.grille(P, np.stack(np.broadcast_arrays(np.linspace(0, 1.9, n+1)[None], z[:, None]), -1)/.7, fv=True, envers=True); L('Billot', 'ecorce').plus(s.pose(None, c))
    t = Piece(); q = np.linspace(0, 1, 7)[:, None, None]; T = P[-1][None]*[1, 1, 0]*q+[0, 0, .5]; T[..., 2] += .004*bruit(T, 14); t.grille(T, .5+T[:, np.r_[0:n, 0], :2]*.5/.31, fv=True); L('Billot Dessus', 'buche bout').plus(t.pose(None, c)); f = L('Billot Fers', 'fer')
    for z in (.1, .4): f.balaye(c+np.stack([.305*k*np.cos(a), .305*k*np.sin(a), 0*a+z], 1)[np.r_[0:n, 0]], carre(.006, .034), tuile=.8, bouts=False)
    e = Piece(); b = np.linspace(0, 2*np.pi, 28, endpoint=False); se = lambda v, p: np.sign(v)*np.abs(v)**p
    # Pied et taille, de bas en haut, puis la table du talon a la bigorne
    Z = np.array([0, .012, .035, .06, .085, .11, .135, .155, .175]); A = np.array([.15, .155, .15, .118, .096, .092, .104, .13, .16]); B = np.array([.125, .13, .124, .088, .066, .06, .062, .06, .056]); ex = np.array([.3, .3, .32, .45, .5, .5, .45, .35, .3])
    P = np.array([[(se(np.cos(u), k_)*a_*(1-.12*np.cos(2*u)**2*(z_ < .05)), se(np.sin(u), k_)*b_, z_) for u in b] for z_, a_, b_, k_ in zip(Z, A, B, ex)]); e.grille(P, fv=True, envers=True, tuile=.6)
    sec = [(-.25, .05, .022, .25), (-.246, .054, .03, .25), (-.2, .055, .034, .25), (-.12, .056, .05, .25), (0, .057, .055, .25), (.1, .057, .055, .25), (.128, .056, .054, .25), (.131, .05, .046, .3), (.165, .049, .045, .4), (.17, .046, .042, .8), (.23, .041, .037, 1.), (.29, .032, .028, 1.), (.34, .021, .018, 1.), (.375, .011, .01, 1.), (.392, .004, .004, 1.)]
    haut = lambda x: .272-.014*(x > .13)+.03*max(0, (x-.2)/.19)**2*.6; P = np.array([[(x, se(np.cos(u), k_)*w, haut(x)-h+se(np.sin(u), k_)*h) for u in b] for x, w, h, k_ in sec]); e.grille(P, fv=True, tuile=.6)
    o = np.broadcast_to(P[0].mean(0), (28, 3)); m = np.roll(P[0], -1, 0); e.quads(np.stack([o, m, P[0], P[0]], 1), tuile=.6); k = Piece(); k.angle = 45
    L('Enclume', 'acier').plus(e.pose(R, c+UP*.5)); L('Enclume Trou', 'suie').plus(Piece().bloc((-.19, 0, .2725), (.024, .024, .003), None, .001).pose(R, c+UP*.5))
    for x, y in ((-.12, .15), (.12, .15), (-.12, -.15), (.12, -.15)): v = R@np.array([x, y, 0])+c+UP*.5; f.balaye([v-UP*.03, v+UP*.03, v+UP*.045-R@np.array([0, np.sign(y)*.04, 0])], carre(.014, .014), tuile=.5)
    marteau(L, c+UP*.796+R@np.array([-.02, .01, 0]), R@rot(UP, 2.5), 1.25); fe = L('Quincaille', 'fer'); pince(fe, c+R@np.array([.27, -.03, 0])+UP*.52, R@rot(UP, 1.2), .46); p = L('Fer chaud', 'braise'); a = c+UP*.783+R@np.array([.07, -.01, 0]); d = R@np.array([.28, .96, 0])
    for t in range(5): k = len(p.q); p.balaye([a+d*(.03*t), a+d*(.03*t+.03)], carre(.03, .012), tuile=.5, bouts=t == 0); teinte(p, k, .92-.2*t)
    fe.balaye([a+d*.15, a+d*.3, a+d*.44], carre(.026, .012), tuile=.5)


def cuve(L, c, r=.3, h=.52):
    m, f = Piece(), Piece()
    for k in range(18):
        u = np.linspace(k, k+.955, 4)/18*2*np.pi; z = np.linspace(0, h*(1+.012*np.sin(k*5.)), 6)
        for e, inv in ((0, True), (.022, False)): rr = r*(.9+.1*z/h)-e; m.grille(np.stack([rr[:, None]*np.cos(u), rr[:, None]*np.sin(u), np.broadcast_to(z[:, None], (6, 4))], -1), np.stack(np.broadcast_arrays(u*r/1.3+k*.37, z[:, None]/1.3), -1), envers=inv)
        ri = r*(.9+.1)-.022; m.quads([[(q*np.cos(w), q*np.sin(w), z[-1]) for q, w in ((r, u[0]), (r, u[-1]), (ri, u[-1]), (ri, u[0]))]], tuile=1.)
    for t in (.14, .52, .86): q = r*(.9+.1*t)+.004; f.tourne((0, 0, t*h-.019), [(q-.008, 0), (q, .0), (q, .038), (q-.008, .038)], 30, .8)
    L('Cuve', 'bois gris').plus(m.pose(None, c)); L('Cuve Fers', 'fer').plus(f.pose(None, c)); L('Eau de trempe', 'eau seau').tourne((c[0], c[1], c[2]+h*.82), [(r*.955, 0), (r*.5, 0), (0, 0)], 30)


def soufflet(L, g):
    """Soufflet a deux ais : cuir plisse cloue, tuyere de fer dans le flanc du foyer, bati et levier."""
    o = np.array([2.62, -.14, .74]); n = 44; a = np.linspace(0, 2*np.pi, n, endpoint=False); l = 1.12; w = .33
    y = -.5*l*(1-np.cos(a)); k = np.sqrt(np.clip(-y/l, 0, 1)); x = w*np.sin(a)*(.32+.68*k**.8)+.0; ferme = np.stack([x, y], -1); pente = lambda v: .05-.36*v/l; ouv = pente(y)
    for s, z0 in ((0, -.03), (1, .0)):
        P = np.stack([np.stack([ferme[:, 0]*q, v, (pente(v) if s else 0*v)+z0], -1) for q in (1., .66, .33, .02) for v in (y*q-.5*l*(1-q),)]); b = L('Soufflet Ais', 'porte'); V = P[:, np.r_[0:n, 0], :2]/1.1; b.grille(P+o+UP*.03, V, fv=True, envers=False); b.grille(P+o, V, fv=True, envers=True); b.grille(np.stack([P[0], P[0]+UP*.03])+o, fv=True, tuile=1.1)
    t = np.linspace(0, 1, 25); pli = np.abs((t*4 % 1)-.5)*2; C = np.stack([np.stack([ferme[:, 0]*(1-.17*(1-pli[i])*(.35+.65*k)), y*(1-.045*(1-pli[i]))-.02*(1-pli[i]), ouv*t[i]], -1) for i in range(25)]); C += (bruit(C, 9)*.007)[..., None]; L('Soufflet Cuir', 'cuir').grille(C+o, np.stack(np.broadcast_arrays(np.linspace(0, 2.6, n+1)[None], t[:, None]*.55), -1)/.6, fv=True); cl = L('Soufflet Clous', 'laiton')
    for i in range(0, n):
        for z in (.0, ouv[i]+.015): v = o+[ferme[i, 0]*1.004, y[i], z]; m_ = np.array([np.sin(a[i]), np.cos(a[i]), 0.]); cl.bloc(v+m_*.002, (.013, .013, .013), None, .004, 0, 1, .5)
    f = L('Quincaille', 'fer'); f.tourne((0, 0, 0), [(.05, 0), (.042, .1), (.026, .32), (.024, .46)], 14, .6); q = f.q[-1]; f.q[-1] = q@vers((0, 1, -.02)).T+o+[0, -.05, .02] if False else np.stack([q[..., 0], q[..., 2], -q[..., 1]], -1)+o+[0, -.06, .03]
    b = L('Soufflet Bati', 'chene')
    for x_ in (-.42, .37): b.poutre(o*[1, 1, 0]+[x_, -.62, 0], o*[1, 1, 0]+[x_, -.62, 1.62], .1, .1, use=.006, haut=(0, 1, 0)); b.poutre(o*[1, 1, 0]+[x_, -.95, .05], o*[1, 1, 0]+[x_, -.3, .05], .1, .1, use=.005)
    for z in (.66, 1.58): b.poutre(o*[1, 1, 0]+[-.47, -.62, z], o*[1, 1, 0]+[.42, -.62, z], .1, .1, use=.005)
    A, B = o*[1, 1, 0]+[-.1, .1, 1.62], o*[1, 1, 0]+[-.16, -1.5, 1.78]; b.poutre(A, B, .062, .07, use=.008, n=12); v = o+[0, -1.02, .42]; h = A+(B-A)*.76; ch = L('Chaines', 'fer'); chaine(ch, h, v); m = B+(A-B)*.05; tige(L('Cordes', 'jute'), [m, m-UP*.35, m-UP*.55], .009); tige(L('Manches', 'bois gris'), [m-UP*.55-[.08, 0, 0], m-UP*.55+[.08, 0, 0]], .014)


def chaine(p, a, b, e=.05):
    d = np.asarray(b)-a; n = max(2, int(np.linalg.norm(d)/(e*.72))); u = np.linspace(0, 2*np.pi, 13); d = d/np.linalg.norm(d); x = np.cross(d, (1, .1, 0)); x /= np.linalg.norm(x); y = np.cross(d, x)
    for k in range(n): c = a+(np.asarray(b)-a)*(k+.5)/n; w = x if k % 2 else y; p.balaye(c+np.cos(u)[:, None]*w*e*.27+np.sin(u)[:, None]*d*e*.5, ROND[::2]*.0045, tuile=.4, bouts=False, haut=np.cross(d, w))


def etabli(L, g):
    c = np.array([0, -1.05, 0]); b = L('Etabli', 'etabli'); l, h = 2.3, .9
    for k in range(3): i = len(b.q); b.poutre(c+[-l/2+g.uniform(0, .03), (k-1)*.235, h-.04], c+[l/2-g.uniform(0, .03), (k-1)*.235, h-.04], .23, .08, use=.003, n=26, s=k, haut=UP); teinte(b, i, g.random())
    p = L('Etabli Pieds', 'chene')
    for x in (-.95, .95):
        for y in (-.26, .26): p.poutre(c+[x, y, 0], c+[x, y, h-.08], .115, .115, use=.005, haut=(0, 1, 0))
        p.poutre(c+[x, -.33, h-.13], c+[x, .33, h-.13], .1, .11, use=.004); p.poutre(c+[x, -.3, .2], c+[x, .3, .2], .08, .09, use=.004)
    for y in (-.2, 0, .2): i = len(b.q); b.poutre(c+[-.98, y, .265], c+[.98, y, .265], .19, .03, use=.003, n=14); teinte(b, i, g.random())
    f, z = L('Quincaille', 'fer'), h+.002; A = lambda x, y, z_=0.: c+[x, y, z+z_]
    marteau(L, A(.36, -.12, .021), rot(UP, 2.75), 1.); marteau(L, A(.72, .2, .017), rot(UP, -2.2), .75, 1); pince(f, A(.02, .17, .008), rot(UP, 1.85), .5)
    for k, (x, y, a) in enumerate(((-.36, -.2, .4), (-.29, -.16, 1.7), (-.42, -.1, 2.9))): fer_a_cheval(f, A(x, y, .006+.008*k), rot(UP, a)@rot((1, 0, 0), .06*k))
    for k in range(5): x = -.03+.048*k; m = g.uniform(.2, .28); q = L('Outils', 'acier'); q.balaye([A(x, -.29, .008), A(x+g.normal(0, .008), -.29+m, .008)], [carre(.024, .007), ROND*.007, carre(.016, .016), carre(.012, .006), ROND*.0055][k], tuile=.4); L('Manches', 'bois gris').tourne((0, 0, 0), [(.0, 0), (.012, .004), (.0155, .04), (.012, .085), (.008, .1), (0, .1)][::-1], 9, .5); w = L('Manches', 'bois gris'); w.q[-1] = np.stack([w.q[-1][..., 0], -w.q[-1][..., 2], w.q[-1][..., 1]], -1)+A(x, -.27, .013)
    # Lame de couteau ebauchee, pentures finies, bol de rivets, chiffon
    t = np.linspace(0, 1, 12); pr = np.stack([-.012-.006*np.sin(t*3), .018*(1-t**3.2)], 1); q = L('Outils', 'acier'); s = np.stack([t*.24, 0*t, 0*t], 1); K = np.stack([s+np.stack([0*t, pr[:, 0], 0*t+.001], 1), s+np.stack([0*t, pr[:, 0], 0*t+.006], 1), s+np.stack([0*t, pr[:, 1], 0*t+.002], 1)]); R = rot(UP, .5); q.grille(K@R.T+A(.98, -.2), tuile=.4); q.balaye(np.array([(-.1, 0, .003), (.005, 0, .003)])@R.T+A(.98, -.2), carre(.012, .006), tuile=.4)
    for k in range(3): v = A(-.62+.012*k, .2-.03*k, .004+.007*k); f.balaye([v, v+[.34, .02*k, 0]], np.array([[-.0165, -.003], [.0165, -.003], [.0165, .003], [-.0165, .003]])*[1.1-.05*k, 1], np.linspace(1.15, .55, 2), tuile=.5); f.tourne(v+[.35, .02*k, -.003], [(0, 0), (.02, 0), (.02, .006), (0, .006)][::-1], 12, .5); f.tourne(v-[0, 0, .003], [(.006, 0), (.014, 0), (.014, .02), (.006, .02)][::-1], 10, .5)
    vaisselle(L, A(.55, .02), 'bol', 3); vaisselle(L, A(-1.02, .2), 'chope', 5)
    for _ in range(40): r = .05*np.sqrt(g.random()); a = g.uniform(0, 6.28); f.tourne(A(.55+r*np.cos(a), .02+r*np.sin(a), .035+g.uniform(0, .018)), [(0, 0), (.006, .001), (.004, .006), (0, .007)][::-1], 6, .4)
    # Etau a pied
    e = L('Etau', 'fer'); v = c+[-.78, .43, 0]; e.poutre(v, v+UP*1.02, .045, .05, use=.002, haut=(0, 1, 0))
    for s in (0, 1): e.bloc(v+[0, .055*s, 1.02], (.13, .042, .1), None, .012, .002, s, .5); e.bloc(v+[0, .055*s+(.012 if s else -.012)*0, .9], (.06, .045, .22), None, .01, .002, s, .5)
    e.balaye([v+[0, -.08, .86], v+[0, .2, .86]], ROND*.017, tuile=.4); e.balaye([v+[0, .18, .86], v+[0, .225, .86]], ROND*.028, tuile=.4); tige(e, [v+[-.1, .205, .84], v+[.12, .205, .88]], .007)
    # Sous l'etabli : caisse de ferraille
    k = L('Caisse', 'bois gris'); o = c+[.35, 0, .28]
    for s in (-1, 1): k.bloc(o+[0, s*.15, .09], (.52, .018, .18), None, .004, .002, s+3, 1.2, 0); k.bloc(o+[s*.25, 0, .09], (.018, .28, .18), None, .004, .002, s+5, 1.2, 1)
    for _ in range(26): a = g.uniform(0, 3.14); d = np.array([np.cos(a), np.sin(a), g.normal(0, .25)])*g.uniform(.05, .13); q = o+[g.uniform(-.14, .14), g.uniform(-.06, .06), g.uniform(.05, .17)]; f.balaye([q-d, q+d*.2+UP*.01, q+d], carre(g.uniform(.012, .03), .007), tuile=.5)


def ratelier(L, g):
    c = np.array([.5, 1.955, 0]); b = L('Ratelier', 'chene'); f = L('Quincaille', 'fer'); R = np.stack([(0, 0, -1.), (1., 0, 0), (0, -1., 0)], 1)
    for z in (1.78, 1.38): b.poutre(c+[-.68, 0, z], c+[.68, 0, z], .035, .11, use=.003, n=12)
    for x in np.linspace(-.6, .6, 9): tige(f, [c+[x, -.01, 1.8], c+[x, -.07, 1.8], c+[x, -.078, 1.818]], .0055)
    for x, k, t in ((-.525, 1.1, 0), (-.375, .8, 1), (-.225, 1.5, 0), (-.07, .7, 1), (.07, 1., 0)): marteau(L, c+[x, -.06, 1.83], R@rot((1, 0, 0), g.normal(0, .06)), k, t)
    P = np.stack([(1., 0, 0), (0, 0, -1.), (0, 1., 0)], 1)
    for x, l in ((.24, .52), (.375, .44), (.525, .58)): pince(f, c+[x, -.055, 1.76], P@rot((0, 0, 1), g.normal(0, .05)), l)
    for x in np.linspace(-.6, .62, 8): tige(f, [c+[x, -.01, 1.4], c+[x, -.06, 1.4], c+[x, -.066, 1.415]], .005)
    for k, x in enumerate(np.linspace(-.6, .62, 8)):
        if k % 3 == 1: a = np.linspace(.4, 2*np.pi-.4, 22); f.balaye(c+np.stack([x+.075*np.sin(a), 0*a-.045, 1.335+.075*np.cos(a)], 1), ROND[::2]*.005, tuile=.4)
        elif k % 3 == 0: fer_a_cheval(f, c+[x, -.045, 1.345], np.stack([(1., 0, 0), (0, 0, 1.), (0, -1., 0)], 1), .06)
        else: L('Outils', 'acier').balaye([c+[x, -.045, 1.42], c+[x+.004, -.045, 1.08]], carre(.022, .006), tuile=.4)


def etagere(L, g):
    c = np.array([-2.79, -.6, 0]); b = L('Etagere', 'bois gris'); f = L('Quincaille', 'fer')
    for y in (-.93, 0, .93): b.poutre(c+[.14, y, 0], c+[.14, y, 1.95], .06, .055, use=.004, haut=(0, 1, 0)); b.poutre(c+[-.12, y, 0], c+[-.12, y, 1.95], .06, .055, use=.004, haut=(0, 1, 0))
    for z in (.32, .86, 1.36, 1.84):
        for x in (-.09, .1): k = len(b.q); b.poutre(c+[x, -.98, z], c+[x, .98, z], .185, .032, arc=.008, use=.002, n=14, s=int(z*10)); teinte(b, k, g.random())
    for k in range(17): r = g.uniform(.008, .014); y = g.uniform(-.8, -.1); x = -.08+.02*(k % 9); q = c+[x, y*.2-.45, .34+r+.024*(k//9)]; f.balaye([q-[0, .43+g.uniform(0, .05), 0], q+[0, .43, 0]], carre(2*r, 2*r) if k % 2 else ROND*r, tuile=.6)
    for k in range(6): fer_a_cheval(f, c+[.02, .45, .345+.0085*k], rot(UP, 1.4+g.normal(0, .12)), .066)
    for k in range(5): fer_a_cheval(f, c+[.03, .7, .345+.0085*k], rot(UP, 1.7+g.normal(0, .12)), .062)
    for k, (y, s, n) in enumerate(((-.7, .11, 'cruche'), (-.43, 0, 'chope'), (.16, 0, 'bol'), (.36, 0, 'bol'))): vaisselle(L, c+[0, y, .877], n, k+20)
    for y, r, h in ((.62, .085, .2), (.83, .07, .15)): tonneau(L('Barils', 'bois gris'), L('Barils Fers', 'fer'), c+[0, y, .877], r, h)
    k = L('Boites', 'porte')
    for y, l, h in ((-.68, .34, .13), (-.25, .28, .17), (.5, .42, .15)):
        o = c+[0, y, 1.377]
        for s in (-1, 1): i = len(k.q); k.bloc(o+[s*.11, 0, h/2], (.014, l, h), None, .003, .001, 1, 1., 1); k.bloc(o+[0, s*(l/2-.007), h/2], (.21, .014, h), None, .003, .001, 2, 1., 0); teinte(k, i, g.random())
        k.bloc(o+[0, 0, .006], (.21, l-.02, .012), None, .002, 0, 3, 1., 1)
        for _ in range(16): q = o+[g.uniform(-.08, .08), g.uniform(-l/2+.05, l/2-.05), h*g.uniform(.5, .95)]; d = g.standard_normal(3)*[.03, .03, .012]; f.balaye([q-d, q+d], carre(.007, .007), tuile=.4)
    chandelle(L, c+[.03, -.05, .877], .07, .016, 4)
    for y, r, h in ((-.6, .06, .16), (-.4, .05, .12), (.05, .07, .19)): L('Pots', 'terre cuite').tourne(c+[0, y, 1.857], [(0, 0), (r*.7, 0), (r*.98, h*.3), (r, h*.55), (r*.72, h*.86), (r*.6, h*.92), (r*.68, h), (r*.55, h*.98), (r*.5, h*.86), (0, h*.8)][::-1][::-1], 20, .5)


def tablier(L, g):
    """Tablier de cuir pendu a un clou, sur le poteau ouest."""
    t = np.linspace(0, 1, 26); s = np.linspace(-1, 1, 21); T, S_ = np.meshgrid(t, s, indexing='ij'); w = .1+.2*lisse(.05, .34, T); P = np.stack([.045+.03*np.sin(S_*7+2*T)*lisse(.05, .6, T)+.02*bruit(np.stack([S_, T, 0*T], -1), 3), S_*w*(1-.1*T), 1.78-T*1.0-.05*S_**2*(T < .3)], -1); L('Tablier', 'cuir').grille(P+[-2.93, .62, 0], np.stack([S_*w, T], -1)/.7); L('Tablier', 'cuir').grille(P+[-2.934, .62, 0], np.stack([S_*w, T], -1)/.7, envers=True)
    tige(L('Tablier', 'cuir'), [(-2.89, .53, 1.76), (-2.9, .6, 1.93), (-2.9, .64, 1.93), (-2.89, .71, 1.76)], .006); tige(L('Quincaille', 'fer'), [(-2.99, .62, 1.92), (-2.87, .62, 1.925)], .006)


def reserves(L, g):
    b = L('Bac a charbon', 'bois gris'); c = np.array([2.52, -1.98, 0]); l, w, h = .86, .84, .5
    for s in (-1, 1):
        for k in range(3): z = .085+k*.165; b.poutre(c+[-l/2, s*w/2, z], c+[l/2, s*w/2, z], .03, .155, use=.003); b.poutre(c+[s*l/2, -w/2, z], c+[s*l/2, w/2, z], .03, .155, use=.003)
        for t in (-1, 1): b.poutre(c+[s*(l/2-.05), t*(w/2-.05), 0], c+[s*(l/2-.05), t*(w/2-.05), h+.05], .06, .06, use=.003, haut=(0, 1, 0))
    def dans(): x, y = g.uniform(-1, 1, 2); return c+[x*(l/2-.05), y*(w/2-.05), .3+.24*(1-x*x*.6)*(1-y*y*.6)+.1*x*.6+g.uniform(-.04, .02)]
    tas(L, g, 'Charbon', 'charbon', 520, dans, (.028, .062)); q = Piece(); u = np.linspace(-1, 1, 12); X, Y = np.meshgrid(u, u, indexing='ij'); L('Charbon Fond', 'suie').grille(np.stack([X*l/2*.98+c[0], Y*w/2*.98+c[1], .24+.24*(1-X*X*.6)*(1-Y*Y*.6)+.06*X], -1))
    def pied(): a = g.uniform(1.6, 3.6); r = .62+abs(g.normal(0, .22)); p = c+[r*np.cos(a), r*np.sin(a), 0]; return [p[0], min(p[1], 1.), terre(p[0], p[1])+.012]
    tas(L, g, 'Charbon', 'charbon', 60, pied, (.012, .04))
    # Pelle plantee dans le tas
    a, d = c+[-.1, .1, .5], np.array([-.42, .5, 1.]); d /= np.linalg.norm(d); tige(L('Manches', 'bois gris'), [a, a+d*.55, a+d*1.05], .016); R = vers(d) if True else None; p = Piece(); u = np.linspace(-1, 1, 9); v = np.linspace(0, 1, 9); U_, V_ = np.meshgrid(u, v, indexing='ij'); p.grille(np.stack([U_*.11*(1-.25*V_**3), .03*U_**2-.01, -V_*.27+.03], -1), tuile=.5); p.grille(np.stack([U_*.11*(1-.25*V_**3), .03*U_**2-.007, -V_*.27+.03], -1), tuile=.5, envers=True); L('Quincaille', 'fer').plus(p.pose(R, a))
    # Fers en barre dans l'angle sud-ouest, tonneau, roue a ferrer
    f = L('Quincaille', 'fer')
    for k in range(11): x, y = -2.9+.045*(k % 6)+g.normal(0, .01), -2.36+.06*(k//6)+g.normal(0, .02); t = np.array([g.normal(0, .05), -.18+g.normal(0, .02), 0]); m = g.uniform(1.5, 2.3); f.balaye([(x, y, .02), (x+t[0], y+t[1], m)], [carre(.022, .022), carre(.034, .009), ROND*.011][k % 3], tuile=.6)
    tonneau(L('Barils', 'bois gris'), L('Barils Fers', 'fer'), (-2.05, -2.22, .02), .27, .78); roue(L, np.array([-2.84, 1.32, .47]), vers((1., 0, .17)), .47)
    # Meule a eau, le long du mur sud
    o = np.array([-.55, -2.2, 0]); b = L('Meule Bati', 'chene'); m = Piece(); prof = np.array([(.03, -.055), (.3, -.055), (.318, -.045), (.321, 0), (.318, .045), (.3, .055), (.03, .055)]); m.tourne((0, 0, 0), prof, 40, .9, bosse=lambda P: P*(1+.006*np.sin(3*np.arctan2(P[..., 1], P[..., 0])))[..., None] if False else P)
    X_ = np.stack([(0, 1., 0), (0, 0, 1.), (1., 0, 0)], 1); L('Meule', 'gres').plus(m.pose(np.stack([(1., 0, 0), (0, 0, 1.), (0, -1., 0)], 1), o+UP*.62)); tige(f, [o+[0, -.24, .62], o+[0, .27, .62], o+[.0, .285, .62], o+[.13, .29, .72], o+[.13, .4, .72]], .012)
    for s in (-1, 1):
        b.poutre(o+[-.46, s*.17, .6], o+[.46, s*.17, .6], .07, .08, use=.004)
        for t in (-1, 1): b.poutre(o+[t*.36, s*.17, .6], o+[t*.46, s*.21, 0], .07, .07, use=.004, haut=(0, 1, 0))
    for t in (-1, 1): b.poutre(o+[t*.4, -.19, .25], o+[t*.4, .19, .25], .05, .06, use=.003)
    for y in (-.1, .1): L('Meule Auge', 'bois gris').bloc(o+[0, y, .36], (.7, .02, .15), None, .004, .002, 1, 1.2, 0)
    L('Meule Auge', 'bois gris').bloc(o+[0, 0, .295], (.7, .2, .02), None, .004, .002, 1, 1.2, 0)
    for t in (-1, 1): L('Meule Auge', 'bois gris').bloc(o+[t*.35, 0, .36], (.02, .2, .15), None, .004, .002, 1, 1.2, 1)
    L('Eau de trempe', 'eau seau').quads([[o+[-.34, -.09, .4], o+[.34, -.09, .4], o+[.34, .09, .4], o+[-.34, .09, .4]]])
    # Balai de genet contre le mur sud
    a = np.array([1.15, -2.47, .02]); tige(L('Manches', 'bois gris'), [a+[0, .1, .42], a+[.03, -.02, 1.45]], .013); p = L('Balai', 'paille')
    for k in range(90): v = g.normal(0, 1, 2)*[.07, .045]; p.balaye([a+[.0, .09, .5], a+[v[0]*.5, .1+v[1]*.5, .25], a+[v[0]*1.3, .12+v[1], .0]], ROND[::3]*.0025, tuile=.3, bouts=False)


def debris(L, g):
    """Battitures et charbon tombes autour de l'enclume et du foyer, copeaux sous l'etabli."""
    p = L('Battitures', 'battiture'); n = 1500; m = g.random(n) < .72; c = np.where(m[:, None], np.array([-1.5, .25])+g.standard_normal((n, 2))*.42, np.array([1.2, .3])+g.standard_normal((n, 2))*.45)
    c = c[(np.hypot(c[:, 0]+1.6, c[:, 1]-.4) > .33) & (c[:, 0] < 2.2) & (c[:, 1] < 1.3) & (c[:, 0] > -2.6)]; n = len(c); a = g.uniform(0, 6.28, n); r = g.uniform(.003, .011, n); z = terre(c[:, 0], c[:, 1])+.004
    q = np.stack([np.stack([c[:, 0]+r*w*np.cos(a+t), c[:, 1]+r*np.sin(a+t)*.7, z+g.uniform(0, .004, n)], -1) for t, w in ((0, 1.3), (1.6, 1), (3.1, 1.2), (4.7, .9))], 1); p.quads(q, tuile=.4)
    def tire(): x, y = np.array([1.35, .25])+g.standard_normal(2)*.38; x, y = (x, y) if (np.array([x, y, 0])-[1.69, .71, 0])@AXE > .05 else (1.2, .2+g.normal(0, .25)); return x, y, terre(x, y)+.008
    tas(L, g, 'Charbon', 'charbon', 70, tire, (.008, .024))


def suie(L):
    """Salissure des sommets : le panache du foyer, le dessous du plafond, les mains autour de l'etabli."""
    for (nom, mat), p in L.o.items():
        if 'suie' not in mat: continue
        for q, c in zip(p.q, p.c):
            r = np.linalg.norm(q[..., :2]-[2.45, 1.35], axis=-1); z = q[..., 2]; pan_ = np.exp(-(r/(.75+.55*lisse(.8, 3., z)))**2)*lisse(.5, 1.7, z); haut = lisse(1.9, 3.3, z)*(.25+.55*np.exp(-r/2.2)); bas = .35*lisse(.5, 0, z)
            dos = np.exp(-(np.maximum(np.linalg.norm(q[..., :2]-COEUR[:2], axis=-1)-.75, 0)/.55)**2)*lisse(.8, 1.15, z)
            c[..., 2] = np.clip(1.15*pan_+haut+bas, 0, 1.2) if not nom.startswith(('Foyer', 'Hotte')) else np.clip(.42+.85*dos+.35*fbm(q, 2.4, 3, 8), 0, 1.35)


def fermeture(L):
    """Coque au-dessus des planches et derriere les murs : ni ciel ni soleil entre les joints."""
    p = L('Coque', 'suie'); a, b, c, d, h = X0-.42, X1+.42, Y0-.42, Y1+.28, H+.3
    p.quads([[(a, c, h), (b, c, h), (b, d, h), (a, d, h)], [(a, c, -.1), (b, c, -.1), (b, c, h), (a, c, h)], [(a, d, -.1), (a, c, -.1), (a, c, h), (a, d, h)], [(b, c, -.1), (b, d, -.1), (b, d, h), (b, c, h)]]
            +[[(x1, d, z0), (x0, d, z0), (x0, d, z1), (x1, d, z1)] for x0, x1, z0, z1 in ((a, X0+PORTE[0]-.1, -.1, h), (X0+PORTE[1]+.1, b, -.1, h), (X0+PORTE[0]-.1, X0+PORTE[1]+.1, PORTE[2]+.1, h))])


def place(L, feux):
    """De la piece vers la rue : demi-tour, la porte retombe dans celle de la facade."""
    R = np.diag([-1., -1, 1]); T = np.array([-3., .1, .1])
    for p in L.o.values(): p.pose(R, T)
    for q in feux: q['p'] = [float(v) for v in R@np.array(q['p'])+T]


def fait():
    L, g, feux = Lot(), np.random.default_rng(88), []; murs(L, g); vantail(L, g); plafond(L, g); sol(L, g); foyer(L, g, feux); enclume(L, g); cuve(L, (1.05, -.12, .01)); soufflet(L, g); etabli(L, g); ratelier(L, g); etagere(L, g); tablier(L, g); reserves(L, g); debris(L, g)
    b = np.array([-.6, -.4, 2.5]); f = L('Lanternes', 'fer'); chaine(f, np.array([-.6, -.4, 3.05]), b, .045); u = np.array([.94, .34, 0]); cage(L, f, feux, u, np.stack([u, np.cross(UP, u), UP], 1), b, 1.5)
    q = np.array([.93, -1.1, .902]); f.tourne(q, [(0, .004), (.04, .003), (.072, .013), (.077, .023), (.073, .023), (.068, .01), (0, .009)][::-1], 20, .5); chandelle(L, q+UP*.009, .115, .0125, 9); feux.append(dict(p=[*(q+UP*.155)], f=1.1, flamme=1))
    suie(L); fermeture(L); place(L, feux); t = L.ecrit('sortie/forge.vmsh', 40); json.dump(dict(feux=feux, piece=dict(mini=[-6, -1.9, .1], maxi=[0, 2.7, 3.3], centre=[-3., .5, 1.7], porte=[-1.5, -2.3, 1.2], depart=[-3.2, 2.45, .12], lacet=180., exposition=.9, jour=4., lampes=2., facade=['Forge', 'Nord-ouest'])), open('sortie/forge.json', 'w'))
    print(sorted({o['matiere'] for o in t}))
    for o in sorted(t, key=lambda o: -o['triangles'])[:14]: print(o['nom'], o['triangles'], end=' ; ')


if __name__ == '__main__': os.makedirs('sortie', exist_ok=True); fait()
