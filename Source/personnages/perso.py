"""Un personnage en repère Unity : squelette sans échelle, maillage soudé par matière, clips posés au sol, reciblage d'un squelette à l'autre."""
import numpy as np, glb
from glb import qmul, qinv, qrot, qmat, unite
def P3(p): return np.stack([p[..., 2], p[..., 1], p[..., 0]], -1)
def Q4(q): return np.stack([-q[..., 2], -q[..., 1], -q[..., 0], q[..., 3]], -1)
def arc(a, b):
    a = a / np.linalg.norm(a); b = b / np.linalg.norm(b); return unite(np.append(np.cross(a, b), 1 + a @ b))
CLES = ['jawOpen', 'eyeBlink_L', 'eyeBlink_R', 'mouthSmile_L', 'mouthSmile_R', 'browInnerUp', 'browDown_L', 'browDown_R', 'mouthPucker', 'mouthFunnel', 'mouthClose']

class Perso:
    def __init__(self, chemin):
        G = self.G = glb.Glb(chemin + '.glb'); self.noms = G.noms; self.parents = G.parents; self.n = len(G.noms)
        self.rp, self.rq = P3(G.repos_t), Q4(G.repos_q); self.k = {n: i for i, n in enumerate(self.noms)}
        self.maille(); self.fils = [[c for c in range(self.n) if self.parents[c] == i] for i in range(self.n)]
        self.lp = np.stack([self.rp[i] if p < 0 else qrot(qinv(self.rq[p]), self.rp[i] - self.rp[p]) for i, p in enumerate(self.parents)])
        bas = self.V[:, 1].min(); self.V[:, 1] -= bas; self.rp[:, 1] -= bas; self.lp[0, 1] -= bas
    def maille(self):
        G = self.G; g = G.g; V, N, U, C, J, W, S, K = [], [], [], [], [], [], [], {}; base = 0; M0 = G.vers[0]; tete = self.k['Head']
        for i, nd in enumerate(g['nodes']):
            if 'mesh' not in nd: continue
            m = g['meshes'][nd['mesh']]; nomscles = m.get('extras', {}).get('targetNames', [])
            for p in m['primitives']:
                a = p['attributes']; v = G.acc(a['POSITION']).astype(float); no = G.acc(a['NORMAL']).astype(float); s = len(v)
                if 'skin' in nd: M = M0; j = np.array(G.skins[nd['skin']])[G.acc(a['JOINTS_0']).astype(int)]; w = G.acc(a['WEIGHTS_0']).astype(float); w = w / (w.sum(1, keepdims=True) if w.sum(1).max() < 1.5 else w.sum(1, keepdims=True))
                else: G.monde({}); t, q, e = G._m(i); M = G.trs(t, unite(q), e); j = np.zeros((s, 4), int); j[:, 0] = tete; w = np.zeros((s, 4)); w[:, 0] = 1
                R = M[:3, :3]; e = np.cbrt(np.linalg.det(R)); V.append(P3(v @ R.T + M[:3, 3])); N.append(P3(no @ R.T / e)); u = G.acc(a['TEXCOORD_0']).astype(float) if 'TEXCOORD_0' in a else np.zeros((s, 2)); u = u.copy(); u[:, 1] = 1 - u[:, 1]; U.append(u)
                mat = g['materials'][p['material']]; pb = mat['pbrMetallicRoughness']; C.append(np.tile(np.array(pb.get('baseColorFactor', [1, 1, 1, 1.])), (s, 1))); J.append(j); W.append(w)
                S.append((p['material'], G.acc(p['indices']).reshape(-1, 3).astype(int)[:, ::-1] + base))
                for nomc, tg in zip(nomscles, p.get('targets', [])):
                    if nomc not in CLES or 'POSITION' not in tg: continue
                    d = P3(G.acc0(tg['POSITION']) @ R.T); dn = P3(G.acc0(tg['NORMAL']) @ R.T / e) if 'NORMAL' in tg else np.zeros_like(d); q = np.where(np.abs(d).max(1) > 2e-5)[0]
                    if len(q): K.setdefault(nomc, []).append((q + base, d[q], dn[q]))
                base += s
        self.V, self.N, self.U, self.C, self.J, self.W = [np.concatenate(x) for x in (V, N, U, C, J, W)]; self.S = S; self.K = {k: [np.concatenate(x) for x in zip(*v)] for k, v in K.items()}
        self.N /= np.maximum(np.linalg.norm(self.N, axis=1, keepdims=True), 1e-9)
    # --- poses : positions et rotations monde, (images, os, 3|4)
    def fk(self, L, h):
        Q = np.empty_like(L); P = np.empty(L.shape[:-1] + (3,))
        for i, p in enumerate(self.parents):
            if p < 0: Q[:, i] = L[:, i]; P[:, i] = h
            else: Q[:, i] = qmul(Q[:, p], L[:, i]); P[:, i] = P[:, p] + qrot(Q[:, p], np.broadcast_to(self.lp[i], h.shape))
        return P, unite(Q)
    def locales(self, Q): return unite(np.stack([Q[:, i] if p < 0 else qmul(qinv(Q[:, p]), Q[:, i]) for i, p in enumerate(self.parents)], 1))
    def peau(self, P, Q, idx=None):
        """Sommets déformés pour une image."""
        idx = slice(None) if idx is None else idx; V, J, W = self.V[idx], self.J[idx], self.W[idx]; r = 0; d = qmul(Q, qinv(self.rq))
        for c in range(4): j = J[:, c]; r = r + W[:, c:c+1] * (P[j] + qrot(d[j], V - self.rp[j]))
        return r
    def pieds(self):
        if not hasattr(self, '_pieds'): self._pieds = np.where(self.V[:, 1] < .12)[0][::7]
        return self._pieds
    def clip(self, nom, marche=False):
        P, Q, d = self.G.clip(nom); P, Q = P3(P), Q4(Q); h = P[:, 0].copy()
        if np.linalg.norm(h - self.rp[0], axis=1).mean() > .5: h = self.rp[0] + (h - h[0])
        return self.pose(Q, h, d, marche)
    def pose(self, Q, h, d, marche):
        L = self.locales(Q); t = np.linspace(0, 1, len(h))[:, None]; h = h.copy(); avance = 0.
        if marche: h[:, [0, 2]] -= (h[-1] - h[0])[[0, 2]] * t; h[:, [0, 2]] += self.rp[0, [0, 2]] - h[:, [0, 2]].mean(0)
        else: h[:, [0, 2]] += self.rp[0, [0, 2]] - h[:, [0, 2]].mean(0)
        P, Q = self.fk(L, h); I = self.pieds(); Y = [self.peau(P[i], Q[i], I) for i in range(len(h))]; bas = np.array([y[:, 1].min() for y in Y]); n = len(bas); r = 3
        lisse = np.array([np.median(np.take(bas, range(i - r, i + r + 1), mode='wrap')) for i in range(n)]); lisse = np.array([np.mean(np.take(lisse, range(i - r, i + r + 1), mode='wrap')) for i in range(n)]); h[:, 1] -= lisse
        if marche:
            dt = d / (n - 1); v = []
            for i in range(n - 1):
                y = Y[i][:, 1]; c = np.where(y < y.min() + .012)[0]; v.append(-(Y[i + 1][c, 2] - Y[i][c, 2]).mean() / dt)
            avance = float(np.median(v))
        return dict(L=L, h=h, d=d, avance=avance, bas=(float(bas.min()), float(bas.max())))
    def recible(self, src, nom, marche=False, garde=()):
        """Clip d'un autre personnage : écart à sa pose de repos, reporté sur celle-ci après avoir aligné les membres."""
        P, Q, d = src.G.clip(nom); P, Q = P3(P), Q4(Q); h0 = P[:, 0]; n = len(h0); R = np.empty((n, self.n, 4)); A = []
        for i, nm in enumerate(self.noms):
            s = src.k.get(nm); p = self.parents[i]
            if s is None: R[:, i] = qmul(R[:, p], qmul(qinv(self.rq[p]), self.rq[i])[None]); A.append(A[p]); continue
            a = A[p] if p >= 0 else np.array([0, 0, 0, 1.])
            if any(x in nm for x in ('Arm', 'Shoulder', 'UpLeg', 'Leg')):
                f = [c for c in self.fils[i] if self.noms[c] in src.k]
                if f: a = arc(self.rp[f[0]] - self.rp[i], src.rp[src.k[self.noms[f[0]]]] - src.rp[s])
            A.append(a); R[:, i] = qmul(qmul(Q[:, s], qinv(src.rq[s])[None]), qmul(a, self.rq[i])[None])
        h = self.rp[0] + (h0 - (src.rp[0] if np.linalg.norm(h0 - src.rp[0], axis=1).mean() < .5 else h0[0])) * (self.rp[0, 1] / src.rp[0, 1]); return self.pose(unite(R), h, d, marche)
