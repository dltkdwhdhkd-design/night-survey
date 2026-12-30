import bpy,sys,numpy as np
from mathutils import Vector
from body import *
def scene(res=(700,900),spp=48):
    bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene
    s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.render.resolution_x,s.render.resolution_y=res
    s.view_settings.view_transform='AgX'; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.05,.055,.065,1)
    return s
def mesh(name,V,F,mat=None,smooth=True):
    me=bpy.data.meshes.new(name); me.from_pydata([(x,-z,y) for x,y,z in V],[],F); me.update()
    if smooth: me.shade_smooth()
    o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o)
    if mat: me.materials.append(mat)
    return o
def mat(n,c,r=.55):
    m=bpy.data.materials.new(n); m.use_nodes=True; b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; return m
def cam(pos,tgt,lens=85):
    c=bpy.data.cameras.new('c'); c.lens=lens; o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o)
    p=Vector((pos[0],-pos[2],pos[1])); t=Vector((tgt[0],-tgt[2],tgt[1])); o.location=p; o.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler(); bpy.context.scene.camera=o; c.clip_end=500; return o
def area(pos,tgt,e,size,col=(1,1,1)):
    l=bpy.data.lights.new('l','AREA'); l.energy=e; l.size=size; l.color=col; o=bpy.data.objects.new('l',l); bpy.context.collection.objects.link(o)
    p=Vector((pos[0],-pos[2],pos[1])); t=Vector((tgt[0],-tgt[2],tgt[1])); o.location=p; o.rotation_euler=(t-p).to_track_quat('-Z','Y').to_euler()
def shot(f): bpy.context.scene.render.filepath=f; bpy.ops.render.render(write_still=True)
if __name__=='__main__':
    V,VT,G=build(); V=sculpt(V,13380); B,names,M=bindings(V)
    J={}
    for k,rot in enumerate([{}, {'jaw':rx(24)}]):
        P,_=pose(V,B,names,M,rot); s=scene((560,760),40); m=mat('clay',(.55,.5,.46)); F,_=faces(G,'body'); o=mesh('b',P[:13380],F,m); o.modifiers.new('s','SUBSURF').render_levels=1
        e=mat('eye',(.8,.8,.78),.1)
        for q in('helper-l-eye','helper-r-eye','helper-upper-teeth','helper-lower-teeth','helper-tongue'): F,_=faces(G,q); x=mesh(q,P,F,e); x.modifiers.new('s','SUBSURF').render_levels=1
        h=B['head']['head']; area((-6,17,12),(0,11,1),900,4); area((9,12,4),(0,10.5,1),250,5,(.7,.8,1)); 
        cam((1.0,h[1]+.35,13),(0,h[1]+.32,.9),105); shot(f'/home/claude/gh/f{k}.png')
        if k==0: cam((12,h[1]+.35,3),(0,h[1]+.1,.7),90); shot('/home/claude/gh/f2.png')
    from PIL import Image
    c=Image.new('RGB',(1680,760)); [c.paste(Image.open(f'/home/claude/gh/f{k}.png'),(560*i,0)) for i,k in enumerate((0,2,1))]; c.save('/home/claude/gh/c.png')
