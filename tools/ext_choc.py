# Chocs avec contacts entre pieces (simulateur de la RW1, lu sur place) : voiture du jeu, mod actuel, nos panneaux. python Outils/ext_choc.py [scenario:kmh ...]
import os, sys, io, runpy, types, subprocess, contextlib, concurrent.futures as F
I = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, I); RW = 'C:/Users/%s/Desktop/RW1/Outils/' % os.environ['USERNAME']; import controle as C, jb, ext_jbeam_controle as K
S = 'D:/rallye2_ext/chocs/'; os.makedirs(S, exist_ok=True); K.copie(); V = {'jeu': os.path.join(C.OFF, 'gravel_SQ.pc'), 'actuel': K.SRC + '/rally2_gravel.pc', 'nous': K.T + '/rally2_gravel.pc'}
def get(n): pc = jb.parse(open(V[n], encoding='utf8').read()); return C.P, jb.assemble(C.P, pc['parts'], 'vivace'), pc.get('vars', {})
sys.modules['compare_officiel'] = types.SimpleNamespace(CASES={}, Z=lambda x: x, COMMON='', get=get)
if __name__ == '__main__':
    ARG = [x for x in sys.argv[1:] if ':' in x]
    for n in V: sys.argv = ['exporte.py', n, S + n + '.json']; runpy.run_path(RW + 'exporte.py')
    cas = [a.split(':') for a in (ARG or os.environ.get('CAS', 'avant:50 decale:50 arriere:50 flanc:30 repos:0').split())]
    def un(q): n, (s, v) = q; o = subprocess.run(['node', RW + 'choc.js', S + n + '.json', s, v, 'cellule=^vivace_(stiffening|body)', 'detail=1', 'sortie=%s%s_%s.out' % (S, n, s)], capture_output=True, text=True); return n, s, o.stdout + o.stderr[-600:]
    with F.ThreadPoolExecutor(2) as ex:                                                  # deux a la fois : le PC chauffe
        for n, s, o in ex.map(un, [(n, c) for c in cas for n in V]):
            L = o.split('\n'); print(L[0][:420] if L else ''); [print('   ', l.strip()) for l in L[1:] if any(x in l for x in ('bumper', 'fender', 'sideskirt', 'door_R', 'mirror', 'roofscoop', 'hood', 'groupes', 'Error'))]; print(flush=True)
