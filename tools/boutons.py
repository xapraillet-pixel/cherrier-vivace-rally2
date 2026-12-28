# Zones cliquables ecrites comme celles des voitures du jeu (913 zones sur 966) : baseTranslation dans le repere de trois points de la caisse.
# Repere deduit des boutons officiels de la Vivace (portes interieures a x 0,70, boutons ESC a z 0,58) : X = idRef->idX, Y = vers idY, Z = -(X x Y).
# Verifier : python Outils/boutons.py
import os, sys, itertools, functools, numpy as np
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); import jb
OFF = os.path.join(I, '..', 'Voiture du jeu', 'vehicles', 'vivace')
u = lambda v: v/np.linalg.norm(v)
def lire(f): return jb.parse(open(os.path.join(OFF, f), encoding='utf8').read())
def points(p): return {r[0]: np.array(r[1:4], float) for r in p.get('nodes', [])[1:] if isinstance(r, list) and all(isinstance(v, (int, float)) for v in r[1:4])}
def axes(N, ref):
    o, a, b = [N[k] for k in ref]; x = u(a - o); z = -u(np.cross(x, b - o)); return o, np.array([x, np.cross(x, z)*-1 if np.cross(x, z)@(b - o) < 0 else np.cross(x, z), z])
def local(N, ref, p): o, M = axes(N, ref); return M @ (np.asarray(p, float) - o)
def monde(N, ref, q): o, M = axes(N, ref); return o + np.asarray(q, float) @ M
def droit(N, ref): o, a, b = [N[k] for k in ref]; return abs(u(a - o) @ u(b - o))
def repere(N, p, noms, tol=.02):                                                         # trois points d'equerre (a 1 degre pres), les plus proches du bouton
    L = [(sum(np.linalg.norm(N[k] - p) for k in r), r) for r in itertools.permutations(noms, 3) if min(np.linalg.norm(N[r[1]] - N[r[0]]), np.linalg.norm(N[r[2]] - N[r[0]])) > .12 and droit(N, r) < tol]
    return min(L)[1]
zero = lambda: {'x': 0, 'y': 0, 'z': 0}
ENTETE = ['id', 'idRef:', 'idX:', 'idY:', 'type', 'size', 'baseRotation', 'rotation', 'translation', 'baseTranslation']
def zone(N, ref, nom, p, r): q = local(N, ref, p); assert np.abs(monde(N, ref, q) - p).max() < 1e-9; return [nom, *ref, 'sphere', r, zero(), zero(), zero(), dict(zip('xyz', [round(float(v), 4) for v in q])), {'color': [1, .5, 0, 1]}]
if __name__ == '__main__':
    N = {}
    for f in ('vivace_body.jbeam', 'vivace_interior.jbeam', 'vivace_doors_F.jbeam'):
        for p in lire(f).values(): N = {**points(p), **N}
    for f, s, w in (('vivace_interior.jbeam', 'vivace_dash', ('previousESCMode', 'nextESCMode', 'parkingBrake', 'hazard', 'sw_ignition')), ('vivace_doors_F.jbeam', 'vivace_doorpanel_FL', ('door_FL_int',))):
        for r in lire(f)[s]['triggers2'][1:]:
            if isinstance(r, list) and r[0] in w: print(r[0], monde(N, r[1:4], [r[9][c] for c in 'xyz']).round(3))
    # zones des autres pieces d'habitacle, reecrites (la session Interieur les reprend dans hab_export.py)
    for f in ('vivace_doors_F.jbeam', 'vivace_handbrake.jbeam', 'vivace_steer.jbeam'):
        if os.path.exists(os.path.join(OFF, f)):
            for p in lire(f).values(): N = {**points(p), **N}
    J = jb.parse(open(os.path.join(I, '..', 'Mod', 'cherrier_rally2', 'vehicles', 'vivace', 'vivace_rally2_cockpit.jbeam'), encoding='utf8').read())
    for p, d in J.items():
        t = d.get('triggers2') or [[]]
        if 'baseTranslationGlobal' not in t[0]: continue
        for r in t[1:]:
            P = np.array([r[9][c] for c in 'xyz']); noms = [k for k in N if k.startswith('d') and k[1:2].isdigit() and k[-1] == ('l' if P[0] > 0 else 'r')] if 'door' in p else ['f2l', 'f2r', 'f3l', 'f3r'] if 'handbrake' in p or 'kit' in p else ['dsh2l', 'dsh2r', 'dshl', 'dshr']
            R = repere(N, P, noms, .02 if 'door' not in p else .12); q = zone(N, R, r[0], P, r[5]); print('%-28s %s %s' % (p, r[0], [*q[1:4], q[9]]), '' if droit(N, R) < .001 else 'equerre a %.1f deg pres' % np.degrees(np.arcsin(droit(N, R))))
