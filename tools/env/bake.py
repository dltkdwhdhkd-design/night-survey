import bpy,pickle,numpy as np,sys,time
from mathutils import Vector
kind=sys.argv[1]; sp=int(sys.argv[2]); NM=sys.argv[3] if len(sys.argv)>3 else 'school'; O=pickle.load(open(NM+'.pkl','rb')); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=sp; s.cycles.use_adaptive_sampling=False; s.cycles.max_bounces=5; s.cycles.diffuse_bounces=4; s.cycles.sample_clamp_indirect=3
img=bpy.data.images.new('lm',2048,2048,float_buffer=True,alpha=True); AL=dict(floor=(.17,.12,.08),trim=(.12,.08,.055),wall=(.36,.35,.28),ceil=(.48,.45,.38),metal=(.45,.44,.40),board=(.6,.6,.6),paper=(.6,.56,.45),black=(0,0,0))
def T(P): return np.c_[P[:,0],-P[:,2],P[:,1]]
objs=[]
for m,g in O.items():
    if m in('glass','night','debris','decal','mirror','tube','wire','leaf','crack'): continue
    me=bpy.data.meshes.new(m); me.from_pydata(T(g['P']).tolist(),[],g['F'].tolist()); uv=me.uv_layers.new(name='lm'); uv.data.foreach_set('uv',(g['U2'][g['F'].ravel()]*[1,-1]+[0,1]).ravel()); ca=me.color_attributes.new('c','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.c_[np.clip(g['C']*AL.get(m,(.5,.5,.5)),0,1),np.ones(len(g['P']))].ravel()); me.normals_split_custom_set_from_vertices(T(g['N']).tolist())
    mt=bpy.data.materials.new(m); mt.use_nodes=True; n=mt.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0; a=n.nodes.new('ShaderNodeVertexColor'); a.layer_name='c'; n.links.new(a.outputs[0],b.inputs['Base Color']); t=n.nodes.new('ShaderNodeTexImage'); t.image=img; n.nodes.active=t; me.materials.append(mt); o=bpy.data.objects.new(m,me); bpy.context.collection.objects.link(o)
    if g['lm']: objs.append(o)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.light_settings.distance=.45 if NM=='school' else 1.3
if kind=='moon':
    w.node_tree.nodes['Background'].inputs[0].default_value=(.0,.0,.0,1)
    L=bpy.data.lights.new('m','SUN'); L.energy=3.2; L.angle=.018; L.color=(.62,.78,1.); o=bpy.data.objects.new('m',L); bpy.context.collection.objects.link(o); d=np.array([.80,-.60,-.30]); o.rotation_euler=Vector((d[0],-d[2],d[1])).to_track_quat('-Z','Y').to_euler()
    def area(c,sz,e,dirv,col): l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=sz; l.energy=e; l.color=col; q=bpy.data.objects.new('a',l); bpy.context.collection.objects.link(q); q.location=(c[0],-c[2],c[1]); q.rotation_euler=Vector((dirv[0],-dirv[2],dirv[1])).to_track_quat('-Z','Y').to_euler()
    area((-3.0,2.6,0),(26,2.4),95,(1,-.25,0),(.50,.68,1.))
    for md in range(3): area((1.35+.16+5.45,1.6,-13+.07+md*8.62+4.3),(7.5,1.2),26,(-1,-.12,0),(.50,.68,1.))
    # 마른 나뭇가지 그림자
    for k in range(3):
        me=bpy.data.meshes.new('g'); z0=-15+k*10.5; me.from_pydata([(-3.4,-z0,-.5),(-3.4,-z0-10.5,-.5),(-3.4,-z0-10.5,7.),(-3.4,-z0,7.)],[],[(0,1,2,3)]); u=me.uv_layers.new(); u.data.foreach_set('uv',[.05+.3*k,0,.38+.3*k,0,.38+.3*k,.95,.05+.3*k,.95]); mt=bpy.data.materials.new('g'); mt.use_nodes=True; n=mt.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0,0,0,1); t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load('/home/claude/env/branch.png'); n.links.new(t.outputs[1],b.inputs['Alpha']); me.materials.append(mt); g=bpy.data.objects.new('g',me); bpy.context.collection.objects.link(g)
s.render.bake.margin=3; s.render.bake.use_clear=True; t0=time.time(); bpy.ops.object.select_all(action='DESELECT')
for i,o in enumerate(objs):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; s.render.bake.use_clear=(i==0)
    if kind=='ao': bpy.ops.object.bake(type='AO')
    else: s.render.bake.use_pass_color=False; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'})
    print(o.name,round(time.time()-t0),flush=True)
a=np.empty(2048*2048*4,np.float32); img.pixels.foreach_get(a); np.save(f'lm_{kind}.npy' if NM=='school' else f'lm_{NM}_{kind}.npy',a.reshape(2048,2048,4)[::-1])
