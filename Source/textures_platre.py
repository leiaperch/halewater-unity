"""textures_platre.py : enduit a la chaux taloche, raccordable, carreau de 1,8 m. Usage : python Source/textures_platre.py Assets/_Project/Art/Textures"""
import sys
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
from textures import N, X, Y, ecrit, flou, monte, nuage

g = np.random.default_rng(907); L = 1.8


def passes(n, portee, larg):
    """Coups de taloche en arcs : chaque passe laisse un plan legerement incline et une arete fine sur son bord."""
    h = np.zeros((N, N)); bord = np.zeros((N, N))
    for _ in range(n):
        cx, cy, r, a0 = *g.random(2), g.uniform(.25, .6), g.uniform(0, 6.283); ox, oy = cx-r*np.cos(a0), cy-r*np.sin(a0); m = int(portee*N)
        j, i = np.meshgrid(np.arange(-m, m)+int(cx*N), np.arange(-m, m)+int(cy*N)); x, y = j/N, i/N; d = np.hypot(x-ox, y-oy)-r; t = ((np.arctan2(y-oy, x-ox)-a0+np.pi) % (2*np.pi)-np.pi)*r
        k = monte(portee*.98, portee*.55, np.abs(t))*monte(larg*1.02, larg*.94, np.abs(d)); f = g.uniform(.35, 1)
        h[i % N, j % N] += k*f*(.5*d/larg+.18*np.sin(d*N*.22+g.uniform(0, 6)))*.5; bord[i % N, j % N] = np.maximum(bord[i % N, j % N]*(1-k), f*np.exp(-((np.abs(d)-larg*.97)*N/2.2)**2)*monte(portee*.95, portee*.4, np.abs(t)))
    return h, bord


def fissures(n):
    """Faiencage par plaques : aretes de Voronoi deformees, presentes par endroits seulement."""
    p = g.random((n, 2)); q = np.concatenate([p+[i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); dx, dy = .012*flou(6)+.0025*flou(45), .012*flou(6)+.0025*flou(45); d, _ = cKDTree(q).query(np.stack([X+dx, Y+dy], -1).reshape(-1, 2), 2, workers=2); return (d[:, 1]-d[:, 0]).reshape(N, N)


if __name__ == '__main__':
    onde = flou(3.5, .5); h1, b1 = passes(150, .15, .05); grain = flou(330, .45); sable = monte(1.9, 2.8, flou(210, .3)); tr = monte(2.35, 2.75, flou(120, .35))*monte(-.2, 1, nuage(5)); v = fissures(26); ou = monte(.35, 1.1, nuage(2.5)); f = np.exp(-(v*N/2.3)**2)*ou; age = nuage(2.2); poud = nuage(9)
    c = np.ones((N, N, 3))*[.60, .54, .44]; c *= (1+.045*age+.035*poud+.02*grain+.05*h1)[..., None]; c *= (1-.07*monte(.2, 2, nuage(4)))[..., None]*[1, .985, .95]; c *= (1-.42*f-.30*tr-.05*b1+.07*sable)[..., None]
    h = .0016*onde+.0011*h1+.00035*b1+.00010*grain+.00022*sable-.0009*f-.0011*tr
    ecrit('platre', sys.argv[1], c, h, L, np.clip(1-.35*f-.45*tr, 0, 1), np.clip(.90+.03*poud-.05*h1, .7, 1), .53)
