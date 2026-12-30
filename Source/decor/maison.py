"""Maison heritee, au plan du jeu : une piece a colombage, le lit, la table et les lettres du parent, l'etagere au soleil couchant."""
import os
import numpy as np
from forme import Lot, UP, bruit, fbm, rot
from bati import bois, teinte
from auberge import ballot, drap, miche, oreiller, vaisselle
from objets import ROND, cage, paille, seau, tige
from forge import chaine
from salle import Salle
from taverne import bougeoir, coffre, siege
from herboristerie import botte
from recensement import feuillets, livre

S = Salle(5.6, 3.6, 2.8, dict(sud=[(1.68, .95, 0., 2.05)], nord=[(1.792, .92, .95, 2.05)]), socle=.5, graine=140, haut='enduit blanc', bois='chene', travee=1.25)


def lit(L, g):
    """Lit de chene : tete pleine a l'ouest, sangles, paillasse, matelas, courtepointe rejetee."""
    o = np.array([-1.72, 1.24, .02]); b = L('Lit', 'chene'); l, w = 1.95, 1.02
    for y in (-1, 1):
        i = len(b.q); b.poutre(o+[-l/2, y*w/2, .32], o+[l/2, y*w/2, .32], .05, .2, use=.004, n=16, s=3+y); teinte(b, i, g.random())
        for x, h in ((-1, 1.12), (1, .66)):
            c = o+[x*l/2, y*w/2, 0]; b.bloc(c+[0, 0, h/2], (.085, .085, h), None, .008, .004, int(5+x+y), 1.5, 2); b.tourne(c+[0, 0, h], [(.045, 0), (.03, .012), (.024, .024), (.04, .05), (.043, .07), (.034, .092), (0, .102)], 20, .5)
    for k in range(5): i = len(b.q); b.poutre(o+[-l/2, -w/2+.05, .42+.125*k], o+[-l/2, w/2-.05, .42+.125*k], .122, .026, use=.003, n=8, s=k, haut=(1, 0, 0)); teinte(b, i, g.random())
    for k in range(2): b.poutre(o+[l/2, -w/2+.05, .36+.15*k], o+[l/2, w/2-.05, .36+.15*k], .14, .026, use=.003, n=8, s=k+7, haut=(1, 0, 0))
    oreiller(L, np.eye(3), o+[0, 0, .33], (1.86, .96, .16), 4, 'jute'); oreiller(L, np.eye(3), o+[.02, 0, .45], (1.84, .95, .16), 5, 'toile claire')
    oreiller(L, rot(UP, .06), o+[-.72, .03, .58], (.4, .68, .17), 11, 'toile claire'); drap(L, o+[-.2, 0, .634], (.34, .84), .05, 9, 'toile claire', .025)


def table(L, g, feux):
    """La lettre du parent, depliee sous la bougie, et le paquet noue dont elle sort."""
    o = np.array([.036, .405, 0]); b = L('Table', 'chene'); z = .762
    for k in range(4): i = len(b.q); b.poutre(o+[-.61, (k-1.5)*.176, z-.02], o+[.61, (k-1.5)*.176, z-.02], .173, .038, use=.0025, n=14, s=k+20); teinte(b, i, g.random())
    for x in (-.5, .5):
        b.poutre(o+[x, -.3, z-.07], o+[x, .3, z-.07], .05, .065, use=.003)
        for y in (-.28, .28): b.poutre(o+[x, y, .005], o+[x, y, z-.04], .062, .062, use=.003, n=8)
    b.poutre(o+[-.5, 0, .2], o+[.5, 0, .2], .04, .075, use=.003); [b.poutre(o+[x, -.28, .2], o+[x, .28, .2], .04, .07, use=.003) for x in (-.5, .5)]
    feuillets(L, g, o+[.24, -.08, z], 2, -1.45); feuillets(L, g, o+[.02, .16, z], 3, .5, (.15, .21))
    for k in range(6): i = len(L('Lettres', 'papier').q); L('Lettres', 'papier').bloc(o+[-.2+g.normal(0, .004), -.12+g.normal(0, .004), z+.004+.007*k], (.16, .105, .006), rot(UP, .25+g.normal(0, .04)), .0015, .0008, k, .5); teinte(L('Lettres', 'papier'), i, g.random())
    f = L('Ficelles', 'jute'); R = rot(UP, .25); c = o+[-.2, -.12, z]
    for u, w in ((np.array([.084, 0, 0]), 0), (np.array([0, .056, 0]), 1)): u = R@u; f.balaye([c-u+UP*.002, c-u+UP*.045, c+UP*.0465, c+u+UP*.045, c+u+UP*.002], ROND*.0016, tuile=.2)
    bougeoir(L, g, o+[.02, -.02, z], .13, feux, 1.5); vaisselle(L, o+[.46, .2, z], 'bol', 8); m = L('Pain', 'pain'); miche(m, o+[-.46, -.19, z], .085, .078, 5)


def cheval(L, c, a):
    """Jouet d'enfant taille au couteau."""
    p = Lot()('x', 'bois proche'); q = L('Jouet', 'bois proche'); R = rot(UP, a); P = lambda *v: np.array(v, float)
    p.balaye([P(-.055, 0, .075), P(-.03, 0, .08), P(.02, 0, .077), P(.052, 0, .084)], ROND*.021, tuile=.3); p.balaye([P(.045, 0, .085), P(.066, 0, .12), P(.078, 0, .142)], ROND*.0135, tuile=.3); p.balaye([P(.07, 0, .147), P(.093, 0, .139), P(.112, 0, .126)], ROND*.0105, tuile=.3)
    for x in (-.046, .042):
        for y in (-.012, .012): p.balaye([P(x, y, .07), P(x+.003, y*1.25, .036), P(x-.002, y*1.4, .008)], ROND*.0072, tuile=.3)
    p.balaye([P(-.07, 0, .085), P(-.085, 0, .07), P(-.088, 0, .045)], ROND*.005, tuile=.3); p.bloc((0, 0, .005), (.17, .06, .01), None, .002, .001, 3, .4); q.plus(p.pose(R, np.asarray(c, float)))


def etagere(L, g):
    """Trois rayons sur consoles, contre le mur est."""
    b = L('Etagere', 'chene'); x = 2.66; y0, y1 = -.98, .08
    for z in (1.02, 1.38, 1.74):
        i = len(b.q); b.poutre((x, y0, z), (x, y1, z), .24, .032, arc=.004, use=.0025, n=14, s=int(z*50)); teinte(b, i, g.random())
        for y in (y0+.12, y1-.12): b.balaye([(2.79, y, z-.17), (2.76, y, z-.1), (2.66, y, z-.045), (2.57, y, z-.02)], ROND*.014, tuile=.6)
    y = y0+.05
    for e, h, m in ((.035, .2, 'cuir'), (.028, .18, 'toile bleue'), (.044, .21, 'cuir'), (.03, .17, 'toile rouge'), (.036, .195, 'cuir')): livre(L, g, (x+.02, y+e/2, 1.397+h/2), np.pi/2, (.14, h, e), m, True); y += e+.003
    cheval(L, (x-.02, -.42, 1.397), 1.9)
    for y, n, s in ((-.85, 'bol', 2), (-.66, 'bol', 6), (-.4, 'cruche', 3), (-.12, 'bol', 9)): vaisselle(L, (x, y, 1.037), n, s)
    for y, w, h in ((-.8, .3, .13), (-.3, .24, .1)): L('Boites', 'bois gris').bloc((x, y, 1.757+h/2), (.18, w, h), None, .005, .002, int(w*90), .8, 1)
    livre(L, g, (x, -.3, 1.757+.1+.02), 1.7, (.14, .2, .036), 'cuir')


def souvenirs(L, g):
    """Entailles de taille sur le poteau de la porte, manteau au clou, lettres glissees sous la porte."""
    e = L('Entailles', 'encre')
    for z in (.78, .86, .93, .99, 1.04): e.bloc((1.68-.475-.08, -1.8+.052, z), (.07, .004, .004), rot((0, 1, 0), g.normal(0, .06)), .001, 0, 1, .3)
    f = L('Quincaille', 'fer'); m = L('Manteau', 'couverture grise')
    for x in (.55,): f.balaye([(x, -1.79, 1.72), (x, -1.71, 1.71), (x, -1.69, 1.75)], ROND*.006, tuile=.3)
    n, k = 40, 30; t, s = np.meshgrid(np.linspace(0, 1, k), np.linspace(-1, 1, n), indexing='ij'); l = .035+.20*t**.55; pli = .034*t**.6*np.sin(s*13+2.2*np.sin(s*3)+t*1.3)+.012*bruit(np.stack([s*3, t*3, 0*s], -1), 1.4, 4); X = .55+s*l+.02*np.sin(t*4); Y = -1.70+.05*np.sqrt(np.clip(1-s*s, 0, 1))*(1+t)+pli; Z = 1.735-1.02*t-.02*np.cos(s*9)*t-.05*(1-np.abs(s))*(t < .05)
    m.grille(np.stack([X, np.maximum(Y, -1.765), Z], -1), np.stack([s*.35, t], -1)/1.6, envers=True); m.grille(np.stack([X, np.maximum(Y-.012, -1.775), Z], -1), np.stack([s*.35, t], -1)/1.6)
    p = L('Courrier', 'papier')
    for x, y, a in ((1.55, -1.42, .4), (1.8, -1.3, -.7), (1.7, -1.5, 1.2)): i = len(p.q); p.bloc((x, y, .023), (.17, .11, .003), rot(UP, a), .001, .0006, int(x*50), .5); teinte(p, i, g.random()); L('Courrier', 'cire').tourne((x, y, .0245), [(.013, 0), (.012, .003), (0, .0035)], 14, .2)


def tapis(L, g):
    """Natte de jonc usee sous la table."""
    x, y = np.linspace(-.95, 1.1, 90), np.linspace(-.35, 1.0, 60); X, Y = np.meshgrid(x, y, indexing='ij'); q = np.stack([X, Y, 0*X], -1); r = np.minimum(np.minimum(X+.95, 1.1-X), np.minimum(Y+.35, 1.-Y)); L('Natte', 'jute').grille(np.stack([X+.012*bruit(q, 2., 3), Y+.012*bruit(q, 2., 5), .021+.007*np.clip(r/.03, 0, 1)+.004*np.maximum(0, fbm(q, 2.2, 3, 9))], -1), q[..., :2]/.7)


def fait():
    L, g, feux = Lot(), np.random.default_rng(141), []; S.murs(L, g); S.baies(L, g, matiere='volet'); S.plafond(L, g, (-.35,)); S.plancher(L, g, 'chene')
    lit(L, g); table(L, g, feux); siege(L, g, 1.08, .42, np.pi+.18); etagere(L, g); souvenirs(L, g); tapis(L, g)
    T = Lot(); coffre(T, g)
    for (n, m), q in T.o.items(): L(n, m).plus(q.pose(np.eye(3), np.array([-2.42+6.14, -.99+4.2, 0])))
    drap(L, (-2.42, -1.12, .625), (.4, .42), .1, 12, 'couverture grise', .05); seau(L, (-1.85, -1.5, .02), g=g); ballot(L, (-1.4, -1.52, 0), .19, 4, 'jute')
    # Rebord de fenetre : pot de lavande et chandelle eteinte
    b = L('Appuis', 'chene'); b.poutre((1.32, 1.68, .9), (2.26, 1.68, .9), .26, .035, use=.003, n=12, s=9)
    vaisselle(L, (1.5, 1.66, .918), 'bol', 12)
    # Balai contre le mur, bouquet seche a la poutre
    B = L('Balai', 'bois proche'); a, c = np.array([2.62, -1.5, .3]), np.array([2.74, -1.62, 1.45]); B.balaye([a, c], ROND*.013, tuile=.7); p = L('Balai Paille', 'paille')
    for k in range(70): d = np.array([*g.normal(0, .055, 2), 0]); p.balaye([a+d*.2+UP*.08, a+d*.5-UP*.08, a+d+[-.03, .03, -.275]], ROND[::3]*.002, tuile=.2, bouts=False)
    for y in (-.5, -.2): botte(L, g, (-.35, y, 2.27), .3, 'lavande' if y < -.3 else 'seche', 22, .09)
    paille(L, g, [(1.7, -1.4, .4, 40)], lambda X, Y: 0*X+.02); f = L('Lanternes', 'fer'); b = np.array([-.896, 0., 2.02]); chaine(f, np.array([-.896, 0, S.H-.2]), b, .04); u = np.array([.92, .39, 0]); cage(L, f, feux, u/np.linalg.norm(u), np.stack([u/np.linalg.norm(u), np.cross(UP, u/np.linalg.norm(u)), UP], 1), b, 1.5)
    S.salit(L, [], .25)
    S.ecrit(L, 'maison', feux, (-9.735, -13.1, .1), tour=False, centre=(.4, -.3, 1.5), porte=(1.68, -1.95, 1.5), depart=(1.68, -1.3, .02), lacet=-28., exposition=.95, jour=4., lampes=2.2, soleil=[-.40, .876, .27], facade=['Herboristerie', 'Sud 0'])


if __name__ == '__main__': os.makedirs('sortie', exist_ok=True); fait()
