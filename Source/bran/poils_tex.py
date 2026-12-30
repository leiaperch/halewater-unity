"""Planche des meches : huit tuiles de brins. R opacite, G nuance du brin, B profondeur, A inutilise. 0-3 cheveux, 4-6 barbe drue, 7 brins isoles."""
import numpy as np
from PIL import Image
g = np.random.default_rng(4); L, H, S = 256, 1024, 2; O = np.zeros((H, L*8, 3), np.float32)
for t in range(8):
    w = L*S; a, nu, pr = np.zeros((H, w), np.float32), np.zeros((H, w), np.float32)+.5, np.zeros((H, w), np.float32); v = np.arange(H)/H; X = np.arange(w)[None]
    n = [46, 40, 34, 26, 40, 32, 24, 7][t]; dur = t >= 4 and t < 7
    for k in range(n):
        x0 = g.uniform(.07, .93); x0 = .5+(x0-.5)*(1 if t < 7 else .8); fin = g.uniform(.62, 1.) if t < 7 else g.uniform(.5, .98); deb = g.uniform(0, .02); con = (.5-x0)*g.uniform(.1, .75)*v**1.6; f1, f2 = g.uniform(.6, 1.6), g.uniform(2, 4.5); o = (.030 if not dur else .040)*np.sin(6.28*(f1*v+g.random()))*v+(.006 if not dur else .020)*np.sin(6.28*(f2*v+g.random()))*v
        c = np.clip(x0+con+o, .02, .98)*w; r = (g.uniform(2.6, 4.4) if not dur else g.uniform(3.6, 5.6))*S/2*np.clip((fin-v)/.35, 0, 1)**.6*(v >= deb); e = np.clip(r[:, None]-np.abs(X-c[:, None])+.5, 0, 1); z = g.random(); ni = z; q = e > 0
        devant = q & (z >= pr); nu = np.where(devant, ni*.75+.25*g.random(), nu); pr = np.where(devant, z, pr); a = np.maximum(a, e)
    A = lambda M: M.reshape(H, L, S).mean(-1); O[:, t*L:(t+1)*L] = np.stack([A(a), A(nu), A(pr)], -1)
Image.fromarray((np.clip(O[::-1], 0, 1)*255).astype('u1')).save('sortie/meches.png'); print([round(float((O[:, i*L:(i+1)*L, 0]).mean()), 2) for i in range(8)])
