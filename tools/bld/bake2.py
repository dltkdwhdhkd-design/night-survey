# 층마다 그늘(ao)과 달빛(moon)을 굽는다 : bake2.py 층 종류 표본수
import bpy,pickle,numpy as np,sys,time
from mathutils import Vector
fl,kind,sp=sys.argv[1],sys.argv[2],int(sys.argv[3]); bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=sp; s.cycles.use_adaptive_sampling=False; s.cycles.max_bounces=4; s.cycles.diffuse_bounces=3; s.cycles.sample_clamp_indirect=2; s.render.threads_mode='FIXED'; s.render.threads=1
img=bpy.data.images.new('lm',2048,2048,float_buffer=True,alpha=True); AL=dict(floor=(.17,.12,.08),trim=(.12,.08,.055),wall=(.36,.35,.28),ceil=(.48,.45,.38),metal=(.45,.44,.40),board=(.6,.6,.6),paper=(.6,.56,.45),black=(0,0,0),tile=(.5,.52,.48),cloth=(.5,.5,.46),plank=(.2,.15,.1))
T=lambda P:np.c_[P[:,0],-P[:,2],P[:,1]]; objs=[]
for f in('1','2'):
    for m,g in pickle.load(open(f'f{f}.pkl','rb')).items():
        if m in('glass','night','debris','decal','mirror','tube','wire','sign') or (f!=fl and m in('board','metal','paper')): continue
        me=bpy.data.meshes.new(m+f); me.from_pydata(T(g['P']).tolist(),[],g['F'].tolist()); uv=me.uv_layers.new(name='lm'); uv.data.foreach_set('uv',(g['U2'][g['F'].ravel()]*[1,-1]+[0,1]).ravel()); ca=me.color_attributes.new('c','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.c_[np.clip(g['C']*AL.get(m,(.5,.5,.5)),0,1),np.ones(len(g['P']))].ravel()); me.normals_split_custom_set_from_vertices(T(g['N']).tolist())
        mt=bpy.data.materials.new(m+f); mt.use_nodes=True; n=mt.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=0; a=n.nodes.new('ShaderNodeVertexColor'); a.layer_name='c'; n.links.new(a.outputs[0],b.inputs['Base Color'])
        if f==fl: t=n.nodes.new('ShaderNodeTexImage'); t.image=img; n.nodes.active=t
        me.materials.append(mt); o=bpy.data.objects.new(m+f,me); bpy.context.collection.objects.link(o)
        if f==fl and g['lm']: objs.append(o)
w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.light_settings.distance=.5
if kind=='moon':
    w.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1); C=bpy.context.collection.objects
    def sun(d,e): L=bpy.data.lights.new('m','SUN'); L.energy=e; L.angle=.018; L.color=(.62,.78,1.); o=bpy.data.objects.new('m',L); C.link(o); o.rotation_euler=Vector((d[0],-d[2],d[1])).to_track_quat('-Z','Y').to_euler()
    sun(np.array([.80,-.60,-.30]),3.2)
    def area(c,sz,e,dv,col=(.50,.68,1.)): l=bpy.data.lights.new('a','AREA'); l.shape='RECTANGLE'; l.size,l.size_y=sz; l.energy=e; l.color=col; q=bpy.data.objects.new('a',l); C.link(q); q.location=(c[0],-c[2],c[1]); q.rotation_euler=Vector((dv[0],-dv[2],dv[1])).to_track_quat('-Z','Y').to_euler()
    for y in(0,3.3): area((-3.0,2.6+y,0),(40,2.4),146,(1,-.25,0)); area((7.51+2.4,1.7+y,0),(40,1.6),190,(-1,-.15,0))
    for k in range(5):
        me=bpy.data.meshes.new('g'); z0=-22+k*10; me.from_pydata([(-3.4,-z0,-.5),(-3.4,-z0-10.5,-.5),(-3.4,-z0-10.5,10.),(-3.4,-z0,10.)],[],[(0,1,2,3)]); u=me.uv_layers.new(); q=k%3; u.data.foreach_set('uv',[.05+.3*q,0,.38+.3*q,0,.38+.3*q,.95,.05+.3*q,.95]); mt=bpy.data.materials.new('g'); mt.use_nodes=True; n=mt.node_tree; b=n.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(0,0,0,1); t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load('/home/claude/env/branch.png'); n.links.new(t.outputs[1],b.inputs['Alpha']); me.materials.append(mt); g=bpy.data.objects.new('g',me); C.link(g)
s.render.bake.margin=3; t0=time.time()
for i,o in enumerate(objs):
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; s.render.bake.use_clear=(i==0)
    if kind=='ao': bpy.ops.object.bake(type='AO')
    else: s.render.bake.use_pass_color=False; bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'})
    print(o.name,round(time.time()-t0),flush=True)
a=np.empty(2048*2048*4,np.float32); img.pixels.foreach_get(a); np.save(f'lm2_{fl}_{kind}.npy',a.reshape(2048,2048,4)[::-1]); print('끝',flush=True)
