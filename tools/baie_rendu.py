import bpy,json,numpy as np,sys,math,mathutils
R='~/AppData/Local/Temp/claude/s/441091535176/scratchpad/'
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; T=json.load(open(R+'baie/mats.json')); Z=np.load(R+'baie/baie.npz'); MM={}
PEINT=('vivace',)
def mat(m):
    if m in MM: return MM[m]
    a=bpy.data.materials.new(m); a.use_nodes=True; nt=a.node_tree; b=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'); q=T.get(m,{})
    def tex(c,nc):
        t=nt.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(R+q[c]); t.image.colorspace_settings.name='Non-Color' if nc else 'sRGB'; return t
    if m=='vivace' : b.inputs['Base Color'].default_value=(.32,.62,.03,1); b.inputs['Roughness'].default_value=.3; b.inputs['Coat Weight'].default_value=.6
    elif 'baseColorMap' in q: nt.links.new(tex('baseColorMap',0).outputs[0],b.inputs['Base Color'])
    else:
        c={'rollcage':(.5,.5,.5),'generic_rallyparts':(.05,.05,.05)}.get(m,(.06,.06,.065)); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=.45
    if m!='vivace':
        if 'roughnessMap' in q: nt.links.new(tex('roughnessMap',1).outputs[0],b.inputs['Roughness'])
        if 'metallicMap' in q: nt.links.new(tex('metallicMap',1).outputs[0],b.inputs['Metallic'])
        if 'opacityMap' in q: nt.links.new(tex('opacityMap',1).outputs[0],b.inputs['Alpha'])
    if 'normalMap' in q and 'glass' not in m:
        n=nt.nodes.new('ShaderNodeNormalMap'); n.uv_map='u'; t=tex('normalMap',1); s=nt.nodes.new('ShaderNodeSeparateColor'); c=nt.nodes.new('ShaderNodeCombineColor'); nt.links.new(t.outputs[0],s.inputs[0]); nt.links.new(s.outputs[0],c.inputs[0]); nt.links.new(s.outputs[1],c.inputs[1]); c.inputs[2].default_value=1; nt.links.new(c.outputs[0],n.inputs['Color']); nt.links.new(n.outputs[0],b.inputs['Normal'])
    MM[m]=a; return a
for k in Z.files:
    if not k.endswith('|p'): continue
    i,n,m,_=k.split('|')
    if m in('glass_invisible',): continue
    p=Z[k]; nn=Z[k[:-1]+'n']; u=Z[k[:-1]+'u']; me=bpy.data.meshes.new(n); t=len(p)//3; me.from_pydata(p.tolist(),[],np.arange(3*t).reshape(-1,3).tolist()); 
    uv=me.uv_layers.new(name='u'); uv.data.foreach_set('uv',u.astype(np.float32).ravel()); me.normals_split_custom_set(nn.tolist()); me.materials.append(mat(m)); o=bpy.data.objects.new(n,me); sc.collection.objects.link(o)
w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.8,.82,.86,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
def lum(p,cible,e,s):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=s; o=bpy.data.objects.new('l',l); o.location=p; o.rotation_euler=(mathutils.Vector(cible)-mathutils.Vector(p)).to_track_quat('-Z','Y').to_euler(); sc.collection.objects.link(o)
lum((0,-2.2,3.6),(0,-1.5,.7),120,2.5); lum((2.5,-3.5,2.2),(0,-1.5,.7),60,1.2)
bpy.ops.mesh.primitive_plane_add(size=30,location=(0,0,-.0))
c=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',c); sc.collection.objects.link(co); sc.camera=co
def vue(f,p,cible,mm,rx=1500,ry=1000):
    co.location=p; co.rotation_euler=(mathutils.Vector(cible)-mathutils.Vector(p)).to_track_quat('-Z','Y').to_euler(); c.lens=mm; sc.render.resolution_x=rx; sc.render.resolution_y=ry; sc.render.filepath=R+'baie/'+f; bpy.ops.render.render(write_still=True)
sc.render.engine='CYCLES'; sc.cycles.samples=48; sc.cycles.use_denoising=True; sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'
vue('baie_avant.png',(0,-3.9,3.0),(0,-1.55,.62),50); vue('baie_dessus.png',(.0,-1.75,2.9),(0,-1.45,.6),50)
