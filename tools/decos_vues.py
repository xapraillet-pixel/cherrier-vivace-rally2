# Images des decos posees, par voir_jeu.py : roues a leur place, fond gris.   python Outils/decos_vues.py <vivace assemble> <dossier de sortie> raceware,oilex avant_gauche,profil
import sys,re; O=__import__("os").path.dirname(__import__("os").path.abspath(__file__)); sys.path.insert(0,O)
import types,numpy as np
from PIL import Image
G=types.ModuleType('voir_jeu'); G.__file__=O+'/voir_jeu.py'; src=open(G.__file__,encoding='utf8').read(); assert '(.55, .18, .55)' in src; exec(compile(src.replace('(.55, .18, .55)','(.30, .32, .35)'),G.__file__,'exec'),G.__dict__)
V, out, noms = sys.argv[1:4]; import decos_lots as DL, os; LARG = int(os.environ.get('LARG', 1000))
s = lambda h: [(lambda c: c/12.92 if c <= .04045 else ((c + .055)/1.055)**2.4)(int(h[i:i+2], 16)/255) for i in (1, 3, 5)]
C={'avant_gauche':((3.9,-4.6,1.9),(0,-.15,.60),2.9),'arriere_droite':((-3.9,4.8,1.9),(0,.15,.62),2.9),'profil':((7,.05,.9),(0,-.05,.66),2.9),'dessus':((2.2,-3.6,4.6),(0,-.1,.6),2.2),
 'avant_droite':((-3.9,-4.6,1.9),(0,-.15,.60),2.9),'arriere':((0.6,6.5,1.5),(0,0,.7),4.2),'face':((0,-6.5,1.4),(0,0,.66),4.2),
 'z_porte':((4,.6,.9),(.8,.6,.62),4.2),'z_avant':((3,-1.6,1.0),(.8,-.7,.6),3.6),'z_capot':((0,-3.6,2.2),(0,-1.3,.9),3.2),'z_flanc_d':((-4,1.9,1.15),(-.8,.80,.72),4.0),'z_flanc_g':((4,1.9,1.15),(.8,.80,.72),4.0),'profil_droit':((-7,.05,.9),(0,-.05,.66),2.9),'z_ar':((2.4,4.2,1.3),(.4,1.8,.75),3.6)}
vues=sys.argv[4].split(',') if len(sys.argv)>4 else list(C)[:4]
L=G.scene(V,V+'/rally2_gravel.pc'); J=G.matieres(V); M=[]; k=0
def pneu(x,y):
    a=np.linspace(0,2*np.pi,49); pr=np.array([(.10,.205),(.115,.24),(.112,.30),(.095,.325),(-.095,.325),(-.112,.30),(-.115,.24),(-.10,.205)]); g=np.array([[(x+u,y+r*np.cos(t),.325+r*np.sin(t)) for u,r in pr] for t in a]); T=[]
    for i in range(48):
        for j in range(7): q=g[i,j],g[i+1,j],g[i+1,j+1],g[i,j+1]; T+=[(q[0],q[1],q[2]),(q[0],q[2],q[3])]
    P=np.array(T); n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); return ['pneu','tire',P,np.repeat((n/np.linalg.norm(n,axis=1)[:,None])[:,None],3,1),np.zeros((len(P),3,2)),np.zeros((len(P),3,2))]
for l in L:
    if l[0].startswith('cherrier_rally2_wheel_') and abs(l[2][...,2].mean())<.1:
        sg=np.sign(l[2][...,0].mean()); y=1.338 if k<2 else -1.344; k+=1; l=(l[0],l[1],l[2]+np.array((sg*.335,y,.325)),*l[3:]); M.append(pneu(sg*.82,y))
    M.append(l)
J['tire']={'doubleSided':True,'Stages':[{'baseColorFactor':[.02,.02,.021,1]}],'mapTo':'tire'}
for nom in noms.split(','):
    G.SK = {**G.SK, 'vivace': ('vivace.skin.cherrier_rally2_' + nom,), 'cherrier_rally2_numbers': ('cherrier_rally2_numbers.skin.cherrier_rally2_' + nom,)}; G.PEINT = np.array([s(DL.PEINT[p][1]) for p in DL.DECOS[nom]['peint']]); I = []; [G._t.pop(q) for q in list(G._t) if DL.k(nom) not in str(q) and any(DL.k(d) in str(q) for d in DL.DECOS)]
    for v in vues: o, c, z = C[v]; f = '%s/%s_%s.png' % (out, nom, v); G.image(V, M, f, o, c, z, LARG, J=J); I.append(Image.open(f))
    w, h = I[0].size; n = 2 if len(I) > 1 else 1; W = Image.new('RGB', (n*w, -(-len(I)//n)*h)); [W.paste(i, (j % n*w, j//n*h)) for j, i in enumerate(I)]; W.save('%s/%s.jpg' % (out, nom), quality=93); print(nom, flush=True)
