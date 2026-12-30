"""Chapelle de l'Aube Cendree, au plan du jeu : nef sous charpente, soleil de laiton face au couchant, brasero de cendres, bancs et lits de soins."""
import os
import numpy as np
from forme import Lot, UP, bruit, fbm, lisse, rot
from bati import Cadre, bois, pose, teinte
from maconnerie import claveaux, ecoincon, moellons
from forme import mur
from auberge import ballot, chandelle, drap, oreiller, vaisselle
from objets import ROND, buches, cage, caisse, paille, seau
from forge import chaine, tas
from salle import EP, Salle
from taverne import coffre

EGOUT, PENTE = 4.4, np.tan(np.radians(47)); LARGE = 9.5; FAITE = EGOUT+LARGE/2*PENTE
S = Salle(LARGE, 6., EGOUT, dict(sud=[(0., 1.5, 0., 3.2), (0., 1.6, 4.6, 7.2)], est=[(.1, .95, 1.75, 3.2)], ouest=[(-1.3, .95, 1.75, 3.2)]), graine=61, pans=False)
haut = lambda u: EGOUT+PENTE*np.maximum(0, LARGE/2-np.abs(np.asarray(u)-LARGE/2))
SOLEIL, BR = np.array([0, 2.9, 3.15]), np.array([0, .1, 0.])


def murs(L, g):
    for k, (nom, C) in enumerate(S.C.items()):
        w, trous = S.w[nom], S.trous[nom]; pignon = nom in ('nord', 'sud'); h = haut if pignon else None; zt = FAITE+.05 if pignon else EGOUT+.15; us = np.linspace(0, w, int(w/(.09 if nom == 'nord' else .16))+1 | 1)
        bas = [(a, b, 0., 1.15) for a, b, c, _ in trous if c < .1]; mur(L('Mortier', 'mortier suie'), C.va(d=.02).Pi, us, np.linspace(-.05, 1.15, 9), bas, EP, None, 1.4, .02, k)
        lib = lambda u, z, t=trous: np.all([~((u > a-.02) & (u < b+.02) & (z < e)) for a, b, c, e in t if c < .1] or [np.ones(np.shape(u), bool)], 0)
        moellons(L('Moellons', 'moellon suie'), lambda u, z, d, C=C, w=w: C.P(np.clip(u, 0, w), z, d), 0, w, -.02, 1.15, .23, .4, lib, 70+k)
        mur(L('Enduit', 'enduit suie'), C.Pi, us, np.linspace(1.15, zt, int((zt-1.15)/(.09 if nom == 'nord' else .16))), [(a, b, max(c, 1.15), d) for a, b, c, d in trous], EP, h, 2.2, .03, k)
        for a, b, c, e in trous:
            r, zn = (b-a), e-.8661*(b-a)*(.93 if c > 4 else .9); p = L('Encadrements', 'pierre thermes'); ecoincon(L('Enduit', 'enduit suie'), C.Pi, a, b, zn, e, EP, .9); claveaux(p, C.Pi, a, b, zn, max(c, 0.), .24, .055, .9, s=int(a*9)+k)


def toiture(L, g):
    b, v = L('Charpente', 'chene suie'), L('Voliges', 'volige suie'); X = LARGE/2; N = lambda s: np.array([s*PENTE, 0, 1.])/np.hypot(PENTE, 1); P = lambda s, t, y, e=0.: np.array([s*X*(1-t), y, EGOUT+X*PENTE*t])+N(s)*e
    for y in (-1.5, 1.5):
        b.poutre((-X-.1, y, EGOUT), (X+.1, y, EGOUT), .2, .27, arc=.05, use=.011, n=34, s=int(g.integers(999))); [b.poutre((x, y, EGOUT+.12), (x, y, EGOUT+PENTE*(X-abs(x))-.3), .17, .17, use=.008, n=16, s=2, haut=(0, 1, 0)) for x in (-1.5, 1.5)]; b.poutre((-1.5, y, EGOUT+PENTE*(X-1.5)-.75), (1.5, y, EGOUT+PENTE*(X-1.5)-.75), .15, .2, use=.007, n=16, s=6)
        for s in (-1, 1):
            b.poutre(P(s, -.02, y, -.3), P(s, 1., y, -.3), .17, .22, use=.009, n=24, s=int(g.integers(999))); b.poutre((s*1.6, y, EGOUT+.3), P(s, .26, y, -.4), .12, .14, use=.006, n=10, s=5)
            m = np.linspace(0, 1, 9); b.balaye([np.array([s*(X-.05-1.05*np.sin(q*np.pi/2)), y, EGOUT-1.25+1.12*(1-np.cos(q*np.pi/2))**.8+.0]) for q in m], np.array([(-.07, -.08), (.07, -.08), (.07, .08), (-.07, .08)]), tuile=1.5); b.poutre((s*(X-.05), y, 1.15), (s*(X-.05), y, EGOUT-.1), .17, .17, use=.007, n=14, s=8, haut=(0, 1, 0))
    for s in (-1, 1):
        for t in (.02, .36, .7): b.poutre(P(s, t, -3.1, -.12), P(s, t, 3.1, -.12), .15, .15, use=.008, n=16, s=int(g.integers(999)), haut=N(s))
        for y in np.arange(-2.8, 3., .47): b.poutre(P(s, -.03, y, -.01), P(s, 1, y, -.01), .085, .1, use=.007, n=16, s=int(g.integers(999)), haut=N(s))
        t = -.03; l = X*np.hypot(1, PENTE)
        while t < 1.:
            e = g.uniform(.17, .25)/l; y = -3.15; k = g.uniform(1.5, 3.2)
            while y < 3.15: f = min(y+k, 3.2); v.poutre(P(s, t+e/2, y, .06+g.normal(0, .003)), P(s, t+e/2, f-.006, .06+g.normal(0, .003)), e*l-.007, .03, use=.002, n=int((f-y)/.25)+3, s=int(g.integers(999)), haut=N(s)); y = f; k = g.uniform(1.6, 3.)
            t += e
        q = [P(s, -.12, -3.6, .12), P(s, -.12, 3.6, .12), P(s, 1.02, 3.6, .12), P(s, 1.02, -3.6, .12)]; L('Coque', 'suie').quads([q if s < 0 else q[::-1]])
    b.poutre((0, -3.1, FAITE-.14), (0, 3.1, FAITE-.14), .16, .2, use=.008, n=16, s=4)


def cornieres(L, g):
    """Poteaux d'angle, du soubassement a l'egout."""
    b = L('Charpente', 'chene suie')
    for x in (-1, 1):
        for y in (-1, 1): b.poutre((x*(LARGE/2-.05), y*2.95, 1.13), (x*(LARGE/2-.05), y*2.95, EGOUT+.05), .17, .17, use=.007, n=16, s=11+x+2*y, haut=(0, 1, 0))


def soleil(L, g):
    """Disque de laiton martele, seize flammes decoupees dans la tole, sur un enduit creuse."""
    c = SOLEIL; R = np.array([[1., 0, 0], [0, 0, -1.], [0, 1., 0]]); W = lambda x, y, z: np.stack(np.broadcast_arrays(x, y, z), -1)@R.T+c
    r, a = np.meshgrid(np.linspace(0, .6, 26), np.linspace(0, 2*np.pi, 97), indexing='ij'); q = np.stack([r*np.cos(a), r*np.sin(a), 0*r], -1); z = .05+.085*np.sqrt(np.clip(1-(r/.6)**2, 0, 1))-.02*np.exp(-((r-.47)/.018)**2)+.0035*bruit(q, 17., 3)+.004*fbm(q, 5., 2, 8)
    p = L('Soleil de laiton', 'laiton soleil'); p.grille(W(q[..., 0], q[..., 1], z), q[..., :2]/.7); t = np.linspace(0, 1, 15)
    for k in range(16):
        l = .62 if k % 2 == 0 else .4; w = .115 if k % 2 == 0 else .075; th = np.pi*k/8+np.pi/16; s = .62+l*t; o = .035*np.sin(t*2*np.pi)*(l/.62)*t; larg = w*(1-t)**.75+.004; u = np.array([-1., -.5, 0, .5, 1.])[None]; Y = (o[:, None]+u*larg[:, None]); X = np.repeat(s[:, None], 5, 1); Z = .034+.026*(1-np.abs(u))*(1-t[:, None]*.6)+.002*bruit(np.stack([X*9, Y*9, 0*X+k], -1), 1.6, k)
        x, y = X*np.cos(th)-Y*np.sin(th), X*np.sin(th)+Y*np.cos(th); p.grille(W(x, y, Z), np.stack([X, Y], -1)/.7+k*.21); b = np.concatenate([np.arange(15), np.arange(15)[::-1]]); e = np.r_[np.zeros(15, int), np.full(15, 4)]; bx, by, bz = x[b, e], y[b, e], Z[b, e]; p.grille(np.stack([W(bx, by, bz), W(bx, by, 0*bz-.02)], 1), tuile=.7, envers=True)
        for d in (.12, .8): i = int(d*14); L('Soleil Clous', 'fer').bloc(W(x[i, 2], y[i, 2], Z[i, 2]+.004), (.02, .012, .02), None, .005, .001, k, .3)


def autel(L, g, feux, bougies):
    p = L('Autel', 'pierre thermes'); p.bloc((0, 1.72, .42), (1.3, .52, .8), None, .02, .007, 3, 1.5, 0); p.bloc((0, 1.72, .87), (1.55, .68, .12), None, .025, .006, 4, 1.5, 0); p.bloc((0, 1.72, .06), (1.7, .84, .12), None, .02, .006, 5, 1.5, 0)
    b = L('Coupe', 'laiton'); b.tourne((0, 1.68, .932), [(0, 0), (.1, 0), (.105, .02), (.05, .04), (.045, .08), (.12, .12), (.2, .18), (.225, .24), (.215, .243), (.18, .19), (0, .15)], 40, .6); L('Cendre', 'cendre').tourne((0, 1.68, .932), [(.2, .212), (.12, .232), (0, .25)], 24, .5, bosse=lambda P: P+np.stack([0*P[..., 0], 0*P[..., 0], .012*bruit(P, 14., 3)], -1))
    for x, h in ((-.62, .19), (-.5, .12), (.55, .16), (.66, .09), (.42, .07)): chandelle(L, (x, 1.6+g.uniform(-.05, .12), .931), h, .019, int(g.integers(99))); bougies.append((x, 1.6+0*h, .931+h+.03))
    # Gradins de cierges contre le mur, de part et d'autre
    for s in (-1, 1):
        for k in range(3): p.bloc((s*1.85, 2.72-.24*k, (.86-.24*k)/2), (1.35, .26, .86-.24*k), None, .018, .006, 8+k, 1.4, 0)
        for k in range(3):
            for x in np.linspace(-.58, .58, 8):
                if g.random() < .16: continue
                h = g.choice([.05, .08, .13, .18, .24], p=[.2, .25, .25, .2, .1]); q = np.array([s*1.85+x+g.normal(0, .018), 2.72-.24*k+g.normal(0, .025), .861-.24*k]); chandelle(L, q, h, g.uniform(.014, .023), int(g.integers(99))); bougies.append((*q[:2], q[2]+h+.03))
        feux.append(dict(p=[s*1.85, 2.3, 1.12], f=5., r=.3))
    feux.append(dict(p=[0, 1.5, 1.25], f=1.6, r=.12))
    r = L('Rubans', 'couverture grise')
    for x in (-.45, .1, .5): l = g.uniform(.4, .62); t = np.linspace(0, 1, 14); r.grille(np.stack([np.stack([x+s*.024+.012*np.sin(t*7+x*9), 1.374-.008-.012*np.sin(t*5+x), .935-l*t], -1) for s in (-1, 1)]), tuile=.4); r.grille(np.stack([np.stack([x+s*.024+.012*np.sin(t*7+x*9), 1.372-.012*np.sin(t*5+x), .935-l*t], -1) for s in (1, -1)]), tuile=.4)


def brasero(L, g, feux):
    c = BR; f = L('Brasero', 'fer'); f.tourne(c+[0, 0, .3], [(0, 0), (.28, .015), (.46, .1), (.58, .24), (.62, .33), (.655, .335), (.66, .365), (.625, .375), (.595, .35), (.55, .25), (.43, .125), (0, .05)], 64, .9, bosse=lambda P: P*(1+.008*fbm(P, 3., 3, 5))[..., None])
    for k in range(3): a = k*2*np.pi/3+.5; u = np.array([np.cos(a), np.sin(a), 0]); f.balaye([c+u*.4+UP*.4, c+u*.56+UP*.3, c+u*.54+UP*.16, c+u*.66+UP*.03], ROND*.026, tuile=.6); f.bloc(c+u*.68+UP*.025, (.11, .09, .03), rot(UP, a), .008, .002, k, .5)
    n = np.linspace(0, 2*np.pi, 65); f.balaye([c+np.array([np.cos(a)*.62, np.sin(a)*.62, .56]) for a in n], ROND*.012, tuile=.5, bouts=False)
    u = np.linspace(-1, 1, 33); X, Y = np.meshgrid(u, u, indexing='ij'); x, y = X*np.sqrt(1-Y*Y/2)*.585, Y*np.sqrt(1-X*X/2)*.585; r = np.hypot(x, y)/.585; q = np.stack([x, y, 0*x], -1); dome = lambda r: .60+.085*(1-r**2); L('Cendre', 'cendre').grille(np.stack([x+c[0], y+c[1], dome(r)+.022*fbm(q, 6., 3, 4)*(1-r**4)], -1), tuile=.7)
    def coeur(): r, a = np.sqrt(g.random())*.36, g.uniform(0, 6.28); return c+np.array([r*np.cos(a), r*np.sin(a), dome(r/.585)+.02+g.uniform(0, .05)*(1-r/.4)])
    tas(L, g, 'Braises', 'braise', 420, coeur, (.013, .034), lambda p: 1.12-np.hypot(*(p-c)[:2])/.36*.95+g.normal(0, .14))
    def bord(): r, a = g.uniform(.3, .55), g.uniform(0, 6.28); return c+np.array([r*np.cos(a), r*np.sin(a), dome(r/.585)+.012])
    tas(L, g, 'Charbon', 'charbon', 260, bord, (.012, .034))
    for k in range(6): a = k*1.05+g.uniform(-.2, .2); u = np.array([np.cos(a), np.sin(a), 0]); L('Buches', 'charbon').balaye([c+u*.5+UP*.67, c+u*.28+UP*.72, c+u*.05+UP*.79], ROND*g.uniform(.033, .046), tuile=.5)
    def pied(): r, a = .7+abs(g.normal(0, .14)), g.uniform(0, 6.28); return c+np.array([r*np.cos(a), r*np.sin(a), .025])
    tas(L, g, 'Charbon', 'charbon', 90, pied, (.006, .02)); feux.append(dict(p=[*(c+UP*1.0)], f=11., r=.2, flamme=2))


def bancs(L, g):
    b = L('Bancs', 'chene')
    for x in (-2.5, 2.5):
        for y in (-1.05, -1.95):
            a = g.normal(0, .025); R = rot(UP, a); c = np.array([x, y, .02]); i = len(b.q); b.bloc(c+[0, 0, .44], (1.9, .3, .055), R, .01, .006, int(x*9+y*7) % 99, 1.5, 0); teinte(b, i, g.random())
            for s in (-1, 1): b.bloc(c+R@np.array([s*.72, 0, .205]), (.06, .26, .41), R, .008, .004, 3+s, 1.4, 2)
            b.poutre(c+R@np.array([-.72, 0, .2]), c+R@np.array([.72, 0, .2]), .04, .09, use=.004)


def soins(L, g, feux):
    """Fourneau de pierre et sa marmite, deux lits, linge et eau."""
    c = np.array([-3.85, 1.72, 0.]); p = L('Fourneau', 'moellon suie')
    for k in range(4):
        for s in range(4):
            a = np.pi/4+s*np.pi/2; h = .19
            for q in (-.26, .26):
                u = np.array([np.cos(a), np.sin(a), 0]); v = np.array([-u[1], u[0], 0]); R = np.stack([v, -u, UP], 1)
                if s == 3 and k in (1, 2) and abs(q) > 0: q *= 1.35
                i = len(p.q); p.bloc(c+u*.43+v*(q+.05*(-1)**k)+UP*(.1+k*h), (.5 if not (s == 3 and k in (1, 2)) else .3, .24, h-.01), R, .025, .01, int(g.integers(999)), 1.3, 0); teinte(p, i, g.random())
    f = L('Marmite', 'fer'); f.tourne(c+[0, 0, .8], [(0, 0), (.16, .01), (.27, .07), (.33, .18), (.32, .3), (.27, .37), (.3, .4), (.31, .425), (.285, .43), (.25, .385), (.28, .3), (.28, .25), (0, .25)][:], 48, .7, bosse=lambda P: P*(1+.008*fbm(P, 4., 3, 3))[..., None]); L('Soupe', 'joint').tourne(c+[0, 0, .8], [(.282, .335), (.1, .338), (0, .34)], 28, .3)
    for s in (-1, 1): f.balaye([c+np.array([s*.31, 0, 1.13]), c+np.array([s*.4, 0, 1.12]), c+np.array([s*.4, 0, 1.03]), c+np.array([s*.32, 0, 1.0])], ROND*.012, tuile=.4)
    L('Louche', 'chene').balaye([c+[.1, .1, 1.1], c+[.24, .2, 1.32], c+[.33, .27, 1.5]], ROND*.011, tuile=.5); w = np.array([.707, -.707, 0]); tas(L, g, 'Braises du fourneau', 'braise', 120, lambda: c+np.array([*g.normal(0, .12, 2), .1+abs(g.normal(0, .04))]), (.012, .03), lambda q: g.uniform(.15, .55)); feux.append(dict(p=[*(c+w*.35+UP*.35)], f=1.6, r=.08))
    for x, y in ((4.2, 1.3), (4.2, -1.1)):
        k = int(abs(y)*10); b = L('Lits', 'chene'); o = np.array([x, y, .02])
        for sx in (-1, 1):
            b.poutre(o+[sx*.42, -.98, .3], o+[sx*.42, .98, .3], .06, .13, use=.004, n=14, s=k)
            for sy in (-1, 1): b.poutre(o+[sx*.42, sy*.96, 0], o+[sx*.42, sy*.96, .46 if sy < 0 else .82], .075, .075, use=.004, s=k+1)
        for sy, z in ((-1, .3), (1, .36), (1, .62)): b.poutre(o+[-.42, sy*.96, z], o+[.42, sy*.96, z], .035, .15, use=.004)
        oreiller(L, rot(UP, 0.), o+[0, 0, .33], (.8, 1.86, .17), k, 'jute'); oreiller(L, rot(UP, np.pi/2+.08), o+[0, .7, .47], (.34, .58, .13), k+1, 'toile claire'); drap(L, o+[0, -.22, .475], (.92, 1.3), .03, k+2, 'couverture laine' if y > 0 else 'couverture grise', .06)
    # Guéridon entre les lits : bol, cruche, chandelle
    b = L('Gueridon', 'chene'); b.tourne((4.35, .1, .02), [(.21, .58), (.215, .6), (.21, .62), (0, .62)], 28, .8); b.tourne((4.35, .1, .02), [(0, .58), (.2, .58)][::-1], 28, .8)
    for a in (.3, 2.4, 4.5): b.poutre((4.35+.1*np.cos(a), .1+.1*np.sin(a), .6), (4.35+.2*np.cos(a), .1+.2*np.sin(a), .02), .035, .035, use=.002)
    vaisselle(L, (4.4, .17, .642), 'cruche', 4); vaisselle(L, (4.26, .02, .642), 'bol', 7); seau(L, (3.55, .1, .02), g=g)


def fait():
    L, g, feux, bougies = Lot(), np.random.default_rng(83), [], []; murs(L, g); S.baies(L, g, matiere='volet'); toiture(L, g); cornieres(L, g); S.dalles(L, g, .6, .74); soleil(L, g); autel(L, g, feux, bougies); brasero(L, g, feux); bancs(L, g); soins(L, g, feux)
    T = Lot(); coffre(T, g)
    for (n, m_), q in T.o.items(): L(n, m_).plus(q.pose(np.eye(3), np.array([-4.28+6.14, -.45+4.2, 0])))
    for x, y, r, s in ((-4.3, .5, .24, 2), (-4.05, .82, .2, 5), (-4.38, .95, .18, 8)): ballot(L, (x, y, 0), r, s, 'jute')
    caisse(L, g, (-4.25, -1.75, .02), .26); buches(L, g, (-4.72, 2.75, 0), (0, -1, 0), (1, 0, 0), .55, .7, .02); paille(L, g, [(-4., .4, .5, 120), (4.1, -.6, .7, 160)], lambda X, Y: 0*X+.02); f = L('Lanternes', 'fer')
    for x, y in ((-2.6, -1.5), (2.6, -1.5)): b = np.array([x, y, 2.75]); chaine(f, np.array([x, y, EGOUT-.12]), b, .045); u = np.array([1., .25, 0]); u /= np.linalg.norm(u); cage(L, f, feux, u, np.stack([u, np.cross(UP, u), UP], 1), b, 1.6)
    S.salit(L, [(0, .1, .9, .5), (-3.85, 1.72, 1.1, .4)], .55, .3)
    S.ecrit(L, 'chapelle', feux, (15.9, 6., .1), tour=[[0, 1, 0], [-1, 0, 0], [0, 0, 1]], bougies=bougies, centre=(.6, -.9, 2.), porte=(0., -2.9, 1.6), depart=(0., -2.35, .02), lacet=90., faite=FAITE+.3, exposition=.7, jour=3., lampes=1.25, soleil=[-.903, 0., .43], facade=['Chapelle'])


if __name__ == '__main__': os.makedirs('sortie', exist_ok=True); fait()
