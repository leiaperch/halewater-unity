"""Buffet d'eau des thermes : niche de mosaique a ecailles, trois becs de bronze, auge cannelee et goulotte qui remplit le bassin."""
import numpy as np
from forme import Piece, UP, bruit, lisse
from bati import pose, teinte
from maconnerie import claveaux
from auberge import chandelle, vaisselle
from objets import ROND

NIV, R, NAIS, BAS = .86, .95, 1.98, .42   # niveau de l'eau de l'auge, demi-largeur de la niche, naissance de l'arc, dessous de l'auge


def cintre(m, n=48):
    """Plein cintre de la niche."""
    a = np.linspace(np.pi, 0, n+1); return np.stack([m+R*np.cos(a), NAIS+R*np.sin(a)], 1)


def mosaique(L, g, C, m):
    """Grandes ecailles bleues ourlees de clair, bordure claire et brique, tesselles manquantes par endroits."""
    pas, r = .0235, .27; x, z = np.meshgrid(np.arange(-R+pas/2, R, pas), np.arange(NIV-.06, NAIS+R, pas), indexing='ij'); bord = np.where(z > NAIS, R-np.hypot(x, z-NAIS), R-np.abs(x)); use = bruit(np.stack([x, z, 0*x], -1)*3.1, 1., 9); k = (bord > .010) & (g.random(x.shape) > .006+.05*lisse(.45, .9, use)); x, z, bord = x[k], z[k], bord[k]
    i = np.floor((z-NIV)/(r/2)); d = np.full(x.shape, .99)
    for n in (i, i-1): q = np.hypot(x-(np.round(x/(2*r)-.5*(n % 2))+.5*(n % 2))*2*r, z-NIV-n*r/2)/r; d = np.where(q < 1, q, d)
    c = np.where(bord < .045, 0, np.where(bord < .095, 2, np.where(bord < .12, 0, np.where(d > .86, 0, 1)))); fonce = np.where(d > .55, .2, .75); a = g.normal(0, .05, len(x)); e = pas/2-.0016+g.normal(0, .0007, len(x)); h = .052+g.normal(0, .0007, (len(x), 4))
    Q = np.stack([C.P(m+x+e*(np.cos(a)*s-np.sin(a)*t), z+e*(np.sin(a)*s+np.cos(a)*t), h[:, l]) for l, (s, t) in enumerate(((-1, -1), (1, -1), (1, 1), (-1, 1)))], 1)
    for l, nom in enumerate(('tesselle claire', 'tesselle bleue', 'tesselle brique')): p = L('Niche Mosaique', nom); w = c == l; o = len(p.c); p.quads(Q[w], tuile=.5); p.c[o][..., 1] = np.clip((fonce[w] if l == 1 else .5)+g.normal(0, .16, w.sum()), 0, 1)[:, None]
    A = cintre(m, 32); t = np.linspace(0, 1, 6)[None]; Z = NIV-.08+(A[:, 1:]-NIV+.08)*t; U = np.repeat(A[:, :1], 6, 1); L('Niche Fond', 'mortier').grille(C.P(U, Z, .049), np.stack([U, Z], -1))


def bec(L, g, C, u):
    """Rosace repoussee a douze petales et tuyau de bronze recourbe."""
    M = np.stack([C.U, UP, -C.I], 1); q = Piece(); f = lambda P: P*np.concatenate([np.repeat((1+.045*np.cos(12*np.arctan2(P[..., 1], P[..., 0]))*lisse(.03, .085, np.hypot(P[..., 0], P[..., 1])))[..., None], 2, -1), np.ones((*P.shape[:2], 1))], -1)
    q.tourne((0, 0, 0), [(.092, 0), (.094, .010), (.080, .017), (.060, .012), (.048, .016), (.044, .032), (.030, .040), (0, .042)], 48, .5, bosse=f); b = L('Becs', 'bronze'); b.plus(q.pose(M, C.P(u, 1.47, .055)))
    s = np.linspace(0, 1, 13); ch = C.P(u+0*s, 1.47+.028*np.sin(s*2.2)-.085*s**3, .08+.20*s); b.balaye(ch, ROND, np.r_[.030, .029, np.full(8, .025), .027, .031, .033], .3); l = ch[-1]; t = ch[-1]-ch[-2]; t /= np.linalg.norm(t); b.balaye([l-t*.010, l+t*.004], ROND*.036, tuile=.3)
    return u, 1.47+.028*np.sin(2.2)-.085, .285


def filet(L, C, u, z0, d0, z1, d1, r0, r1, plat=1.):
    """Eau qui tombe : v compte la longueur, pour que le shader la fasse descendre."""
    t = np.linspace(0, 1, 15); z = z0+(z1-z0)*t**1.7; d = d0+(d1-d0)*t; ch = C.P(u+0*t, z, d); a = np.linspace(0, 2*np.pi, 11); r = r0+(r1-r0)*t**.6; l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(ch, axis=0), axis=1))]
    G = ch[:, None]+(np.cos(a)[None]*r[:, None]*plat)[..., None]*C.U-(np.sin(a)[None]*r[:, None])[..., None]*C.I; uv = np.stack(np.broadcast_arrays(a[None]*.05*plat, l[:, None]), -1); L('Filets', 'filet').grille(G, uv)


def auge(L, g, C, m):
    """Cuve de pierre a cannelures en S, bord mouluré, pieds et goulotte."""
    p = L('Auge', 'pierre fontaine'); l, f = 1.12, .50
    for s in (-1, 1): pose(p, C, m+s*(l-.05), .66, .27, (.10, .46, .48), g, .012, 0, tuile=1.2); pose(p, C, m+s*(l-.30), .215, .26, (.26, .36, .43), g, .02, 0, tuile=1.2)
    pose(p, C, m, .47, .27, (2*l-.2, .44, .10), g, .01, 0, tuile=1.2); pose(p, C, m, .66, .455, (2*l-.2, .07, .44), g, .006, 0, tuile=1.2); pose(p, C, m, .66, .055, (2*l-.2, .05, .44), g, .006, 0, tuile=1.2)
    u, z = np.linspace(-l+.13, l-.13, 220), np.linspace(.50, .82, 14); U, Z = np.meshgrid(u, z, indexing='ij'); t = (Z-.66)/.16; k = np.abs(np.sin(np.pi*(U*10.5+np.sign(U)*.36*np.sin(t*np.pi/2)))); b = np.clip(np.minimum((l-.13-np.abs(U))/.02, (1-np.abs(t))/.10), 0, 1)
    c = np.ones((*U.shape, 3)); c[..., 1] = .35+.5*k; c[..., 2] = .35*(1-k)*b; p.grille(C.P(m+U, Z, .492+.018*b*(1-(1-k)**2)), np.stack([U, Z], -1)/1.2, c=c)
    # Bord mouluré, ouvert au milieu pour la goulotte
    for a, b in ((-l-.03, -.17), (.17, l+.03)):
        w, x0 = b-a, m+(a+b)/2; pose(p, C, x0, .895, .47, (w, .13, .07), g, .018, 0, tuile=1.2)
    for s in (-1, 1): pose(p, C, m+s*(l-.02), .895, .24, (.12, .42, .07), g, .018, 0, tuile=1.2)
    pose(p, C, m, .90, .055, (2*l-.16, .05, .06), g, .01, 0, tuile=1.2)
    # Goulotte jusqu'au-dessus du bassin, sur une console
    pose(p, C, m, .785, .72, (.34, .60, .07), g, .014, 0, tuile=1.); [pose(p, C, m+s*.145, .84, .715, (.055, .59, .09), g, .012, 0, tuile=1.) for s in (-1, 1)]
    pose(p, C, m, .66, .60, (.22, .26, .18), g, .03, 0, tuile=1.); pose(p, C, m, .31, .57, (.26, .18, .54), g, .02, 0, tuile=1.)
    e = L('Auge Eau', 'eau seau'); x, y = np.meshgrid(np.linspace(-l+.09, l-.09, 13), np.linspace(.07, .43, 5), indexing='ij'); e.grille(C.P(m+x, NIV+0*x, y), np.stack([x, y], -1), envers=True); x, y = np.meshgrid(np.linspace(-.12, .12, 3), np.linspace(.42, 1.0, 5), indexing='ij'); e.grille(C.P(m+x, .843-.012*(y-.42), y), np.stack([x, y], -1), envers=True)


def applique(L, feux, C, u, s):
    """Bras de bronze, coupelle et chandelle."""
    b = L('Appliques', 'bronze'); M = np.stack([C.U, UP, -C.I], 1); b.plus(Piece().tourne((0, 0, 0), [(.055, 0), (.055, .008), (.03, .016), (0, .018)], 24, .4).pose(M, C.P(u, 1.62, .035)))
    t = np.linspace(0, 1, 12); b.balaye(C.P(u+0*t, 1.62-.07*np.sin(t*np.pi)+.05*t, .045+.15*t), ROND*.009, tuile=.3); c = C.P(u, 1.675, .195); b.tourne(c, [(0, -.012), (.012, -.010), (.02, 0), (.052, .006), (.060, .018), (.056, .019), (.048, .010), (0, .008)], 28, .4); h = .13+.03*(s % 2); chandelle(L, c+UP*.009, h, .019, s); feux.append(dict(p=[*(c+UP*(h+.035))], f=.15, r=.05, flamme=1))


def fontaine(L, g, feux, S, banc, linge):
    C, m = S.C['nord'], S.w['nord']/2; mosaique(L, g, C, m); claveaux(L('Niche Arc', 'pierre fontaine'), C.Pi, m-R, m+R, NAIS, .0, .25, .15, s=4, trace=cintre(m, 96)); auge(L, g, C, m)
    pose(L('Niche Arc', 'pierre fontaine'), C, m, NAIS+R+.15, .10, (.24, .26, .40), g, .02, 0, tuile=1.2); y1 = float(C.o[1])
    for k, u in enumerate((-.55, 0, .55)): x, z, d = bec(L, g, C, m+u); filet(L, C, x, z-.012, d, NIV-.01, d+.05, .017, .012)
    filet(L, C, m, .845, 1.005, -.10, 1.10, .020, .015, 5.4)
    for u, s in ((-1.75, 2), (1.75, 5)): applique(L, feux, C, m+u, s)
    x0 = float(C.P(m, 0, 0)[0])
    for s in (-1, 1): banc(L, g, x0+s*2.28, y1-.27, 1.15)
    linge(L, g, (x0-2.52, y1-.27, .492), 4, .05); linge(L, g, (x0-2.08, y1-.25, .492), 2, -.1, 'toile bleue'); vaisselle(L, (x0+2.05, y1-.24, .492), 'cruche', 11); vaisselle(L, (x0+2.26, y1-.3, .492), 'bol', 6); vaisselle(L, (x0+2.62, y1-.22, .492), 'cruche', 13)
    # Pierre mouillee : mousse au pied et sous la goulotte, usure claire sur les bords que les mains touchent
    for nom in ('Auge', 'Niche Arc'):
        for (n, _), p in L.o.items():
            if n != nom: continue
            for q, c in zip(p.q, p.c):
                u, z = q[..., 0]-x0, q[..., 2]; eau = np.exp(-(np.minimum(abs(u), np.minimum(abs(u-.55), abs(u+.55)))/.22)**2); c[..., 2] = np.clip(.62*lisse(.55, .05, z)+.38*eau*lisse(1.3, .8, z)+.30*lisse(.9, .55, z), 0, .8); c[..., 1] = np.clip(c[..., 1]*.7+.35*lisse(.88, .93, z)*(nom == 'Auge'), 0, 1)
    return [(x0+u, y1-.3, .92, 3) for u in (-.55, .55)]
