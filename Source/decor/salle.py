"""Coque d'une piece rectangulaire, aux materiaux de la rue : murs, baies vitrees au plomb, plafond, sol. Repere : centre de la piece, x est, y nord, z haut, porte au sud."""
import json
import numpy as np
from forme import Lot, UP, fbm, lisse, mur
from maconnerie import decoupe, moellons
from bati import Cadre, bois, fenetre, porte, pose, teinte
from forge import carre, dalles
EP = .42


class Salle:
    """trous : {'sud': [(x ou y du milieu, largeur, bas, haut)]} ; une baie qui part du sol est la porte."""

    def __init__(self, l, p, h, trous, socle=.9, graine=20, pans=True, bas='moellon suie', haut='enduit suie', bois='chene suie', travee=1.5):
        self.X0, self.X1, self.Y0, self.Y1, self.H, self.socle, self.s, self.pans, self.bas, self.haut, self.bois, self.travee = -l/2, l/2, -p/2, p/2, h, socle, graine, pans, bas, haut, bois, travee
        X0, X1, Y0, Y1 = self.X0, self.X1, self.Y0, self.Y1
        self.C = dict(nord=Cadre((X0, Y1, 0), (1, 0, 0)), est=Cadre((X1, Y1, 0), (0, -1, 0)), sud=Cadre((X1, Y0, 0), (-1, 0, 0)), ouest=Cadre((X0, Y0, 0), (0, 1, 0)))
        self.w = dict(nord=l, est=p, sud=l, ouest=p); u = dict(nord=lambda v: v-X0, est=lambda v: Y1-v, sud=lambda v: X1-v, ouest=lambda v: v-Y0); self.u = u
        self.trous = {k: [(u[k](m)-w/2, u[k](m)+w/2, a, b) for m, w, a, b in trous.get(k, [])] for k in self.C}

    def murs(self, L, g, sans=()):
        H, S = self.H, self.socle
        for k, (nom, C) in enumerate(self.C.items()):
            w, trous, s = self.w[nom], self.trous[nom], self.s+k; us = np.linspace(0, w, int(w/.14)+1); bas = [(a, b, 0., S) for a, b, c, _ in trous if c < .1]
            if S > .1:
                mur(L('Mortier', 'mortier suie'), C.va(d=.02).Pi, us, np.linspace(-.05, S, 9), bas, EP, None, 1.4, .02, s)
                libre = lambda u, z, bas=bas: np.all([~((u > a-.02) & (u < b+.02)) for a, b, _, _ in bas], 0) if bas else np.ones(np.shape(u), bool)
                moellons(L('Moellons', self.bas), lambda u, z, d, C=C, w=w: C.P(np.clip(u, 0, w), z, d), 0, w, -.02, S, .19, .32, libre, s)
            mur(L('Enduit', self.haut), C.Pi, us, np.linspace(S, H-.05, max(12, int((H-S)/.14))), [(a, b, max(c, S), d) for a, b, c, d in trous], EP, None, 2.2, .022, s)
            if not self.pans or nom in sans: continue
            b = L('Colombage', self.bois)
            for z, h in ((S+.06, .14), (H-.14, .18)):
                u = sorted([0., w]+[v for a, d, c, e in trous if c < z < e or z < c < z+.05 for v in (a-.08, d+.08)])
                for a, e in zip(u[::2], u[1::2]):
                    if e-a > .1: bois(b, C, (a, z, -.03), (e, z, -.03), .15, h, g, arc=.006, sale=.2)
            x = [.08, w-.08]+[v for a, d, _, _ in trous for v in (a-.08, d+.08)]
            for q in np.linspace(0, w, int(w/self.travee)+1)[1:-1]:
                if all(abs(q-v) > .4 for v in x) and not any(a < q < d for a, d, _, _ in trous): x.append(q)
            x.sort(); portes = [v for a, d, c, _ in trous if c < .1 for v in (a-.08, d+.08)]
            for u in x: bois(b, C, (u, 0. if any(abs(u-v) < .02 for v in portes) else S, -.035), (u, H-.1, -.035), .155, .155, g, use=.006, debout=True, sale=.2)
            for i, (a, d) in enumerate(zip(x[:-1], x[1:])):
                if d-a > .95 and i % 2 == 0 and not any(p < (a+d)/2 < q for p, q, _, _ in trous): bois(b, C, (a+.09, S+.12, -.05), (d-.09, H-.24, -.05), .11, .14, g, use=.005, debout=True, sale=.2)
            for a, d, c, e in trous: bois(b, C, (a-.2, e+.09, -.02), (d+.2, e+.09, -.02), .2, .18, g, arc=.008, sale=.2)

    def baies(self, L, g, d=-.27, traverse=True, barreaux=False, matiere=None):
        T = Lot(); f_ = L('Quincaille', 'fer')
        for nom, C in self.C.items():
            for a, b, c, e in self.trous[nom]:
                if c < .1:
                    porte(L, 'Entree ', C, a, b, e, g, d=-.2, z0=.02, marche=False); f_.bloc(C.P(b-.13, 1.06, -.13), (.13, .15, .03) if nom in ('sud', 'nord') else (.03, .15, .13), None, .006, .002, 1, .6)
                    [L('Seuil', 'dalle suie').bloc(C.P((a+b)/2, -.037, v), (b-a+.06, l, .11), C.R, .008, .004, 7, 1.4) for v, l in ((-.065, .21), (-.32, .27))]
                    q = L('Entree Porte', 'porte'); [pose(q, C, u, (c+e)/2, -.255, (.07, .035, e-c), g, .003) for u in (a+.03, b-.03)]; pose(q, C, (a+b)/2, e-.03, -.255, (b-a, .035, .07), g, .003, 0); continue
                fenetre(T, 'Fenetre ', C, a, b, c, e, g, 0., 0., d, 2 if b-a < 1.15 else 3, traverse); pose(L('Appuis', self.bois), C, (a+b)/2, c-.02, -.12, (b-a-.01, .3, .045), g, .006, 0)
                if barreaux:
                    for u in np.linspace(a, b, int((b-a)/.14)+1)[1:-1]: f_.poutre(C.P(u, c, d-.09), C.P(u, e, d-.09), .017, .017, use=.001, haut=C.U)
        for (n, m), p in T.o.items():
            if m != 'vitre': L(n, matiere or m).plus(p); continue
            v, pl = L('Fenetre Verre', 'verre'), L('Fenetre Plombs', 'fer')
            for q in np.concatenate(p.q):
                o, U, V = q[0], q[1]-q[0], q[3]-q[0]; w, h = np.linalg.norm(U), np.linalg.norm(V); U, V = U/w, V/h; N = np.cross(U, V); v.quads([q])
                for s in (1, -1):
                    for c in np.arange(-h*.62 if s > 0 else .06, w+h*.62 if s < 0 else w, .118):
                        z = np.sort([np.clip((0-c)/(s*.62), 0, h), np.clip((w-c)/(s*.62), 0, h)])
                        if z[1]-z[0] > .03: x, y = (o+U*(c+s*.62*t)+V*t for t in z); pl.balaye([x, y], carre(.0075, .006), tuile=.3, bouts=False, haut=N)

    def sabliere(self, L, g):
        """Poutre couchee en tete de mur : elle ferme le joint avec les voliges."""
        for nom, C in self.C.items(): bois(L('Sabliere', self.bois), C, (0, self.H-.13, .035), (self.w[nom], self.H-.13, .035), .11, .15, g, use=.004)

    def plafond(self, L, g, fermes=(), pas=.52, lambris=False):
        """fermes : abscisses des grosses poutres sud-nord. lambris : planches jointives sans solive."""
        X0, X1, Y0, Y1, H = self.X0, self.X1, self.Y0, self.Y1, self.H; b, v = L('Charpente', self.bois), L('Voliges', 'volige suie')
        for x in fermes:
            b.poutre((x, Y0-.1, H-.36), (x, Y1+.1, H-.36), .23, .27, arc=.03, use=.011, n=30, s=int(g.integers(999)))
            for y, s in ((Y0, 1), (Y1, -1)): b.poutre((x, y-s*.12, H-1.335), (x, y+s*.62, H-.48), .12, .14, arc=-.03, use=.006, n=8, s=3)
        if not lambris:
            for y in np.arange(Y0+.22, Y1, pas): e = g.normal(0, .01, 2); b.poutre((X0-.1, y+e[0], H-.15), (X1+.1, y+e[1], H-.15), .105, .135, use=.008, n=int((X1-X0)/.4)+3, s=int(g.integers(999)))
        x = X0-.1
        while x < X1+.1:
            l = g.uniform(.17, .25); y = Y0-.1; k = g.uniform(1.4, 3.)
            while y < Y1+.1: e = min(y+k, Y1+.12); v.poutre((x+l/2, y, H-.065+g.normal(0, .003)), (x+l/2, e-.006, H-.065+g.normal(0, .003)), l-.007, .033, use=.002, n=int((e-y)/.25)+3, s=int(g.integers(999))); y = e; k = g.uniform(1.6, 3.)
            x += l
        for x, i in ((X0, -1), (X1, 1)):
            for y, j in ((Y0, -1), (Y1, 1)): L('Coque', 'suie').bloc((x+i*.15, y+j*.15, H/2), (.24, .24, H+.1), None, .002, 0, 1, 1.)
        f = L('Coque', 'suie'); a, c, d, e = X0-.6, X1+.6, Y0-.6, Y1+.6; f.quads([[(a, d, H-.04), (c, d, H-.04), (c, e, H-.04), (a, e, H-.04)][::-1]])

    def dalles(self, L, g, pose_=.46, long=.58, matiere='dalle suie'):
        x, y = np.arange(self.X0-.05, self.X1+.3, .25), np.arange(self.Y0-.4, self.Y1+.3, .25); X, Y = np.meshgrid(x, y, indexing='ij'); L('Joints', 'joint').grille(np.stack([X, Y, 0*X+.0115+.003*fbm(np.stack([X, Y, 0*X], -1), .3, 3, 5)], -1), np.stack([X, Y], -1)/1.6)
        A = decoupe(g, self.X0, self.X1, self.Y0-.3, self.Y1, pose_, long, None); j = .0055; A = A+np.array([j, -j, j, -j]); n = len(A); c = np.stack([A[:, :2].mean(1), A[:, 2:].mean(1), 0*A[:, 0]], 1)
        dalles(L('Dalles', matiere), lambda u, v, d: np.stack(np.broadcast_arrays(u, v, d), -1), A, (.019+.004*fbm(c, .6, 2, 3))[:, None]+g.normal(0, .0011, (n, 1))+g.normal(0, .0009, (n, 4)), .006, g, .0045, 1.5, -.03)

    def plancher(self, L, g, matiere='etabli'):
        y = self.Y0-.05
        while y < self.Y1:
            l = g.uniform(.17, .25); x = self.X0-.02
            while x < self.X1: k = min(x+g.uniform(1.6, 3.4), self.X1+.03); p = L('Plancher', matiere); i = len(p.q); p.poutre((x, y+l/2, -.002+g.normal(0, .0015)), (k-.004, y+l/2, -.002+g.normal(0, .0015)), l-.006, .04, use=.0025, n=int((k-x)/.16)+3, s=int(g.integers(999))); teinte(p, i, g.random()); x = k
            y += l
        x, y = np.meshgrid(np.arange(self.X0-.1, self.X1+.2, .15), np.arange(self.Y0-.42, self.Y1+.2, .15), indexing='ij'); L('Dessous', 'suie').grille(np.stack([x, y, 0*x-.0235], -1))

    def salit(self, L, foyers=(), fume=.5, base=.3):
        """foyers : (x, y, z, rayon). Noircit au-dessus des flammes, le haut des murs et leur pied."""
        for (nom, mat), p in L.o.items():
            if 'suie' not in mat: continue
            for q, c in zip(p.q, p.c):
                z = q[..., 2]; ta = fbm(q, 1.1, 3, 6); v = lisse(self.H*.6, self.H, z)*fume+base*lisse(.45, 0, z)+.14*ta
                for x, y, h, r in foyers: d = np.hypot(q[..., 0]-x, q[..., 1]-y); v = v+1.05*np.exp(-(np.maximum(d-r, 0)/(.4+.35*np.maximum(z-h, 0)))**2)*lisse(h-.1, h+.4, z)
                c[..., 2] = np.clip(v, 0, 1.25)

    def ecrit(self, L, nom, feux, T, tour=True, bougies=(), faite=None, **piece):
        """Pose la piece dans la rue. tour : porte tournee vers le nord du monde."""
        R = np.diag([-1., -1, 1]) if tour is True else np.eye(3) if tour is False else np.asarray(tour, float); T = np.asarray(T, float); M = lambda p: [float(v) for v in R@np.asarray(p, float)+T]
        for p in L.o.values(): p.pose(R, T)
        for q in feux: q['p'] = M(q['p'])
        a, b = M((self.X0, self.Y1, 0)), M((self.X1, self.Y0, faite or self.H)); t = L.ecrit(f'sortie/{nom}.vmsh', 40)
        for k in ('centre', 'porte', 'depart'): piece[k] = M(piece[k])
        json.dump(dict(feux=feux, bougies=[M(v) for v in bougies], piece=dict(mini=np.minimum(a, b).tolist(), maxi=np.maximum(a, b).tolist(), **piece)), open(f'sortie/{nom}.json', 'w'))
        noms = {m['nom'] for m in json.load(open('../matieres.json'))['matieres']}|{'braise', 'filet', 'verre', 'lueur', 'eau seau', 'eau thermale', 'flaque', 'vitre'}; print(sum(o['triangles'] for o in t), 'triangles ; sans matiere :', sorted({o['matiere'] for o in t}-noms))
