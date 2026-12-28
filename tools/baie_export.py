import sys,zipfile,json,io,re,numpy as np,xml.etree.ElementTree as ET
from PIL import Image
sys.path.insert(0,r'~/Desktop/Rallye 1 Rallye 2/Outils'); import jb
N='{http://www.collada.org/2005/11/COLLADASchema}'
M=r'~/Desktop/Rallye 1 Rallye 2/Mod/cherrier_rally2/vehicles/vivace/'
P=jb.load_parts(['viv','com',M]); pc=json.load(open(M+'rally2_gravel.pc')); O=jb.assemble(P,pc['parts'],'vivace'); W=set()
for p in O:
    if 'spare' in p or not p.startswith('vivace'): continue
    for r in P[p].get('flexbodies',[])[1:]:
        if isinstance(r,list) and not any(isinstance(x,dict) and 'pos' in x for x in r):
            n=r[0]; W|=set(re.findall(r"'(vivace_\w+)'",n)) if n[0]=='$' else {n}
W-={'vivace_hood_b','vivace_logo_hood','vivace_hood_a'}
z=zipfile.ZipFile('D:/BeamNG.drive/content/vehicles/vivace.zip'); r=ET.fromstring(z.read('vehicles/vivace/vivace.dae')); geo={g.get('id'):g for g in r.iter(N+'geometry')}; out={}; mats=set()
def lire(g,X):
    me=g.find(N+'mesh'); S={}
    def src(i):
        if i not in S:
            s=[q for q in me.findall(N+'source') if q.get('id')==i][0]; st=int(s.find('.//'+N+'accessor').get('stride')); S[i]=np.array(s.find(N+'float_array').text.split(),float).reshape(-1,st)
        return S[i]
    vp=me.find(N+'vertices/'+N+'input[@semantic="POSITION"]').get('source')[1:]; L=[]
    for t in me.findall(N+'triangles'):
        inp=t.findall(N+'input'); st=max(int(i.get('offset')) for i in inp)+1; ix=np.array(t.find(N+'p').text.split(),int).reshape(-1,st); uv=nn=None
        for i in inp:
            o=int(i.get('offset')); s=i.get('semantic')
            if s=='VERTEX': p=src(vp)[ix[:,o]]
            elif s=='NORMAL': nn=src(i.get('source')[1:])[ix[:,o]]
            elif s=='TEXCOORD' and uv is None: uv=src(i.get('source')[1:])[ix[:,o]][:,:2]
        L.append((t.get('material').replace('-material',''),p@X[:3,:3].T+X[:3,3],nn@X[:3,:3].T,uv))
    return L
def walk(nd,X):
    m=nd.find(N+'matrix'); X=X@np.array(m.text.split(),float).reshape(4,4) if m is not None else X
    for i in nd.findall(N+'instance_geometry'):
        if nd.get('name') in W and nd.get('name') not in out: out[nd.get('name')]=lire(geo[i.get('url')[1:]],X)
    for c in nd.findall(N+'node'): walk(c,X)
for sc in r.iter(N+'visual_scene'):
    for nd in sc.findall(N+'node'): walk(nd,np.eye(4))
D={}; k=0
for n,L in out.items():
    for m,p,nn,uv in L: D['%d|%s|%s|p'%(k,n,m)]=p; D['%d|%s|%s|n'%(k,n,m)]=nn; D['%d|%s|%s|u'%(k,n,m)]=uv; k+=1; mats.add(m)
np.savez('baie/baie.npz',**D); MJ={}
for f in z.namelist():
    if f.endswith('materials.json') and 'ardente' not in f: MJ.update(jb.parse(z.read(f).decode('utf8')))
names={n.lower():n for n in z.namelist()}; T={}
for m in mats:
    e=next((v for v in MJ.values() if v.get('mapTo')==m or v.get('name')==m),None)
    if not e: T[m]={}; continue
    s=e.get('Stages',[{}])[0]; q={'col':s.get('baseColorFactor'),'metal':s.get('metallicFactor'),'rough':s.get('roughnessFactor')}
    for c in ('baseColorMap','normalMap','roughnessMap','metallicMap','opacityMap'):
        t=s.get(c)
        if not t: continue
        b=t.lower().lstrip('/').rsplit('.',1)[0]; h=next((v for a,v in names.items() if a.rsplit('.',1)[0]==b),None)
        if h:
            im=Image.open(io.BytesIO(z.read(h))); fn='baie/'+b.split('/')[-1]+'.png'; (im if im.mode in('L','RGB','RGBA') else im.convert('RGB')).save(fn); q[c]=fn
    T[m]=q
json.dump(T,open('baie/mats.json','w'),indent=1); print(len(out),'maillages, manquent',sorted(W-set(out))); print(json.dumps(T,indent=0)[:3500])
