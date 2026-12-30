"""Écrit un .vper par personnage (maillage, os, clés du visage, clips) et ses textures. Le modèle d'origine n'est jamais retouché."""
import json, sys, numpy as np
from pathlib import Path
from perso import Perso, qmul, qinv, qrot
from geste_forge import geste, de_mat, COUPS
ICI = Path(__file__).resolve().parent; ART = ICI.parents[1] / 'Assets/_Project/Art/Personnages'; ART.mkdir(exist_ok=True)
CALME = ['breathing_idle', 'unarmed_idle', 'looking_around', 'talking', 'talking_question', 'agreeing', 'thinking', 'weight_shift', 'walking']
# nom : (modèle, clips à lui, clips repris d'un autre, modèle prêteur)
H = lambda n, *plus: ('habitants/' + n, CALME + list(plus), [], None)
QUI = {
    'apprenti': H('apprenti', 'box_idle', 'yawn', 'laughing'), 'baigneuse': H('baigneuse', 'box_idle', 'laughing'), 'clerc': H('clerc', 'bored', 'fast_walk'), 'crieur': H('crieur', 'arguing', 'yelling', 'pointing'),
    'curiste': H('curiste', 'sad_idle', 'old_man_walk', 'warming_hands'), 'garde': H('garde', 'arguing', 'salute', 'pointing'), 'lavandiere': H('lavandiere', 'kneeling_idle', 'box_idle', 'laughing'), 'maraichere': H('maraichere', 'pointing', 'laughing', 'warming_hands'),
    'novice': H('novice', 'praying', 'looking_distance'), 'passeur': H('passeur', 'looking_distance', 'warming_hands', 'bored'), 'tavernier': H('tavernier', 'bartending', 'drinking', 'laughing'),
    'reine': ('habitants/reine', ['agreeing', 'breathing_idle', 'looking_distance', 'old_man_walk', 'sad_idle', 'unarmed_idle'], [], None),
    'hester': ('habitants/hester', ['agreeing', 'breathing_idle', 'looking_around', 'talking', 'talking_question', 'unarmed_idle', 'walking', 'weight_shift'], ['laughing'], 'habitants/maraichere'),
    'ilse': ('habitants/ilse', ['unarmed_idle', 'walking'], ['breathing_idle', 'talking', 'talking_question', 'agreeing', 'looking_around', 'weight_shift', 'warming_hands'], 'habitants/maraichere'),
    'lysandre': ('habitants/lysandre', ['unarmed_idle', 'walking'], ['breathing_idle', 'talking', 'talking_question', 'agreeing', 'looking_around', 'laughing', 'weight_shift', 'drinking'], 'habitants/tavernier'),
    'orvane': ('habitants/orvane', ['unarmed_idle', 'walking'], ['breathing_idle', 'talking', 'talking_question', 'agreeing', 'thinking', 'looking_around', 'weight_shift'], 'habitants/clerc'),
    'mira': ('mira_rig', ['unarmed_idle', 'walking', 'button_pushing'], ['breathing_idle', 'talking', 'talking_question', 'agreeing', 'thinking', 'looking_around', 'weight_shift'], 'habitants/maraichere'),
    'julian': ('julian_t_rig', ['unarmed_idle', 'walking'], ['breathing_idle', 'talking', 'talking_question', 'agreeing', 'thinking', 'looking_around', 'weight_shift'], 'habitants/clerc'),
    'bran': ('bran_rig', ['unarmed_idle', 'walking'], ['breathing_idle', 'talking', 'talking_question', 'agreeing', 'looking_around', 'laughing', 'weight_shift', 'arm_stretching'], 'habitants/tavernier'),
}
def matiere(m):
    """Une texture par rôle ; les matières unies partagent la couleur des sommets."""
    n = m.get('name', ''); t = 'baseColorTexture' in m['pbrMetallicRoughness']
    if not t: return 'uni'
    return 'corps' if n.startswith('tripo') else 'yeux' if n == 'oeil' else 'peau'
def ecrire(nom):
    chemin, siens, repris, preteur = QUI[nom]; p = Perso(chemin); g = p.G.g; blob = bytearray(); X = (0, 0, 0)
    def range_(a, t): a = np.asarray(a, t); d = len(blob); blob.extend(a.tobytes()); blob.extend(b'\0' * (-len(blob) % 4)); return d
    clips = {c: p.clip(c, c in ('walking', 'old_man_walk', 'fast_walk')) for c in siens}
    if repris:
        s = Perso(preteur)
        for c in repris: clips[c] = p.recible(s, c)
    acc = []
    if nom == 'bran':
        f = geste(p, clips['breathing_idle'], 30); clips['forge'] = f
        for c, a in f['acc'].items(): i = p.k[a['os']]; acc.append(dict(os=i, nom='marteau' if c == 'Right' else 'pince', p=[float(v) for v in a['centre']], q=[float(v) for v in qmul(qinv(p.rq[i]), de_mat(a['rep'] * [1, 1, 1 if np.linalg.det(a['rep']) > 0 else -1]))]))
    ordre = {}; images = {}; mats = []
    for m, tri in p.S:
        mat = g['materials'][m]; r = matiere(mat); cle = r if r in ('uni', 'yeux') else mat['name']
        if cle not in ordre:
            ordre[cle] = []; tx = {}
            pb = mat['pbrMetallicRoughness']
            for k, q in (('couleur', pb.get('baseColorTexture')), ('masque', pb.get('metallicRoughnessTexture')), ('normale', mat.get('normalTexture'))):
                if q is None or r == 'uni': continue
                im = g['textures'][q['index']]['source']; im = g['textures'][q['index']].get('source', im)
                if im not in images:
                    v = g['bufferViews'][g['images'][im]['bufferView']]; d = p.G.B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]; f = f"{nom}_{r}{'' if sum(x['role'] == r for x in mats) == 0 else sum(x['role'] == r for x in mats) + 1}_{k}.jpg"; (ART / f).write_bytes(d); images[im] = f
                tx[k] = images[im][:-4]
            mats.append(dict(role=r, cle=cle, rugosite=float(pb.get('roughnessFactor', 1)), metal=float(pb.get('metallicFactor', 1)), couleur=tx.get('couleur', ''), masque=tx.get('masque', ''), normale=tx.get('normale', '')))
        ordre[cle].append(tri)
    # Les faces rangées par matière.
    tris = []; deb = 0
    for m in mats: T = np.concatenate(ordre[m.pop('cle')]); m['debut'] = deb; m['nombre'] = len(T) * 3; deb += len(T) * 3; tris.append(T)
    ent = dict(nom=nom, sommets=len(p.V), taille=float(np.percentile(p.V[:, 1], 99.95)), yeux=float(p.rp[p.k['Head'], 1]), tete=p.k['Head'], cou=p.k['Neck'], os=p.noms, parents=[int(i) for i in p.parents], matieres=mats, accessoires=acc, coups=COUPS if nom == 'bran' else [],
        dPos=range_(p.V, '<f4'), dNor=range_(p.N, '<f4'), dUv=range_(p.U, '<f4'), dCoul=range_(np.clip(p.C, 0, 1) * 255, 'u1'), dOs=range_(p.J, 'u1'), dPoids=range_(p.W, '<f4'), dTri=range_(np.concatenate(tris), '<i4'), indices=deb, dReposP=range_(p.rp, '<f4'), dReposQ=range_(p.rq, '<f4'),
        cles=[dict(nom=k, n=len(v[0]), debut=range_(v[0], '<i4'), dPos=range_(v[1], '<f4'), dNor=range_(v[2], '<f4')) for k, v in p.K.items()],
        clips=[dict(nom=k, duree=float(c['d']), images=len(c['h']), avance=float(c['avance']), dHanche=range_(c['h'], '<f4'), dRot=range_(np.round(c['L'] * 32767), '<i2')) for k, c in clips.items()])
    j = json.dumps(ent).encode(); j += b' ' * (-len(j) % 4); (ART / f'{nom}.vper').write_bytes(np.array([len(j)], '<i4').tobytes() + j + blob)
    print(nom, len(p.V), 'sommets', len(blob) // 1024, 'Ko', [m['role'] for m in mats], 'marche', round(clips.get('walking', clips.get('old_man_walk'))['avance'], 2))
if __name__ == '__main__':
    for n in sys.argv[1:] or QUI: ecrire(n)
