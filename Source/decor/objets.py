"""Objets de la rue : chacun sert a quelqu'un qui habite ou travaille la."""
import numpy as np
from forme import Piece, UP, bruit, fbm, lisse, rot, vers
from bati import Cadre, bois, pose, teinte
from auberge import tonneau
import etals

ROND = np.stack([np.cos(np.linspace(0, 2*np.pi, 8, endpoint=False)), np.sin(np.linspace(0, 2*np.pi, 8, endpoint=False))], 1)
E, O, N, S = (1., 0, 0), (-1., 0, 0), (0, 1., 0), (0, -1., 0)


def tige(p, pts, r, tuile=.6, haut=UP): return p.balaye(np.asarray(pts, float), ROND*r, tuile=tuile, haut=haut)


def lanterne(L, feux, c, n, force=1., bras=.42, haut=.2):
    """Potence de fer forge et cage vitree. c : point d'attache au mur ; n : vers la rue."""
    f = L('Lanternes', 'fer'); c, n = np.asarray(c, float), np.asarray(n, float); u = np.cross(UP, n); b = c+n*bras; R = np.stack([u, -n, UP], 1)
    f.bloc(c+n*.012, (.07, .024, .34), R, .006, .001, 1, .8); tige(f, [c+n*.02+UP*.1, c+n*bras*.5+UP*.11, b+UP*.1, b+n*.04+UP*.115], .011); a = np.linspace(0, 1, 9)[:, None]; tige(f, c+n*.02-UP*.13+(n*bras*.72)*a+UP*(.23*a**2.2), .008)
    t = np.linspace(0, 2.2*np.pi, 16); tige(f, b+n*.04+UP*.115+(n*np.sin(t)[:, None]+UP*(1-np.cos(t))[:, None])*np.linspace(.028, .008, 16)[:, None], .006); tige(f, [b+UP*.1, b+UP*.02], .005)
    cage(L, f, feux, u, R, b, force)


def cage(L, f, feux, u, R, b, force=1.):
    """Cage vitree pendue au point b, chandelle allumee dedans."""
    z = b-UP*.34; w = .085
    for q, s in ((z, w), (z+UP*.24, w*1.02)):
        for k in range(4): d = rot(UP, k*np.pi/2)@u; e = rot(UP, k*np.pi/2+np.pi/2)@u; f.poutre(q+d*s-e*s, q+d*s+e*s, .013, use=0)
    for k in range(4): d = rot(UP, k*np.pi/2+np.pi/4)@u*w*1.414; f.poutre(z+d, z+d*1.02+UP*.24, .011, use=0)
    f.tourne(z-UP*.02, [(0, 0), (w*1.2, 0), (w*1.2, .018), (0, .02)], 4, bosse=lambda P: P@rot(UP, np.pi/4).T@R.T); f.tourne(z+UP*.245, [(w*1.65, 0), (w*.7, .075), (.03, .1), (.03, .125), (.0, .13)][::1], 4, bosse=lambda P: P@R.T@rot(UP, np.pi/4).T)
    v = L('Lanternes Verre', 'verre')
    for k in range(4):
        d = rot(UP, k*np.pi/2)@u*w*.97; e = rot(UP, k*np.pi/2+np.pi/2)@u*w*.94; v.quads([[z+d-e, z+d+e, z+d+e+UP*.24, z+d-e+UP*.24]])
    L('Lanternes Cire', 'cire').tourne(z, [(.0, .001), (.03, .001), (.028, .07), (.0, .066)][::-1], 10); feux.append(dict(p=[*(z+UP*.115)], f=force, flamme=1))


def roue(L, c, R, r=.48, rais=10, mat='bois gris'):
    """Roue de charrette : jantes, rais, moyeu tourne, bandage de fer."""
    p, f = Piece(), Piece(); a = np.linspace(0, 2*np.pi, 41)
    pr = np.array([[-.03, -.035], [.03, -.035], [.03, .035], [-.03, .035]]); ch = np.stack([np.cos(a), np.sin(a), 0*a], 1); p.balaye(ch*(r-.045), pr[:, ::-1]*1., tuile=1.2, bouts=False); f.balaye(ch*(r-.006), np.array([[-.032, -.004], [.032, -.004], [.032, .004], [-.032, .004]]), tuile=.8, bouts=False)
    for k in range(rais): d = np.array([np.cos(2*np.pi*k/rais), np.sin(2*np.pi*k/rais), 0]); p.poutre(d*.06, d*(r-.06), .042, .034, use=.001)
    p.tourne((0, 0, -.11), [(0, 0), (.055, 0), (.075, .05), (.085, .11), (.075, .17), (.055, .22), (0, .22)][::-1], 14); f.tourne((0, 0, -.075), [(.079, 0), (.082, 0), (.086, .025), (.083, .025)], 16)
    L('Charronnerie', mat).plus(p.pose(R, c)); L('Charronnerie Fer', 'fer').plus(f.pose(R, c))


def buches(L, g, o, U, n, w, h, z0=0.):
    """Tas de bois fendu : quartiers empiles contre le mur. o : pied du tas, n : vers la rue."""
    U, n = np.asarray(U, float), np.asarray(n, float); p, e = L('Buches', 'buche'), L('Buches Ecorce', 'ecorce'); b = L('Buches Bouts', 'buche bout'); r = .068
    for j in range(int(h/(r*1.5))):
        for i in range(int(w/(r*1.9))):
            q, lg, t0 = r*g.uniform(.96, 1.16), g.uniform(.39, .42), g.uniform(0, 2*np.pi); c = np.asarray(o, float)+U*((i+.5*(j % 2)+.5)*r*1.9+g.normal(0, .006))+UP*(z0+.07+j*r*1.5+g.normal(0, .004))+n*g.normal(0, .008)
            ch = np.stack([c, c+n*lg*.5+UP*g.normal(0, .003), c+n*lg]); rond = g.random() < .3; f = 2*np.pi if rond else g.uniform(1.6, 2.7); a = t0+np.linspace(0, f, 11 if rond else 7)[:10 if rond else 7]; P = np.stack([np.cos(a), np.sin(a)], 1)*(q*(1+g.normal(0, .03, len(a))))[:, None]; dec, ec = 0., 1.
            # Le quartier garde son coeur, recule vers le centre du tas ; l'ecorce est une peau posee sur l'arc
            if not rond: P = np.r_[P, [[g.normal(0, .006), g.normal(0, .006)]]]*1.28; ec = 1.28; dec = P.mean(0); P = P-dec
            k, m = len(p.q), len(e.q); p.balaye(ch, P, tuile=.45, bouts=False); teinte(p, k, g.random(), 0.); kb = len(b.q)
            # Bout scie cote rue, dans le repere de balaye : le coeur de l'arbre tombe au centre de l'image
            t_ = ch[-1]-ch[-2]; t_ /= np.linalg.norm(t_); x_ = np.cross(UP, t_); x_ /= np.linalg.norm(x_); y_ = np.cross(t_, x_); B = np.roll(P, -1, 0); Z = np.zeros_like(P); tour = g.uniform(0, 6.28); Rt = np.array([[np.cos(tour), -np.sin(tour)], [np.sin(tour), np.cos(tour)]])
            F2 = np.stack([Z, P, B, B], 1); b.quads(ch[-1]+F2[..., :1]*x_+F2[..., 1:]*y_, (F2+dec)@Rt/(q*ec*2.12)+.5); teinte(b, kb, g.random(), 0.)
            if g.random() < .85:
                A = P if rond else P[:-1]; V = np.stack([np.r_[A*1.03, A[::-1]*.99]], 0)[0]; e.balaye(ch[[0, 2]]+n*np.array([[.004], [-.004]]), V, tuile=.6, bouts=False); teinte(e, m, g.random(), 0.)


def lierre(L, g, C, base, haut, large, n=1500, d=.05):
    """Lierre : tiges qui montent en se ramifiant, feuilles a cinq pointes posees en tuiles vers la lumiere."""
    t = L('Lierre Tiges', 'ecorce'); f = L('Lierre', 'feuille'); S_ = []
    for k in range(9):
        u, z, a = base+g.normal(0, .12), .02, g.normal(0, .5); P = [(u, z)]
        while z < haut*g.uniform(.55, 1.05) and len(P) < 60: a = a*.86+g.normal(0, .28); u += np.sin(a)*.09; z += abs(np.cos(a))*.1; P.append((u, z))
        P = np.array(P); tige(t, C.P(P[:, 0], P[:, 1], .035+.012*np.sin(np.arange(len(P)))), .012 if k < 4 else .007); S_ += [tuple(q) for q in P]
    S_ = np.array(S_); i = g.integers(0, len(S_), n); et = (.05+large*np.sqrt(np.clip(S_[i, 1]/haut, 0, 1))*.32)[:, None]; q = S_[i]+g.normal(0, 1, (n, 2))*et; q[:, 1] = np.abs(q[:, 1]); s = g.uniform(.035, .075, n); r = g.normal(np.pi, .55, n); inc = g.uniform(.15, .75, n); prof = d+g.uniform(0, .09, n)
    forme = np.array([[0, -1.], [.78, -.35], [.5, .1], [.62, .62], [0, .45], [-.62, .62], [-.5, .1], [-.78, -.35]]); V = forme[None]*s[:, None, None]; co, si = np.cos(r)[:, None], np.sin(r)[:, None]; x, y = V[..., 0]*co-V[..., 1]*si, V[..., 0]*si+V[..., 1]*co
    W = C.P(q[:, :1]+x, q[:, 1:]+y*np.cos(inc)[:, None], prof[:, None]-y*np.sin(inc)[:, None]+np.abs(V[..., 0])*.25); c = C.P(q[:, 0], q[:, 1], prof+.004)[:, None]
    A = W; Bb = np.roll(W, -1, 1); quads = np.stack([np.broadcast_to(c, A.shape), A, Bb, Bb], 2).reshape(-1, 4, 3); uv = np.stack([np.broadcast_to(0*forme[None], V.shape), np.broadcast_to(forme[None], V.shape), np.broadcast_to(np.roll(forme, -1, 0)[None], V.shape), np.broadcast_to(np.roll(forme, -1, 0)[None], V.shape)], 2).reshape(-1, 4, 2)
    col = np.zeros((n, 8, 4, 3)); col[..., 0] = 1; col[..., 1] = g.random(n)[:, None, None]; f.quads(quads, uv, col.reshape(-1, 4, 3))


def jardiniere(L, g, C, u, z, w=.8, fleurs=True):
    p = L('Jardinieres', 'bois gris'); f = L('Fleurs Feuilles', 'feuille'); r = L('Fleurs', 'fleur')
    for d, t in ((.045, (w, .02, .17)), (.225, (w, .02, .17))): pose(p, C, u, z, d, t, g, .004, 0)
    for s in (-1, 1): pose(p, C, u+s*(w/2-.01), z, .135, (.02, .2, .17), g, .004)
    pose(L('Jardinieres Terre', 'joint'), C, u, z+.05, .135, (w-.04, .17, .02), g, .003); n = int(w*170); a = g.uniform(-.5, .5, n)*w; h = np.abs(g.normal(.1, .07, n)); d = .135+g.normal(0, .075, n)+h*.25; s = g.uniform(.022, .045, n); k = np.arange(9)*2*np.pi/8; c = C.P(u+a, z+.07+h, d); nrm = np.stack([g.normal(0, .5, n), g.normal(-.5, .5, n), np.full(n, 1.)], 1)
    for i in range(n):
        Rm = vers(C.R@nrm[i]); rr = s[i]*(1+.12*np.cos(k*4)); e = c[i]+(np.stack([np.cos(k)*rr, np.sin(k)*rr, .25*rr], 1))@Rm.T; q = len(f.q); f.quads(np.stack([np.broadcast_to(c[i], (8, 3)), e[:-1], e[1:], e[1:]], 1), np.stack([np.zeros((8, 2)), np.stack([np.cos(k), np.sin(k)], 1)[:-1], np.stack([np.cos(k), np.sin(k)], 1)[1:], np.stack([np.cos(k), np.sin(k)], 1)[1:]], 1)); teinte(f, q, g.random(), .3)
    if fleurs:
        for i in range(int(w*13)):
            o = C.P(u+g.uniform(-.46, .46)*w, z+.2+abs(g.normal(0, .05)), .15+g.normal(0, .07)); q = len(r.q)
            for m in range(14): v = g.normal(0, 1, 3); v /= np.linalg.norm(v); v[2] = abs(v[2])*.8; Rm = vers(v+1e-3); t = .013; r.quads([o+v*.028+np.array([[-t, -t, 0], [t, -t, 0], [t, t, .004], [-t, t, 0]])@Rm.T])
            teinte(r, q, g.random(), 0.)


def herbes(L, g, pts, relief):
    f = L('Herbes', 'feuille')
    for x, y in pts:
        for k in range(g.integers(5, 14)):
            a = g.uniform(0, 6.28); d = np.array([np.cos(a), np.sin(a), 0]); h = g.uniform(.04, .13); o = np.array([x+g.normal(0, .03), y+g.normal(0, .02), float(relief(x, y))-.03]); w = np.cross(d, UP)*.004; t = np.linspace(0, 1, 4)[:, None]; m = o+UP*h*t+d*h*.55*t**2; e = (1-t*.92); q = len(f.q); f.grille(np.stack([m-w*e, m+w*e], 1), np.zeros((4, 2, 2))); teinte(f, q, g.random(), .6)


def paille(L, g, centres, relief):
    p = L('Brins de paille', 'paille')
    for x, y, r, n in centres:
        X = g.normal(x, r, n); Y = g.normal(y, r*.6, n); a = g.uniform(0, 3.14, n); l = g.uniform(.05, .17, n); w = .0021
        d = np.stack([np.cos(a), np.sin(a), g.normal(0, .06, n)], 1)*l[:, None]/2; c = np.stack([X, Y, relief(X, Y)+.009+g.uniform(0, .008, n)], 1); s = np.stack([-np.sin(a), np.cos(a), 0*a], 1)*w; q = len(p.q); p.quads(np.stack([c-d-s, c+d-s, c+d+s, c-d+s], 1), tuile=.6); teinte(p, q, .7, 0.)


def seau(L, c, r=.15, h=.27, plein=True, g=None):
    m, f = Piece(), Piece()
    for k in range(11):
        u = np.linspace(k, k+.94, 3)/11*2*np.pi; z = np.array([0, h*.5, h]); rr = r*(.82+.18*z/h); m.grille(np.stack([rr[:, None]*np.cos(u), rr[:, None]*np.sin(u), np.broadcast_to(z[:, None], (3, 3))], -1), envers=True, tuile=1.4); m.grille(np.stack([(rr-.016)[:, None]*np.cos(u), (rr-.016)[:, None]*np.sin(u), np.broadcast_to(z[:, None], (3, 3))], -1), tuile=1.4)
    m.tourne((0, 0, .02), [(r*.8, 0), (0, 0)][::1], 12)
    for t in (.16, .78): q = r*(.82+.18*t)+.003; f.tourne((0, 0, t*h), [(q-.003, 0), (q, 0), (q, .026), (q-.003, .026)], 18, .8)
    a = np.linspace(0, np.pi, 14); tige(f, np.stack([r*1.0*np.cos(a), .35*r*np.sin(a)*.6, h-.03+r*.95*np.sin(a)], 1), .005); L('Seaux', 'bois gris').plus(m.pose(None, c)); L('Seaux Fer', 'fer').plus(f.pose(None, c))
    if plein: L('Eau des seaux', 'eau seau').tourne((c[0], c[1], c[2]+h*.8), [(r*.94, 0), (0, 0)], 16)


def caisse(L, g, c, a, t=(.62, .44, .36)):
    p = Piece(); w, d, h = t
    for k in range(3):
        z = (k+.5)*h/3
        for s in (-1, 1): p.bloc((0, s*d/2, z), (w, .018, h/3-.008), None, .004, .002, int(g.integers(999)), 1.4, 0); p.bloc((s*w/2, 0, z), (.018, d, h/3-.008), None, .004, .002, int(g.integers(999)), 1.4, 1)
    for x in (-1, 1):
        for y in (-1, 1): p.bloc((x*(w/2-.03), y*(d/2-.026), h/2), (.04, .035, h), None, .004, .001, 3, 1.4, 2)
    p.bloc((0, 0, .02), (w-.03, d-.03, .02), None, .003, 0, 5, 1.4, 0); L('Caisses', 'bois gris').plus(p.pose(rot(UP, a), c))


def enseigne(L, c, n, dessin, g):
    """Panneau de chene pendu a une potence, avec un relief decoupe des deux cotes."""
    f = L('Enseignes Fer', 'fer'); p = L('Enseignes', 'porte'); c, n = np.asarray(c, float), np.asarray(n, float); u = np.cross(UP, n); R = np.stack([n, u, UP], 1)
    f.bloc(c+n*.012+UP*.1, (.024, .06, .5), R, .005, 0, 1, .8); tige(f, [c+UP*.24, c+n*.45+UP*.25, c+n*.86+UP*.24], .013); a = np.linspace(0, 1, 10)[:, None]; tige(f, c-UP*.1+n*.55*a+UP*.32*a**2, .009); t = np.linspace(0, 2.6*np.pi, 22); tige(f, c+n*.86+UP*.24+(n*np.sin(t)[:, None]-UP*(1-np.cos(t))[:, None])*np.linspace(.045, .01, 22)[:, None], .008)
    m = c+n*.5-UP*.08
    for s in (-.2, .2): tige(f, [m+n*s+UP*.33, m+n*s+UP*.2], .004)
    for k in range(3): p.bloc(m+UP*(-.13+.13*k), (.6-.05*(k != 1), .034, .126), R, .006, .002, int(g.integers(999)), 1.4, 0)
    for s in (-1, 1):
        q = m+u*s*.026
        if dessin == 'enclume':
            for x, z, l, h in ((0, .055, .32, .075), (.02, 0, .13, .06), (.02, -.055, .24, .05)): f.bloc(q+n*x+UP*z, (l, .02, h), R, .008, .001, 3, .8)
            b = np.array([[.16, .09], [.27, .075], [.16, .02]]); f.quads([[q+n*x+UP*z+u*s*.01 for x, z in (*b, b[-1])][::-int(s)]])
        else:
            f.tourne(q-UP*.09, [(.055, 0), (.06, .02), (.052, .1), (.062, .17), (.056, .17), (.0, .15)][::1], 14, .8); a = np.linspace(-.5*np.pi, .5*np.pi, 9); tige(f, q-UP*.0+n*(.055+.045*np.cos(a))[:, None]+UP*(.05*np.sin(a))[:, None], .008)


def table(L, g, c, a, l=1.7):
    b = Piece()
    for k in range(3): b.bloc((0, (k-1)*.215, .75), (l-.03*(k % 2), .207, .045), None, .008, .003, int(g.integers(999)), 1.5, 0)
    for x in (-l*.36, l*.36): b.poutre((x, -.24, .72), (x, -.3, 0), .07, use=.003).poutre((x, .24, .72), (x, .3, 0), .07, use=.003).poutre((x, -.28, .3), (x, .28, .3), .05, .07, use=.002)
    b.poutre((-l*.36, 0, .3), (l*.36, 0, .3), .05, .07, use=.003)
    for y in (-.62, .62):
        b.bloc((0, y, .44), (l*.96, .25, .042), None, .008, .003, int(g.integers(999)), 1.5, 0)
        for x in (-l*.37, l*.37):
            for s in (-1, 1): b.poutre((x, y+s*.06, .42), (x*1.06, y+s*.12, 0), .045, use=.002)
    k = len(L('Tables', 'bois gris').q); L('Tables', 'bois gris').plus(b.pose(rot(UP, a), c)); teinte(L('Tables', 'bois gris'), k, g.random())


def charrette(L, g, c, a):
    R = rot(UP, a); c = np.asarray(c, float); b = Piece()
    for y in (-.42, .42): b.poutre((-1.2, y, .72), (1.95, y*.72, .62), .075, .09, use=.005)
    for k in range(9): b.bloc((-1.1+k*.24, 0, .79), (.225, 1.06, .03), None, .005, .003, int(g.integers(999)), 1.5, 1)
    for y in (-.54, .54):
        for z in (.93, 1.12): b.poutre((-1.2, y, z), (.98, y, z), .025, .13, use=.004)
        for x in (-1.1, -.1, .9): b.poutre((x, y*1.03, .7), (x, y*1.1, 1.25), .05, use=.003)
    b.poutre((0, -.78, .52), (0, .78, .52), .08, use=.002).poutre((1.3, 0, .62), (1.25, .02, 0), .05, use=.004); L('Charronnerie', 'bois gris').plus(b.pose(R, c))
    for y in (-.7, .7): roue(L, c+R@np.array([0, y, .52]), R@rot([1, 0, 0], np.pi/2), .52, 12)


def rue(L, g, relief):
    feux = []; bas = lambda x, y, e=0.: (x, y, float(relief(x, y))+e); t = L('Tonneaux', 'bois gris'); f = L('Tonneaux Fer', 'fer')
    lanterne(L, feux, (-.62, -2.17, 2.62), S, 1.); lanterne(L, feux, (11.02, -3.05, 2.75), O, 1.1); lanterne(L, feux, (4.02, -6.29, 2.45), N, .85); lanterne(L, feux, (-8.6, -1.7, 2.5), O, .9)
    enseigne(L, (1.05, -2.52, 2.98), S, 'enclume', g); enseigne(L, (10.62, -5.55, 3.2), O, 'chope', g)
    # Devant la forge : baquet de trempe, meule, roue a referrer, bois, charbon
    C = Cadre((-4., -2.2, 0), E); b = L('Baquet', 'bois gris'); x0, y0 = 1.02, -2.62; z0 = float(relief(x0, y0))
    for s in (-1, 1): b.bloc((x0, y0+s*.24, z0+.27), (1.25, .05, .44), None, .012, .005, 4+s, 1.5, 0); b.bloc((x0+s*.6, y0, z0+.27), (.05, .44, .42), None, .012, .004, 9+s, 1.5, 1); b.bloc((x0+s*.42, y0, z0+.03), (.1, .6, .1), None, .012, .004, 12+s, 1.5, 1)
    L('Eau du baquet', 'eau seau').quads([[(x0-.58, y0-.22, z0+.42), (x0+.58, y0-.22, z0+.42), (x0+.58, y0+.22, z0+.42), (x0-.58, y0+.22, z0+.42)]])
    for s in (-1, 1): L('Baquet Fer', 'fer').bloc((x0+s*.42, y0-.27, z0+.27), (.045, .012, .45), None, .003, 0, 3, .8)
    roue(L, bas(3.15, -2.44, .5), vers((0.12, -1., .28)), .5, 12); roue(L, bas(2.55, -2.52, .43), vers((-.1, -1., .36)), .43, 10); buches(L, g, bas(-3.85, -2.24), E, S, 1.15, 1.05)
    tonneau(t, f, bas(-.42, -2.6), .29, .84, None, 2); tonneau(t, f, bas(3.55, -2.75), .31, .9, None, 5); seau(L, bas(.1, -2.75), plein=True); seau(L, bas(-2.55, -2.55), .14, .25, False)
    k = L('Fers a cheval', 'fer'); pose(L('Rateliers', 'chene'), C, 6.85, 1.75, .09, (.95, .05, .09), g, .008, 0)
    for i in range(6): a = np.linspace(-.35, np.pi+.35, 13); o = C.P(6.47+i*.155, 1.66, .125); pr = np.array([[-.012, -.004], [.012, -.004], [.012, .004], [-.012, .004]]); k.balaye(o+np.stack([.052*np.cos(a), 0*a+g.normal(0, .004), .06*np.sin(a)-.02], 1), pr, tuile=.6, haut=S)
    # Voisins
    tonneau(t, f, bas(7.35, -2.62), .28, .8, None, 7); buches(L, g, bas(4.98, -6.28), O, N, .95, .9); buches(L, g, bas(-1.0, -6.25), O, N, 1.35, 1.15); tonneau(t, f, bas(-3.2, -5.92), .3, .86, None, 9); tonneau(t, f, bas(-7.9, -2.66), .27, .78, None, 3)
    caisse(L, g, bas(6.2, -5.98), .1); caisse(L, g, (6.24, -5.98, float(relief(6.2, -5.98))+.37), -.12, (.5, .4, .3)); caisse(L, g, bas(-5.2, -2.62), .06)
    for x, y, U, w in ((-1.95, -6.0, O, 1.2), (6.75, -2.55, E, 1.1)): B = L('Bancs', 'bois gris'); z = float(relief(x, y)); B.bloc((x, y, z+.45), (w, .3, .055), None, .01, .005, 5, 1.5, 0); [B.bloc((x+s*w*.36, y, z+.21), (.07, .26, .42), None, .01, .004, 6+s, 1.5, 2) for s in (-1, 1)]
    seau(L, bas(-1.3, -5.98), .14, .25, False)
    # Terrasse de la taverne
    table(L, g, bas(10.05, -6.9), 1.57); table(L, g, bas(9.85, -1.75), 1.5, 1.5)
    for x, y, r in ((10.72, -4.95, .31), (10.68, -5.55, .31), (10.6, -2.95, .28)): tonneau(t, f, bas(x, y), r, r*2.85, None, int(x*9+y*7))
    # Place du marche
    h = np.random.default_rng(23)
    for x, y, a, m, q, raye in ((-17.5, 1.5, 1.57, 'toile claire', etals.pains, False), (-17.5, 6.5, 1.57, 'toile rayee', etals.poterie, True), (-11.6, 7.5, -1.57, 'toile claire', etals.fruits, False), (-11.6, 2.6, -1.57, 'toile guede', etals.legumes, False)): etals.etal(L, h, bas(x, y), a, m, q, raye)
    charrette(L, g, bas(-13.6, 9.4), .5); p = L('Puits', 'moellon'); a = np.linspace(0, 2*np.pi, 15)
    for j in range(4):
        for i in range(14): b_ = a[i]+.22*(j % 2); q = len(p.q); p.bloc((-14.5+.8*np.cos(b_), 3+.8*np.sin(b_), .1+j*.2), (.24, .34, .19), rot(UP, b_), .03, .012, i+20*j, 1.3); teinte(p, q, g.random(), .3)
    b = L('Puits Bois', 'chene')
    for s in (-1, 1): b.poutre((-14.5+s*.85, 3, 0), (-14.5+s*.85, 3, 2.1), .13, use=.005)
    b.poutre((-15.5, 3, 2.05), (-13.5, 3, 2.05), .13, use=.005).poutre((-15.3, 3, 1.45), (-13.7, 3, 1.45), .1, use=.003); tige(L('Puits Corde', 'jute'), [(-14.5, 3, 1.45), (-14.5, 3, .5)], .014, .4)
    # Vegetation : lierre au pignon, jardinieres, touffes au pied des murs
    lierre(L, g, Cadre((3.66, -2.24, 0), E), 3.72, 4.6, 1.15, 5200, .06); lierre(L, g, Cadre((-6.03, -6.3, 0), O), .25, 4.4, 1., 4200, .06)
    jardiniere(L, g, Cadre((3.66, -2.62, 0), E), 1.2, 3.38, .85); jardiniere(L, g, Cadre((1.2, -6.7, 0), O), 3.4, 3.38, .9); jardiniere(L, g, Cadre((-4., -2.62, 0), E), 1.35, 3.68, .9, False); jardiniere(L, g, Cadre((10.7, -.95, 0), S), 3.7, 3.78, 1.4)
    pts = [(x, -2.27+g.normal(0, .02)) for x in np.r_[g.uniform(-8.5, 7.6, 70)]]+[(x, -6.25+g.normal(0, .02)) for x in g.uniform(-9, 10.3, 80)]+[(10.55, y) for y in g.uniform(-8, -1.5, 14)]; herbes(L, g, pts, relief)
    paille(L, g, [(-1.3, -3.2, .8, 420), (2.6, -3.1, .7, 260), (-4.2, -4.6, 1.2, 260), (6.5, -4.9, 1.1, 220), (9.6, -4.2, .9, 200)], relief)
    feux += [dict(p=[1., -2.75, 1.6], f=1.5), dict(p=[-.9, -2.9, .9], f=.0), dict(p=[10.1, -2.3, 1.6], f=1.2), dict(p=[10.1, -6.5, 1.6], f=1.5), dict(p=[6.3, -2.75, 1.5], f=.55), dict(p=[-.35, -5.8, 1.45], f=.55), dict(p=[2.57, -5.85, 1.5], f=.5), dict(p=[9.25, 20.2, 1.8], f=5.)]; return [q for q in feux if q['f'] > 0]
