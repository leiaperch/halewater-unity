"""Lecture brute d'un .vmsh : entete, corps, sommets et normales."""
import json
import numpy as np


def ouvre(f): d = open(f, 'rb').read(); n = int(np.frombuffer(d, '<i4', 1)[0]); return json.loads(d[4:4+n]), d[4+n:]


def sommets(b, o): s, p = o['sommets'], o['debut']; return np.frombuffer(b, '<f4', s*3, p).reshape(-1, 3), np.frombuffer(b, '<f4', s*3, p+s*12).reshape(-1, 3)
