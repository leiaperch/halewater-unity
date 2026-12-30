"""Reperes de feux et de fumees, en axes Unity. Argument : dossier de sortie."""
import json, sys
F = [f for q in ('rue', 'loin') for f in json.load(open(f'sortie/{q}.json'))['fumees']]; o = json.load(open('sortie/objets.json'))
json.dump(dict(feux=[dict(x=q['p'][0], y=q['p'][2], z=q['p'][1], force=q['f'], flamme=q.get('flamme', 0)) for q in o['feux']], fumees=[dict(x=f[0], y=f[2], z=f[1]) for f in F]), open(sys.argv[1]+'/reperes.json', 'w'))
