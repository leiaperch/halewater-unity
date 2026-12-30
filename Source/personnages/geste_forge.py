"""Bran au travail : marteau et pince tenus, coups portés sur le fer, puis il lève la pièce pour la juger. Repère : pieds au sol, face vers +Z, enclume devant."""
import numpy as np
from perso import qmul, qinv, qrot, unite, arc
from glb import qmat
TABLE, DEVANT, FER = .773, .50, .014          # hauteur de la table de l'enclume, distance du point frappé, épaisseur du fer
COUPS = [round(c*30)/30 for c in (.85, 1.9, 2.95, 4., 5.05)]; DUREE = 8.6
MANCHE, TETE = .29, .07                        # de la prise à la tête, demi-hauteur de la tête
def n1(v): return v / np.linalg.norm(v, axis=-1, keepdims=True)
def de_mat(M):
    q = np.empty(4); t = np.trace(M)
    if t > 0: s = 2*np.sqrt(1+t); q[:] = [(M[2,1]-M[1,2])/s, (M[0,2]-M[2,0])/s, (M[1,0]-M[0,1])/s, s/4]
    else:
        i = int(np.argmax(np.diag(M))); j, k = (i+1) % 3, (i+2) % 3; s = 2*np.sqrt(max(1+M[i,i]-M[j,j]-M[k,k], 1e-9)); q[i] = s/4; q[j] = (M[j,i]+M[i,j])/s; q[k] = (M[k,i]+M[i,k])/s; q[3] = (M[k,j]-M[j,k])/s
    return unite(q)
def axe(a, deg): r = np.radians(deg)/2; return np.append(n1(np.array(a, float))*np.sin(r), np.cos(r))
def adoucit(x): x = np.clip(x, 0, 1); return x*x*(3-2*x)
def cadre(u, w, cote): u = n1(u); w = n1(w-u*(w@u)); return np.stack([u, w, np.cross(u, w)*cote], 1)

def leve(t):
    """Hauteur du marteau, 0 sur le fer et 1 au plus haut."""
    s = .16
    for k, c in enumerate(COUPS):
        a = c-(COUPS[0] if k == 0 else c-COUPS[k-1]); d = t-a; p = c-a
        if 0 <= d < p: x = d/p; reb = .16 if k else .16; return min(x/.035, 1)*(reb*(1-x/.22)+.10*(x/.22)) if x < .10 else (.13+.87*adoucit((x-.08)/.60) if x < .70 else (1-((x-.70)/.30)**2.1))
    d = t-COUPS[-1]
    if 0 <= d: return .16*min(d/.035, 1)+.06*adoucit((d-.3)/.6)-.06*adoucit((d-2.6)/.6)
    return s

def deux_os(P, a, b, c, but, pli):
    """Rotations monde à appliquer aux deux os (a vers b vers c) pour que c atteigne le but, le coude tourné vers pli."""
    A, B, C = P[a], P[b], P[c]; l1, l2 = np.linalg.norm(B-A), np.linalg.norm(C-B); d = but-A; D = min(np.linalg.norm(d), (l1+l2)*.997); u = n1(d); x = (l1*l1-l2*l2+D*D)/(2*D); v = n1(pli-u*(pli@u)); K = A+u*x+v*np.sqrt(max(l1*l1-x*x, 0)); F = A+u*D
    return K, F, arc(B-A, K-A), arc(C-B, F-K)

def geste(p, base, ips=30):
    k = p.k; n = round(DUREE*ips)+1; T = np.linspace(0, DUREE, n); m = len(base['h']); L0 = base['L']; sortie = np.empty((n, p.n, 4)); H = np.empty((n, 3))
    S = np.array([.0, TABLE+FER, DEVANT]); dirp = n1(np.array([.52, -.05, .80])); suite = lambda i: [j for j in range(p.n) if i == j or (p.parents[j] >= 0 and j > i and _desc(p, j, i))]
    P0, Q0 = p.fk(L0, base['h']); pied = {s: P0[0, k[s+'Foot']].copy() for s in ('Left', 'Right')}; pied['Left'] += [-.05, 0, .10]; pied['Right'] += [.05, 0, -.14]; pq = {s: Q0[0, k[s+'Foot']] for s in pied}
    prise = {}
    for s, c in (('Right', 1), ('Left', -1)):
        h = p.rp[k[s+'Hand']]; w = n1(p.rp[k[s+'HandIndex3']]-h); prise[s] = (cadre(np.array([0, 0, 1.]), w, -c), h+w*.105+np.array([-c*.032, 0, .004])); 
    bouts = {}
    for f, t in enumerate(T):
        g = (t/base['d']) % 1*(m-1); L = L0[int(g)].copy(); h = base['h'][int(g)].copy(); s = leve(t); s2 = s; juge = adoucit((t-5.5)/.7)*(1-adoucit((t-7.5)/.7)); choc = sum(np.exp(-((t-c)/.07)**2) if t < c else np.exp(-(t-c)/.13) for c in COUPS)
        h += [.0, -.045-.012*choc, .02]; penche = 15+4*choc-5*s-7*juge; tord = -13*s+6*choc+5*juge
        for o, part in (('Spine', .4), ('Spine1', .35), ('Spine2', .25)):
            i = k[o]; Pa, Qa = p.fk(L[None], h[None]); q = qmul(axe([0, 1, 0], tord*part), axe([1, 0, 0], penche*part)); L[i] = qmul(qinv(Qa[0, p.parents[i]]), qmul(q, Qa[0, i]))
        Pa, Qa = (x[0] for x in p.fk(L[None], h[None])); Q = Qa.copy()
        def pose(i, q): L[i] = unite(qmul(qinv(Q[p.parents[i]]), q)); Q[i] = q
        # Jambes : chevilles tenues.
        for c in ('Left', 'Right'):
            a, b, e = k[c+'UpLeg'], k[c+'Leg'], k[c+'Foot']; K, F, r1, r2 = deux_os(Pa, a, b, e, pied[c], np.array([(-.25 if c == 'Left' else .25), 0, 1.])); q1 = qmul(r1, Qa[a]); q2 = qmul(r2, Qa[b]); pose(a, q1); pose(b, q2); pose(e, qmul(axe([0, 1, 0], -12 if c == 'Left' else 16), pq[c]))
        # Mains : prise, manche, coude.
        th = 118*s2; u = qrot(axe([1, 0, 0], -th), np.array([-.10, 0, 1.])); w = qrot(axe([1, 0, 0], -th), np.array([0, -1., .12])); bas = S+[0, TETE, 0]-n1(np.array([-.10, 0, 1.]))*MANCHE; haut = np.array([.27, 1.36, .13]); G = bas*(1-s)+haut*s+np.array([.03, 0, .10])*np.sin(np.pi*min(s, 1)); G += np.array([.10, .02, -.02])*juge*(1-s)
        d2 = qrot(axe([0, 1, 0], -28*juge), qrot(axe([1, 0, 0], -30*juge), dirp)); roule = 38*np.sin(np.pi*sum(adoucit((t-c-.12)/.3) for c in COUPS[:-1]))+75*juge*np.sin((t-5.5)*2.2)*.5
        Gg = (S-dirp*.10-dirp*.345)*(1-juge)+np.array([-.22, 1.13, .20])*juge; Gg = Gg+[0, -.006*choc, 0]
        for c, (g0, u_, w_) in {'Right': (G, u, w), 'Left': (Gg, d2, qrot(np.append(d2*np.sin(np.radians(roule*.35)/2), np.cos(np.radians(roule*.35)/2)), np.array([.12, -1., .25])))}.items():
            C0, g_r = prise[c]; e = k[c+'Hand']; M = cadre(u_, w_, -1 if c == 'Right' else 1); r = de_mat(M@C0.T); but = g0-qrot(r, g_r-p.rp[e]); a, b = k[c+'Arm'], k[c+'ForeArm']; pli = np.array([.75, -.75, -.5]) if c == 'Right' else np.array([-.8, -.6, -.35])
            K, F, r1, r2 = deux_os(Pa, a, b, e, but, pli); pose(a, qmul(r1, Qa[a])); pose(b, qmul(r2, Qa[b])); pose(e, qmul(r, p.rq[e])); bouts.setdefault(c, []).append(np.linalg.norm(but-F))
            par = e
            for nm, deg in (('Index1', 48), ('Index2', 62), ('Index3', 50)):
                i = k.get(c+'Hand'+nm)
                if i is not None: L[i] = unite(qmul(qmul(qinv(p.rq[p.parents[i]]), qmul(axe([0, 0, 1], (-deg if c == 'Right' else deg)), p.rq[p.parents[i]])), qmul(qinv(p.rq[p.parents[i]]), p.rq[i])))
        # Regard sur le fer, puis sur la pièce levée.
        cible = S*(1-juge)+np.array([-.02, 1.12, .52])*juge
        for o, part in (('Neck', .4), ('Head', .75)):
            Pb, Qb = (x[0] for x in p.fk(L[None], h[None])); i = k[o]; av = qrot(qmul(Qb[k['Head']], qinv(p.rq[k['Head']])), np.array([0, -.08, 1.])); r = arc(av, cible-Pb[k['Head']]-[0, .06, 0]); r = unite(np.append(r[:3]*part, 1-(1-r[3])*part)); L[i] = unite(qmul(qinv(Qb[p.parents[i]]), qmul(r, Qb[i])))
        sortie[f] = L; H[f] = h
    acc = {c: dict(os=c+'Hand', centre=qrot(qinv(p.rq[k[c+'Hand']]), prise[c][1]-p.rp[k[c+'Hand']]), rep=prise[c][0]) for c in prise}
    return dict(L=sortie, h=H, d=DUREE, avance=0., bas=(0, 0), manque={c: float(max(v)) for c, v in bouts.items()}, acc=acc)
def _desc(p, j, i):
    while j >= 0:
        if j == i: return True
        j = p.parents[j]
    return False
