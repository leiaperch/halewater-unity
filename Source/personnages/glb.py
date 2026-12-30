"""Lecture d'un personnage .glb : squelette, maillages et clips ramenés au repère Unity (mètres, face vers +Z, sans échelle dans les os)."""
import json, struct, numpy as np
from pathlib import Path
MODELES = Path(__file__).resolve().parents[3] / 'demo/assets'
TYPES = {5120: 'i1', 5121: 'u1', 5122: '<i2', 5123: '<u2', 5125: '<u4', 5126: '<f4'}
TAILLE = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4, 'MAT4': 16}

def qmul(a, b):
    ax, ay, az, aw = np.moveaxis(a, -1, 0); bx, by, bz, bw = np.moveaxis(b, -1, 0)
    return np.stack([aw*bx+ax*bw+ay*bz-az*by, aw*by-ax*bz+ay*bw+az*bx, aw*bz+ax*by-ay*bx+az*bw, aw*bw-ax*bx-ay*by-az*bz], -1)
def qinv(q): return q * np.array([-1, -1, -1, 1.])
def qrot(q, v):
    u = q[..., :3]; t = 2 * np.cross(u, v); return v + q[..., 3:] * t + np.cross(u, t)
def qmat(q):
    e = np.eye(3); return np.stack([qrot(q, np.broadcast_to(e[i], q.shape[:-1] + (3,))) for i in range(3)], -1)
def unite(q): return q / np.linalg.norm(q, axis=-1, keepdims=True)
def slerp(a, b, t):
    d = (a * b).sum(-1, keepdims=True); b = np.where(d < 0, -b, b); d = np.clip(np.abs(d), 0, 1); o = np.arccos(d); s = np.sin(o)
    return unite(np.where(s < 1e-4, a + (b - a) * t, (np.sin((1-t)*o) * a + np.sin(t*o) * b) / np.maximum(s, 1e-9)))

class Glb:
    def __init__(self, chemin):
        b = open(MODELES / chemin, 'rb').read(); L = struct.unpack('<I', b[12:16])[0]
        self.g = json.loads(b[20:20+L]); self.B = b[28+L:]; g = self.g; self.noeuds = g['nodes']
        self.parent = {c: i for i, k in enumerate(self.noeuds) for c in k.get('children', [])}
        sk = max(g['skins'], key=lambda s: len(s['joints'])); J = set(sk['joints']); ibm = dict(zip(sk['joints'], self.acc(sk['inverseBindMatrices']).reshape(-1, 4, 4).transpose(0, 2, 1).astype(float)))
        self.ordre = []
        def descend(i):
            if i in J: self.ordre.append(i)
            for c in self.noeuds[i].get('children', []): descend(c)
        for r in g['scenes'][0]['nodes']: descend(r)
        self.rang = {n: k for k, n in enumerate(self.ordre)}; self.skins = [[self.rang[j] for j in s['joints']] for s in g['skins']]
        self.noms = [self.noeuds[i]['name'].replace('mixamorig:', '') for i in self.ordre]
        self.parents = []
        for i in self.ordre:
            p = self.parent.get(i)
            while p is not None and p not in self.rang: p = self.parent.get(p)
            self.parents.append(-1 if p is None else self.rang[p])
        self.repos_t, self.repos_q, s = self.monde({})
        # Le maillage est ramené en mètres dans la pose de liaison, celle que donnent les matrices du skin.
        M = np.stack([np.linalg.inv(ibm[i]) for i in self.ordre]); r = M[:, :3, :3]; e = np.cbrt(np.linalg.det(r))[:, None, None]; self.lie_t = M[:, :3, 3]; self.lie_r = r / e
        self.vers = [self.trs(self.repos_t[k], self.repos_q[k], s[k]) @ ibm[i] for k, i in enumerate(self.ordre)]
        ec = max(np.abs(self.vers[k] - self.vers[0]).max() for k in range(len(self.ordre))); self.ecart = ec
    @staticmethod
    def trs(t, q, s): M = np.eye(4); M[:3, :3] = qmat(q) * s; M[:3, 3] = t; return M
    def acc(self, i):
        a = self.g['accessors'][i]; v = self.g['bufferViews'][a['bufferView']]; N = TAILLE[a['type']]
        q = np.frombuffer(self.B, TYPES[a['componentType']], a['count']*N, v.get('byteOffset', 0) + a.get('byteOffset', 0)).reshape(-1, N)
        if 'sparse' in a:
            q = q.copy(); sp = a['sparse']; raise SystemExit('sparse')
        return q
    def acc0(self, i):
        a = self.g['accessors'][i]
        if 'bufferView' in a and 'sparse' not in a: return self.acc(i).astype(float)
        N = TAILLE[a['type']]; q = np.zeros((a['count'], N)) if 'bufferView' not in a else None
        if q is None: b = dict(a); sp = b.pop('sparse'); self.g['accessors'][i] = b; q = self.acc(i).astype(float).copy(); self.g['accessors'][i] = a
        sp = a['sparse']; v = self.g['bufferViews']; I = sp['indices']; W = sp['values']
        idx = np.frombuffer(self.B, TYPES[I['componentType']], sp['count'], v[I['bufferView']].get('byteOffset', 0) + I.get('byteOffset', 0))
        val = np.frombuffer(self.B, '<f4', sp['count']*N, v[W['bufferView']].get('byteOffset', 0) + W.get('byteOffset', 0)).reshape(-1, N); q[idx] = val; return q
    def local(self, i):
        k = self.noeuds[i]; return np.array(k.get('translation', [0, 0, 0.])), np.array(k.get('rotation', [0, 0, 0, 1.])), float(np.mean(k.get('scale', [1.])))
    def monde(self, pose):
        """pose : {noeud: (t, q)} ; rend position, rotation et échelle monde (repère glTF) de chaque os."""
        fait = {}
        def m(i):
            if i in fait: return fait[i]
            t, q, s = self.local(i); 
            if i in pose: t2, q2 = pose[i]; t = t if t2 is None else t2; q = q if q2 is None else q2
            if i in self.parent: T, Q, S = m(self.parent[i]); r = (T + qrot(Q, S * t), qmul(Q, q), S * s)
            else: r = (t, q, s)
            fait[i] = r; return r
        R = [m(i) for i in self.ordre]; self.tous = fait; self._m = m
        return np.stack([r[0] for r in R], -2), np.stack([unite(r[1]) for r in R], -2), np.array([r[2] for r in R])
    def clips(self): return {a['name']: a for a in self.g['animations']}
    def clip(self, nom, ips=20):
        """Positions et rotations monde (glTF) échantillonnées, et la durée."""
        a = self.clips()[nom]; duree = max(self.g['accessors'][s['input']]['max'][0] for s in a['samplers']); n = max(2, round(duree * ips) + 1); T = np.linspace(0, duree, n); pose = {}
        for c in a['channels']:
            i, ch = c['target']['node'], c['target']['path']
            if ch == 'scale' or (ch == 'translation' and not self.noeuds[i]['name'].endswith('Hips')): continue
            s = a['samplers'][c['sampler']]; x = self.acc(s['input'])[:, 0]; y = self.acc(s['output']).astype(float); k = np.clip(np.searchsorted(x, T) - 1, 0, max(len(x) - 2, 0)); k2 = np.minimum(k + 1, len(x) - 1); f = np.clip((T - x[k]) / np.maximum(x[k2] - x[k], 1e-6), 0, 1)[:, None]
            t, q = pose.get(i, (None, None))
            if ch == 'rotation': q = slerp(unite(y[k]), unite(y[k2]), f)
            else: t = y[k] * (1 - f) + y[k2] * f
            pose[i] = (t, q)
        P, Q, _ = self.monde(pose); L = np.broadcast_shapes(P.shape, (n, len(self.ordre), 3)); return np.broadcast_to(P, L).copy(), np.broadcast_to(Q, (n, len(self.ordre), 4)).copy(), duree
