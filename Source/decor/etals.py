"""Etals du marche : bache cousue et nouee, treteaux, cagettes inclinees, marchandises propres a chaque marchand.
Repere d'un etal : x en largeur, -y vers le client, z depuis le sol."""
import numpy as np
from forme import Lot, Piece, UP, bruit, lisse, rot
from bati import teinte
from auberge import ballot, miche

W, D, AVANT, ARRIERE, PLATEAU = 2.3, 1.2, 2.17, 2.53, .845
A8 = np.linspace(0, 2*np.pi, 8, endpoint=False); ROND = np.stack([np.cos(A8), np.sin(A8)], 1)
X, Y = np.array([1., 0, 0]), np.array([0, 1., 0])


A5 = np.linspace(0, 2*np.pi, 5, endpoint=False); FIN = np.stack([np.cos(A5), np.sin(A5)], 1)


def tube(p, pts, r, tuile=.4): return p.balaye(np.asarray(pts, float), (FIN if r < .007 else ROND)*r, tuile=tuile, bouts=r > .003)


def verse(L, T, R, c):
    for (n, m), p in T.o.items(): L(n, m).plus(p.pose(R, np.asarray(c, float)))


def charpente(L, g):
    b = L('Etals', 'bois gris'); f = L('Etals Cordes', 'jute')
    def piece(*a, **k): i = len(b.q); b.poutre(*a, **k); teinte(b, i, g.random())
    for x in (-W/2, W/2):
        for y, z in ((-D/2, AVANT), (D/2, ARRIERE)):
            piece((x, y, 0), (x, y, z-.028), .068, use=.005, s=int(g.integers(99)))
            a = np.linspace(0, 6*np.pi, 28)[:, None]; tube(f, [x, y, z-.075]+.047*np.concatenate([np.cos(a), np.sin(a), 0*a], 1)*[1, 1, 0]+UP*np.linspace(0, .055, 28)[:, None], .006, .1)
            tube(f, [(x+.045, y-.02, z-.05), (x+.062, y-.034, z-.12), (x+.055, y-.03, z-.24)], .0045, .1)
        piece((x, -D/2, AVANT-.09), (x, D/2, ARRIERE-.09), .045, use=.003); piece((x, D/2, 1.55), (x*.62, D/2, ARRIERE-.05), .042, use=.002)
    for y, z in ((-D/2, AVANT), (D/2, ARRIERE)): piece((-W/2-.14, y, z), (W/2+.14, y, z), .055, use=.004, n=9)
    for x in (-.78, .78):
        for y in (-1, 1): piece((x-.05, y*.4, PLATEAU-.075), (x-.05, y*.53, .0), .055, use=.003)
        piece((x-.05, -.55, PLATEAU-.055), (x-.05, .55, PLATEAU-.055), .07, use=.002); piece((x-.05, -.47, .3), (x-.05, .47, .3), .04, .06, use=.002)
    for k in range(5): i = len(b.q); b.bloc((g.normal(0, .012), -D/2+.12+k*.24, PLATEAU-.015), (W+.06, .228, .03), None, .006, .003, int(g.integers(999)), 1.5, 0); teinte(b, i, g.random())


def bache(L, g, mat, raye):
    """Quatre les cousus, poses sur les deux barres : creux entre les attaches, bavolet devant, double epaisseur et ourlet."""
    m = 10; ns = 4*m+1; s = np.linspace(0, 1, ns); x = (s-.5)*(W+.34); yf, yb = -D/2, D/2; h = .034; t = np.linspace(0, 1, 11)[1:-1]
    prof = [(yf-.036, AVANT-.25), (yf-.037, AVANT-.17), (yf-.037, AVANT-.08), (yf-.035, AVANT+.005), (yf-.018, AVANT+h-.004), (yf, AVANT+h)]+[(yf+(yb-yf)*q, AVANT+h+(ARRIERE-AVANT)*q) for q in t]+[(yb, ARRIERE+h), (yb+.02, ARRIERE+h-.006), (yb+.037, ARRIERE), (yb+.038, ARRIERE-.09), (yb+.036, ARRIERE-.15)]
    pr = np.array(prof); n = len(pr); q = np.clip((pr[:, 0]-yf)/(yb-yf), 0, 1); creux = np.sin(np.pi*q)*((np.arange(n) > 5) & (np.arange(n) < n-5)); bas = np.clip((AVANT-pr[:, 1])/.25, 0, 1)*(pr[:, 0] < 0)
    S, _ = np.meshgrid(s, np.arange(n), indexing='ij'); f = g.uniform(0, 6, 4); dents = np.abs(np.sin(np.pi*2*S))
    P = np.stack([np.repeat(x[:, None], n, 1), np.repeat(pr[None, :, 0], ns, 0), np.repeat(pr[None, :, 1], ns, 0)], -1)
    # Le poids tire l'etoffe vers le bas entre les attaches, et des plis partent de chaque attache.
    P[..., 2] -= creux*(.030+.055*dents**.8+.006*np.sin(S*58+f[0])*(1-dents)**2+.007*bruit(P, 2.6, 3)); P[..., 1] += bas*(.022*np.sin(S*34+f[1])+.012*np.sin(S*61+f[2])-.012); P[..., 2] += bas*.012*np.sin(S*17+f[3])
    P[..., 0] *= 1-.012*creux; N = np.cross(np.gradient(P, axis=0), np.gradient(P, axis=1)); N /= np.linalg.norm(N, axis=-1, keepdims=True); l = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pr, axis=0), axis=1))]; T = L('Etals Toile', mat)
    for k in range(4):
        i = slice(k*m, k*m+m+1); uv = np.stack(np.broadcast_arrays(s[i, None]*W/.8+k*.31, l[None]/.8), -1); c = np.zeros((m+1, n, 3)); c[..., 0] = 1; c[..., 1] = (k % 2) if raye else g.uniform(.2, .8); c[..., 2] = .5*np.clip(bas*2-1, 0, 1)
        T.grille(P[i]+N[i]*.003, uv, c); T.grille(P[i]-N[i]*.003, uv, c, envers=True)
        if k: tube(T, P[k*m]+N[k*m]*.003, .0042, .3)
    for bord in (P[:, 0], P[:, -1], P[0], P[-1]): tube(T, bord, .0062, .3)
    c = L('Etals Cordes', 'jute'); a = np.linspace(0, 2*np.pi, 13)
    for x0 in (-W/2-.06, -W/4, 0, W/4, W/2+.06):
        for y, z in ((yf, AVANT), (yb, ARRIERE)): tube(c, np.stack([0*a+x0+.004*np.sin(a), y+.043*np.cos(a), z+.043*np.sin(a)], 1), .0045, .1); w = g.normal(0, .02); tube(c, [(x0, y-.044, z-.01), (x0+w, y-.056, z-.06), (x0+w*1.5, y-.054, z-.12)], .0036, .1)


def feuille(p, base, U, V, N, l, w, creux=.2, onde=.12, g=0., g1=None, n=(6, 5), ph=0.):
    """Une feuille epaisse : U en longueur, V en largeur, N vers le dessus ; elle se creuse et son bord ondule."""
    s = np.linspace(0, 1, n[0])[:, None]; v = np.linspace(-1, 1, n[1])[None]; larg = w*np.sin(np.pi*np.clip(s*.86+.1, 0, 1))**.7
    P = base+U*(l*s)[..., None]+V*(larg*v)[..., None]+N*(l*creux*4*s*(1-s)*0+w*creux*v**2+onde*w*np.sin(s*9+ph+v*1.5)*np.abs(v)**2-l*.25*creux*s**2)[..., None]
    c = np.ones(P.shape); c[..., 1] = g if g1 is None else g+(g1-g)*(1-np.abs(v)); c[..., 2] = 0; p.grille(P, np.stack(np.broadcast_arrays(larg*v/.25+ph, l*s/.25+ph*.7), -1), c=c)


def chou(L, c, r, g):
    """Pomme serree, puis deux tours de feuilles nervurees qui s'ouvrent."""
    p = L('Choux', 'chou'); k = Piece(); k.tourne((0, 0, 0), [(r*.76*np.cos(v), r*.70*np.sin(v)) for v in np.linspace(-1.5, 1.5, 9)], 14, .25, bosse=lambda q: q*(1+.05*bruit(q/r*2.2, 1., int(r*1e4)))[..., None], teinte=(1, .95, 0))
    for tour, (nb, e, ouvre) in enumerate(((5, .78, .0), (6, .86, .30))):
        for i in range(nb):
            a = 2*np.pi*(i+.5*tour)/nb+g.normal(0, .12); s = np.linspace(0, 1, 8)[:, None]; v = np.linspace(-1, 1, 7)[None]; el = -1.15+s*((2.45, 1.75)[tour])*g.uniform(.94, 1.05); az = a+v*(.74+.1*tour)*np.sin(np.pi*np.clip(.12+s*.80, 0, 1))**.6
            q = r*(e+.012*i+ouvre*lisse(.45, 1., s)*s+.05*np.sin(v*11+i)*np.abs(v)**2*s+.018*np.cos(v*np.pi*5)*(1-s*.5)); P = np.stack([q*np.cos(el)*np.cos(az), q*np.cos(el)*np.sin(az), q*np.sin(el)*np.ones_like(v)*.93], -1)
            col = np.ones(P.shape); col[..., 1] = np.clip((.62-.5*tour)+.45*np.exp(-(v/.12)**2)-.2*s+g.normal(0, .06), 0, 1); col[..., 2] = 0; uv = np.stack(np.broadcast_arrays(v*r*.8/.25+i*.37, s*r*2/.25+tour*.61), -1); k.grille(P, uv, c=col); k.grille(P*.985, uv, c=col, envers=True)
    p.plus(k.pose(rot(UP, g.uniform(0, 6))@rot(X, g.normal(0, .35))@rot(Y, g.normal(0, .35)), c))


def pomme(L, c, r, g):
    f = np.linspace(0, np.pi, 8); a = np.linspace(0, 2*np.pi, 16, endpoint=False); R = rot(UP, g.uniform(0, 6))@rot(X, g.normal(0, .6)); t = np.ones((8, 16, 3)); joue = g.uniform(.2, .75); t[..., 1] = np.clip(joue+.42*np.cos(a)[None]+.25*np.cos(f)[:, None]+.1*np.interp(np.arange(16)*.625, np.arange(11), np.resize(g.normal(size=10), 11))[None], 0, 1); t[..., 2] = 0
    x = Piece().tourne((0, 0, 0), np.stack([r*np.sin(f)*(1.05-.1*f/np.pi), -r*.92*np.cos(f)*(1-.32*np.exp(-(np.sin(f)/.3)**2))], 1)[::-1], 16, .3, teinte=t); q = L('Pommes', 'pomme'); q.angle = 85; q.plus(x.pose(R, c)); u = R@UP; tube(L('Queues', 'ecorce'), [c+u*r*.55, c+u*r*.9, c+u*r*1.2+X*.004], .0016, .1)


def navet(L, c, r, g):
    f = np.linspace(-1.5, 1.45, 9); z = np.sin(f); t = np.zeros((10, 16, 3)); t[..., 0] = 1; t[..., 1] = np.r_[0, lisse(-.1, .55, z)][:, None]
    x = Piece().tourne((0, 0, 0), np.r_[[(.001, -1.75*r)], np.stack([r*np.cos(f)*1.05, r*.8*z], 1)], 16, .3, teinte=t); R = rot(UP, g.uniform(0, 6))@rot(X, g.uniform(.3, 1.5)); q = L('Navets', 'navet'); q.angle = 85; q.plus(x.pose(R, c)); u = R@UP
    for k in range(4): d = np.array([*g.normal(0, .5, 2), 0]); tube(L('Fanes', 'fane'), [c+u*r*.7, c+u*r*1.3+d*r*.3, c+u*r*1.8+d*r*.9], .0022, .1)


def oignon(L, c, r, g, R=None):
    x = Piece().tourne((0, 0, 0), [(.004, -.86*r), (r*.42, -.8*r), (r*.86, -.42*r), (r, 0), (r*.88, .4*r), (r*.5, .74*r), (r*.2, .98*r), (r*.1, 1.35*r), (.002, 1.5*r)], 9, .2); i = len(L('Oignons', 'oignon').q); L('Oignons', 'oignon').plus(x.pose(rot(UP, g.uniform(0, 6))@rot(X, g.normal(0, .5)) if R is None else R, c)); teinte(L('Oignons', 'oignon'), i, g.random())


def carottes(L, c, a, g, n=7):
    """Une botte couchee : racines cote client, fanes liees derriere."""
    T = Lot(); p = T('Carottes', 'racine'); fa = T('Fanes', 'fane')
    for k in range(n):
        x, z = (k % 4-1.5)*.034+(.017 if k > 3 else 0), .02+(k > 3)*.03; l = g.uniform(.15, .2); r = g.uniform(.015, .02); s = np.linspace(0, 1, 9); e = np.array([x*1.9+g.normal(0, .004), -l, z*.55]); o = np.array([x, 0, z]); ch = o+(e-o)*s[:, None]; i = len(p.q)
        p.balaye(ch, ROND*r, np.clip((1-s)**.55, .06, 1)*(1+.05*np.sin(s*40+k)), .2); teinte(p, i, g.random())
        for j in range(5):
            d = np.array([x*2.4+g.normal(0, .028), 1, .10+g.normal(0, .13)]); q = o+d*(np.linspace(0, 1, 5)[:, None]*g.uniform(.12, .2))-UP*np.linspace(0, 1, 5)[:, None]**2*.02; q[:, 2] = np.maximum(q[:, 2], .006); tube(fa, q, .0016, .1)
            for m in range(5):
                w = g.normal(0, 1, 3)*[1, .5, .6]+Y*.8; w /= np.linalg.norm(w); v = np.cross(w, UP); v /= np.linalg.norm(v); b = q[1+min(m, 3)]; e2 = g.uniform(.028, .05); i = len(fa.q); fa.quads([[b, b+w*e2*.5-v*e2*.26, b+w*e2, b+w*e2*.5+v*e2*.26]], tuile=.2); teinte(fa, i, g.random())
    u = np.linspace(0, 2*np.pi, 13); tube(T('Ficelles', 'jute'), np.stack([.072*np.cos(u), 0*u+.012, .032+.036*np.sin(u)], 1), .0035, .1); verse(L, T, rot(UP, a), c)


def poireau(L, c, a, g):
    T = Lot(); s = np.linspace(0, 1, 8); fl = g.normal(0, .015); p = T('Poireaux', 'peau poireau'); p.balaye(np.stack([fl*np.sin(s*3), -.30+.30*s, .018+0*s], 1), ROND*.0165, np.r_[.75, 1.12, np.linspace(1, 1.12, 6)], .3)
    for q, k in zip(p.q, p.c): k[..., 1] = lisse(-.17, 0, q[..., 1]); k[..., 2] = 0
    f = T('Fanes', 'fane')
    for k in range(7): b = (k/6-.5)*2; w = np.array([b*.30, 1, .04+.12*(1-abs(b))]); w /= np.linalg.norm(w); v = np.cross(w, UP); v /= np.linalg.norm(v); feuille(f, np.array([b*.008, -.03, .02+.002*k]), w, v, np.cross(v, w), g.uniform(.2, .3), .019, .35, .1, g.random()*.5, .9, (7, 3), k)
    for k in range(9): d = g.normal(0, .008, 2); tube(T('Racines', 'cire'), [(0, -.30, .018), (d[0], -.325, .016+d[1]*.5), (d[0]*2, -.345, .008)], .0009, .1)
    verse(L, T, rot(UP, a), c)


def cagette(L, g, x, y, garnit, t=(.6, .46, .17), pente=.30):
    """Cagette inclinee vers le client sur une cale, garnie de paille puis de marchandise. garnit(T, w, d, z) remplit le rang du dessus."""
    from objets import caisse
    T = Lot(); caisse(T, g, (0, 0, 0), 0., t); w, d, h = t; u, v = np.meshgrid(np.linspace(-.5, .5, 9), np.linspace(-.5, .5, 7), indexing='ij'); P = np.stack([u*(w-.02), v*(d-.02), h*.62+.02*bruit(np.stack([u*9, v*9, 0*u], -1), 1., int(g.integers(99)))], -1); T('Etals Paille', 'paille').grille(P, tuile=.4)
    garnit(T, w-.05, d-.05, h*.62); R = rot(UP, g.normal(0, .035))@rot(X, pente); verse(L, T, R, (x, y+.0, PLATEAU+np.sin(pente)*d/2+.004)); L('Etals', 'bois gris').bloc((x, y+d*.40, PLATEAU+.055), (w*.7, .05, .11), None, .005, .002, 3, 1.5, 0)


def range_(n, m, w, d, r, g, z, serre=1., haut=0):
    """Places en quinconce, plus un second rang au creux du premier."""
    pts = [((i-(n-1)/2+.25*(-1)**j)*w/n+g.normal(0, r*.08), (j-(m-1)/2)*d/m+g.normal(0, r*.08), z+r*.75+g.normal(0, r*.1)) for j in range(m) for i in range(n)]
    pts += [(g.uniform(-.36, .36)*w, g.uniform(-.34, .34)*d, z+r*2.05) for _ in range(haut)]; return np.array(pts)


def corbeille(L, c, r, h, garnit, g):
    """Vannerie : montants et brins qui passent devant puis derriere, bord torsade."""
    p = L('Corbeilles', 'osier'); m = 15; a = np.linspace(0, 2*np.pi, m*2+1); c = np.asarray(c, float); nb = int(h/.015); evase = lambda z: r*(.80+.20*(z/h)**.7)
    for k in range(nb): z = (k+.5)*h/nb; R = evase(z)+.0042*np.cos(a*m/1.+np.pi*(k % 2)); i = len(p.q); p.balaye(c+np.stack([R*np.cos(a), R*np.sin(a), 0*a+z], 1), ROND[::2]*.0082, tuile=.2, bouts=False); teinte(p, i, g.random())
    for b in a[:-1:2]: z = np.linspace(0, h, 5); p.balaye(c+np.stack([evase(z)*np.cos(b), evase(z)*np.sin(b), z], 1), ROND[::2]*.0045, tuile=.2)
    b = np.linspace(0, 2*np.pi, 46)
    for f in (0, np.pi): p.balaye(c+np.stack([(r+.006*np.cos(b*11+f))*np.cos(b), (r+.006*np.cos(b*11+f))*np.sin(b), h+.006*np.sin(b*11+f)], 1), ROND[::2]*.0068, tuile=.2)
    p.tourne(c, [(0, .012), (r*.8, .010)][::-1], 20, .3); garnit(c, r)


def sac(L, c, r, h, contenu, g, mat='jute'):
    """Sac ouvert, bord roule, contenu en dome."""
    f = g.uniform(0, 6, 3); c = np.asarray(c, float)
    def plis(P): a = np.arctan2(P[..., 1], P[..., 0]); t = P[..., 2]/h; return P*np.stack([1+.035*np.sin(5*a+f[0]+t*2)+.02*np.sin(11*a+f[1])*(t > .4)]*2+[np.ones_like(t)], -1)+(bruit(P/r+f, 1.2)*.05*r)[..., None]*[1, 1, .3]
    L('Sacs', mat).tourne(c, [(0, .004), (r*.8, .0), (r*1.04, h*.12), (r*1.08, h*.4), (r*.98, h*.7), (r*.93, h*.9), (r*1.0, h*.97), (r*1.03, h*1.01), (r*.96, h*1.03), (r*.87, h*.98), (r*.85, h*.86)], 26, .5, bosse=plis); contenu(c+UP*h*.86, r*.84)


def grain(L, c, r, g, mat): L('Grain '+mat, mat).tourne(c, [(r*1.02, -.01), (r*.8, .02), (r*.45, .05), (0, .062)], 20, .16, bosse=lambda P: P+(bruit(P*28, 1., 3)*.004)[..., None]*UP)


def fromage(L, c, r, h, g, entame=0.):
    """Meule a croute ; entame : angle du quartier retire, la pate se voit."""
    a = np.linspace(entame, 2*np.pi, 34); p = L('Fromages', 'croute'); q = [(r-.006, 0), (r, .008), (r*1.012, h/2), (r, h-.008), (r-.008, h), (0, h)]; i = len(p.q); p.grille(np.stack([np.stack([c[0]+u*np.cos(a), c[1]+u*np.sin(a), 0*a+c[2]+z], -1) for u, z in q], 0), tuile=.3, envers=True); teinte(p, i, g.random())
    if entame:
        for b in (entame, 2*np.pi): d = np.array([np.cos(b), np.sin(b), 0]); o = np.asarray(c, float); L('Fromages Pate', 'pate').quads([[o, o+d*r*.99, o+d*r*.99+UP*h, o+UP*h]], tuile=.3)


def cruche(L, c, r, h, mat, g, anse=True):
    p = L('Poterie '+mat, mat); i = len(p.q); c = np.asarray(c, float); a = g.uniform(0, 6.28)
    p.tourne(c, [(0, .003), (r*.62, 0), (r*.66, .008), (r*.9, h*.22), (r, h*.42), (r*.86, h*.64), (r*.5, h*.82), (r*.44, h*.88), (r*.54, h*.985), (r*.55, h), (r*.47, h*.99), (r*.4, h*.86), (0, h*.7)], 24, .4)
    if anse: d = np.array([np.cos(a), np.sin(a), 0]); s = np.linspace(0, 1, 9)[:, None]; p.balaye(c+d*(r*(.5+.42*s+.5*np.sin(np.pi*s)))+UP*(h*(.92-.44*s)), ROND*[.011, .007], tuile=.3, haut=np.cross(d, UP))
    teinte(p, i, g.random())


def ecuelles(L, c, r, n, mat, g):
    p = L('Poterie '+mat, mat)
    for k in range(n): i = len(p.q); p.tourne(np.asarray(c)+[g.normal(0, .003), g.normal(0, .003), k*.022], [(0, .004), (r*.45, 0), (r*.5, .012), (r*.86, .04), (r, .066), (r*.96, .069), (r*.8, .046), (r*.4, .02), (0, .017)], 24, .4); teinte(p, i, g.random())


def tresse(L, c, n, g):
    """Oignons tresses, pendus a un poteau."""
    tube(L('Ficelles', 'jute'), [c, c-UP*(n*.045+.08)], .008, .1)
    for k in range(n*2): a = k*2.4+g.normal(0, .2); d = np.array([np.cos(a), np.sin(a), 0]); q = c+d*.036-UP*(.10+k*.0235); oignon(L, q, g.uniform(.026, .033), g, rot(np.cross(UP, -d*.7+UP), g.uniform(.5, .8)))


def legumes(L, g):
    cagette(L, g, -.78, -.12, lambda T, w, d, z: [chou(T, q, .088, g) for q in range_(3, 2, w*.98, d, .088, g, z)], (.62, .46, .17))
    cagette(L, g, -.10, -.12, lambda T, w, d, z: [navet(T, q, g.uniform(.034, .044), g) for q in range_(6, 5, w, d, .038, g, z, haut=9)], (.56, .46, .16))
    for k in range(8): carottes(L, (.40+(k % 4)*.165+g.normal(0, .008), -.22+.03*(k//4)*1., PLATEAU+.062*(k//4)), g.normal(0, .1), g)
    for k in range(11): poireau(L, (.36+(k % 6)*.052+.02*(k//6), .30, PLATEAU+.030*(k//6)), g.normal(0, .07), g)
    chou(L, (.86, .33, PLATEAU+.075), .092, g); chou(L, (1.02, .22, PLATEAU+.07), .08, g)
    sac(L, (-.35, -.18, 0), .20, .46, lambda c, r: [navet(L, c+[*(g.uniform(-.7, .7, 2)*r), g.uniform(0, .03)], .04, g) for _ in range(22)], g); sac(L, (.12, -.05, 0), .19, .40, lambda c, r: [oignon(L, c+[*(g.uniform(-.7, .7, 2)*r), g.uniform(0, .03)], .033, g) for _ in range(26)], g); tresse(L, np.array([W/2+.02, -D/2-.055, 1.72]), 9, g)


def fruits(L, g):
    from herboristerie import botte
    for x in (-.78, -.12): cagette(L, g, x, -.12, lambda T, w, d, z: [pomme(T, q, g.uniform(.033, .038), g) for q in range_(7, 6, w, d, .036, g, z, haut=14)], (.6, .46, .16))
    corbeille(L, (.46, -.25, PLATEAU), .19, .15, lambda c, r: [oignon(L, c+[*(g.uniform(-.62, .62, 2)*r), .118+g.uniform(0, .03)], .032, g) for _ in range(34)], g)
    for i, (x, y) in enumerate(((.82, -.32), (.95, -.24), (.80, -.17), (.93, -.08))): cruche(L, (x, y, PLATEAU), .052, .12, 'gres', g, False); L('Coiffes', 'toile claire').tourne((x, y, PLATEAU+.105), [(.041, 0), (.036, .012), (.031, .018), (0, .021)], 16, .2)
    for i, (x, k) in enumerate(((-.86, 'sauge'), (-.58, 'lavande'), (-.30, 'seche'), (.02, 'sauge'), (.34, 'lavande'), (.64, 'seche'))): botte(L, g, (x, D/2-.06, ARRIERE-.27), .32, k, 22, .08); tube(L('Ficelles', 'jute'), [(x, D/2-.06, ARRIERE-.02), (x, D/2-.06, ARRIERE-.27)], .003, .1)
    corbeille(L, (-.42, -.2, 0), .23, .30, lambda c, r: [pomme(L, c+[*(g.uniform(-.62, .62, 2)*r), .26+g.uniform(0, .035)], .036, g) for _ in range(40)], g); ballot(L, (.2, -.05, 0), .2, 31, 'jute')


def pains(L, g):
    n = L('Nappes', 'toile claire'); x, y = np.meshgrid(np.linspace(-1.12, .28, 90), np.r_[np.linspace(-.675, -.60, 9), np.linspace(-.57, .52, 22)], indexing='ij'); bas = np.clip(-.61-y, 0, 1); z = PLATEAU+.004+.003*(1+bruit(np.stack([x, y, 0*x], -1), 6, 2)); P = np.stack([x, np.maximum(y, -.622), z-bas*3.4*(1+.05*np.sin(x*9))], -1); P[..., 1] -= bas*(.30+.22*np.sin(x*21)+.10*np.sin(x*47+1)); P[..., 0] += bas*.12*np.sin(x*21+1.2); dessous = np.stack([0*x, np.where(bas > 0, -.005, 0), np.where(bas > 0, 0, .003)], -1); n.grille(P, np.stack([x, y], -1)/.6); n.grille(P-dessous, np.stack([x, y], -1)/.6, envers=True)
    p = L('Pains', 'pain')
    for k in range(9): miche(p, (-.92+(k % 5)*.255+.12*(k//5), -.36+.27*(k//5), PLATEAU+.006), g.uniform(.108, .124), g.uniform(.10, .125), k, 44, 22)
    for k in range(3): miche(p, (-.78+k*.27, -.24, PLATEAU+.105), .11, .11, 20+k, 44, 22)
    corbeille(L, (-.72, .3, PLATEAU), .19, .13, lambda c, r: [miche(p, c+[*(np.array([np.cos(2.1*k), np.sin(2.1*k)])*r*.45*(k < 5)), .075+.05*(k > 4)], .072, .07, 40+k, 32, 16) for k in range(8)], g)
    for x, y, r, h, k, e in ((.52, -.30, .15, .085, 2, 0.), (.88, -.32, .165, .095, 1, .9), (.60, .10, .13, .075, 3, 0.), (.93, .08, .14, .085, 2, 0.)):
        for j in range(k): fromage(L, (x+g.normal(0, .006), y+g.normal(0, .006), PLATEAU+j*(h+.002)), r*(1-.03*j), h, g, e if j == k-1 else 0.)
    sac(L, (-.38, -.12, 0), .2, .5, lambda c, r: grain(L, c, r, g, 'paille'), g); ballot(L, (.12, -.1, 0), .21, 12, 'toile claire')


def poterie(L, g):
    for x, y, r, h, m in ((-.98, -.02, .105, .30, 'terre cuite'), (-.72, .12, .12, .34, 'gres'), (-.44, .02, .10, .27, 'terre cuite'), (-.98, .33, .12, .36, 'gres'), (-.46, .36, .115, .33, 'terre cuite'), (-.16, .2, .11, .30, 'gres')): cruche(L, (x, y, PLATEAU), r, h, m, g)
    for x, y, n, m, r in ((-.95, -.37, 5, 'terre cuite', .1), (-.68, -.36, 7, 'gres', .09), (-.42, -.38, 4, 'terre cuite', .105), (.92, .3, 6, 'gres', .1)): ecuelles(L, (x, y, PLATEAU), r, n, m, g)
    for k in range(9): cruche(L, (-.12+(k % 5)*.125+.06*(k//5), -.40+.13*(k//5), PLATEAU), .045, .10+.02*(k % 2), ('gres', 'terre cuite')[(k*2//3) % 2], g, k % 3 > 0)
    def paquet(T, w, d, z):
        for k in range(4): cruche(T, ((k-1.5)*w/4, 0, z), .062, .19, ('terre cuite', 'gres')[k % 2], g)
    cagette(L, g, .62, .02, paquet, (.58, .34, .17), .14); cruche(L, (-.4, -.15, 0), .17, .46, 'terre cuite', g); cruche(L, (.02, -.02, 0), .15, .40, 'gres', g); sac(L, (.36, -.12, 0), .17, .34, lambda c, r: grain(L, c, r, g, 'paille'), g)


def etal(L, g, c, a, mat, garniture, raye=False):
    T = Lot(); charpente(T, g); bache(T, g, mat, raye); garniture(T, g); verse(L, T, rot(UP, a), c)
