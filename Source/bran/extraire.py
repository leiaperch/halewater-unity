"""Extrait Bran du fichier d'origine (lecture seule) : sommets, triangles, UV, poids, os au repos, bouche et yeux.
blender -b --factory-startup -P extraire.py -- dossier modele.blend"""
import sys
import bpy
import numpy as np
D = sys.argv[sys.argv.index('--')+1]
bpy.ops.wm.open_mainfile(filepath=sys.argv[sys.argv.index('--')+2])
A = bpy.data.objects['bran_rig']; A.data.pose_position = 'REST'; bpy.context.view_layer.update(); os_ = [b.name for b in A.data.bones]; r = {}
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    m = o.data; m.calc_loop_triangles(); M = np.array(o.matrix_world); n = len(m.vertices); v = np.empty(n*3); m.vertices.foreach_get('co', v); v = v.reshape(-1, 3)@M[:3, :3].T+M[:3, 3]
    t = np.empty(len(m.loop_triangles)*3, 'i4'); m.loop_triangles.foreach_get('vertices', t); l = np.empty(len(t), 'i4'); m.loop_triangles.foreach_get('loops', l); u = np.zeros(len(m.loops)*2); m.uv_layers and m.uv_layers[0].data.foreach_get('uv', u)
    q = np.empty(len(m.loop_triangles), 'i4'); m.loop_triangles.foreach_get('material_index', q); w = np.zeros((n, len(os_)), 'f4'); g = {k.index: os_.index(k.name) for k in o.vertex_groups if k.name in os_}
    for i, s in enumerate(m.vertices):
        for e in s.groups:
            if e.group in g: w[i, g[e.group]] = e.weight
    if o.parent_bone: w[:, os_.index(o.parent_bone)] = 1
    r |= {o.name+'_V': v, o.name+'_T': t.reshape(-1, 3), o.name+'_U': u.reshape(-1, 2)[l].reshape(-1, 3, 2), o.name+'_W': w, o.name+'_Q': q}; print(o.name, n, len(q), [x.name for x in m.materials], v.min(0).round(3), v.max(0).round(3), w.sum(1).min().round(2))
    for x in m.materials:
        for k in x.node_tree.nodes if x and x.node_tree else ():
            if k.type == 'TEX_IMAGE' and k.image: print('  ', x.name, k.image.name, tuple(k.image.size), [(y.to_node.type, y.to_socket.name) for y in k.outputs[0].links])
r['os'] = np.array(os_); r['parents'] = np.array([os_.index(b.parent.name) if b.parent else -1 for b in A.data.bones]); r['repos'] = np.array([np.array(A.matrix_world@b.matrix_local) for b in A.data.bones]); np.savez(D+'/bran.npz', **r)
for i in bpy.data.images:
    if i.size[0] > 256: i.filepath_raw = f'{D}/src_{i.name.split(".")[0]}.png'; i.file_format = 'PNG'; i.save(); print(i.name, tuple(i.size))
