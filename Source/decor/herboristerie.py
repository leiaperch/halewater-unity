"""Herboristerie de Mira, au plan du jeu : comptoir, bocaux, alambic sur son fourneau, bottes d'herbes aux solives."""
import os
import numpy as np
from forme import Lot, Piece, UP, bruit, fbm, lisse, rot
from bati import Cadre, teinte
from auberge import ballot, chandelle, tonneau, vaisselle
from objets import ROND, cage, caisse, paille, tige
from forge import briques, carre, chaine, tas
from salle import Salle
from taverne import bougeoir, coffre, siege

S = Salle(6.3, 4.8, 3.2, dict(sud=[(1.68, 1.0, 0., 2.12), (-1.05, 1.15, .97, 2.15)], nord=[(.735, 1.1, 1.0, 2.15)]), graine=41, travee=1.35)
FOUR = np.array([2.62, 1.62, 0.])


def bocal(L, g, c, r=.05, h=.13, contenu='herbe seche', bouchon='liege'):
    """Verre souffle epais, contenu tasse, bouchon de liege ou toile ficelee, etiquette."""
    c = np.asarray(c, float); L('Bocaux', 'verre').tourne(c, [(0, .002), (r*.93, .002), (r, .012), (r, h*.76), (r*.9, h*.87), (r*.66, h*.93), (r*.66, h), (r*.72, h+.004)][::-1], 18, .3)
    k = g.uniform(.45, .8)*h; m = L('Contenu', contenu); m.tourne(c, [(0, .008), (r*.92, .008), (r*.93, k*.5), (r*.92, k), (r*.55, k+.006), (0, k+.009)][::-1], 14, .2, bosse=lambda q: q*(1+.05*bruit(q*30, 1., 3))[..., None])
    if bouchon == 'liege': L('Bouchons', 'ecorce').tourne(c+UP*(h-.012), [(0, 0), (r*.6, 0), (r*.64, .026), (0, .027)][::-1], 12, .2)
    else:
        u = np.linspace(0, 2*np.pi, 25); R = np.array([0, .45, .74, .78, .98]); Z = np.array([.012, .011, .004, -.014, -.034]); P = np.stack([np.stack([c[0]+r*q*np.cos(u)*(1+.09*np.sin(9*u)*(q > .8)), c[1]+r*q*np.sin(u)*(1+.09*np.sin(9*u)*(q > .8)), c[2]+h+z+.006*np.sin(5*u)*(q > .8)], -1) for q, z in zip(R, Z)]); L('Coiffes', 'toile claire').grille(P, tuile=.3, envers=True); L('Coiffes', 'toile claire').grille(P, tuile=.3)
    a = np.linspace(-.6, .6, 7)-np.pi/2+g.normal(0, .3); e = L('Etiquettes', 'papier'); e.grille(np.stack([np.stack([c[0]+(r+.001)*np.cos(a), c[1]+(r+.001)*np.sin(a), 0*a+c[2]+z], -1) for z in (h*.28, h*.55)], 1), tuile=.3)


def botte(L, g, c, l=.42, genre='sauge', n=30, ouvert=.16):
    """Tiges liees tete en bas ; feuilles pliees le long de la tige, epis pour la lavande."""
    c = np.asarray(c, float); t = L('Tiges', 'herbe seche'); f = L('Herbes '+genre, 'herbe seche' if genre == 'seche' else genre); F = []
    for k in range(n):
        a = g.uniform(0, 6.28); r = ouvert*np.sqrt(g.random()); m = l*g.uniform(.72, 1.); d = np.array([np.cos(a), np.sin(a), 0]); s = np.linspace(0, 1, 6); P = c+d*(.012+r*s[:, None]**1.6)-UP*(m*s[:, None])+g.normal(0, .004, (6, 3)); t.balaye(P, ROND[::3]*.0016, tuile=.2, bouts=False)
        haut = c-d*.02+UP*g.uniform(.05, .1); t.balaye([haut, c+d*.012], ROND[::3]*.0016, tuile=.2, bouts=False)
        if genre == 'lavande':
            for j in range(16): q = P[-1]+(P[-1]-P[-2])/np.linalg.norm(P[-1]-P[-2])*(.0052*j-.02); b = g.uniform(0, 6.28); w = np.array([np.cos(b), np.sin(b), -.7]); F.append((q, w, .013, .0042))
        else:
            for j in range(11):
                u = g.uniform(.24, 1); i = min(int(u*5), 4); q = P[i]+(P[i+1]-P[i])*(u*5-i); b = g.uniform(0, 6.28); w = np.array([np.cos(b), np.sin(b), -g.uniform(.5, 1.8)]); F.append((q, w, g.uniform(.03, .058) if genre != 'seche' else g.uniform(.018, .04), g.uniform(.007, .012)))
    Q = np.array([x[0] for x in F]); W = np.array([x[1] for x in F]); W /= np.linalg.norm(W, axis=1)[:, None]; H = np.array([x[2] for x in F])[:, None]; E = np.array([x[3] for x in F])[:, None]; N = np.cross(W, UP); N /= np.linalg.norm(N, axis=1)[:, None]; pli = np.cross(N, W)*E*.45
    i = len(f.q); m = Q+W*H*.45; f.quads(np.stack([Q, m-N*E+pli, Q+W*H, m+N*E+pli], 1), tuile=.3)
    for col in f.c[i:]: col[..., 1] = g.random(len(col))[:, None]
    L('Ficelles', 'jute').tourne(c-UP*.014, [(.012, 0), (.019, .004), (.02, .02), (.013, .026)][::-1], 10, .2); tige(L('Ficelles', 'jute'), [c+UP*.01, c+UP*.27], .0018)


def etagere(L, g, c, l, a):
    """Rayons sur montants, garnis de bocaux, pots, boites d'ecorce et bols."""
    T = Lot(); e = T('Etageres', 'chene')
    for x in (-l/2, l/2) if l < 1.85 else (-l/2, 0, l/2): e.poutre((x, .0, 0), (x, .0, 2.12), .045, .27, use=.004, haut=(0, 1, 0))
    for z in (.3, .78, 1.2, 1.6, 2.02): i = len(e.q); e.poutre((-l/2-.03, 0, z), (l/2+.03, 0, z), .28, .032, arc=.006, use=.002, n=14, s=int(z*19)); teinte(e, i, g.random())
    genres = ['herbe seche', 'sauge', 'lavande', 'racine', 'charbon', 'cendre', 'feuille', 'paille']
    for z in (.316, .796, 1.216, 1.616, 2.036):
        x = -l/2+.09
        while x < l/2-.07:
            k = g.random(); y = g.uniform(-.035, .02)
            if k < .62 and .5 < z < 2: r = g.uniform(.04, .062); bocal(T, g, (x+r, y, z), r, g.uniform(.11, .19), str(g.choice(genres)), 'liege' if g.random() < .6 else 'toile'); x += 2*r+.022
            elif k < .82 or z > 2: r, h = g.uniform(.055, .09), g.uniform(.12, .23); mat = str(g.choice(['gres', 'terre cuite', 'gres'])); T('Pots '+mat, mat).tourne((x+r, y, z), [(0, 0), (r*.7, 0), (r*.98, h*.3), (r, h*.55), (r*.72, h*.86), (r*.62, h*.92), (r*.7, h), (r*.56, h*.98), (r*.5, h*.86), (0, h*.8)][::-1], 22, .4); x += 2*r+.025
            elif z < .5 or k < .9: w = g.uniform(.13, .2); T('Boites', 'bois gris').tourne((x+w/2, y, z), [(0, 0), (w/2, 0), (w/2, .1), (w/2+.004, .102), (w/2+.004, .13), (0, .133)][::-1], 24, .5); x += w+.02
            else: vaisselle(T, (x+.07, y, z), 'bol', int(g.integers(99))); x += .17
    R = rot(UP, a)
    for (n, m), p in T.o.items(): L(n, m).plus(p.pose(R, np.asarray(c, float)))


def balance(L, c):
    """Trebuchet de laiton : socle mouluré, fleau, deux plateaux pendus a trois chainettes."""
    m = L('Balance', 'laiton'); c = np.asarray(c, float); m.bloc(c+UP*.012, (.17, .11, .024), None, .006, 0, 1, .4); m.bloc(c+UP*.032, (.12, .075, .018), None, .006, 0, 2, .4)
    m.tourne(c+UP*.04, [(0, 0), (.026, 0), (.03, .012), (.014, .03), (.009, .06), (.0085, .3), (.013, .315), (.017, .335), (.012, .352), (.006, .36), (.012, .375), (.009, .39), (0, .394)][::-1], 18, .3)
    s = np.linspace(-1, 1, 15); P = c+np.stack([s*.185, 0*s, .368+.014*(1-np.abs(s))-.02*s], -1); m.balaye(P, carre(.007, .015), 1-.35*np.abs(s), .3)
    for k in (-1, 1):
        h = c+[k*.185, 0, .366-.02*k]; b = h-UP*.215; m.tourne(b-UP*.012, [(0, 0), (.03, .002), (.052, .012), (.058, .02), (.055, .021), (.03, .008), (0, .006)][::-1], 24, .3); tige(m, [h, h-UP*.02], .002)
        for j in range(3): t = 2.094*j+.4; tige(m, [h-UP*.018, b+np.array([np.cos(t)*.056, np.sin(t)*.056, .008])], .0011)
    L('Contenu', 'lavande').tourne(c+[-.185, 0, .165], [(0, 0), (.03, 0), (.018, .012), (0, .018)][::-1], 12, .2); m.tourne(c+[.185, 0, .125], [(0, 0), (.014, 0), (.014, .02), (.006, .024), (.007, .03), (0, .032)][::-1], 12, .2)


def mortier(L, c):
    c = np.asarray(c, float); m = L('Mortier Pilon', 'verni'); m.tourne(c, [(0, 0), (.05, 0), (.056, .008), (.044, .022), (.052, .04), (.072, .08), (.08, .118), (.079, .124), (.07, .122), (.058, .08), (.03, .045), (0, .04)][::-1], 30, .5)
    a, b = c+[.004, 0, .055], c+[.105, .035, .19]; t = np.linspace(0, 1, 11); m.balaye(a+(b-a)*t[:, None], ROND, np.interp(t, [0, .08, .22, .4, .8, .93, 1], [.012, .02, .018, .009, .01, .015, .008]), .4); L('Contenu', 'sauge').tourne(c+UP*.045, [(0, 0), (.05, .008), (.03, .02), (0, .022)][::-1], 12, .2)


def alambic(L, g, feux):
    """Fourneau de brique, cucurbite de cuivre, chapiteau et col de cygne vers le serpentin dans sa cuve d'eau."""
    f, b = FOUR, L('Fourneau', 'brique suie'); w, p, h = .78, .74, .7; mo = L('Fourneau Mortier', 'mortier suie')
    faces = [Cadre(f+[-w/2, -p/2, 0], (1, 0, 0)), Cadre(f+[-w/2, p/2, 0], (0, -1, 0)), Cadre(f+[w/2, -p/2, 0], (0, 1, 0)), Cadre(f+[w/2, p/2, 0], (-1, 0, 0))]; gueule = (.24, .54, .1, .4)
    for i, C in enumerate(faces): l = w if i in (0, 3) else p; t = [(.22, .52, .12, .4)] if i == 1 else []; briques(b, C.P, 0, l, 0, h-.06, t, 30+i); mo.bloc(C.P(l/2, .32, -.07), (l-.05, .1, .62) if i in (0, 3) else (.1, l-.05, .62), None, .004, .003, i, 1.4) if i != 1 else [mo.bloc(C.P(u, .32, -.07), (.1, .2, .62), None, .004, .003, 7, 1.4) for u in (.12, .62)]
    L('Fourneau Dalle', 'dalle suie').bloc(f+UP*(h-.03), (w+.07, p+.07, .06), None, .012, .006, 3, 1.4); L('Fourneau Gueule', 'suie').bloc(f+UP*.05, (w-.1, p-.1, .1), None, .004, 0, 3, 1.); L('Fourneau Fers', 'fer').poutre(f+[-w/2-.005, -.19, .425], f+[-w/2-.005, .19, .425], .05, .05, use=.002)
    # Briques noircies autour de la gueule et dans le foyer
    for q, k in zip(b.q, b.c): m = np.asarray(q)-f; r = np.hypot((m[..., 1]+.0)/.17, (m[..., 2]-.25)/.21); k[..., 2] = np.maximum(k[..., 2], lisse(1.75, .85, r)*(m[..., 0] < -w/2+.16)*.95)
    c = f+[-.22, .0, .1]
    def coeur(): r, a = np.sqrt(g.random()), g.uniform(0, 6.28); return c+np.array([.13*r*np.cos(a), .12*r*np.sin(a), .015+.05*(1-r*r)*g.random()])
    tas(L, g, 'Braises', 'braise', 170, coeur, (.012, .026), lambda q: 1.02-np.hypot(*(q-c)[:2])/.15*.8+g.normal(0, .14)); feux += [dict(p=[*(c+[-.05, -.02, .17])], f=.85, r=.07, flamme=2), dict(p=[*(c+[.04, .03, .17])], f=.85, r=.07, flamme=2)]
    m = L('Alambic', 'cuivre poli'); o = f+[-.04, 0, h]
    m.tourne(o, [(0, .004), (.2, .004), (.222, .02), (.238, .1), (.236, .2), (.215, .27), (.17, .315), (.125, .335), (.108, .35), (.106, .39), (.122, .395), (.124, .41), (.107, .415), (.105, .5), (.12, .53), (.14, .585), (.135, .645), (.1, .69), (.055, .715), (.04, .73), (.038, .77)], 64, .7, bosse=lambda q: q*(1+.0016*bruit(q*34, 1., 5)*np.minimum(1, np.hypot(q[..., 0], q[..., 1])/.1))[..., None])
    for s in (-1, 1): t = np.linspace(0, np.pi, 11); m.balaye(o+np.stack([.045*np.cos(t), s*(.226+.055*np.sin(t)), .19+.012*np.sin(t)], -1), ROND*.008, tuile=.3)
    for z in (.02, .27): u = np.linspace(0, 6.2832, 41); r = .24 if z < .1 else .218; m.balaye(o+np.stack([r*np.cos(u), r*np.sin(u), 0*u+z], -1), ROND*.006, tuile=.4, bouts=False)
    for k in range(20): t = k*.314; m.bloc(o+[.125*np.cos(t), .125*np.sin(t), .402], (.009, .009, .009), None, .003, 0, k, .2)
    s = np.linspace(0, 1, 26); K = np.array([o+UP*.765, o+UP*.9, o+[-.02, -.12, 1.], o+[-.02, -.34, .95], o+[-.02, -.62, .72], o+[-.02, -.8, .5]]); n = len(K)-1; B = sum(np.array([1, 5, 10, 10, 5, 1])[i]*(s**i*(1-s)**(n-i))[:, None]*K[i] for i in range(n+1)); m.balaye(B, ROND, .037-.022*s, .5)
    q = np.array([o[0]-.02, f[1]-.98, 0]); tonneau(L('Cuve', 'bois gris'), L('Cuve Fers', 'fer'), q+UP*.01, .235, .72, np.eye(3), 7); a = np.linspace(0, 6.2832*2.5, 60); m.balaye(np.r_[[B[-1]], q+np.stack([.13*np.cos(a), .13*np.sin(a), .8-.05*a/6.28*2.2], -1)], ROND*.012, tuile=.4)
    for z in (.72,): L('Eau', 'eau seau').quads([[q+[-.16, -.16, z], q+[.16, -.16, z], q+[.16, .16, z], q+[-.16, .16, z]]])
    tige(m, [q+[-.2, 0, .2], q+[-.33, 0, .17]], .011); L('Pots gres', 'gres').tourne(q+[-.35, 0, 0], [(0, 0), (.07, 0), (.09, .05), (.085, .11), (.075, .115), (.07, .05), (0, .012)][::-1], 22, .4)


def comptoir(L, g, feux):
    x0, x1, y, h = -1.215, 1.385, .432, .95; t, p, b = L('Comptoir Dessus', 'etabli'), L('Comptoir Planches', 'volet'), L('Comptoir', 'chene')
    for k in range(3): i = len(t.q); t.poutre((x0-.06, y-.2+.2*k, h-.025), (x1+.06, y-.2+.2*k, h-.025), .197, .05, use=.002, n=26, s=k+5); teinte(t, i, .4+.5*g.random())
    x = x0
    while x < x1-.04: l = min(g.uniform(.13, .18), x1-x); i = len(p.q); p.poutre((x+l/2, y-.24, .09), (x+l/2, y-.24, h-.09), l-.005, .026, use=.002, n=8, s=int(g.integers(999)), haut=(0, 1, 0)); teinte(p, i, .2*g.random()); x += l
    for u in (x0+.013, x1-.013):
        for k in range(3): i = len(p.q); p.poutre((u, y-.15+.155*k, .09), (u, y-.15+.155*k, h-.09), .15, .026, use=.002, n=8, s=k, haut=(1, 0, 0)); teinte(p, i, .2*g.random())
    for z, e in ((.06, .09), (h-.09, .06)): b.poutre((x0-.02, y-.255, z), (x1+.02, y-.255, z), .04, e, use=.003, n=20)
    for k in range(2): b.poutre((x0+.02, y+.05, .3+.33*k), (x1-.02, y+.05, .3+.33*k), .42, .028, use=.002, n=14)
    z = h+.001; mortier(L, (-.755, .4, z)); balance(L, (.82, .47, z)); bougeoir(L, g, (.12, .55, z), .11, feux, 1.1)
    for x, yy, r, hh, m in ((-1.08, .56, .06, .17, 'lavande'), (-1.03, .36, .05, .12, 'herbe seche'), (-.4, .6, .055, .15, 'sauge'), (1.28, .55, .05, .16, 'racine')): bocal(L, g, (x, yy, z), r, hh, m, 'toile' if m == 'sauge' else 'liege')
    # Botte couchee en cours de tri, couteau, papier plie
    T = Lot(); botte(T, g, (0, 0, 0), .3, 'lavande', 26, .05); R = rot(UP, .5)@rot((0, 1, 0), np.pi/2-.02)
    for (n, m), q in T.o.items(): L(n, m).plus(q.pose(R@np.diag([.35, 1, 1]), np.array([.1, .33, z+.016]))) if n != 'Ficelles' else None
    pa = L('Papiers', 'papier'); u = np.linspace(0, 1, 7); U, V = np.meshgrid(u, u, indexing='ij'); pa.grille(np.stack([.42+.17*U, .27+.13*V, z+.002+.012*(U-.5)**2+.006*np.sin(5*V)], -1), tuile=.4); pa.bloc((1.12, .32, z+.022), (.1, .07, .042), rot(UP, .3), .005, .002, 4, .4); tige(L('Ficelles', 'jute'), [(1.07, .306, z+.0445), (1.17, .336, z+.0445)], .0015)
    a = L('Couteau', 'acier'); a.balaye([(-.25, .28, z+.004), (-.13, .30, z+.004)], np.array([[-.011, -.001], [.011, -.001], [.011, .001], [-.011, .001]]), np.linspace(1, .5, 2), .3); L('Mortier Pilon', 'verni').balaye([(-.35, .263, z+.008), (-.25, .28, z+.008)], ROND*.009, tuile=.3)


def fait():
    L, g, feux = Lot(), np.random.default_rng(77), []; S.murs(L, g); S.baies(L, g, matiere='volet'); S.plafond(L, g, (-1.05, 1.05)); S.sabliere(L, g); S.dalles(L, g)
    paille(L, g, [(-2.2, -1.2, .6, 160), (.2, .1, .8, 120)], lambda X, Y: 0*X+.02); comptoir(L, g, feux); alambic(L, g, feux)
    etagere(L, g, (-2.96, .48, 0), 1.8, np.pi/2); etagere(L, g, (-1.47, 2.2, 0), 1.9, 0.)
    H = L('Perches', 'chene')
    for x0, x1, y, z in ((-1.2, 1.35, .72, 2.36), (-2.4, -.6, 1.62, 2.4)):
        H.balaye([(x0, y, z), ((x0+x1)/2, y, z-.015), (x1, y, z)], ROND*.018, tuile=.8)
        for u in (x0+.1, x1-.1): tige(L('Ficelles', 'jute'), [(u, y, z-.02), (u, y, S.H-.2)], .004)
        n = int((x1-x0)/.24)
        for k in range(n): ge = ('sauge', 'lavande', 'seche', 'feuille')[int(g.integers(4))]; botte(L, g, (x0+.16+(x1-x0-.3)*k/(n-1), y+g.normal(0, .012), z-.09-g.uniform(0, .05)), g.uniform(.3, .46), ge, 26, g.uniform(.08, .14))
    # Table de rempotage sous la fenetre du fond
    t = L('Tables', 'etabli')
    for k in range(3): i = len(t.q); t.poutre((1.13, 1.67+.18*k, .75), (2.12, 1.67+.18*k, .75), .176, .04, use=.002, n=12, s=k); teinte(t, i, g.random())
    for x in (1.2, 2.05):
        for y in (1.66, 2.04): L('Tables Pieds', 'chene').poutre((x, y, .005), (x, y, .73), .06, .06, use=.003)
    for x, y, z, r in ((1.3, 2.0, .771, .06), (1.5, 1.93, .771, .05), (.42, 2.52, 1.005, .05), (.62, 2.5, 1.005, .055), (1.03, 2.52, 1.005, .05)):
        L('Pots terre cuite', 'terre cuite').tourne((x, y, z), [(0, 0), (r*.7, 0), (r*.96, r*1.45), (r*1.06, r*1.47), (r*1.08, r*1.75), (r*.92, r*1.75), (r*.86, r*1.5), (0, r*1.48)][::-1], 22, .4); L('Terreau', 'joint').tourne((x, y, z+r*1.5), [(0, 0), (r*.9, 0), (r*.4, .008), (0, .01)][::-1], 12, .2)
        T = Lot(); botte(T, g, (0, 0, 0), r*2.6, 'feuille' if x > .5 else 'sauge', 12, r*1.1)
        for (n, m), q in T.o.items():
            if n != 'Ficelles': L(n, m).plus(q.pose(np.diag([1., 1, -1]), np.array([x, y, z+r*1.55])))
    vaisselle(L, (1.78, 1.8, .771), 'bol', 5); vaisselle(L, (1.9, 2.02, .771), 'cruche', 6)
    siege(L, g, -.125, 1.3, -np.pi/2+.2); m, f = L('Tonneaux', 'bois gris'), L('Tonneaux Fers', 'fer')
    for k, (x, y) in enumerate(((-2.68, -1.8), (-2.06, -1.98))): tonneau(m, f, (x, y, .02), .27, .78, np.eye(3), k+2)
    for x, y, r, s in ((-2.72, -.98, .23, 1), (-2.35, -1.12, .2, 4), (-2.72, -.55, .19, 9)): ballot(L, (x, y, 0), r, s, 'jute')
    caisse(L, g, (2.62, -1.7, .02), .14)
    T = Lot(); coffre(T, g)
    for (n, m_), q in T.o.items(): L(n, m_).plus(q.pose(np.diag([-1., -1, 1]), np.array([2.7-6.14+.0, -.19-4.2, 0])))
    b = np.array([.63, -.864, 2.45]); f = L('Lanternes', 'fer'); chaine(f, np.array([.63, -.864, S.H-.2]), b, .045); u = np.array([.9, .43, 0]); u /= np.linalg.norm(u); cage(L, f, feux, u, np.stack([u, np.cross(UP, u), UP], 1), b, 1.5)
    S.salit(L, [(*FOUR[:2], .7, .35)], .4)
    S.ecrit(L, 'herboristerie', feux, (-11.27, -7.44, .1), centre=(.2, -.4, 1.6), porte=(-1.05, -2.35, 1.6), depart=(1.68, -1.75, .02), lacet=180., exposition=.95, jour=4., lampes=2.8, soleil=[-.485, .84, .242], facade=['Herboristerie', 'Sud 0'])


if __name__ == '__main__': os.makedirs('sortie', exist_ok=True); fait()
