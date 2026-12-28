# Bouts de tubes de l'arceau : chaque point du dernier anneau doit etre dans un autre tube (ou dans un pied), sinon on voit le tube coupe.   python Outils/arceau_bouts.py
import os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import arceau_modele as A
def controle(n=12):
    T = A.tubes(); r = []
    for nom, C, ray in T:
        for i, (p, v) in enumerate(((C[0], C[1] - C[0]), (C[-1], C[-1] - C[-2]))):
            v = v/np.linalg.norm(v); a = np.cross(v, (0, 0, 1) if abs(v[2]) < .9 else (1, 0, 0)); a /= np.linalg.norm(a); b = np.cross(v, a); t = np.linspace(0, 2*np.pi, 48, False)
            q = p + ray*(np.cos(t)[:, None]*a + np.sin(t)[:, None]*b); m = []
            for n2, C2, r2 in T:
                if n2 != nom:
                    d = np.linalg.norm(q[:, None] - C2[None], axis=2).min(1); m.append((float((d - r2).max()), float((d - r2).min()), n2, float(np.linalg.norm(C2 - p, axis=1).min())))
            x = min(m); r.append((x[0]*1000, nom, 'debut' if i == 0 else 'fin', x[2], x[3]*1000, tuple(p.round(3))))
    return sorted(r, key=lambda x: -x[0])
if __name__ == '__main__':
    for x in controle(): print('%7.1f mm dehors  %-18s %-5s contre %-18s axe a %5.1f mm  %s' % x)
