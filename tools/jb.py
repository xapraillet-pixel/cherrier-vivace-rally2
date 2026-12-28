# Assembleur jbeam simplifie, fidele au chargeur BeamNG (slots, variables, proprietes heritees, valeurs par defaut).
import re,json,glob,os,math
inconnus=[]
DEF={'beamSpring':4300000,'beamDamp':580,'nodeWeight':25,'beamDeform':220000}
TOK=re.compile(r'"(?:[^"\\]|\\.)*"|[\[\]{}:]|[^\s,\[\]{}:"]+')
def strip(s):
    s=re.sub(r'/\*.*?\*/','',s,flags=re.S)
    out=[];i=0
    # retire // hors chaines
    res=[];inq=False;j=0
    while j<len(s):
        c=s[j]
        if c=='"' and (j==0 or s[j-1]!='\\'):inq=not inq;res.append(c);j+=1;continue
        if not inq and s.startswith('//',j):
            k=s.find('\n',j);j=len(s) if k<0 else k;continue
        res.append(c);j+=1
    return ''.join(res)
def parse(s):
    tok=TOK.findall(strip(s));p=[0]
    def val():
        t=tok[p[0]];p[0]+=1
        if t=='{':
            d={}
            while tok[p[0]]!='}':
                k=tok[p[0]];k=k[1:-1] if k[0]=='"' else k;p[0]+=1
                if tok[p[0]]==':':p[0]+=1
                d[k]=val()
            p[0]+=1;return d
        if t=='[':
            l=[]
            while tok[p[0]]!=']':l.append(val())
            p[0]+=1;return l
        if t[0]=='"':return t[1:-1]
        if t=='true':return True
        if t=='false':return False
        if t=='null':return None
        try:return float(t)
        except:return t
    return val()
def load_parts(folders):
    parts={}
    for f in folders:
        for fn in glob.glob(os.path.join(f,'**','*.jbeam'),recursive=True):
            try:d=parse(open(fn,encoding='utf-8',errors='replace').read())
            except Exception as e:print('PARSE FAIL',fn,e);continue
            for k,v in d.items():
                if isinstance(v,dict):v['_file']=os.path.basename(fn);parts[k]=v
    return parts
def slots_of(part):
    out=[]
    if 'slots2' in part:
        for r in part['slots2'][1:]:
            if isinstance(r,list):out.append((r[0],r[3] if len(r)>3 else '',r[-1] if isinstance(r[-1],dict) else {}))
    elif 'slots' in part:
        for r in part['slots'][1:]:
            if isinstance(r,list):out.append((r[0],r[1] if len(r)>1 else '',r[-1] if isinstance(r[-1],dict) else {}))
    return out
def assemble(parts,chosen=None,main=None):
    chosen=chosen or {}
    if main is None:main=[k for k,v in parts.items() if v.get('slotType')=='main'][0]
    order=[];seen=set()
    # nodeOffset / nodeMove des emplacements : cumules du parent vers l'enfant (utilise par build)
    def walk(pn,off=()):
        if pn in seen or pn not in parts:return
        seen.add(pn);order.append(pn);parts[pn]['_off']=off
        for sname,default,opt in slots_of(parts[pn]):
            c=chosen.get(sname,default)
            if c:walk(c,off+tuple((k,o) for k,o in opt.items() if re.match(r'node(Offset|Move|Rotate)\d*$',k) and isinstance(o,dict)))
    walk(main);return order
def resolve(v,vars):
    if isinstance(v,str) and v.startswith('$') and not v.startswith('$='):
        return vars.get(v[1:],v)
    if isinstance(v,str) and v.startswith('$='):
        e=v[2:]
        e=re.sub(r'\$([A-Za-z_][A-Za-z0-9_]*)',lambda m:repr(vars.get(m.group(1),0)),e)
        e=e.replace('math.','');e=re.sub(r'==\s*nil','== None',e);e=re.sub(r'\bnil\b','None',e)
        e=re.sub(r'~=','!=',e)
        try:return float(eval(e,{'__builtins__':{}},{'sin':math.sin,'cos':math.cos,'rad':math.radians,'clamp':lambda x,a,b:max(a,min(b,x)),'case':lambda c,a,b:a if c else b,'max':max,'min':min,'abs':abs,'sqrt':math.sqrt,'pi':math.pi}))
        except:return v
    return v
def build(parts,order,pcvars=None):
    vars={}
    for pn in order:
        for r in parts[pn].get('variables',[])[1:]:
            if isinstance(r,list) and len(r)>4:vars[r[0].lstrip('$')]=r[4]
    for k,v in (pcvars or {}).items():vars[k.lstrip('$')]=v
    nodes={};beams=[]
    for pn in order:
        part=parts[pn];ctx={}
        for r in part.get('nodes',[])[1:]:
            if isinstance(r,dict):ctx.update(r)
            elif isinstance(r,list) and len(r)>=4 and isinstance(r[0],str):
                c=dict(ctx)
                for x in r[4:]:
                    if isinstance(x,dict):c.update(x)
                w=resolve(c.get('nodeWeight',DEF['nodeWeight']),vars)
                q=[(lambda t: float(t) if isinstance(t,(int,float)) else (inconnus.append((pn,r[0],t)) or 0.0))(resolve(x,vars)) for x in r[1:4]]
                # numeros 1 a 99 (occupant, siege incline) : chacun tourne puis deplace, le plus grand numero en premier, comme utils.lua du jeu ; ensuite seulement les reglages sans numero
                tr=[(int(re.search(r'\d*$',k).group() or 0),k,o) for k,o in part.get('_off',())]
                for n in sorted({t[0] for t in tr if t[0]},reverse=True):
                    for _,k,o in [t for t in tr if t[0]==n and 'Rotate' not in t[1]]:q=[a+float(resolve(o.get(ax,0),vars)) for a,ax in zip(q,'xyz')]
                    for _,k,o in [t for t in tr if t[0]==n and 'Rotate' in t[1]]:
                        assert not o.get('y') and not o.get('z') and not any(o.get(c) for c in ('px','py','pz')) or abs(o.get('z',0))==180,(pn,o)
                        if abs(o.get('z',0))==180:q=[-q[0],-q[1],q[2]]
                        a=math.radians(-float(o.get('x',0)));q=[q[0],q[1]*math.cos(a)+q[2]*math.sin(a),q[2]*math.cos(a)-q[1]*math.sin(a)]
                for _,k,o in [t for t in tr if not t[0]]:
                    for i,ax in enumerate('xyz'):
                        t=resolve(o.get(ax,0),vars);t=float(t) if isinstance(t,(int,float)) else 0.0
                        if k=='nodeOffset' and i==0:t=0.0 if q[0]==0 else math.copysign(1,q[0])*t
                        q[i]+=t
                nodes[r[0]]={'pos':tuple(q),'w':float(w) if isinstance(w,(int,float)) else 25.0,'part':pn,'p':c}
        for sec in ('beams','hydros'):
          ctx={}
          for r in part.get(sec,[])[1:]:
            if isinstance(r,dict):ctx.update(r)
            elif isinstance(r,list) and len(r)>=2 and isinstance(r[0],str) and isinstance(r[1],str):
                c=dict(ctx)
                for x in r[2:]:
                    if isinstance(x,dict):c.update(x)
                c={k:resolve(v,vars) for k,v in c.items()}
                beams.append((r[0],r[1],c,pn))
    return nodes,beams,vars
def num(v,d):
    return float(v) if isinstance(v,(int,float)) else d
def metrics(nodes,beams,dt=0.0005):
    rows=[];nk={};nc={}
    for a,b,c,pn in beams:
        if a not in nodes or b not in nodes or c.get('optional') and False:continue
        bt=str(c.get('beamType','|NORMAL'))
        k=num(c.get('beamSpring'),DEF['beamSpring']);d=num(c.get('beamDamp'),DEF['beamDamp'])
        if 'BOUNDED' in bt:
            k=max(k,num(c.get('beamLimitSpring'),0));d=max(d,num(c.get('beamLimitDamp'),0),num(c.get('beamDampRebound'),0),num(c.get('beamDampFast'),0))
        if 'ANISOTROPIC' in bt:k=max(k,num(c.get('springExpansion'),k));d=max(d,num(c.get('dampExpansion'),d))
        m1=nodes[a]['w'];m2=nodes[b]['w'];mr=m1*m2/(m1+m2)
        rows.append({'a':a,'b':b,'k':k,'d':d,'f':math.sqrt(max(k,0)/mr)/(2*math.pi),'dr':d*dt/mr,'part':pn,'type':bt})
        for n in(a,b):nk[n]=nk.get(n,0)+max(k,0);nc[n]=nc.get(n,0)+d
    nrows=[{'n':n,'w':v['w'],'f':math.sqrt(nk.get(n,0)/v['w'])/(2*math.pi),'dr':nc.get(n,0)*dt/v['w'],'part':v['part'],'nb':0} for n,v in nodes.items()]
    return rows,nrows
def pct(xs,ps=(50,90,99,100)):
    xs=sorted(xs)
    return [xs[min(len(xs)-1,int(round(p/100*(len(xs)-1))))] for p in ps] if xs else [0]*len(ps)
