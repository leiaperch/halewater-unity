"""Bois de chauffage : bout scie (coeur au centre de l'image), face fendue et ecorce. Fibre selon la hauteur de l'image ; fendu et ecorce sont raccordables."""
import numpy as np
from pathlib import Path
from PIL import Image
D = Path(__file__).resolve().parent.parent/'Assets/_Project/Art/Textures'; N = 1024
FY, FX = np.meshgrid(np.fft.fftfreq(N)*N, np.fft.rfftfreq(N)*N, indexing='ij')


def spectre(f0, large, etire, s):
    """Bruit raccordable de frequence f0 ; etire : allongement selon la hauteur."""
    g = np.random.default_rng(s); f = np.hypot(FX, FY*etire)+1e-6
    b = np.fft.irfft2(np.fft.rfft2(g.standard_normal((N, N)))*np.exp(-(np.log(f/f0)/large)**2), s=(N, N)); return (b-b.mean())/b.std()


def ecrit(nom, coul, h, rug, force):
    d = D/nom; d.mkdir(exist_ok=True); gy, gx = np.gradient(h); n = np.stack([-gx*force, gy*force, np.ones_like(h)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    ao = np.clip(1+(h-h.mean())/h.std()*.13, .3, 1)
    for suf, im in (('diff', coul), ('nor_gl', n*.5+.5), ('arm', np.stack([ao, rug, 0*h], -1))): Image.fromarray((np.clip(im, 0, 1)*255+.5).astype(np.uint8)).save(d/f'{nom}_{suf}_2k.jpg', quality=92)


def melange(a, b, t): return np.array(a)+(np.array(b)-np.array(a))*np.clip(t, 0, 1)[..., None]


# Bout scie : cernes resserres vers l'ecorce, aubier clair, fentes de sechage rayonnantes, traits de scie
y, x = np.mgrid[0:N, 0:N]/(N/2)-1; r = np.hypot(x, y); a = np.arctan2(y, x); gros = spectre(3, .5, 1, 1); fin = spectre(160, .6, 1, 2)
R = r*(1+.035*np.sin(a*2+.7)+.02*np.sin(a*5+1.3))+gros*.011; c = (np.maximum(R, 0)**.85*21+spectre(9, .5, 1, 3)*.06) % 1; cerne = np.exp(-((1-c)/.22)**1.4)
g = np.random.default_rng(5); fente = np.zeros((N, N))
for k in range(17):
    a0, l, e = g.uniform(-np.pi, np.pi), g.uniform(.25, .95), g.uniform(.006, .017); bord = k % 3 > 0; da = np.angle(np.exp(1j*(a-a0-gros*.05-.06*np.sin(r*7+k))))*r
    prof = np.clip((r-(1-l))/l, 0, 1) if bord else np.clip(1-r/l, 0, 1); fente = np.maximum(fente, np.exp(-(da/(e*prof+1e-4))**2)*(prof > .02))
scie = spectre(60, .35, .06, 7); h = -.35*cerne-2.6*fente+.09*scie+.06*fin
coul = melange((.60, .43, .27), (.74, .60, .42), (r-.45)*2.5+gros*.12); coul = coul*(1-.36*cerne[..., None])*(1+.05*fin+.05*scie)[..., None]; coul = melange((0, 0, 0), (1, 1, 1), 1-.82*fente)*coul; coul *= (1-.35*np.clip((r-.9)*9, 0, 1))[..., None]
ecrit('bois_bout', coul, h, .8+.05*fin, 5.)
# Face fendue : fibres longues et arrachees
f1, f2, f3 = spectre(70, .5, 22, 11), spectre(18, .5, 14, 12), spectre(5, .5, 5, 13); h = .5*f1+.8*f2+.5*f3
ecrit('bois_fendu', melange((.50, .34, .20), (.76, .60, .41), .5+.17*f1+.14*f2+.12*f3), h, .82+.04*f1, 2.2)
# Ecorce : plaques allongees separees par des crevasses
from scipy.spatial import cKDTree
g = np.random.default_rng(31); K = 260; P = g.random((K, 2)); E = np.array([1., .3])   # cellules trois fois plus hautes que larges, raccordees par copies voisines
P = np.concatenate([(P+[i, j])*E for i in (-1, 0, 1) for j in (-1, 0, 1)]); y, x = np.mgrid[0:N, 0:N]/N; b = spectre(75, .6, 1.6, 23); t = spectre(6, .5, 1, 24); f = spectre(45, .6, 9, 25)
Q = np.stack([x+.010*spectre(14, .5, 2, 26)+.004*spectre(50, .5, 1, 27), y+.02*spectre(9, .5, 1, 28)], -1)*E; d, _ = cKDTree(P).query(Q.reshape(-1, 2), 2); cre = np.exp(-(((d[:, 1]-d[:, 0]).reshape(N, N)/.0085)**1.3))
h = -1.9*cre+.16*b+.22*f+.2*t; ecrit('ecorce', melange((.09, .068, .05), (.42, .345, .27), 1-cre+.08*b+.11*f+.12*t-.1), h, .93+.02*b, 4.)
