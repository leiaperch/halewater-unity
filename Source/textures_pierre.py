"""textures_pierre.py : calcaire taille au ciseau, raccordable, carreau de 1,6 m. Usage : python Source/textures_pierre.py Assets/_Project/Art/Textures"""
import sys
import numpy as np
from textures import N, X, Y, ecrit, flou, monte, nuage

L = 1.6; g = np.random.default_rng(1212)


def tailles(n, long, larg):
    """Coups de ciseau courts, presque paralleles, plus ou moins appuyes : sillons creux a bords doux, en metres."""
    h = np.zeros((N, N)); m = int(long*1.3/L*N/2)
    j0, i0 = np.meshgrid(np.arange(-m, m), np.arange(-m, m)); x, y = j0*L/N, i0*L/N
    for _ in range(n):
        a = 1.02+g.normal(0, .13); u, v = x*np.cos(a)+y*np.sin(a), -x*np.sin(a)+y*np.cos(a); v = v+g.uniform(-3, 3)*u*u
        k = monte(long*.5, long*.22, np.abs(u))*np.exp(-(v/larg)**2)*g.uniform(.3, 1); j, i = j0+g.integers(N), i0+g.integers(N); h[i % N, j % N] = np.maximum(h[i % N, j % N], k)
    return h


if __name__ == '__main__':
    ou = monte(-.5, 1.1, nuage(3)); t = tailles(2600, .062, .0026)*(.25+.75*ou); grain = flou(420, .4); sable = flou(170, .5); bosse = nuage(6)
    trou = monte(2.0, 2.9, flou(150, .4))*monte(-.6, 1., nuage(4)); vide = monte(2.5, 3.0, flou(46, .4)); patine = nuage(2.2); lit = flou(9, .6, (.16, 1)); ocre = monte(.3, 2.2, nuage(4))
    c = np.ones((N, N, 3))*[.50, .445, .35]; c *= (1+.05*patine+.028*lit+.035*grain+.03*sable)[..., None]; c *= 1-ocre[..., None]*[.02, .06, .13]; c *= (1-.13*t-.36*trou-.42*vide)[..., None]
    h = .0011*bosse+.00016*sable+.00008*grain-.0011*t-.0012*trou-.0022*vide
    ecrit('calcaire', sys.argv[1], c, h, L, np.clip(1-.22*t-.45*trou-.55*vide, 0, 1), np.clip(.86+.03*sable-.05*t, .6, 1), .42)
