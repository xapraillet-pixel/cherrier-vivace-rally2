# Lecture d'un modele .dae : {maillage: triangles (n, 3, 3)} en place dans la voiture
import numpy as np, xml.etree.ElementTree as ET
def lire(f):
    r = ET.parse(f).getroot(); q = lambda t: '{%s}%s' % (r.tag[1:].split('}')[0], t); G = {}; S = {}
    for g in r.iter(q('geometry')):
        src = {s.get('id'): s for s in g.iter(q('source'))}; L = []
        for v in g.iter(q('vertices')): vs = [i.get('source')[1:] for i in v if i.get('semantic') == 'POSITION'][0]
        P = np.array(src[vs].find(q('float_array')).text.split(), float).reshape(-1, 3)
        for t in g.iter(q('triangles')):
            I = t.findall(q('input')); n = max(int(i.get('offset')) for i in I) + 1; o = [int(i.get('offset')) for i in I if i.get('semantic') == 'VERTEX'][0]; L.append(P[np.array(t.find(q('p')).text.split(), int).reshape(-1, n)[:, o]].reshape(-1, 3, 3))
        G[g.get('id')] = np.concatenate(L)
    for n in r.iter(q('node')):
        i = n.find(q('instance_geometry')); m = n.find(q('matrix'))
        if i is None: continue
        M = np.array(m.text.split(), float).reshape(4, 4) if m is not None else np.eye(4); S[n.get('name') or n.get('id')] = G[i.get('url')[1:]] @ M[:3, :3].T + M[:3, 3]
    return S
