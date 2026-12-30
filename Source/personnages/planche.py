"""Contrôle : poses déformées, vues de face et de profil, dessinées en points."""
import numpy as np, sys
from PIL import Image
def vue(V, N, C, w=150, h=300, angle=0, e=150):
    a = np.radians(angle); x = V[:, 0] * np.cos(a) + V[:, 2] * np.sin(a); z = -V[:, 0] * np.sin(a) + V[:, 2] * np.cos(a); px = (w/2 - x * e).astype(int); py = (h - 8 - V[:, 1] * e).astype(int); ok = (px >= 0) & (px < w - 1) & (py >= 0) & (py < h - 1); o = np.argsort(z)
    o = o[ok[o]]; im = np.full((h, w, 3), 40, np.uint8); im[h - 8] = 90; c = (C * (0.45 + .55 * np.clip(N, 0, 1))[:, None] * 255).astype(np.uint8)
    for dx in (0, 1):
        for dy in (0, 1): im[py[o] + dy, px[o] + dx] = c[o]
    return im
def planche(p, clips, sortie, t=(0, .25, .5, .75), angles=(0, 90)):
    L = []
    for nom, c in clips.items():
        P, Q = p.fk(c['L'], c['h']); r = []
        for f in t:
            i = int(f * (len(c['h']) - 1)); V = p.peau(P[i], Q[i])
            for a in angles: r.append(vue(V, np.full(len(V), .8) + V[:, 1] * 0, np.full((len(V), 3), .75) * (0.4 + .6 * ((V[:, [2]] - V[:, 2].min()) / np.ptp(V[:, 2]))), angle=a))
        L.append(np.concatenate(r, 1))
    Image.fromarray(np.concatenate(L, 0)).save(sortie, quality=80)
