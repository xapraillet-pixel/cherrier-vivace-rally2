# Faces de dos des freins encore visibles, frein seul puis monte (porte-moyeu, bras, jante) : 26 directions, en pixels de 1,15 mm.   python Outils/freins_dos.py   (a lancer depuis le dossier du projet)
import sys, numpy as np
R='Outils/../3D/'
def vue(P,v,H=400):
    v=np.array(v,float);v/=np.linalg.norm(v);a=np.cross(v,(0,0,1.) if abs(v[2])<.9 else (0,1.,0));a/=np.linalg.norm(a);b=np.cross(v,a);pas=.46/H;q=np.stack((P@a,P@b,P@v),-1);Z=np.full((H,H),-9.);I=np.full((H,H),-1)
    for k,t in enumerate(q):
        u=t[:,:2]/pas+H/2;x0,y0=np.maximum(np.floor(u.min(0)).astype(int),0);x1,y1=np.minimum(np.ceil(u.max(0)).astype(int)+1,H);e1,e2=u[1]-u[0],u[2]-u[0];de=e1[0]*e2[1]-e1[1]*e2[0]
        if abs(de)<1e-6 or x1<=x0 or y1<=y0: continue
        yy,xx=np.mgrid[y0:y1,x0:x1];dx,dy=xx+.5-u[0,0],yy+.5-u[0,1];s=(dx*e2[1]-dy*e2[0])/de;w=(e1[0]*dy-e1[1]*dx)/de;g=(s>=0)&(w>=0)&(s+w<=1);z=t[0,2]+s*(t[1,2]-t[0,2])+w*(t[2,2]-t[0,2]);g&=z>Z[y0:y1,x0:x1];Z[y0:y1,x0:x1][g]=z[g];I[y0:y1,x0:x1][g]=k
    return I,v
S=np.load('D:/rallye2_livree/scene.npz')
E=[S[k].reshape(-1,3,3)-(.8595,-1.342,.32) for k in S.files if k.endswith('|p') and k[0]!='r' and any(q in k for q in ('hub_race_FL','coilover_FL','lowerarm_race_FL','tierod_race_L','halfshaft'))]
E=[e[(np.abs(e.mean(1))<.4).all(1)] for e in E]; E=np.concatenate(E)
for t in ('355','300'):
    B=np.load(R+'frein_%s.npz'%t); J=np.load(R+'jante_%s.npz'%('asphalte' if t=='355' else 'terre')); P=B['p'].astype(float); n=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]); k=B['k']
    for nom,X in (('seul',P),('dans la voiture',np.concatenate((P,E,J['p'].reshape(-1,3,3).astype(float))))):
        print(t,nom)
        for v in [q for q in np.ndindex(3,3,3) if q!=(1,1,1)]:
            v=np.array(v)-1; I,w=vue(X,v); m=(I>=0)&(I<len(P)); d=I[m]; d=d[(n[d]@w)<0]
            if len(d)>12: print('  ',v,len(d),{str(a):int((k[d]==a).sum()) for a in np.unique(k[d])})
