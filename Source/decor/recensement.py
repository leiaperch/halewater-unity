"""Bureau du recensement de Julian Ashby, au plan du jeu : bureau et registre ouvert, mur de casiers, poele de fonte, plan de la ville au mur."""
import os
import numpy as np
from forme import Lot, UP, fbm, rot
from bati import Cadre, bois, pose, teinte
from auberge import ballot
from objets import ROND, cage, caisse, tige
from forge import carre, chaine, tas
from salle import Salle
from taverne import banquette, bougeoir, siege

S = Salle(6.9, 4.4, 3.2, dict(sud=[(-1.84, 1.05, 0., 2.15)], nord=[(.23, 1.25, 1.0, 2.3)]), socle=0., graine=61, pans=False)
BUREAU = np.array([.23, .748, .78])


def ecriture(e, P, lignes, u0, u1, z0, dz, g, gras=.0011, haut=.0034, titre=False):
    """Lignes manuscrites : jambages irreguliers poses en rubans sur la surface P(u, z)."""
    for k in range(lignes):
        u, fin = u0+g.uniform(0, .004), u1-g.uniform(0, .22)*(u1-u0)
        while u < fin:
            l = min(g.uniform(.008, .03), fin-u); n = max(4, int(l/.0021)); s = np.linspace(0, 1, n); x = u+l*s; h = haut*(1+.9*(g.random(n) > .83))*np.where(np.arange(n) % 2, 1., -.35)*g.uniform(.6, 1.1, n); z = z0-dz*k+h
            p = P(x, z); q = P(x+gras, z+gras*.35); e.quads(np.stack([p[:-1], p[1:], q[1:], q[:-1]], 1), tuile=.3); u += l+g.uniform(.004, .008)


def livre(L, g, c, a, t=(.24, .33, .05), cuir='cuir', debout=False):
    """Registre relie : plats debordants, tranche de papier en retrait, dos nervure."""
    l, h, e = t; T = Lot(); b, p = T('Registres '+cuir, cuir), T('Tranches', 'papier')
    for s in (-1, 1): b.bloc((0, 0, s*(e/2-.002)), (l, h, .0045), None, .0015, .0006, int(g.integers(99)), .5)
    d = np.linspace(-np.pi/2, np.pi/2, 7); prof = np.stack([-l/2-.007*np.cos(d), e/2*np.sin(d)], -1); b.grille(np.stack([np.stack([prof[:, 0], 0*d+y, prof[:, 1]], -1) for y in np.linspace(-h/2, h/2, 6)]), tuile=.5, envers=True)
    for y in (-.34, -.12, .12, .34): b.poutre((-l/2-.006, y*h, -e/2), (-l/2-.006, y*h, e/2), .009, .006, use=0)
    n = 5; z = np.linspace(-e/2+.004, e/2-.004, n+1)
    for i in range(n): w = l-.014-g.uniform(0, .004); k = len(p.q); p.bloc((-.003, 0, (z[i]+z[i+1])/2), (w, h-.014-g.uniform(0, .003), z[i+1]-z[i]-.0005), None, .0008, .0004, i, .5); teinte(p, k, g.random())
    R = rot(UP, a)@(rot((0, 1, 0), -np.pi/2)@rot((0, 0, 1), np.pi/2) if debout else np.eye(3))
    for (n_, m), q in T.o.items(): L(n_, m).plus(q.pose(R, np.asarray(c, float)))


def pile(L, g, c, n, a=0.):
    z = c[2]
    for k in range(n): e = g.uniform(.03, .06); livre(L, g, (c[0]+g.normal(0, .009), c[1]+g.normal(0, .009), z+e/2), a+g.normal(0, .07), (g.uniform(.21, .25), g.uniform(.29, .34), e), 'cuir' if g.random() < .7 else 'toile bleue'); z += e
    return z


def feuillets(L, g, c, n, a, t=(.2, .29)):
    p = L('Feuillets', 'papier'); e = L('Encre', 'encre')
    for k in range(n):
        R = rot(UP, a+g.normal(0, .05)); o = np.asarray(c, float)+[g.normal(0, .005), g.normal(0, .005), k*.0014]; co = g.uniform(0, .012); f = lambda u, z, d=0.: (np.stack(np.broadcast_arrays(u, z, d+.0012+co*np.exp(-((u-t[0]/2)**2+(z+t[1]/2)**2)/.002)), -1))@R.T+o
        U, Z = np.meshgrid(np.linspace(-t[0]/2, t[0]/2, 9), np.linspace(-t[1]/2, t[1]/2, 9), indexing='ij'); i = len(p.q); p.grille(f(U, Z), tuile=.5); teinte(p, i, g.random())
        if k == n-1: ecriture(e, lambda u, z: f(u, z, .0006), 18, -t[0]/2+.02, t[0]/2-.015, t[1]/2-.03, .0135, g)


def registre(L, g, c, a):
    """Registre ouvert : deux pages bombees, colonnes tracees, noms ecrits a gauche, la page de droite a moitie vide."""
    R = rot(UP, a); c = np.asarray(c, float); w, h = .235, .36; b = L('Registres cuir', 'cuir'); p, e = L('Feuillets', 'papier'), L('Encre', 'encre'); b.bloc(c+UP*.003, (2*w+.02, h+.016, .006), R, .002, .0005, 3, .5)
    prof = lambda u: .007+.027*np.sin(np.clip(np.abs(u)/w, 0, 1)**.5*np.pi)**.8*(1-.35*np.abs(u)/w)
    f = lambda u, z, d=0.: np.stack(np.broadcast_arrays(u, z, prof(u)+d), -1)@R.T+c
    for s in (-1, 1):
        u = s*np.linspace(.0015, w, 26); U, Z = np.meshgrid(u if s > 0 else u[::-1], np.linspace(-h/2, h/2, 10), indexing='ij'); p.grille(f(U, Z), tuile=.5)
        for z in (-h/2, h/2): q = np.sort(u); A = f(q, 0*q+z); B = A.copy(); B[:, 2] = c[2]+.006; p.grille(np.stack([A, B] if z < 0 else [B, A], 1), tuile=.5)
        q = np.linspace(-h/2, h/2, 6); A = f(0*q+s*w, q); B = A.copy(); B[:, 2] = c[2]+.006; p.grille(np.stack([A, B] if s > 0 else [B, A], 1), tuile=.5)
        for x in (.028, .125, .172, .218):
            q = np.linspace(-h/2+.02, h/2-.02, 12); e.quads(np.stack([f(0*q[:-1]+s*x, q[:-1], .0008), f(0*q[:-1]+s*x+.0007, q[:-1], .0008), f(0*q[:-1]+s*x+.0007, q[1:], .0008), f(0*q[:-1]+s*x, q[1:], .0008)], 1), tuile=.4)
        P = lambda u, z: f(u, z, .0009); n = 22 if s < 0 else 9
        for x0, x1 in ((.032, .122), (.129, .169), (.176, .216)): ecriture(e, P, n, *((-x1, -x0) if s < 0 else (x0, x1)), h/2-.038, .0142, g)
    for k in (4, 11, 12): q = np.linspace(-.122, -.036, 12); z = h/2-.0375-.0142*k; e.quads(np.stack([P(q[:-1], z), P(q[1:], z), P(q[1:], z+.0014), P(q[:-1], z+.0014)], 1), tuile=.4)
    r = L('Signet', 'toile rouge'); v = np.linspace(-h/2-.06, h/2, 14); r.grille(np.stack([f(0*v+x, v, .004) if True else None for x in (.002, .012)]), tuile=.3)


def bureau(L, g, feux):
    c = BUREAU; m, t = L('Bureau', 'verni'), L('Bureau Cuir', 'cuir'); w, p, h = 1.75, .85, c[2]
    m.bloc((c[0], c[1], h-.022), (w, p, .044), None, .008, .001, 2, 1.); t.bloc((c[0], c[1], h+.0008), (w-.2, p-.18, .003), None, .001, .0006, 3, .7)
    f = L('Bureau Laiton', 'laiton')
    for x in np.linspace(-w/2+.115, w/2-.115, 34):
        for s in (-1, 1): f.tourne((c[0]+x, c[1]+s*(p/2-.105), h+.002), [(0, .003), (.004, .002), (.0055, 0)], 8, .1)
    for s in (-1, 1):
        o = np.array([c[0]+s*(w/2-.26), c[1], 0]); m.bloc(o+UP*.4, (.42, p-.1, .66), None, .006, .001, 4, 1.); m.bloc(o+UP*.045, (.45, p-.07, .07), None, .008, .001, 5, 1.)
        for k in range(3):
            for d in (-1, 1): z = .19+.2*k; q = len(m.q); m.bloc(o+[0, d*(p/2-.045), z], (.36, .018, .175), None, .005, .0006, k, 1.); teinte(m, q, g.random()); f.tourne(o+[0, d*(p/2-.028), z], [(0, .012), (.011, .009), (.013, 0)], 12, .2) if False else f.bloc(o+[0, d*(p/2-.03), z], (.05, .012, .012), None, .004, 0, k, .2)
    m.bloc((c[0], c[1]+.36, .47), (w-.9, .022, .5), None, .004, .001, 8, 1.)
    z = h+.002; registre(L, g, (c[0]+.02, c[1]-.1, z), .03); pile(L, g, (c[0]-.62, c[1]+.12, z), 6, .15); pile(L, g, (c[0]+.68, c[1]+.17, z), 3, -.1); feuillets(L, g, (c[0]+.52, c[1]-.17, z), 7, -.22)
    bougeoir(L, g, (c[0]-.3, c[1]+.26, h), .15, feux, 1.3)
    # Encrier, plume dressee, sable, cire et sceau
    o = np.array([c[0]+.32, c[1]+.2, h]); L('Encrier', 'gres').tourne(o, [(0, 0), (.036, 0), (.04, .01), (.038, .035), (.022, .046), (.018, .054), (.021, .058), (.012, .058), (.011, .04), (0, .038)][::-1], 24, .3); L('Encre', 'encre').tourne(o+UP*.05, [(0, 0), (.0125, 0)][::-1], 14, .2)
    s = np.linspace(0, 1, 14); A = o+UP*.045+np.stack([.075*s**1.2, .02*s, .24*s], -1); tige(L('Plume', 'toile claire'), A, .0022); pl = L('Plume', 'toile claire'); l = np.sin(np.clip((s-.25)/.75, 0, 1)*np.pi)**.6*.02
    for k in (-1, 1): pl.grille(np.stack([A, A+np.outer(l*k, [.55, .8, -.12])+[0, 0, .001]]), tuile=.2, envers=k < 0); pl.grille(np.stack([A, A+np.outer(l*k, [.55, .8, -.12])]), tuile=.2, envers=k > 0)
    ci = L('Cire', 'toile rouge'); tige(ci, [(c[0]+.18, c[1]+.29, h+.008), (c[0]+.27, c[1]+.31, h+.008)], .0065); L('Sceau', 'verni').tourne((c[0]+.13, c[1]+.24, h), [(0, .075), (.012, .07), (.016, .055), (.01, .035), (.014, .018)], 16, .3); f.tourne((c[0]+.13, c[1]+.24, h), [(.014, .018), (.019, .014), (.019, 0), (0, 0)], 20, .3)
    # Cles des maisons vides, etiquetees, sur leur anneau
    q = np.array([c[0]+.76, c[1]-.2, h+.004]); a = np.linspace(0, 6.2832, 24); k_ = L('Cles', 'fer'); k_.balaye(q+np.stack([.032*np.cos(a), .032*np.sin(a), 0*a+.002], -1), ROND*.002, tuile=.2, bouts=False)
    for k in range(5): t_ = -2.6+.42*k; d = np.array([np.cos(t_), np.sin(t_), 0]); n = np.array([-d[1], d[0], 0]); tige(k_, [q+d*.03, q+d*.1], .0028); k_.bloc(q+d*.092+n*.009, (.014, .014, .004), rot(UP, t_), .001, 0, k, .2); L('Etiquettes', 'papier').bloc(q+d*.045-n*.02+UP*.003, (.03, .017, .001), rot(UP, t_+1.2), .0004, 0, k, .2)


def casiers(L, g):
    """Meuble de tout le mur ouest : tiroirs etiquetes en bas, niches a rouleaux en haut."""
    m, f, e, n = L('Casiers', 'verni'), L('Casiers Laiton', 'laiton'), L('Etiquettes', 'papier'), L('Encre', 'encre'); C = Cadre((S.X0+.42, S.Y0+.95, 0), (0, 1, 0)); W, H, P = 3.36, 2.62, .4; nu, w = 8, 3.24/8
    def boite(u, z, d, t, k=0): q = len(m.q); m.bloc(C.P(u, z, d), (t[2], t[0], t[1]), None, .005, .0008, k, 1.); teinte(m, q, g.random())
    boite(W/2, .05, -P/2, (W+.05, .1, P+.03)); boite(W/2, H, -P/2+.01, (W+.1, .06, P+.08)); boite(W/2, H-.05, -P/2+.005, (W+.05, .04, P+.04)); boite(W/2, H/2, -P+.01, (W, H, .02)); boite(W/2, 1.45, -P/2+.01, (W+.02, .035, P+.03))
    for k in range(nu+1): boite(.06+w*k, H/2, -P/2, (.024, H-.1, P-.01), k)
    fond = np.meshgrid(np.linspace(.03, W-.03, 65), np.linspace(1.46, H-.03, 25), indexing='ij'); [m.grille(C.P(*fond, -P+.024), np.stack(fond, -1), envers=s) for s in (False, True)]
    joue = np.meshgrid(np.linspace(-P+.024, -.008, 8), np.linspace(1.46, H-.05, 25), indexing='ij'); [m.grille(C.P(0*joue[0]+.06+w*k+c, joue[1], joue[0]), np.stack(joue[::-1], -1), envers=s) for k in range(nu+1) for c in (-.0125, .0125) for s in (False, True)]
    for j in range(6):
        z = .22+.207*j
        for k in range(nu):
            u = .06+w*(k+.5); o = .13*g.random() if g.random() < .12 else 0.; o = .17 if (j, k) == (4, 5) else o; boite(u, z, -.012+o, (w-.032, .185, .022), j*9+k); boite(u, z-.02, -.17+o, (w-.05, .13, .3), 3) if o else None
            q = C.P(u, z+.035, o); e.bloc(q, (.002, .1, .042), None, .0004, 0, k, .3); R = (.1, .042)
            for dz in (-.024, .024): f.poutre(C.P(u-.055, z+.035+dz, o+.002), C.P(u+.055, z+.035+dz, o+.002), .005, .004, use=0)
            for du in (-.055, .055): f.poutre(C.P(u+du, z+.011, o+.002), C.P(u+du, z+.059, o+.002), .005, .004, use=0)
            ecriture(n, lambda x, y, o=o: C.P(x, y, o+.0018), 2, u-.042, u+.044, z+.043, .017, g, .0013, .004); a = np.linspace(0, np.pi, 9); f.balaye(C.P(u+.028*np.cos(a), z-.032-.017*np.sin(a), o+.008+.006*np.sin(a)), ROND*.0032, tuile=.2)
    for j in range(4):
        z = 1.47+.27*j
        if j: boite(W/2, z-.012, -P/2, (W-.06, .02, P-.01), j)
        for k in range(nu):
            u0 = .06+w*k+.03; r = L('Rouleaux', 'papier'); x, base = u0+.03, []
            if g.random() < .1: continue
            for i in range(int(g.integers(4, 11))):
                ra = g.uniform(.02, .034)
                if x+ra > u0+w-.06: x = u0+.055; base = [1]
                zz = z+.004+ra+(.055 if base else 0); 
                if zz+ra > z+.24: break
                i0 = len(r.q); d0 = -g.uniform(.03, .09); a = np.linspace(0, 4*np.pi, 26); sp = ra*(1-.055*a); pr = np.stack([sp*np.cos(a), sp*np.sin(a)], -1)
                r.grille(np.stack([C.P(x+pr[:, 0], zz+pr[:, 1], d0), C.P(x+pr[:, 0], zz+pr[:, 1], -P+.03)], 1), tuile=.4); r.grille(np.stack([C.P(x+pr[:, 0], zz+pr[:, 1], -P+.03), C.P(x+pr[:, 0], zz+pr[:, 1], d0)], 1), tuile=.4); teinte(r, i0, g.random())
                if g.random() < .45: L('Rubans', 'toile rouge').balaye(C.P(x+(ra+.001)*np.cos(a[:14]), zz+(ra+.001)*np.sin(a[:14]), d0-.05), carre(.008, .0015), tuile=.2, bouts=False)
                x += 2*ra+.003
    # Marchepied
    for k, (y, z) in enumerate(((.0, .24), (.2, .46))): q = np.array([S.X0+.42+.42-y, 1.15, z]); m.bloc(q, (.21, .44, .026), None, .004, .001, k, 1.); [m.bloc(q+[0, s*.2, -z/2], (.19, .022, z), None, .004, .001, k, 1.) for s in (-1, 1)]


def poele(L, g, feux):
    c = np.array([2.8, 1.5, 0]); f = L('Poele', 'fer'); L('Poele Dalle', 'dalle suie').bloc(c+[0, -.12, .018], (1.05, 1.2, .036), None, .01, .005, 3, 1.4)
    corps = [(.0, .19), (.25, .19), (.265, .205), (.265, .235), (.235, .25), (.24, .4), (.24, .66), (.235, .7), (.27, .715), (.275, .74), (.26, .755), (.1, .775), (.09, .8), (0, .8)][::-1]; f.tourne(c, corps, 8, .8); f.tourne(c+UP*.79, [(.085, 0), (.085, 2.2), (0, 2.2)], 28, .8)
    for z in (.03, .62, 1.25, 1.9): f.tourne(c+UP*(.79+z), [(.085, 0), (.096, .004), (.099, .022), (.096, .04), (.085, .044)], 28, .3)
    f.tourne(c+UP*(S.H-.1), [(.085, -.02), (.17, .0), (.17, .012), (.085, .012)], 28, .3)
    for k in range(4): a = np.pi/4+k*np.pi/2; d = np.array([np.cos(a), np.sin(a), 0]); f.balaye([c+d*.19+UP*.22, c+d*.25+UP*.14, c+d*.23+UP*.08, c+d*.28+UP*.036], ROND*.02, [1.3, 1, .8, 1.2], .4)
    # Porte a fentes face a la piece, braises derriere
    a = -np.pi/2-np.pi/8*3; a = np.pi+np.pi/8; n = np.array([np.cos(a), np.sin(a), 0]); u = np.array([-n[1], n[0], 0]); R = np.stack([u, -n, UP], 1); o = c+n*.224+UP*.47; f.bloc(o, (.2, .03, .3), R, .008, .0015, 4, .6)
    for s in (-1, 1): tige(f, [o+u*s*.105-UP*.1+n*.01, o+u*s*.105+UP*.1+n*.01], .009)
    b = L('Braises poele', 'braise')
    for k in range(5): z = -.06+.04*k; k0 = len(b.q); q = o+n*.0165+UP*z; b.quads([[q-u*.06, q+u*.06, q+u*.06+UP*.016, q-u*.06+UP*.016]]); teinte(b, k0, .5-.07*k); [f.bloc(q+n*.003+UP*(.008+s*.012), (.14, .008, .006), R, .002, 0, 3, .3) for s in (-1, 1)]
    tige(f, [o+u*.07+n*.02+UP*.0, o+u*.07+n*.06], .007); tige(f, [o+u*.07+n*.06-UP*.03, o+u*.07+n*.06+UP*.05], .009); feux.append(dict(p=[*(o+n*.16-UP*.02)], f=1.1, r=.08))
    # Bouilloire, seau a charbon et pelle
    k = c+[.02, -.03, .8]; m = L('Bouilloire', 'cuivre poli'); m.tourne(k+[.0, .0, .0], [(0, 0), (.0, 0)], 3, .3) if False else None
    q = c+[-.62, .28, 0]; f.tourne(q, [(0, .004), (.1, .004), (.12, .02), (.155, .26), (.16, .262), (.15, .25), (.115, .03), (0, .02)][::-1], 26, .5); tas(L, g, 'Charbon', 'charbon', 90, lambda: q+np.array([*(g.normal(0, .05, 2)), g.uniform(.17, .25)]), (.014, .03)); tige(f, [q+[.1, .1, .2], q+[.2, .3, .75]], .008); f.bloc(q+[.09, .08, .2], (.1, .13, .006), rot((1, 0, 0), 1.2), .003, 0, 3, .3)


def plan_ville(L, g):
    """Plan de la ville tendu entre deux baguettes : ilots, rues, bassin des thermes et rempart, a l'encre."""
    C = Cadre((S.X1-.03, .5, 0), (0, -1, 0)); w, h, z0 = 1.3, .98, 1.18; on = lambda u, z: .012+.006*np.sin(u*7+1)*np.sin(z*5); f = lambda u, z, d=0.: C.P(u, z0+z, on(u, z)+d)
    U, Z = np.meshgrid(np.linspace(0, w, 26), np.linspace(0, h, 20), indexing='ij'); L('Plan', 'papier').grille(f(U, Z), np.stack([U, Z], -1)/.7); b = L('Plan Baguettes', 'verni')
    for z in (0, h): b.balaye([C.P(-.04, z0+z, .016), C.P(w+.04, z0+z, .016)], ROND*.015, tuile=.5)
    tige(L('Plan Baguettes', 'verni'), [C.P(.1, z0+h, .02), C.P(w/2, z0+h+.2, .0), C.P(w-.1, z0+h, .02)], .0025); e, t, r = L('Encre', 'encre'), L('Plan Teinte', 'toile bleue'), L('Plan Rouge', 'toile rouge')
    def trait(p, l=.0018, m=e, d=.001):
        p = np.concatenate([np.linspace(a, b_, 5)[:-1] for a, b_ in zip(p[:-1], p[1:])]+[p[-1:]]) if len(p) < 8 else p; v = np.gradient(p, axis=0); n = np.stack([-v[:, 1], v[:, 0]], 1)/np.maximum(np.linalg.norm(v, axis=1), 1e-6)[:, None]*l/2; A, B = p-n, p+n; m.grille(np.stack([f(A[:, 0], A[:, 1], d), f(B[:, 0], B[:, 1], d)], 1)[::-1], tuile=.3); m.grille(np.stack([f(B[:, 0], B[:, 1], d), f(A[:, 0], A[:, 1], d)], 1)[::-1], tuile=.3)
    o = np.array([.64, .5]); a = np.linspace(0, 6.2832, 60); rr = .36+.03*np.sin(3*a)+.018*np.sin(7*a+1); mur_ = o+np.stack([1.35*rr*np.cos(a), rr*np.sin(a)], 1); trait(mur_, .004); trait(o+(mur_-o)*.965, .0014)
    for k in range(9): q = o+(mur_[k*6]-o); s = np.linspace(0, 6.2832, 12); trait(q+.014*np.stack([np.cos(s), np.sin(s)], 1), .002)
    x = np.linspace(0, w, 40); [trait(np.stack([x, .06+.035*np.sin(x*5)+d], 1), .0014, t if d == .012 else e) for d in (0, .012, .024)]
    for i in range(-5, 6):
        for j in range(-4, 5):
            q = o+np.array([i*.083+.02*np.sin(j), j*.074+.014*np.sin(i*1.7)]); d = (q-o)/[1.35, 1]
            if np.hypot(*d) > .3 or np.hypot(*(q-o-[.16, .1])) < .075 or np.hypot(*(q-o+[.1, .02])) < .05: continue
            y = g.uniform(.02, .032, 2); an = g.normal(0, .12); M = np.array([[np.cos(an), -np.sin(an)], [np.sin(an), np.cos(an)]]); K = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1], [-1, -1]])*y@M.T+q; trait(K, .0014)
            for v in np.linspace(-.7, .7, 4): trait(np.array([[v, -1], [v, 1]])*y@M.T+q, .0007)
            if g.random() < .2: s = np.linspace(-.007, .007, 6); [trait(q+np.stack([s, k*s], 1), .0022, r, .0016) for k in (0, )]; [trait(q+.011*np.stack([np.cos(np.linspace(0, 6.28, 12)), np.sin(np.linspace(0, 6.28, 12))], 1), .0022, r, .0016)]
    s = np.linspace(0, 6.2832, 26); trait(o+[.16, .1]+.058*np.stack([np.cos(s), np.sin(s)], 1), .0024); trait(o+[.16, .1]+.044*np.stack([np.cos(s), np.sin(s)], 1), .006, t); ecriture(e, lambda u, z: f(u, z, .0012), 1, .42, .95, h-.07, .02, g, .003, .012); ecriture(e, lambda u, z: f(u, z, .0012), 5, .06, .26, .23, .022, g, .0013, .0045)


def lambris(L, g):
    """Panneaux de bois sombre a hauteur d'appui, corniche, et moulure de plafond."""
    p = L('Lambris', 'verni')
    for nom, C in S.C.items():
        w = S.w[nom]; portes = [(a-.1, b+.1) for a, b, c, _ in S.trous[nom] if c < .1]; bords = [0.]+[v for q in portes for v in q]+[w]
        for a, b in zip(bords[::2], bords[1::2]):
            n = max(1, int((b-a)/.55)); u = np.linspace(a, b, n+1)
            for z, h, d, e in ((.09, .18, .03, .06), (.93, .1, .03, .056), (1.0, .045, .04, .09)): bois(p, C, (a, z, d), (b, z, d), e, h, g, use=.001)
            for x in u: bois(p, C, (np.clip(x, a+.04, b-.04), .1, .03), (np.clip(x, a+.04, b-.04), .9, .03), .08, .054, g, use=.001, debout=True)
            for x, y in zip(u[:-1], u[1:]): l = y-x-.076; U, Z = [np.r_[t-v/2+np.array([.001, .012, .026, .042]), np.linspace(t-v/2+.1, t+v/2-.1, 4), t+v/2-np.array([.042, .026, .012, .001])] for t, v in (((x+y)/2, l), (.53, .7))]; Uu, Zz = np.meshgrid(U, Z, indexing='ij'); [p.grille(C.P(Uu, Zz, .024), np.stack([Zz, Uu], -1)/1.5+x, envers=s) for s in (False, True)]; pose(p, C, (x+y)/2, .53, .034, ((y-x)-.17, .02, .56), g, .007, 1, use=.001)
        for q in portes: [bois(p, C, (x, 0, .03), (x, 2.25, .03), .13, .07, g, use=.001, debout=True) for x in (q[0]+.04, q[1]-.04)]; bois(p, C, (q[0]-.05, 2.24, .03), (q[1]+.05, 2.24, .03), .08, .16, g, use=.001)
        bois(p, C, (0, S.H-.12, .03), (w, S.H-.12, .03), .1, .14, g, use=.001)
        for a, b, c, e in S.trous[nom]:
            if c > .1: [bois(p, C, (x, c-.05, .04), (x, e+.05, .04), .1, .065, g, use=.001, debout=True) for x in (a-.05, b+.05)]; [bois(p, C, (a-.13, z, .03), (b+.13, z, .03), .08, .1, g, use=.001) for z in (c-.05, e+.06)]


def fait():
    L, g, feux = Lot(), np.random.default_rng(91), []; S.murs(L, g); S.baies(L, g, barreaux=True); S.plafond(L, g, (-1.3, 1.3)); S.plancher(L, g); lambris(L, g); casiers(L, g); bureau(L, g, feux); poele(L, g, feux); plan_ville(L, g)
    siege(L, g, .23, 1.42, -np.pi/2); siege(L, g, .3, .02, np.pi/2+.12); banquette(L, g, 1.2, -1.92, 1.7)
    # Etagere aux registres, mur est
    e = L('Casiers', 'verni')
    for k, z in enumerate((.03, .42, .81)):
        e.bloc((1.75, 2.02, z+.0), (1.05, .3, .026), None, .004, .001, k, 1.); x = 1.29
        while x < 2.15 and z < .8: t = g.uniform(.03, .06); livre(L, g, (x+t/2, 2.02, z+.015+.15), 0., (.22, .3, t), 'cuir' if g.random() < .75 else 'toile bleue', True) if g.random() < .9 else None; x += t+.003
    for x in (1.235, 2.265): e.bloc((x, 2.02, .42), (.026, .3, .84), None, .004, .001, 5, 1.)
    pile(L, g, (1.5, 2.0, .824), 4, 1.5); feuillets(L, g, (1.95, 2.0, .826), 9, 1.4)
    # Affaires consignees pres de la porte, chacune avec son etiquette
    caisse(L, g, (2.95, -1.65, .0), .2); caisse(L, g, (2.98, -1.1, .0), -.1, (.5, .4, .32)); ballot(L, (-2.95, -1.75, 0), .23, 5, 'jute'); ballot(L, (-2.6, -1.95, 0), .19, 8, 'jute')
    for x, y, z, a in ((2.7, -1.5, .3, .3), (-2.73, -1.68, .26, -.5)): L('Etiquettes', 'papier').bloc((x, y, z), (.055, .03, .0012), rot(UP, a)@rot((1, 0, 0), .9), .0004, 0, 2, .2)
    b = np.array([-.92, -.352, 2.42]); f = L('Lanternes', 'fer'); chaine(f, np.array([-.92, -.352, S.H-.2]), b, .045); u = np.array([.8, .6, 0]); cage(L, f, feux, u, np.stack([u, np.cross(UP, u), UP], 1), b, 1.4)
    S.salit(L, [(2.8, 1.5, 2.6, .1)], .35, .15)
    S.ecrit(L, 'recensement', feux, (-14.5, 16.22, .1), False, centre=(-.1, -.5, 1.6), porte=(.23, 2.15, 1.7), depart=(-1.84, -1.65, .02), lacet=0., exposition=.95, jour=4., lampes=2.2, soleil=[-.62, .768, .16], facade=['Recensement'])


if __name__ == '__main__': os.makedirs('sortie', exist_ok=True); fait()
