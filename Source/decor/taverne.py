"""Salle de la taverne, au plan du jeu. Repere de la piece : x est, y nord, z haut, porte au sud ; place() la remet derriere sa facade, au bout de la rue."""
import json, os
import numpy as np
from forme import Lot, Piece, UP, bruit, fbm, lisse, mur, rot
from maconnerie import decoupe, moellons
from bati import Cadre, bois, colombage, fenetre, porte, pose, teinte
from auberge import chandelle, miche, tonneau, vaisselle
from objets import ROND, buches, paille, tige
from forge import briques, carre, chaine, dalles, tas

X0, X1, Y0, Y1, H = -6.5, 6.5, -5., 5., 4.4
SOCLE, EP = .9, .42
NORD, EST, SUD, OUEST = Cadre((X0, Y1, 0), (1, 0, 0)), Cadre((X1, Y1, 0), (0, -1, 0)), Cadre((X1, Y0, 0), (-1, 0, 0)), Cadre((X0, Y0, 0), (0, 1, 0))
PORTE = (X1-3.8-.58, X1-3.8+.58, 0., 2.25)
FEN_S = [(X1+1.6-.62, X1+1.6+.62, .97, 2.4), (X1+5.-.62, X1+5.+.62, .97, 2.4)]; FEN_E = [(4.1-.55, 4.1+.55, .97, 2.4), (6.2-.55, 6.2+.55, .97, 2.4)]
FERMES = (-3.3, -.2, 2.6, 5.4)
ATRE = np.array([-6.5, -1.2, 0]); TREMIE = (-3.95, -2.25, 3.95)
TABLES = [(3.9, -1.2), (0., 1.6), (.5, -1.2), (.1, -4.), (-2.9, -1.2), (-3.4, 1.6), (-3.3, -4.)]


def murs(L, g):
    for k, (C, w, trous) in enumerate(((NORD, 13., []), (EST, 10., FEN_E), (SUD, 13., [PORTE]+FEN_S), (OUEST, 10., []))):
        us = np.linspace(0, w, int(w/.14)+1); s = 20+k; bas = [(a, b, 0., SOCLE) for a, b, c, _ in trous if c < .1]
        mur(L('Mortier', 'mortier suie'), C.va(d=.02).Pi, us, np.linspace(-.05, SOCLE, 9), bas, EP, None, 1.4, .02, s)
        libre = lambda u, z, bas=bas: np.all([~((u > a-.02) & (u < b+.02)) for a, b, _, _ in bas], 0) if bas else np.ones(np.shape(u), bool)
        moellons(L('Moellons', 'moellon suie'), lambda u, z, d, C=C, w=w: C.P(np.clip(u, 0, w), z, d), 0, w, -.02, SOCLE, .2, .34, libre, s)
        haut = [(a, b, max(c, SOCLE), d) for a, b, c, d in trous]; mur(L('Enduit', 'enduit suie'), C.Pi, us, np.linspace(SOCLE, H-.05, 26), haut, EP, None, 2.2, .025, s)
        b = L('Colombage', 'chene suie')
        for z, h in ((SOCLE+.06, .15), (2.66, .17), (H-.32, .2)):
            u = [0.]+[v for a, d, c, e in trous if c < z < e or z < c < z+.05 for v in (a-.09, d+.09)]+[w]; u = sorted(u)
            for a, e in zip(u[::2], u[1::2]):
                if e-a > .1: bois(b, C, (a, z, -.03), (e, z, -.03), .16, h, g, arc=.006, sale=.2)
        x = sorted([.09, w-.09]+[v for a, d, _, _ in trous for v in (a-.09, d+.09)]+([X1-f for f in FERMES] if C is SUD else [f-X0 for f in FERMES] if C is NORD else [2.4, 7.6] if C is OUEST else [1.6, 8.4]))
        for u in x:
            pied = 0. if any(abs(u-v) < .02 for a, d, c, _ in trous if c < .1 for v in (a-.09, d+.09)) else SOCLE
            bois(b, C, (u, pied, -.035), (u, H-.2, -.035), .17, .17, g, use=.006, debout=True, sale=.2)
        for a, d in zip(x[:-1], x[1:]):                      # decharges, dans les grands panneaux seulement
            if d-a > 1.25 and not any(p < (a+d)/2 < q for p, q, _, _ in trous): bois(b, C, (a+.1, SOCLE+.13, -.05), (a+.72, 2.6, -.05), .12, .15, g, use=.005, debout=True, sale=.2); bois(b, C, (d-.1, SOCLE+.13, -.05), (d-.72, 2.6, -.05), .12, .15, g, use=.005, debout=True, sale=.2)
        for a, d, c, e in trous: bois(b, C, (a-.22, e+.1, -.02), (d+.22, e+.1, -.02), .22, .19, g, arc=.01, sale=.2)


def baies(L, g):
    """Croisees a petits plombs, vraies vitres : la rue se voit au travers."""
    T = Lot()
    for C, F in ((SUD, FEN_S), (EST, FEN_E)):
        for f in F: fenetre(T, 'Fenetre ', C, *f, g, 0., 0., -.27, 3, True); pose(L('Appuis', 'chene suie'), C, (f[0]+f[1])/2, f[2]-.02, -.12, (f[1]-f[0]-.01, .3, .045), g, .006, 0)
    for (n, m), p in T.o.items():
        if m != 'vitre': L(n, m).plus(p); continue
        v, pl = L('Fenetre Verre', 'verre'), L('Fenetre Plombs', 'fer')
        for q in np.concatenate(p.q):
            o, U, V = q[0], q[1]-q[0], q[3]-q[0]; w, h = np.linalg.norm(U), np.linalg.norm(V); U, V = U/w, V/h; N = np.cross(U, V); v.quads([q])
            for s in (1, -1):
                for c in np.arange(-h*.62 if s > 0 else .06, w+h*.62 if s < 0 else w, .118):
                    # Droite x = c + s*.62*z, bornee au vantail
                    z = np.sort([np.clip((0-c)/(s*.62), 0, h), np.clip((w-c)/(s*.62), 0, h)])
                    if z[1]-z[0] > .03: a, b = (o+U*(c+s*.62*t)+V*t for t in z); pl.balaye([a, b], carre(.0075, .006), tuile=.3, bouts=False, haut=N)
    porte(L, 'Entree ', SUD, PORTE[0], PORTE[1], PORTE[3], g, d=-.2, z0=.02, marche=False)
    f = L('Quincaille', 'fer'); f.bloc(SUD.P(PORTE[1]-.14, 1.08, -.13), (.15, .035, .19), None, .006, .002, 1, .6); f.poutre(SUD.P(PORTE[0]+.05, 1.42, -.12), SUD.P(PORTE[1]-.05, 1.42, -.12), .02, .035, use=.001)


def plafond(L, g):
    b, v = L('Charpente', 'chene suie'), L('Voliges', 'volige suie')
    for x in FERMES:
        b.poutre((x, Y0-.1, 3.9), (x, Y1+.1, 3.9), .3, .36, arc=.05, use=.014, n=40, s=int(g.integers(999)))
        for y, s in ((Y0, 1), (Y1, -1)):
            if y > 0 and x < 0: continue                     # l'escalier passe la
            b.poutre((x, y+s*.05, 2.75), (x, y+s*.98, 3.74), .15, .17, arc=-.05, use=.007, n=9, s=3); b.poutre((x, y+s*.07, SOCLE), (x, y+s*.07, 3.8), .2, .2, use=.008, n=12, s=4, haut=(1, 0, 0))
    for y in np.arange(Y0+.3, Y1, .56):
        for a, c in ((X0-.1, X1+.1),) if y < TREMIE[2] else ((X0-.1, TREMIE[0]), (TREMIE[1], X1+.1)):
            e = g.normal(0, .012, 2); b.poutre((a, y+e[0], 4.155), (c, y+e[1], 4.155), .125, .155, use=.009, n=int((c-a)/.45)+3, s=int(g.integers(999)))
    b.poutre((TREMIE[0]-.05, TREMIE[2], 4.15), (TREMIE[1]+.05, TREMIE[2], 4.15), .13, .17, use=.006)
    for x in TREMIE[:2]: b.poutre((x, TREMIE[2]-.05, 4.15), (x, Y1, 4.15), .13, .17, use=.006)
    x = X0-.1
    while x < X1+.1:
        l = g.uniform(.18, .27); y = Y0-.1; k = g.uniform(1.4, 3.4); fin = Y1+.1 if x+l < TREMIE[0] or x > TREMIE[1] else TREMIE[2]
        while y < fin: e = min(y+k, fin+.02); v.poutre((x+l/2, y, 4.25+g.normal(0, .003)), (x+l/2, e-.006, 4.25+g.normal(0, .003)), l-.007, .035, use=.002, n=int((e-y)/.2)+3, s=int(g.integers(999))); y = e; k = g.uniform(1.8, 3.2)
        x += l
    f = L('Coque', 'suie'); a, c, d, e = X0-.6, X1+.6, Y0-.6, Y1+.6
    f.quads([[(a, d, 5.5), (c, d, 5.5), (c, e, 5.5), (a, e, 5.5)][::-1], [(a, d, 4.28), (c, d, 4.28), (c, TREMIE[2], 4.28), (a, TREMIE[2], 4.28)][::-1], [(a, TREMIE[2], 4.28), (TREMIE[0], TREMIE[2], 4.28), (TREMIE[0], e, 4.28), (a, e, 4.28)][::-1], [(TREMIE[1], TREMIE[2], 4.28), (c, TREMIE[2], 4.28), (c, e, 4.28), (TREMIE[1], e, 4.28)][::-1]])
    for q in ([(a, d), (c, d)], [(c, d), (c, e)], [(c, e), (a, e)], [(a, e), (a, d)]): f.quads([[(*q[0], 4.2), (*q[1], 4.2), (*q[1], 5.5), (*q[0], 5.5)]])
    m = L('Etage', 'enduit suie'); x0, x1, y0 = TREMIE; m.quads([[(x0, y0, 4.2), (x1, y0, 4.2), (x1, y0, 5.5), (x0, y0, 5.5)][::-1], [(x0, Y1, 4.2), (x1, Y1, 4.2), (x1, Y1, 5.5), (x0, Y1, 5.5)], [(x0, y0, 4.2), (x0, Y1, 4.2), (x0, Y1, 5.5), (x0, y0, 5.5)], [(x1, y0, 4.2), (x1, Y1, 4.2), (x1, Y1, 5.5), (x1, y0, 5.5)][::-1]], tuile=2.)


def sol(L, g):
    x, y = np.arange(X0-.05, X1+.3, .25), np.arange(Y0-.4, Y1+.3, .25); X, Y = np.meshgrid(x, y, indexing='ij'); L('Joints', 'joint').grille(np.stack([X, Y, 0*X+.0115+.003*fbm(np.stack([X, Y, 0*X], -1), .3, 3, 5)], -1), np.stack([X, Y], -1)/1.6)
    A = decoupe(g, X0, X1, Y0-.3, Y1, .5, .64, None); j = .0055; A = A+np.array([j, -j, j, -j]); n = len(A); c = np.stack([A[:, :2].mean(1), A[:, 2:].mean(1), 0*A[:, 0]], 1)
    p = L('Dalles', 'dalle suie'); dalles(p, lambda u, v, d: np.stack(np.broadcast_arrays(u, v, d), -1), A, (.019+.004*fbm(c, .6, 2, 3))[:, None]+g.normal(0, .0011, (n, 1))+g.normal(0, .0009, (n, 4)), .006, g, .0045, 1.5, -.03)
    paille(L, g, [(ATRE[0]+1.9, -.2, .7, 260), (2.4, -3.6, 1., 240), (-1.6, .3, 1.2, 260), (4.6, 1.2, .9, 200), (-4.7, 2.6, .8, 160)], lambda X, Y: 0*X+.022)


def cheminee(L, g, feux):
    """Atre en pierre : jambages, linteau de chene, hotte de moellons, contre-coeur de brique noirci."""
    o, q = ATRE, L('Cheminee Taille', 'dalle suie'); m = L('Cheminee Moellons', 'moellon suie'); mo = L('Cheminee Mortier', 'mortier suie')
    for s in (-1, 1):
        z = 0.
        for k, h in enumerate((.3, .27, .32, .26, .3)): q.bloc(o+[.42, s*1.16, z+h/2], (.86-.03*(k % 2), .36+.05*(k % 2), h-.011), b=.022, use=.009, s=k+s*7+20, tuile=1.4); z += h
        for d, w in ((.93, .3), (.8, .18)): q.bloc(o+[d/2-.02, s*1.16, z+.05+(.09 if w < .2 else 0)], (d, .44, .09), b=.018, use=.006, s=int(d*50)+s, tuile=1.4)
    L('Cheminee Linteau', 'chene suie').poutre(o+[.78, -1.62, 1.74], o+[.78, 1.62, 1.75], .3, .3, arc=.02, use=.013, n=22, s=5); L('Cheminee Linteau', 'chene suie').poutre(o+[.86, -1.72, 1.925], o+[.86, 1.72, 1.925], .42, .06, use=.005, n=22, s=8)
    B, S = np.array([(0, -1.5), (.86, -1.5), (.86, 1.5), (0, 1.5)]), np.array([(0, -.78), (.5, -.78), (.5, .78), (0, .78)])
    def face(i):
        w = np.linalg.norm(B[i+1]-B[i])
        def P(u, z, d):
            t = np.clip((np.asarray(z)-1.95)/2.4, 0, 1); t = 1-(1-t)**1.6; a, b = np.asarray(u)/w, t; q0 = B[i]*(1-b[..., None])+S[i]*b[..., None]; q1 = B[i+1]*(1-b[..., None])+S[i+1]*b[..., None]; r = q0+(q1-q0)*a[..., None]; e = B[i+1]-B[i]; nn = np.array([e[1], -e[0]])/w
            r = r+nn*np.asarray(d)[..., None]; return np.stack([r[..., 0]+o[0], r[..., 1]+o[1], np.broadcast_to(z, r.shape[:-1])], -1)
        return P, w
    for i in range(3):
        P, w = face(i); Q = lambda u, z, d, P=P: P(*np.broadcast_arrays(np.asarray(u, float), z, d)); moellons(m, Q, 0, w, 1.96, 4.32, .21, .33, None, 70+i); U, Z = np.meshgrid(np.linspace(0, w, 14), np.linspace(1.94, 4.4, 14), indexing='ij'); mo.grille(Q(U, Z, 0*U+.03), np.stack([U, Z], -1)/1.4, envers=True); mo.grille(Q(U, Z, 0*U+.03), np.stack([U, Z], -1)/1.4)
    ouest = OUEST.va(u=o[1]-Y0-1.); briques(L('Cheminee Briques', 'brique suie'), ouest.va(d=.1).P, 0, 2., .06, 1.95, (), 61); mur(mo, ouest.va(d=.095).Pi, np.linspace(0, 2., 12), np.linspace(.0, 2., 12), [], .08, None, 1.4, .008, 5)
    for s in (-1, 1): C = Cadre(o+[.1 if s > 0 else .84, s*.985, 0], (s, 0, 0)); briques(L('Cheminee Briques', 'brique suie'), C.P, 0, .74, .06, 1.6, (), 64+s)
    q.bloc(o+[.72, 0, .045], (1.5, 1.98, .1), b=.02, use=.008, s=3, tuile=1.4); q.bloc(o+[1.2, -1.2, .035], (.72, .56, .07), b=.02, use=.008, s=4, tuile=1.4); q.bloc(o+[1.2, 1.2, .035], (.72, .56, .07), b=.02, use=.008, s=5, tuile=1.4)
    u = np.linspace(-1, 1, 25); A, D = np.meshgrid(u, u, indexing='ij'); r = np.hypot(A, D); L('Cendre', 'cendre').grille(np.stack([o[0]+.46+A*.36, o[1]+D*.74, .1+.075*(1-lisse(.3, 1., r))+.02*bruit(np.stack([A, D, 0*A], -1), 3.)*(1-lisse(.7, 1, r))], -1), tuile=.8)
    c = o+[.44, 0, .17]
    def coeur(): a, k = g.uniform(0, 6.28), np.sqrt(g.random()); return c+np.array([.17*k*np.cos(a), .36*k*np.sin(a), .02+.05*(1-k*k)*g.uniform(.4, 1.2)])
    tas(L, g, 'Braises', 'braise', 420, coeur, (.013, .032), lambda p: 1.12-np.hypot((p-c)[0]/.17, (p-c)[1]/.36)*.95+g.normal(0, .14))
    def bord(): a, k = g.uniform(0, 6.28), g.uniform(.8, 1.7); return c+np.array([.2*k*np.cos(a), .4*k*np.sin(a), -.01])
    tas(L, g, 'Charbon', 'charbon', 260, bord, (.01, .028))
    f = L('Cheminee Fers', 'fer'); bu = L('Buches Feu', 'charbon')
    for s in (-1, 1):                                        # chenets
        y = s*.36; tige(f, [o+[.16, y, .24], o+[.72, y, .24]], .013); f.poutre(o+[.74, y, .1], o+[.74, y, .56], .024, .024, use=.001, haut=(0, 1, 0)); f.tourne(o+[.74, y, .56], [(0, 0), (.02, .004), (.032, .025), (.02, .05), (0, .056)][::-1], 12, .4); f.balaye([o+[.72, y-.11, .1], o+[.74, y-.06, .16], o+[.74, y, .19], o+[.74, y+.06, .16], o+[.72, y+.11, .1]], ROND*.011, tuile=.4)
    for k, (dx, z, a) in enumerate(((.34, .3, .05), (.52, .3, -.07), (.43, .4, .13))):
        d = np.array([np.sin(a), np.cos(a), .02*k])*.46; P = np.linspace(o+[dx, .02*k, z]-d, o+[dx, .02*k, z]+d, 13); w = np.linspace(0, 6.2832, 15)[:-1]; bu.balaye(P+bruit(P*5, 1, k)[:, None]*.012, np.stack([np.cos(w), np.sin(w)], 1)*(.058*(1+.1*np.sin(3*w+k)+.05*np.sin(7*w)))[:, None], 1+bruit(P, 9)*.18, .8)
    for y, z, r in ((-.2, .47, 2.6), (.0, .5, 2.9), (.2, .47, 2.6), (-.08, .72, 1.8), (.1, .72, 1.8)): feux.append(dict(p=[*(o+[.46, y, z])], f=r, r=.09, flamme=2))
    b = o+[.4, .02, 1.02]; chaine(f, b+UP*.95, b+UP*.38, .05); f.balaye([b+[0, .19*np.cos(t), .3*np.sin(t)+.06] for t in np.linspace(0, np.pi, 15)], ROND*.008, tuile=.4)   # marmite pendue haut
    f.tourne(b-UP*.2, [(0, 0), (.09, .006), (.17, .045), (.205, .11), (.2, .18), (.175, .235), (.185, .25), (.205, .262), (.19, .275), (.165, .25), (.18, .18), (.17, .1), (0, .05)][::-1][::-1], 28, .6)
    t = L('Manteau', 'terre cuite'); vaisselle(L, o+[.92, -1.3, 1.957], 'cruche', 3); vaisselle(L, o+[.93, -1.02, 1.957], 'chope', 4); vaisselle(L, o+[.92, 1.35, 1.957], 'bol', 8)
    for y, h in ((.9, .1), (1.05, .06)): chandelle(L, o+[.93, y, 1.957], h, .015, int(h*100)); 
    buches(L, g, (X0+.04, .5, 0), (0, 1, 0), (1, 0, 0), 1.5, .85, .02)


def tablee(L, g, x, y, l=2.2, larg=.78, h=.77):
    t, p = L('Tables', 'etabli'), L('Tables Pieds', 'chene'); c = np.array([x, y, 0]); n = 4; w = larg/n
    for k in range(n): i = len(t.q); v = c+[0, (k-(n-1)/2)*w, h-.028+g.normal(0, .0015)]; a, b = l/2-g.uniform(0, .025), l/2-g.uniform(0, .025); t.poutre(v-[a, 0, 0], v+[b, 0, 0], w-.006, .055, use=.0025, n=22, s=int(g.integers(999))); teinte(t, i, .25+.6*g.random())
    for s in (-1, 1):
        q = c+[s*l*.36, 0, 0]; p.poutre(q+[0, -.35, h-.09], q+[0, .35, h-.09], .085, .075, use=.004)
        for d in (-1, 1): p.poutre(q+[0, d*.32, .012], q+[0, d*.2, h-.1], .1, .085, use=.004, haut=(1, 0, 0))
        p.poutre(q+[0, -.25, .26], q+[0, .25, .26], .06, .08, use=.003)
    p.poutre(c+[-l*.4, 0, .27], c+[l*.4, 0, .27], .055, .09, use=.003)


def banquette(L, g, x, y, l=2., a=0.):
    t, p = L('Bancs', 'etabli'), L('Bancs Pieds', 'chene'); c = np.array([x, y, 0.]); R = rot(UP, a); T, P = Piece(), Piece(); T.poutre((-l/2, 0, .435), (l/2, 0, .435), .28, .05, use=.003, n=18, s=int(g.integers(999)))
    for s in (-1, 1):
        for d in (-1, 1): P.poutre((s*l*.44, d*.125, .008), (s*l*.38, d*.07, .415), .055, .055, use=.003, haut=(1, 0, 0))
        P.poutre((s*l*.4, -.09, .18), (s*l*.4, .09, .18), .035, .04, use=.002)
    i = len(t.q); t.plus(T.pose(R, c)); teinte(t, i, .25+.6*g.random()); p.plus(P.pose(R, c))


def siege(L, g, x, y, a, dossier=True):
    c = np.array([x, y, 0.]); R = rot(UP, a); P = Piece()
    if dossier:
        for k in range(3): P.poutre((-.21, (k-1)*.143, .45), (.21, (k-1)*.143, .45), .139, .028, use=.002, n=7, s=k)
        for s in (-1, 1): P.poutre((.18, s*.18, .006), (.18, s*.18, .44), .04, .04, use=.002, haut=(1, 0, 0)); P.poutre((-.19, s*.18, .006), (-.25, s*.18, 1.0), .042, .042, arc=0, use=.002, n=8, haut=(1, 0, 0)); P.poutre((-.19, s*.18, .2), (.18, s*.18, .2), .024, .03, use=.001)
        for z in (.62, .77, .93): P.poutre((-.212-.045*(z-.45), -.19, z), (-.212-.045*(z-.45), .19, z), .02, .075, use=.002, n=8)
        P.poutre((.18, -.18, .26), (.18, .18, .26), .024, .03, use=.001)
    else:
        P.tourne((0, 0, .66), [(0, 0), (.15, 0), (.168, .008), (.17, .03), (.155, .04), (.08, .034), (0, .032)], 26, .8, bosse=lambda q: q*(1+.03*bruit(q*4, 1., 3))[..., None])
        for k in range(3): u = k*2.094+.4; d = np.array([np.cos(u), np.sin(u), 0]); P.balaye([d*.2+UP*.006, d*.1+UP*.67], ROND*.019, tuile=.7); e = np.array([np.cos(u+2.094), np.sin(u+2.094), 0]); P.balaye([d*.163+UP*.26, e*.163+UP*.26], ROND*.011, tuile=.6)
    p = L('Sieges', 'chene'); i = len(p.q); p.plus(P.pose(R, c)); teinte(p, i, g.random())


def bougeoir(L, g, c, h, feux, f=1.):
    c = np.asarray(c, float); L('Bougeoirs', 'fer').tourne(c, [(0, .004), (.04, .003), (.072, .013), (.077, .023), (.073, .023), (.068, .01), (0, .009)][::-1], 22, .5); chandelle(L, c+UP*.009, h, .0125, int(g.integers(99))); feux.append(dict(p=[*(c+UP*(h+.04))], f=f, flamme=1))


def couverts(L, g, feux):
    z = .772; pain = L('Pains', 'pain')
    def chopes(c, n, r=.85):
        for _ in range(n): vaisselle(L, (c[0]+g.uniform(-r, r), c[1]+g.choice([-1, 1])*g.uniform(.12, .28), z), 'chope', int(g.integers(99)))
    a, b, c, d, e, f, h = TABLES
    chopes(a, 3); vaisselle(L, (a[0]+.3, a[1]+.03, z), 'cruche', 5); bougeoir(L, g, (a[0]-.12, a[1]+.02, z), .1, feux)
    for x, y in ((-.55, .2), (.5, -.2)): vaisselle(L, (b[0]+x, b[1]+y, z), 'assiette', int(x*9)+20); vaisselle(L, (b[0]+x+.21, b[1]+y+.04, z), 'chope', int(x*9)+40)
    miche(pain, (b[0]+.02, b[1]+.04, z), .125, .1, 2); vaisselle(L, (b[0]-.24, b[1]-.1, z), 'bol', 31)
    chopes(c, 2); vaisselle(L, (c[0]-.35, c[1]+.05, z), 'bol', 7); bougeoir(L, g, (c[0]+.1, c[1]-.03, z), .13, feux)
    jeu = L('Cartes', 'papier')
    for k in range(9): v = np.array([c[0]+.5+g.normal(0, .12), c[1]+g.normal(0, .1), z+.0012+.0004*k]); R = rot(UP, g.uniform(0, 6)); jeu.quads([np.array([(-.028, -.045, 0), (.028, -.045, 0), (.028, .045, .001), (-.028, .045, 0)])@R.T+v], tuile=.4)
    chopes(d, 2); vaisselle(L, (d[0]+.4, d[1]+.08, z), 'assiette', 12); vaisselle(L, (e[0]+.42, e[1]+.12, z), 'cruche', 9); chopes(e, 3); vaisselle(L, (e[0]-.5, e[1]-.16, z), 'assiette', 14); miche(pain, (e[0]-.46, e[1]-.15, z+.012), .085, .075, 5); bougeoir(L, g, (e[0]+.08, e[1]-.02, z), .085, feux)
    vaisselle(L, (f[0]-.3, f[1]+.1, z), 'chope', 61); vaisselle(L, (f[0]+.55, f[1]-.15, z), 'bol', 62); chopes(h, 1)


def comptoir(L, g, feux):
    x0, x1, y, h = 1.05, 6.05, 3., 1.08; b, t, p = L('Comptoir', 'chene'), L('Comptoir Dessus', 'etabli'), L('Comptoir Planches', 'porte')
    for k in range(3): i = len(t.q); t.poutre((x0-.12, y-.22+.22*k, h-.03), (x1+.05, y-.22+.22*k, h-.03), .216, .062, use=.003, n=44, s=k+5); teinte(t, i, .3+.5*g.random())
    x = x0
    while x < x1-.05: l = min(g.uniform(.14, .21), x1-x); i = len(p.q); p.poutre((x+l/2, y-.235, .1), (x+l/2, y-.235, h-.1), l-.006, .03, use=.002, n=9, s=int(g.integers(999)), haut=(0, 1, 0)); teinte(p, i, g.random()); x += l
    for k in range(3): i = len(p.q); p.poutre((x0+.015, y-.14+.17*k, .1), (x0+.015, y-.14+.17*k, h-.1), .165, .03, use=.002, n=9, s=k, haut=(1, 0, 0)); teinte(p, i, g.random())
    for z, e in ((.075, .07), (h-.105, .05)): b.poutre((x0-.03, y-.255, z), (x1, y-.255, z), .055, .11, use=.004, n=30); b.poutre((x0-.02, y-.27, z), (x0-.02, y+.25, z), .055, .11, use=.004)
    for u in (x0+.02, 2.3, 3.55, 4.8, x1-.05): b.poutre((u, y-.262, .02), (u, y-.262, h-.06), .09, .06, use=.004, haut=(0, 1, 0)); b.poutre((u, y-.27, h-.26), (u, y-.39, h-.075), .06, .05, arc=-.02, use=.002, n=6)
    f = L('Quincaille', 'fer'); tige(f, [(x0+.1, y-.44, .19), (x1-.1, y-.44, .19)], .013)      # repose-pieds
    for u in np.linspace(x0+.25, x1-.25, 5): tige(f, [(u, y-.26, .19), (u, y-.44, .19)], .009)
    z = h+.002
    for u, v, n, s in ((1.35, -.1, 'chope', 3), (1.52, .02, 'chope', 7), (1.36, .1, 'chope', 11), (2.5, -.12, 'chope', 15), (3.3, .1, 'cruche', 4), (5.05, .02, 'cruche', 9), (5.3, -.1, 'bol', 2)): vaisselle(L, (u, y+v, z), n, s)
    m, fe = L('Barils', 'bois gris'), L('Barils Fers', 'fer'); R = rot((1, 0, 0), np.pi/2); tonneau(m, fe, (4.35, y+.25, z+.225), .165, .46, R, 3); tige(L('Robinets', 'laiton'), [(4.35, y-.2, z+.1), (4.35, y-.3, z+.1)], .011); tige(L('Robinets', 'laiton'), [(4.35, y-.265, z+.07), (4.35, y-.265, z+.16)], .008)
    for s in (-.14, .14): b.poutre((4.12, y+s-.02, z+.035), (4.58, y+s-.02, z+.035), .05, .07, use=.003)
    miche(L('Pains', 'pain'), (2.98, y-.02, z+.02), .13, .1, 8); L('Comptoir Dessus', 'etabli').poutre((2.72, y-.02, z+.01), (3.2, y-.02, z+.01), .26, .02, use=.002); bougeoir(L, g, (2.05, y+.06, z), .12, feux, 1.2)
    for k in range(14): L('Monnaie', 'laiton').tourne((1.9+g.normal(0, .06), y-.18+g.normal(0, .03), z+.0015*(k % 3)), [(0, 0), (.011, 0), (.011, .0016), (0, .0016)][::-1], 12, .3)


def reserve(L, g):
    """Mur du fond : tonneaux couches sur chantier, etagere garnie, tresses d'oignons."""
    m, f, b = L('Tonneaux', 'bois gris'), L('Tonneaux Fers', 'fer'), L('Chantier', 'chene'); R = rot((1, 0, 0), np.pi/2)
    for y in (4.3, 4.78): b.poutre((4.12, y, .1), (6.42, y, .1), .13, .16, use=.006, n=10)
    for k, (x, z) in enumerate(((4.55, .5), (5.24, .5), (5.93, .5), (4.9, 1.08), (5.59, 1.08))):
        i = len(m.q); tonneau(m, f, (x, 4.94, z), .325, .84, R, k); teinte(m, i, g.random()); r = L('Robinets', 'laiton'); q = np.array([x, 4.08, z-.17]); tige(r, [q+[0, .06, 0], q-[0, .09, 0]], .013); tige(r, [q+[0, -.06, -.035], q+[0, -.06, .06]], .009); r.poutre(q+[-.03, -.06, .062], q+[.03, -.06, .062], .012, .012, use=0)
    e = L('Etagere', 'chene'); c = np.array([2.4, 4.8, 0])
    for x in (-1.2, 0, 1.2): e.poutre(c+[x, 0, 0], c+[x, 0, 2.35], .05, .28, use=.004, haut=(0, 1, 0))
    for z in (.42, .92, 1.38, 1.82, 2.28): i = len(e.q); e.poutre(c+[-1.24, 0, z], c+[1.24, 0, z], .3, .034, arc=.006, use=.002, n=16, s=int(z*9)); teinte(e, i, g.random())
    for z, noms in ((.937, ('cruche', 'cruche', 'bol', 'bol', 'cruche', 'chope')), (1.397, ('chope',)*8), (1.837, ('assiette', 'bol', 'bol', 'cruche', 'chope', 'chope'))):
        for k, n in enumerate(noms): x = -1.05+2.1*k/(len(noms)-1); vaisselle(L, c+[x+(.09 if abs(x) < .12 else 0)+g.normal(0, .015), g.uniform(-.05, .02), z], n, int(z*40)+k)
    for x, r, h, mat in ((-.95, .1, .26, 'gres'), (-.66, .085, .2, 'terre cuite'), (-.38, .1, .3, 'gres'), (.25, .11, .24, 'terre cuite'), (.56, .08, .3, 'gres'), (.95, .1, .22, 'gres')):
        for z in (.437, 2.297):
            k = .9 if z < 1 else .72; L('Pots '+mat, mat).tourne(c+[x+(0 if z < 1 else .04), 0, z], [(0, 0), (r*.7*k, 0), (r*.98*k, h*.3*k), (r*k, h*.55*k), (r*.72*k, h*.86*k), (r*.6*k, h*.92*k), (r*.68*k, h*k), (r*.55*k, h*.98*k), (r*.5*k, h*.86*k), (0, h*.8*k)], 24, .5)
    o, t = L('Oignons', 'racine'), L('Tresses', 'paille')
    for x, l in ((1.7, .75), (3.05, .6), (3.35, .85)):
        a = np.array([x, 3.72, 4.05]); t.balaye([a, a-UP*l], ROND*.012, tuile=.3)
        for k in range(int(l/.05)): u = k*2.4; r = g.uniform(.03, .042); q = a-UP*(.1+k*.05)+np.array([np.cos(u), np.sin(u), 0])*.04; o.tourne(q, [(0, -r*.9), (r*.55, -r*.75), (r, -r*.1), (r*.8, r*.55), (r*.3, r*.95), (.004, r*1.5)], 12, .3)


def luth(L, c, R):
    """Caisse en poire a neuf cotes, table claire, rosace, chevillier renverse. Repere : y vers le manche, z devant."""
    dos, tab = Piece(), Piece(); t = np.linspace(0, 1, 30); w = .158*np.sin(np.pi*np.clip(t, 0, 1)**.72)**.62*(1-.28*t)+.017*lisse(.8, 1, t); w[0] = .004; a = np.linspace(0, np.pi, 28); Y = t*.47
    k = 1+.018*np.abs(np.sin(a*4.5)); P = np.stack([w[:, None]*np.cos(a)*k, np.broadcast_to(Y[:, None], (30, 28)), -w[:, None]*np.sin(a)*.92*k], -1); dos.grille(P, tuile=.6); dos.grille(P, tuile=.6, envers=True)
    x = np.linspace(-1, 1, 9); tab.grille(np.stack([w[:, None]*x, np.broadcast_to(Y[:, None], (30, 9)), 0*w[:, None]*x+.002], -1), tuile=.5); tab.grille(np.stack([w[:, None]*x, np.broadcast_to(Y[:, None], (30, 9)), 0*w[:, None]*x+.002], -1), tuile=.5, envers=True)
    dos.poutre((0, .44, -.006), (0, .78, -.006), .044, .026, use=0, haut=(0, 0, 1)); dos.poutre((0, .775, -.006), (0, .83, -.2), .046, .022, use=0, haut=(0, 1, 0))
    for i in range(6): s = 1 if i % 2 else -1; q = np.array([0, .787+.0075*i, -.04-.026*i]); dos.balaye([q, q+[s*.06, 0, 0]], ROND*.0045, tuile=.3); dos.bloc(q+[s*.068, 0, 0], (.022, .005, .018), None, .002, 0, i, .3)
    dos.poutre((-.05, .1, .009), (.05, .1, .009), .012, .012, use=0, haut=(0, 0, 1)); T = np.array(c, float)
    noir = Piece(); u = np.linspace(0, 6.2832, 25); 
    for r0, r1 in ((0, .012), (.017, .021), (.026, .033), (.037, .04)): noir.grille(np.stack([np.stack([r*np.cos(u), .27+r*np.sin(u), 0*u+.0032], -1) for r in (r1, r0)]), tuile=.4); noir.grille(np.stack([np.stack([r*np.cos(u), .27+r*np.sin(u), 0*u+.0032], -1) for r in (r0, r1)]), tuile=.4)
    co = Piece()
    for i in range(8): x = (i-3.5); co.balaye([(x*.0105, .1, .015), (x*.0045, .78, .01)], ROND[::2]*.0006, tuile=.3, bouts=False)
    for n, m, p in (('Luth', 'verni', dos), ('Luth Table', 'epicea', tab), ('Luth Rosace', 'encre', noir), ('Luth Cordes', 'toile claire', co)): L(n, m).plus(p.pose(R, T))


def estrade(L, g, feux):
    x0, x1, y0, h = X0+.02, -4.3, 2.95, .26; b, p = L('Estrade', 'chene'), L('Estrade Plancher', 'etabli'); y = y0
    while y < Y1: l = min(g.uniform(.17, .23), Y1+.02-y); i = len(p.q); p.poutre((x0, y+l/2, h-.018), (x1+g.uniform(0, .02), y+l/2, h-.018), l-.006, .036, use=.002, n=14, s=int(g.integers(999))); teinte(p, i, .2+.6*g.random()); y += l
    b.poutre((x0, y0+.02, .11), (x1, y0+.02, .11), .05, .21, use=.005, n=12); b.poutre((x1-.02, y0, .11), (x1-.02, Y1, .11), .05, .21, use=.005, n=12); b.poutre((x1+.17, 3.6, .06), (x1+.17, 4.3, .06), .28, .12, use=.005)
    c = np.array([-5.45, 3.95, h]); T = Lot(); siege(T, g, 0, 0, 0., False)
    for (n, m), q in T.o.items(): L(n, m).plus(q.pose(np.eye(3)*[.95, .95, .68], c))
    R = rot(UP, -.5)@rot((1, 0, 0), np.pi/2-.24); luth(L, (-6.02, 4.62, h+.02), R)            # appuye au mur
    tonneau(L('Tonneaux', 'bois gris'), L('Tonneaux Fers', 'fer'), (-4.86, 4.4, h+.01), .21, .6, np.eye(3), 17); bougeoir(L, g, (-4.88, 4.36, h+.612), .11, feux, 2.4); vaisselle(L, (-4.76, 4.5, h+.612), 'bol', 21)


def escalier(L, g):
    b, m = L('Escalier', 'chene suie'), L('Escalier Marches', 'etabli'); n = 15; xa, xb = -.35, -3.55; z = lambda k: 4.3*(k+1)/n; x = lambda k: xa+(xb-xa)*k/(n-1)
    for y in (4.06, 4.92): b.poutre((xa+.2, y, .0), (xb-.1, y, 4.42), .055, .26, use=.005, n=20, haut=UP)
    for k in range(n-1): i = len(m.q); m.poutre((x(k), 4.08, z(k)), (x(k), 4.9, z(k)), .25, .04, use=.002, n=7, s=k); teinte(m, i, .3+.4*g.random())
    for k in (0, 5, 10): b.poutre((x(k)+.02, 4.02, z(k)-.1), (x(k)+.02, 4.02, z(k)+.86), .06, .06, use=.003, haut=(1, 0, 0))
    b.poutre((x(0)+.12, 4.02, z(0)+.74), (x(10)-.1, 4.02, z(10)+.9), .06, .07, use=.003, n=14)


def lustres(L, g, feux, bougies):
    """Roue de chene pendue par trois chaines, huit chandelles sur coupelles de fer."""
    f = L('Lustres Fers', 'fer'); b = L('Lustres', 'chene suie')
    for x in (-1.7, 2.3):
        c = np.array([x, 0., 2.82]); u = np.linspace(0, 2*np.pi, 41); b.balaye([c+np.array([np.cos(t), np.sin(t), 0])*.62 for t in u], carre(.075, .085), tuile=1., bouts=False)
        for s in (1, -1): d = np.array([np.cos(.4), s*np.sin(.4), 0])@rot(UP, .3 if s > 0 else 1.17).T; b.poutre(c-d*.6, c+d*.6, .06, .06, use=.003)
        h = c+UP*.82; f.tourne(h, [(0, -.03), (.028, -.01), (.028, .01), (0, .03)], 10, .4); chaine(f, h, np.array([x, 0, 4.1]), .06)
        for k in range(3): t = 2.094*k+.2; chaine(f, c+np.array([np.cos(t), np.sin(t), 0])*.62+UP*.04, h, .05)
        for k in range(8):
            t = k*np.pi/4+.1; q = c+np.array([np.cos(t), np.sin(t), 0])*.62+UP*.043; f.tourne(q, [(0, 0), (.02, .002), (.045, .014), (.047, .02), (.043, .019), (.02, .009), (0, .009)][::-1], 14, .4); l = g.uniform(.05, .11); chandelle(L, q+UP*.009, l, .0135, int(g.integers(99))); bougies.append([*(q+UP*(l+.045))])
        feux.append(dict(p=[*(c+UP*.24)], f=6.5, r=.35, flamme=0))


def coffre(L, g):
    b, f = L('Coffre', 'porte'), L('Quincaille', 'fer'); c = np.array([-6.14, -4.2, 0]); l, w, h = 1.0, .52, .42
    for s in (-1, 1):
        for k in range(2): i = len(b.q); b.poutre(c+[s*w/2, -l/2, .13+.2*k], c+[s*w/2, l/2, .13+.2*k], .196, .03, use=.003, n=8, haut=(1, 0, 0)); teinte(b, i, g.random())
        b.bloc(c+[0, s*(l/2-.015), .23], (w, .03, .4), None, .005, .003, s+3, 1.2)
    a = np.linspace(0, np.pi, 9); y = np.linspace(-l/2-.02, l/2+.02, 10)
    for i in range(8): u = (a[i]+a[i+1])/2; k = len(b.q); q = c+[np.cos(u)*(w/2+.005), 0, h+.02+np.sin(u)*.17]; b.poutre(q+[0, y[0], 0], q+[0, y[-1], 0], .11, .026, use=.002, n=8, haut=(np.cos(u)*.6, 0, np.sin(u))); teinte(b, k, g.random())
    for y in (-.32, .32): f.balaye([c+[np.cos(u)*(w/2+.026), y, h+.02+np.sin(u)*.192] for u in a]+[c+[-w/2-.024, y, .06]], carre(.05, .005), tuile=.5, haut=(0, 1, 0)); f.poutre(c+[w/2+.024, y, .05], c+[w/2+.024, y, h+.02], .05, .006, use=0, haut=(1, 0, 0))
    f.bloc(c+[w/2+.03, 0, h-.03], (.02, .13, .15), None, .004, .002, 2, .5)


def affiche(L, g):
    """Avis du recensement, cloue a cote de la porte : titre, lignes, sceau."""
    C = SUD.va(u=PORTE[1]+.28, z=1.32, d=.03); u, z = np.meshgrid(np.linspace(0, .42, 12), np.linspace(0, .58, 16), indexing='ij'); coin = np.exp(-((u-.42)**2+z**2)/.012)*.05+.004*np.sin(u*14+z*5); L('Affiche', 'papier').grille(C.P(u, z, coin), np.stack([u, z], -1)/.6); e = L('Affiche Encre', 'encre')
    def trait(a, b, z0, h): u, z = np.meshgrid(np.linspace(a, b, 8), [z0, z0+h], indexing='ij'); e.grille(C.P(u, z, np.exp(-((u-.42)**2+z**2)/.012)*.05+.004*np.sin(u*14+z*5)+.0012), tuile=.4)
    x = .06
    while x < .35: l = g.uniform(.014, .024); trait(x, x+l, .49, .036); x += l+.007
    for z0 in np.arange(.17, .45, .021):
        x = .05
        while x < .36: l = g.uniform(.012, .05); trait(x, min(x+l, .37), z0, .0055); x += l+.008
    L('Affiche Sceau', 'toile rouge').tourne((0, 0, 0), [(0, .003), (.026, .004), (.032, .002), (.033, 0)][::-1], 16, .4)
    s = L('Affiche Sceau', 'toile rouge'); s.q[-3:] = [np.stack([q[..., 0], -q[..., 2]*0, q[..., 1]], -1)@C.R.T+C.P(.31, .095, .008)-np.asarray(q[..., 2])[..., None]*C.I for q in s.q[-3:]]
    for a, b in ((.02, .56), (.4, .56), (.02, .03)): L('Quincaille', 'fer').bloc(C.P(a, b, .006), (.012, .012, .012), None, .003, 0, 1, .3)


def suie(L):
    """Salissure : panache au-dessus de l'atre, plafond fume, mains au bord des tables, bas des murs."""
    for (nom, mat), p in L.o.items():
        if 'suie' not in mat: continue
        for q, c in zip(p.q, p.c):
            z = q[..., 2]; r = np.hypot((q[..., 0]-ATRE[0]-.5)*.9, q[..., 1]-ATRE[1]); ta = fbm(q, 1.1, 3, 6)
            haut = lisse(2.6, 4.3, z)*(.2+.6*np.exp(-r/3.2)); pan_ = 1.05*np.exp(-(np.maximum(r-.5, 0)/1.)**2)*lisse(1.55, 2.1, z)*(1-.55*lisse(2.3, 4., z)); bas = .3*lisse(.45, 0, z); lampe = .55*lisse(3.5, 4.2, z)*sum(np.exp(-(((q[..., 0]-x)**2+q[..., 1]**2)/.6)) for x in (-1.7, 2.3))
            c[..., 2] = np.clip(haut+pan_+bas+lampe+.14*ta, 0, 1.25)
            if nom in ('Cheminee Briques',): c[..., 2] = np.clip(.5+.75*np.exp(-((q[..., 1]-ATRE[1])/.62)**2)*lisse(.15, .6, z)+.25*ta, 0, 1.35)
            if nom == 'Dalles': c[..., 2] = np.clip(.16+.2*ta+.5*np.exp(-(r/1.2)**2), 0, 1)


def place(L, feux, bougies):
    """Le sud de la piece regarde la rue, au couchant ; la fenetre centrale est dans son axe."""
    R = np.array([[0., 1, 0], [-1, 0, 0], [0, 0, 1]]); T = np.array([16.6, -5.8, .12]); M = lambda p: [float(v) for v in R@np.asarray(p, float)+T]
    for p in L.o.values(): p.pose(R, T)
    for q in feux: q['p'] = M(q['p'])
    return M, [M(b) for b in bougies]


def fait():
    L, g, feux, bougies = Lot(), np.random.default_rng(131), [], []
    murs(L, g); baies(L, g); plafond(L, g); sol(L, g); cheminee(L, g, feux)
    for x, y in TABLES: tablee(L, g, x, y); banquette(L, g, x+g.normal(0, .04), y+.66, 2., g.normal(0, .025)); banquette(L, g, x+g.normal(0, .04), y-.66 if y > -3.9 else y-.65, 2., g.normal(0, .02))
    siege(L, g, 5.5, -1.2, np.pi+.15); siege(L, g, 1.7, -4., np.pi-.2)
    for x in (2., 2.8, 3.6): siege(L, g, x, 2.2, g.uniform(0, 6), False)
    couverts(L, g, feux); comptoir(L, g, feux); reserve(L, g); estrade(L, g, feux); escalier(L, g); lustres(L, g, feux, bougies); coffre(L, g); affiche(L, g); suie(L)
    M, bougies = place(L, feux, bougies); a, b = M((X0, Y1, 0)), M((X1, Y0, H)); t = L.ecrit('sortie/taverne.vmsh', 40)
    json.dump(dict(feux=feux, bougies=bougies, piece=dict(mini=np.minimum(a, b).tolist(), maxi=np.maximum(a, b).tolist(), centre=M((.9, .1, 1.9)), porte=M((-1.6, -4.9, 1.7)), depart=M((3.8, -4.3, .02)), lacet=52., exposition=.9, jour=3., lampes=2., soleil=[-.9744, .0, .225], facade=['Taverne', 'Ilot 7'])), open('sortie/taverne.json', 'w'))
    print(sorted({o['matiere'] for o in t}), sum(o['triangles'] for o in t))
    for o in sorted(t, key=lambda o: -o['triangles'])[:12]: print(o['nom'], o['triangles'], end=' ; ')


if __name__ == '__main__': os.makedirs('sortie', exist_ok=True); fait()
