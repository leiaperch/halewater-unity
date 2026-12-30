"""Objets que le joueur pose chez lui : deux par emplacement (lit, table, mur, etagere, fenetre), ranges en deux couches pour etre cuits sans se faire d'ombre l'un a l'autre."""
import json
import numpy as np
from forme import Lot, UP, bruit, fbm, lisse, rot
from auberge import chandelle
from bati import teinte
from herboristerie import botte
from maison import S
from objets import ROND, cage
from recensement import feuillets, livre

T = np.array([-9.735, -13.1, .1])
LIT = np.array([-1.72, 1.24, .02]); TABLE = np.array([-.33, .56, .762]); MUR = np.array([.31, 1.78, 1.72]); RAYON = np.array([2.64, -.15, 1.397]); REBORD = np.array([1.98, 1.67, .918])
TUBE = lambda r: ROND*r


def couvre_lit(L, nom, mat, s, use=False, carres=None):
    """Etoffe epaisse posee sur le matelas : rabat a la tete, faux plis, pan qui pend devant en vagues et ourlet. Rend la grille (points, abscisses, couleurs)."""
    g = np.random.default_rng(4100+s); LX, DESSUS, PAN, RAYON_BORD = 1.30, .93, .30, .055
    u, v = np.linspace(0, LX, 112), np.linspace(0, DESSUS+PAN, 108); U, V = np.meshgrid(u, v, indexing='ij'); q = np.stack([U, V, 0*U], -1)
    W = V+.018*bruit(q, 1.7, s); arc = RAYON_BORD*np.pi/2; w = np.clip(W-DESSUS, 0, arc)/RAYON_BORD; bas = np.maximum(W-DESSUS-arc, 0)
    y = .47-np.minimum(W, DESSUS)-RAYON_BORD*np.sin(w); z = .628-RAYON_BORD*(1-np.cos(w))-bas
    z = z+.022*np.sin(np.clip(V/DESSUS, 0, 1)*np.pi)*np.sin(np.clip(U/LX, 0, 1)*np.pi)**.5
    z = z+.052*(1-lisse(.36, .52, U))*np.clip(1-(W-DESSUS+.02)/.1, 0, 1)  # passe par-dessus le drap replie
    f = 0*U
    for _ in range(9):
        a = g.uniform(-.5, .5)+(np.pi/2 if g.random() < .35 else 0); o = np.array([g.uniform(.1, LX-.1), g.uniform(.05, DESSUS)]); d = (U-o[0])*np.cos(a)+(V-o[1])*np.sin(a)+.05*bruit(q, 3., s+_); l = -(U-o[0])*np.sin(a)+(V-o[1])*np.cos(a); f = f+g.uniform(.010, .021)*np.exp(-(d/g.uniform(.018, .034))**2)*np.exp(-(l/g.uniform(.14, .34))**2)
    plat = np.clip(1-(W-DESSUS+.05)/.1, 0, 1); z = z+plat*(f+.007*fbm(q, 4., 3, s)); t = np.clip(bas/PAN, 0, 1.2)
    y = y-t**.7*(.020+.022*np.sin(U*17+2.4*np.sin(U*3.1+s)+t*.8)+.010*bruit(q, 5., s+3)); x = U+.012*bruit(q, 2.1, s+5)*(.4+t)
    r = np.clip(1-U/.17, 0, 1); z = z+plat*.016*lisse(0, .12, r)+.010*np.exp(-((U-.17)/.012)**2)*plat
    P = np.stack([x-.36, y, z], -1)+np.array([LIT[0], LIT[1], LIT[2]]); uv = np.stack([U, V], -1); masque = np.ones((111, 107), bool)
    if use:
        for _ in range(9):
            c = np.array([g.uniform(.25, LX-.1), g.uniform(.1, DESSUS+PAN-.08)]); m = uv[:-1, :-1]-c; masque &= np.linalg.norm(m, axis=-1) > g.uniform(.010, .026)*(1+.35*bruit(q[:-1, :-1], 40., s+_))
    bandes = {mat: masque} if carres is None else {k: masque & c for k, c in carres(U[:-1, :-1], V[:-1, :-1]).items()}
    for k, c in bandes.items(): L(nom, k).grille(P, uv/.55, masque=c, envers=True)
    N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.linalg.norm(N, axis=-1, keepdims=True)+1e-9; N *= np.sign(N[50, 40, 2]); o = L(nom+' ourlet', mat)
    for i in ((slice(None), -1), (0, slice(None)), (-1, slice(None))): o.balaye(P[i]-N[i]*.004, TUBE(.0065), tuile=.2)
    return P, N, uv


def couverture_mitee(L, g):
    """Laine grise a deux raies, mangee par les mites, franges au bord du pan."""
    raies = lambda U, V: {'couverture laine': (np.abs(U-1.02) < .030) | (np.abs(U-1.13) < .014), 'couverture grise': ~((np.abs(U-1.02) < .030) | (np.abs(U-1.13) < .014))}
    P, N, _ = couvre_lit(L, 'Etoffe', 'couverture grise', 16, True, raies); f = L('Franges', 'couverture grise')
    for x in np.linspace(2, 109, 74):
        i = int(x); a = P[i, -1]; e = np.linspace(0, 1, 6); d = np.array([g.normal(0, .012), g.normal(0, .006), -g.uniform(.035, .055)]); f.balaye(a+np.outer(e, d)+np.outer(e*(1-e), [g.normal(0, .02), 0, 0]), TUBE(.0022), tuile=.1)


def courtepointe(L, g):
    """Carres de trois etoffes cousus bord a bord, bordure unie, piqures creusees aux coutures."""
    M = ('toile claire', 'toile bleue', 'couverture laine')
    def carres(U, V):
        a, b = np.floor(U/.145).astype(int), np.floor(V/.137).astype(int); bord = (a % 9 == 8) | (b >= 8); k = (a*2+b*3+(a*b) % 2) % 3
        return {'toile rouge': bord} | {m: ~bord & (k == i) for i, m in enumerate(M)}
    P, N, uv = couvre_lit(L, 'Carres', 'toile rouge', 23, False, carres); c = L('Piqures', 'toile claire')
    for pas, axe in ((.145, 0), (.137, 1)):
        l = uv[:, 0, 0] if axe == 0 else uv[0, :, 1]
        for v in np.arange(pas, l[-1]-.02, pas):
            i = int(np.searchsorted(l, v)); ch, no = (P[i], N[i]) if axe == 0 else (P[:, i], N[:, i])
            for j in range(1, len(ch)-1, 2): m = ch[j]+no[j]*.0016; t = (ch[j+1]-ch[j-1])*.22; c.balaye([m-t, m+no[j]*.0012, m+t], TUBE(.0011), tuile=.1)


def bougeoir_etain(L, g):
    """Pied large, tige a noeuds, coupelle, chandelle entamee."""
    L('Pied', 'acier').tourne(TABLE, [(0, .004), (.05, .002), (.058, 0), (.06, .006), (.052, .013), (.03, .02), (.014, .03), (.011, .045), (.018, .052), (.018, .058), (.0105, .066), (.0095, .1), (.014, .108), (.03, .113), (.034, .12), (.031, .121), (.016, .117), (.0145, .138), (.0125, .138), (.012, .118), (0, .118)][::-1], 34, .4)
    chandelle(L, TABLE+UP*.119, .075, .0115, 7)


def coupe_pommes(L, g):
    L('Coupe', 'bois proche').tourne(TABLE, [(0, .01), (.045, .008), (.052, 0), (.06, .004), (.062, .014), (.09, .026), (.122, .05), (.138, .078), (.134, .08), (.114, .056), (.08, .034), (0, .026)][::-1], 40, .5); p = L('Pommes', 'pomme'); q = L('Queues', 'ecorce')
    for k in range(9):
        a = 2*np.pi*k/6; c = TABLE+([.068*np.cos(a), .068*np.sin(a), .068] if k < 6 else [.034*np.cos(a*2+.6), .034*np.sin(a*2+.6), .115]); r = g.uniform(.031, .036); R = rot(UP, g.uniform(0, 6))@rot((1, 0, 0), g.normal(0, .5)); t = Lot(); f = np.linspace(0, np.pi, 15); x = t('p', 'p')
        x.tourne((0, 0, 0), np.stack([r*np.sin(f)*(1.05-.1*(f/np.pi)), -r*.92*np.cos(f)*(1-.32*np.exp(-(np.sin(f)/.3)**2))], 1)[::-1], 20, .3); x.pose(R, c); i = len(p.q); p.plus(x); teinte(p, i, g.random()); u = R@UP; q.balaye([c+u*r*.55, c+u*r*.9+[.002, 0, 0], c+u*r*1.2+[.005, .002, 0]], TUBE(.0013), tuile=.2)


def broderie(L, g):
    """Lin tendu sur un cadre ; le fil suit l'air de la berceuse, une seule ligne qui s'enroule puis repart."""
    l, h = .36, .46; b = L('Cadre', 'chene'); y = MUR[1]
    for s in (-1, 1): b.poutre(MUR+[s*l/2, 0, -h/2-.016], MUR+[s*l/2, 0, h/2+.016], .032, .022, use=.002, n=10, s=3+s, haut=(0, 1, 0)); b.poutre(MUR+[-l/2, 0, s*h/2], MUR+[l/2, 0, s*h/2], .032, .02, use=.002, n=10, s=7+s, haut=(0, 1, 0))
    u, v = np.meshgrid(np.linspace(-.5, .5, 30), np.linspace(-.5, .5, 36), indexing='ij'); q = np.stack([u*3, v*3, 0*u], -1); f = .0035*bruit(q, 1.6, 4); L('Lin', 'toile claire').grille(np.stack([MUR[0]+u*l, y-.002-f, MUR[2]+v*h], -1), np.stack([u*l, v*h], -1)/.35)
    L('Fond', 'bois gris').bloc(MUR+[0, .008, 0], (l, .006, h), None, .001, 0, 2, 1)
    s = np.linspace(0, 1, 170); a = 2.35*2*np.pi*(1-s)+.4; r = .012+.098*s**.8; P = np.stack([r*np.cos(a), r*np.sin(a)+.035], 1); e = np.linspace(0, 1, 60)[1:]; d = P[-1]; P = np.concatenate([P, np.stack([d[0]-.24*e, d[1]-.015-.15*e+.032*np.sin(e*9.5)], 1)]); P[:, 0] += .02; P = np.clip(P, [-.17, -.215], [.17, .22])
    X = lambda p, z=.0075: np.array([MUR[0]+p[0], y-z, MUR[2]+p[1]])
    c = L('Fil', 'toile bleue'); n = 0; D = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; pts = np.arange(0, D[-1], .0085)
    for a0 in pts:
        p0, p1 = [np.array([np.interp(a0+k, D, P[:, i]) for i in (0, 1)]) for k in (0, .0072)]; k = g.normal(0, .0006, 2); c.balaye([X(p0+k, .004), X((p0+p1)/2+k), X(p1+k, .004)], TUBE(.0019), tuile=.1)
    c = L('Points', 'toile rouge')
    for sx, sy, n in ((1, 0, 22), (-1, 0, 22), (0, 1, 17), (0, -1, 17)):
        for k in range(n):
            w = (k+.5)/n-.5; p = np.array([sx*(l/2-.034), w*(h-.09)]) if sx else np.array([w*(l-.08), sy*(h/2-.034)]); t = np.array([.0035, .0035*(-1)**k]); c.balaye([X(p-t, .004), X(p, .0068), X(p+t, .004)], TUBE(.0014), tuile=.1)


def crochet_forge(L, g):
    """Barre martelee, trois crochets torses finis en feuille, deux clous a tete carree."""
    f = L('Crochet', 'fer'); y = MUR[1]+.008; z = MUR[2]+.05; f.bloc((MUR[0], y, z), (.42, .008, .04), None, .003, .003, 4, .4)
    for s in (-1, 1): f.bloc((MUR[0]+s*.17, y-.007, z), (.016, .009, .016), rot((0, 1, 0), s*.3), .003, .001, 5, .2)
    for x in (-.115, 0, .115):
        t = np.linspace(0, 1, 34); a = np.pi*1.12*t; c = np.stack([MUR[0]+x+0*t, y-.006-.036*(1-np.cos(a)), z-.02-.075*np.minimum(t*1.6, 1)-.035*np.sin(a)*(t > 0)], 1); w = .0062*(1-.45*t); f.balaye(c, np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]], float)*1., ech=w, tuile=.3, tour=np.linspace(0, 5, 34)*(t < .7)+5*.7*(t >= .7)); e = c[-1]
        f.tourne(e-UP*.006, [(0, 0), (.007, .003), (.009, .01), (.006, .02), (0, .027)][::-1], 12, .2, .45)


def ruban_sceau(L, g):
    """Ruban du recensement plie sur le rayon, le cachet pend au bord."""
    x0 = 2.54; n = 40; s = np.linspace(0, 1, n); X = np.where(s < .45, 2.70-(2.70-x0+.006)*s/.45, x0-.006-.004*np.sin((s-.45)*9)); Z = np.where(s < .45, RAYON[2]+.004+.006*np.sin(s*22)*(s < .4), RAYON[2]+.002-.20*(s-.45)/.55)
    for d, k in ((-.018, 0), (.02, 1)):
        u = np.linspace(-.011, .011, 5); Y = RAYON[1]+d+u[None]+(.012*np.sin(s*5+k))[:, None]; G = np.stack([np.broadcast_to(X[:, None]-.002*k, Y.shape), Y, np.broadcast_to((Z-(.03*k*np.maximum(s-.45, 0)))[:, None], Y.shape)], -1); L('Ruban', 'toile rouge').grille(G, np.stack([np.broadcast_to(s[:, None], Y.shape), np.broadcast_to(u[None]*4, Y.shape)], -1), envers=True); L('Ruban', 'toile rouge').grille(G-[.0012, 0, 0], np.stack([np.broadcast_to(s[:, None], Y.shape), np.broadcast_to(u[None]*4, Y.shape)], -1))
    t = Lot(); t('c', 'c').tourne((0, 0, 0), [(0, 0), (.021, 0), (.0245, .003), (.023, .007), (.017, .0075), (.0155, .005), (0, .0055)][::-1], 30, .2, bosse=lambda P: P*(1+.05*np.sin(3*np.arctan2(P[..., 1:2], P[..., :1]))*[1, 1, 0])); c = t('c', 'c').pose(rot((0, 1, 0), -np.pi/2), (x0-.008, RAYON[1]-.006, RAYON[2]-.115)); L('Cachet', 'cire').plus(c)
    feuillets(L, g, RAYON+[.03, .0, .004], 2, 1.4, (.13, .18))


def chansonnier(L, g):
    """Cahier de chansons de Lysandre, ses feuilles volantes et une corde de luth enroulee."""
    livre(L, g, RAYON+[.0, 0, .017], 1.75, (.15, .2, .032), 'toile bleue'); feuillets(L, g, RAYON+[.005, .01, .035], 2, 1.5, (.12, .17)); a = np.linspace(0, 5*2*np.pi, 150); r = .026+.0012*np.sin(a*.37); L('Corde', 'laiton').balaye(np.stack([RAYON[0]-.01+r*np.cos(a), RAYON[1]+.02+r*np.sin(a), RAYON[2]+.041+.0007*a/6.28+.001*np.sin(a*2.2)], 1), TUBE(.0007), tuile=.1)


def romarin(L, g):
    r = .062; L('Pot', 'terre cuite').tourne(REBORD, [(0, 0), (r*.7, 0), (r*.96, r*1.45), (r*1.06, r*1.47), (r*1.08, r*1.75), (r*.92, r*1.75), (r*.86, r*1.5), (0, r*1.48)][::-1], 32, .4); L('Terreau', 'terre').tourne(REBORD+UP*r*1.5, [(0, 0), (r*.9, 0), (0, .01)][::-1], 14, .2)
    t, F = L('Tiges', 'herbe seche'), L('Aiguilles', 'sauge')
    for k in range(17):
        a, o = g.uniform(0, 2*np.pi), g.uniform(.02, .11); h = g.uniform(.13, .25); u = np.linspace(0, 1, 9)[:, None]; b = REBORD+[.02*np.cos(a), .02*np.sin(a), r*1.5]; ch = b+u*UP*h+u**1.7*np.array([np.cos(a), np.sin(a), 0])*o+.004*np.sin(u*7+k)*np.array([1, .6, 0]); t.balaye(ch, TUBE(.0017), ech=np.linspace(1, .5, 9), tuile=.2); Q = []
        for m in range(70):
            w = g.uniform(.16, 1); c = np.array([np.interp(w, u[:, 0], ch[:, i]) for i in range(3)]); f = m*2.4; d = np.array([np.cos(f), np.sin(f), g.uniform(.5, 1.1)]); d /= np.linalg.norm(d); l = g.uniform(.013, .022)*(1.1-.4*w); s = np.cross(d, UP); s *= .0013/np.linalg.norm(s); Q.append([c-s*.6, c+s*.6, c+d*l+s*.5, c+d*l-s*.5]); Q.append(Q[-1][::-1])
        i = len(F.q); F.quads(Q, tuile=.1); teinte(F, i, g.random())


def lanterne(L, g): cage(L, L('Lanterne', 'fer'), [], np.array([.94, .34, 0]), np.stack([[.94, .34, 0], [-.34, .94, 0], [0, 0, 1]], 1), REBORD+UP*.361, 0)


COUCHES = dict(maison_a=(couverture_mitee, bougeoir_etain, broderie, ruban_sceau, romarin), maison_b=(courtepointe, coupe_pommes, crochet_forge, chansonnier, lanterne))

if __name__ == '__main__':
    for nom, objets in COUCHES.items():
        F = Lot()
        for f in objets:
            t = Lot(); f(t, np.random.default_rng(len(f.__name__)*17))
            for (n, m), p in t.o.items(): F(f'Objet {f.__name__} {n}', m).plus(p.pose(None, T))
        r = F.ecrit(f'sortie/{nom}.vmsh', 40); json.dump(json.load(open('sortie/maison.json')), open(f'sortie/{nom}.json', 'w')); print(nom, sum(o['triangles'] for o in r), 'triangles')
