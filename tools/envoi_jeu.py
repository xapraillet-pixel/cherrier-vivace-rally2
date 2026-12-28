# Version a envoyer dans le jeu : copie de Mod/ avec toutes les pieces 3D montees dans les deux configurations, ecrite dans D:/rallye2_envoi_<date>. Ne touche ni a Mod/ ni au jeu.
import os,sys,json,shutil,glob,re,zipfile
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..'); sys.path.insert(0,R+'/Outils'); import montage as M, controle as C, jb
import time
BASE='D:/rallye2_envoi_'+time.strftime('%m%d_%H%M'); S=BASE+'/cherrier_rally2'; V=S+'/vehicles/vivace'
N=M.prepare(); assert not os.path.exists(BASE),'deja la'; print('dossier',BASE)
shutil.copytree(R+'/Mod/cherrier_rally2',S)
for f in M.GEN: shutil.copy(M.T+'/'+f,V+'/'+f)
for c in ('gravel','asphalt'):
    p='%s/rally2_%s.pc'%(V,c); pc=json.load(open(p,encoding='utf8')); 
    NN={t:([x for x in l if not x[0].endswith({'gravel':'_asphalt','asphalt':'_gravel'}[c])] or l) for t,l in N.items()}
    parts,mis,O=M.monter(pc,NN); old=pc['parts']
    parts.update({'vivace_windownet_L':'','vivace_antenna':'','skin_interior':'cherrier_rally2_skin_interior'})   # retires a la demande du pilote d'essai le 27/12/2026
    parts['paint_design']=old.get('paint_design','')   # livree de Mod/ gardee : la 1B se choisit dans le menu tant que le pilote d'essai ne l'a pas mise par defaut
    pc['parts']=parts; O=jb.assemble(C.P,parts,'vivace'); pc.setdefault('vars',{})['$r2_screen']=3
    json.dump(pc,open(p,'w',encoding='utf8',newline='\n'),indent=1)
    print('==',c,len(O),'pieces ; dessous :',{k:v for k,v in parts.items() if 'skidplate' in k or 'mudflap' in k}, 'fueltank',parts.get('vivace_fueltank'),'| r2_screen' ,any('$r2_screen' in str(C.P[q].get('variables')) for q in O))
    nd,bm,v=jb.build(C.P,O,pc.get('vars')); print('  noeuds',len(nd),'poutres',len(bm)); C.voiture(p)
    # deux pieces differentes qui donnent le meme nom a deux points differents : l'une deplace les points de l'autre (aileron et axes de roue, 27/12/2026). Ceux de la voiture du jeu sont voulus
    q={}; [q.setdefault(r[0],{}).setdefault(str(r[1:4]),p) for p in O for r in C.P[p].get('nodes',[])[1:] if isinstance(r,list)]
    dbl={n:list(d.values()) for n,d in q.items() if len(d)>1 and n not in ('fs1r','fs1l','q5r','q5l','q7r','q7l')}; print('  noms de points en double :',dbl or 'aucun')
    # controleurs, actions, sons
    ct={r[0] for q in O for r in C.P[q].get('controller',[])[1:] if isinstance(r,list) and isinstance(r[0],str)}
    lua={os.path.relpath(f,S).replace('\\','/') for f in glob.glob(S+'/**/*.lua',recursive=True)}
    J='D:/BeamNG.drive'
    for x in sorted(ct):
        ok=os.path.exists(J+'/lua/vehicle/controller/'+x+'.lua') or any(l.endswith('controller/'+x+'.lua') for l in lua)
        if not ok: print('  controleur introuvable dans le mod et le jeu de base :',x)
for f in glob.glob(S+'/**/*.json',recursive=True)+glob.glob(V+'/*.pc'):
    try: jb.parse(open(f,encoding='utf8').read())
    except Exception as e: print('JSON KO',f,e)
mats={}; [mats.update(json.load(open(f,encoding='utf8'))) for f in glob.glob(S+'/**/*.materials.json',recursive=True)]
for m,d in mats.items():
    for st in d.get('Stages',[]):
        for t in st.values():
            if isinstance(t,str) and 'cherrier' in t and not t.startswith(('@','#')) and not os.path.exists(S+t if t[0]=='/' else S+'/'+t): print('texture absente',m,t)
txt=[f for f in glob.glob(S+'/**/*',recursive=True) if f.lower().endswith(('.jbeam','.json','.lua','.html','.js','.pc','.dae','.css'))]
for f in txt:
    t=open(f,encoding='utf8',errors='ignore').read()
    if re.search(r'xava|Users[\\/]|Desktop',t,re.I): print('CHEMIN PERSONNEL',f)
print('taille Mo',sum(os.path.getsize(f) for f in glob.glob(S+'/**/*',recursive=True) if os.path.isfile(f))//2**20)
