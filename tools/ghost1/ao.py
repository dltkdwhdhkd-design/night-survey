import pickle,os; from clay import *
sf='-lite' if os.environ.get('LITE') else ''
D=pickle.load(open(f'parts{sf}.pkl','rb')); s=scene((64,64),20); s.cycles.use_denoising=False; s.world.light_settings.distance=.6; m=mat('a',(.8,.8,.8)); obs={}
for k,p in D['parts'].items():
    if k.startswith('hair') or k=='fringe': continue
    o=mesh(k,p['P'],p['F'],m); o.data.color_attributes.new('ao','FLOAT_COLOR','POINT'); o.data.color_attributes.active_color_index=0; obs[k]=o
s.render.bake.target='VERTEX_COLORS'; out={}
for k,o in obs.items():
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='AO')
    a=np.zeros(len(o.data.vertices)*4,np.float32); o.data.color_attributes[0].data.foreach_get('color',a); a=a.reshape(-1,4)[:,0]
    ed=np.array([e.vertices[:] for e in o.data.edges]); 
    for _ in range(2): z=np.zeros_like(a);c=np.zeros_like(a); [ (np.add.at(z,ed[:,i],a[ed[:,1-i]]),np.add.at(c,ed[:,i],1)) for i in(0,1)]; a=.5*a+.5*z/np.maximum(c,1)
    out[k]=a; print(k,a.min(),a.mean(),flush=True)
pickle.dump(out,open(f'ao{sf}.pkl','wb'))
