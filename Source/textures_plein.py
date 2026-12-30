"""Bois massif sans joint : l'interieur des lames de weathered_planks, raccorde en fondu et raccordable en largeur comme en hauteur."""
import numpy as np
from pathlib import Path
from PIL import Image
D = Path(__file__).resolve().parent.parent/'Assets/_Project/Art/Textures'
# La lame 5 porte un eclat clair qui se repeterait : elle est ecartee.
J = [124, 343, 572, 806, 1032, 1262, 1493, 1723, 1947]; MARGE, FONDU = 20, 46


def plein(suf):
    a = np.asarray(Image.open(D/f'weathered_planks/weathered_planks_{suf}_2k.jpg').convert('RGB')).astype(np.float32); moy = a.mean((0, 1)); L = []
    for tour in range(2):
        for k in ([0, 3, 6, 1, 4, 7, 2] if tour == 0 else [2, 0, 7, 3, 1, 6, 4]):
            b = np.roll(a[:, J[k]+MARGE:J[k+1]-MARGE], 830*tour+137*k, 0)
            L.append(b if suf == 'nor_gl' else b-(b.mean((0, 1))-moy)*.85)
    n = sum(b.shape[1]-FONDU for b in L); s, p = np.zeros((a.shape[0], n, 3), np.float32), np.zeros((1, n, 1), np.float32); x = 0
    for b in L:
        w = b.shape[1]; r = np.minimum(np.minimum(np.arange(w)+.5, w-np.arange(w)-.5)/FONDU, 1); r = (r*r*(3-2*r))[None, :, None]; i = (x+np.arange(w)) % n; s[:, i] += b*r; p[:, i] += r; x += w-FONDU
    s /= p
    if suf == 'nor_gl': v = s/127.5-1; v /= np.linalg.norm(v, axis=-1, keepdims=True); s = (v+1)*127.5
    d = D/'bois_plein'; d.mkdir(exist_ok=True); Image.fromarray(np.clip(s+.5, 0, 255).astype(np.uint8)).resize((2048, 2048), Image.LANCZOS).save(d/f'bois_plein_{suf}_2k.jpg', quality=92)


if __name__ == '__main__': [plein(s) for s in ('diff', 'nor_gl', 'arm')]
