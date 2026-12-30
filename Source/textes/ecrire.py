"""dialogues.txt + recit.json -> Assets/_Project/Resources/recit.json. Refuse toute réponse sans suite, tout nœud perdu et tout drapeau jamais posé."""
import json, re, sys
from pathlib import Path
ici = Path(__file__).parent; D = []; d = n = None
for num, l in enumerate((ici/'dialogues.txt').read_text(encoding='utf-8').splitlines(), 1):
    l = l.strip()
    if not l: continue
    if l[0] == '@': i, q = l[1:].split('|'); d = dict(id=i, qui=q, entrees=[], noeuds=[]); D.append(d); n = None
    elif l[0] == '>': c, v = l[1:].split('->'); d['entrees'].append(dict(si=c.strip(), va=v.strip()))
    elif l[0] == '#': n = dict(id=l[1:].strip(), texte='', reponses=[]); d['noeuds'].append(n)
    elif l[0] == '-' and n: p = [x.strip() for x in l[1:].split('|')]+['', '', '']; n['reponses'].append(dict(texte=p[0], va='' if p[1] == 'fin' else p[1], si=p[2], pose=p[3]))
    else: n['texte'] += (' ' if n['texte'] else '')+l
R = json.loads((ici/'recit.json').read_text(encoding='utf-8')); R['dialogues'] = D
poses, lus, erreurs = {'cle', 'entree'}, set(), []
f = lambda s: [x.strip().lstrip('!') for x in s.split(',') if x.strip()]
for d in D:
    ids = {n['id'] for n in d['noeuds']}; vus = {e['va'] for e in d['entrees']}
    for e in d['entrees']: lus |= set(f(e['si']))
    if d['entrees'][-1]['si']: erreurs.append(d['id']+' : pas d\'entrée par défaut')
    for n in d['noeuds']:
        if not n['reponses'] or not n['texte']: erreurs.append(f"{d['id']}/{n['id']} vide")
        if all(r['si'] for r in n['reponses']): erreurs.append(f"{d['id']}/{n['id']} sans réponse sûre")
        for r in n['reponses']: vus |= {r['va']} if r['va'] else set(); lus |= set(f(r['si'])); poses |= set(f(r['pose']))
    erreurs += [f"{d['id']}/{x} absent" for x in vus-ids]+[f"{d['id']}/{x} jamais atteint" for x in ids-vus]
for k in ('objectifs', 'suites'):
    for o in R[k]: lus |= set(f(o['si']))
for o in R['poses']: lus |= set(f(o['si'])); poses.add(o['pose'])
poses |= {t['id'] for t in R['textes']}; erreurs += ['drapeau jamais posé : '+x for x in lus-poses]
erreurs += ['tiret cadratin'] if re.search('[—–]', json.dumps(R, ensure_ascii=False)) else []
L = json.loads((ici/'relations.json').read_text(encoding='utf-8')); R['relations'], R['chargements'] = L['relations'], L['chargements']
noeuds = {d['id']+'/'+n['id']: n for d in D for n in d['noeuds']}; connus = set(noeuds) | poses
M = json.loads((ici/'maison.json').read_text(encoding='utf-8')); R |= M; places = {p['id'] for p in M['places']}
for o in M['objets']:
    if o['place'] not in places or not (o.get('si') or o.get('de')) or o.get('de') and o['de'] not in {r['id'] for r in L['relations']}: erreurs.append('objet mal rangé : '+o['id'])
erreurs += [f"{o['id']} : fait inconnu {x}" for o in M['objets']+M['courrier'] for x in f(o.get('si', '')) if x not in connus]
erreurs += ['tiret cadratin'] if re.search('[—–]', json.dumps(M, ensure_ascii=False)) else []
for h, qui in L['humeurs'].items():
    for x in qui.split(','):
        if x not in noeuds: erreurs.append('humeur sans réplique : '+x)
        else: noeuds[x]['humeur'] = h
for r in L['relations']:
    if r['id'] not in {d['id'] for d in D}: erreurs.append('relation sans personnage : '+r['id'])
    erreurs += [f"{r['id']} : fait inconnu {x}" for x in f(r['aides'])+f(r['brouilles'])+[q['si'] for q in r['notes']] if x not in connus]
erreurs += ['personnage sans relation : '+d['id'] for d in D if d['id'] not in {r['id'] for r in L['relations']}]
erreurs += ['tiret cadratin'] if re.search('[—–]', json.dumps(L, ensure_ascii=False)) else []
s = ici.parents[1]/'Assets/_Project/Resources'; s.mkdir(exist_ok=True); (s/'recit.json').write_text(json.dumps(R, ensure_ascii=False, indent=0), encoding='utf-8')
print(len(D), 'personnages,', sum(len(d['noeuds']) for d in D), 'répliques,', len(R['textes']), 'textes'); print('\n'.join(erreurs) or 'aucune erreur'); sys.exit(bool(erreurs))
