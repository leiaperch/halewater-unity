"""Lumiere cuite en couleur, par sommet : ciel photographie et rebonds du soleil (rvb), flammes (a), soleil direct (5e valeur) ; le rouge du sommet recoit la part de ciel visible.
blender -b --factory-startup -P cuisson.py -- dossier cibles echantillons [occulteurs] [feux] [prefixes d'occulteurs ignores]    noms sans extension, separes par des virgules"""
import bpy, json, os, sys, time
import numpy as np
from mathutils import Vector
D, CIBLES, N, PLUS, LUMIERES, SAUF = (lambda a: a+['', '', ''][len(a)-3:])(sys.argv[sys.argv.index('--')+1:]); SAUF = tuple(filter(None, SAUF.split(','))); N = int(N); t0 = time.time(); ICI = os.path.dirname(os.path.abspath(__file__))
CIEL = json.load(open(ICI+'/ciel.json')); R = {m['nom']: m['cible'] for m in json.load(open(ICI+'/../matieres.json'))['matieres']}
if os.path.exists(f'{D}/{CIBLES}.json'): CIEL['soleil'] = json.load(open(f'{D}/{CIBLES}.json')).get('piece', {}).get('soleil') or CIEL['soleil']
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; S.render.engine = 'CYCLES'; c = S.cycles; c.max_bounces = 4; c.diffuse_bounces = 4; c.glossy_bounces = 0; c.use_denoising = False; c.use_adaptive_sampling = False; c.sample_clamp_indirect = 6
SANS = ('verre', 'lueur', 'filet'); FERME = ('vitre',)
def forme(nom, morceaux):
    """Une seule forme par lot : Cycles recharge toute la scene a chaque objet cuit."""
    dec = np.cumsum([0]+[len(m[0]) for m in morceaux]); v = np.concatenate([m[0]+m[1]*.004 for m in morceaux]); no = np.concatenate([m[1] for m in morceaux]); i = np.concatenate([m[2]+d for m, d in zip(morceaux, dec)]); s, t = len(v), len(i)
    me = bpy.data.meshes.new(nom); me.vertices.add(s); me.vertices.foreach_set('co', v.astype('f4').ravel()); me.loops.add(t*3); me.loops.foreach_set('vertex_index', i.astype('i4').ravel()); me.polygons.add(t); me.polygons.foreach_set('loop_start', np.arange(0, t*3, 3, 'i4'))
    noms = sorted({m[3] for m in morceaux})
    for q in noms:
        m = bpy.data.materials.get(q) or bpy.data.materials.new(q); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs[0].default_value = (*R.get(q, (.03, .03, .03)), 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; me.materials.append(m)
    me.polygons.foreach_set('material_index', np.concatenate([np.full(len(m[2]), noms.index(m[3]), 'i4') for m in morceaux])); me.update(calc_edges=True); me.normals_split_custom_set_from_vertices(no.tolist())
    me.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); ob = bpy.data.objects.new(nom, me); S.collection.objects.link(ob); return ob, dec
def charge(f, lots):
    d = open(f'{D}/{f}.vmsh', 'rb').read(); n = int(np.frombuffer(d, '<i4', 1)[0]); H = json.loads(d[4:4+n]); r = []
    for o in H['objets']:
        if o['matiere'] in SANS or (f in PLUS.split(',') and SAUF and o['nom'].startswith(SAUF)): r.append(None); continue
        p = 4+n+o['debut']; s, t = o['sommets'], o['triangles']; v = np.frombuffer(d, '<f4', s*3, p).reshape(-1, 3)[:, [0, 2, 1]]; no = np.frombuffer(d, '<f4', s*3, p+s*12).reshape(-1, 3)[:, [0, 2, 1]]; i = np.frombuffer(d, '<i4', t*3, p+s*44).reshape(-1, 3)[:, [0, 2, 1]]
        k = 'plus' if f in PLUS.split(',') else 'eau' if o['matiere'] in ('flaque', 'eau seau', 'eau thermale') else 'vitres' if o['matiere'] in FERME else 'corps'; lots.setdefault(k, []).append((v, no, i, o['matiere'])); r.append((k, len(lots[k])-1, v, no, i))
    return d[4+n:], H, r
LOTS = {}; F = {c_: charge(c_, LOTS) for c_ in CIBLES.split(',')}
for c_ in filter(None, PLUS.split(',')): charge(c_, LOTS)
FO = {k: forme(k, m) for k, m in LOTS.items()}
if 'eau' in FO: FO['eau'][0].visible_diffuse = FO['eau'][0].visible_shadow = False
print(f'charge {time.time()-t0:.0f}s', flush=True)
# Ciel : la photo, orientee et relevee comme dans Ciel.shader ; le bas est ferme par la brume.
ph = bpy.data.images.load(ICI+'/../../Assets/_Project/Art/Ciel/couchant.hdr'); W, HH = ph.size; P = np.empty(W*HH*4, 'f4'); ph.pixels.foreach_get(P); P = P.reshape(HH, W, 4)[..., :3]; P = np.minimum(P, CIEL['plafond'])
w, h = 1024, 512; u, v = np.meshgrid((np.arange(w)+.5)/w, (np.arange(h)+.5)/h); az = (u-.5)*2*np.pi; el = (v-.5)*np.pi; dx, dy = -np.cos(az), np.sin(az); us = np.arctan2(dx, dy)/(2*np.pi); e = el/(np.pi/2); L = CIEL['leve']; vv = np.where(e <= L, np.maximum(e, 0)/L*.012, .012+(e-L)/(1-L)*.986)
im = P[np.clip((vv*HH).astype(int), 0, HH-1), (((us-CIEL['tour']+.5) % 1)*W).astype(int) % W]; bas = np.array(CIEL['brume']); im = np.where(e[..., None] < 0, bas*.5, im); env = bpy.data.images.new('env', w, h, alpha=False, float_buffer=True); env.colorspace_settings.name = 'Non-Color'; env.pixels.foreach_set(np.concatenate([im, np.ones((h, w, 1))], -1).astype('f4').ravel()); env.update(); env.pack()
wo = bpy.data.worlds.new('w'); S.world = wo; wo.use_nodes = True; nt = wo.node_tree; fond = nt.nodes['Background']; tx = nt.nodes.new('ShaderNodeTexEnvironment'); tx.image = env
l = bpy.data.lights.new('soleil', 'SUN'); l.angle = .03; lo = bpy.data.objects.new('soleil', l); S.collection.objects.link(lo); vers = np.array(CIEL['soleil']); lo.rotation_euler = Vector(-vers).to_track_quat('-Z', 'Y').to_euler(); l.color = CIEL['couleur']
FEUX = []
for q in [q for f in (LUMIERES or 'objets').split(',') for q in json.load(open(f'{D}/{f}.json'))['feux']]: a = bpy.data.lights.new('f', 'POINT'); a.energy = 14*q['f']; a.shadow_soft_size = q.get('r', .03); b = bpy.data.objects.new('f', a); b.location = q['p']; S.collection.objects.link(b); FEUX.append(b)
O = [FO[k][0] for k in ('corps', 'eau') if k in FO]; [o.select_set(True) for o in O]; bpy.context.view_layer.objects.active = O[0]
def passe(nom, n, ciel, soleil, feux, filtre):
    for k in list(nt.links):
        if k.to_node == fond and k.to_socket.name == 'Color': nt.links.remove(k)
    if ciel == 'photo': nt.links.new(tx.outputs[0], fond.inputs[0])
    fond.inputs[0].default_value = (1, 1, 1, 1); fond.inputs[1].default_value = 1. if ciel else 0.; l.energy = soleil*np.pi; lo.hide_render = not soleil
    for b in FEUX: b.hide_render = not feux
    c.samples = max(4, n); bpy.ops.object.bake(type='DIFFUSE', pass_filter=filtre, target='VERTEX_COLORS'); r = {}
    for o in O: x = np.empty(len(o.data.vertices)*4, 'f4'); o.data.color_attributes['c'].data.foreach_get('color', x); r[o] = x.reshape(-1, 4)[:, :3].copy()
    print(f'{nom} {time.time()-t0:.0f}s', flush=True); return r
A = passe('ciel', N, 'photo', 0, 0, {'DIRECT', 'INDIRECT'}); B = passe('rebonds', N//2, None, CIEL['force'], 0, {'INDIRECT'}); C = passe('flammes', N//2, None, 0, 1, {'DIRECT', 'INDIRECT'}); V = passe('ouverture', N//2, 'blanc', 0, 0, {'DIRECT'}); X = passe('soleil', N//8, None, 1., 0, {'DIRECT'})
def lisse(x, v, no, t):
    """Une moyenne avec les voisins proches et de meme orientation : le grain des tirages s'en va, les aretes restent."""
    e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); e = np.concatenate([e, e[:, ::-1]]); p = np.exp(-(np.linalg.norm(v[e[:, 0]]-v[e[:, 1]], axis=1)/.3)**2)*np.clip((no[e[:, 0]]*no[e[:, 1]]).sum(1), 0, 1)**4
    for _ in range(2):
        s = np.ones(len(v)); y = x.copy(); np.add.at(s, e[:, 0], p*.5); np.add.at(y, e[:, 0], x[e[:, 1]]*(p*.5)[:, None]); x = y/s[:, None]
    return x
for nom, (corps, H, r) in F.items():
    corps = bytearray(corps); plus = []; pos = len(corps); lum = []
    for o, x in zip(H['objets'], r):
        s = o['sommets']; Y = np.zeros((s, 6), 'f4')
        if x and x[0] in ('corps', 'eau'):
            ob, dec = FO[x[0]]; w = slice(dec[x[1]], dec[x[1]+1]); nl = np.clip(x[3]@vers, 0, 1); sol = X[ob][w, :1]/max(CIEL['couleur'][0], .01)/np.maximum(nl, .08)[:, None]; Y = lisse(np.concatenate([A[ob][w]+B[ob][w], C[ob][w, :1], np.clip(sol, 0, 1), np.clip(V[ob][w, :1], 0, 1)], 1), x[2], x[3], x[4]); q = o['debut']+s*32; y = np.frombuffer(corps, '<f4', s*3, q).reshape(-1, 3).copy(); y[:, 0] = Y[:, 5]; corps[q:q+s*12] = y.astype('<f4').tobytes(); lum.append(Y[:, :3].mean(0))
        o['lumiere'] = pos; b = Y[:, :5].astype('<f4').tobytes(); plus.append(b); pos += len(b)
    h_ = json.dumps(H).encode(); open(f'{D}/{nom}.cuit.vmsh', 'wb').write(np.array([len(h_)], '<i4').tobytes()+h_+bytes(corps)+b''.join(plus)); print('CUIT', nom, np.mean(lum, 0).round(3), f'{time.time()-t0:.0f}s', flush=True)
