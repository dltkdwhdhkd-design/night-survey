import pickle,sys; from clay import *
def load_scene(tex=False,skip=(),rot=None,V=None):
    D=pickle.load(open('parts.pkl','rb')); ms={'skin':mat('skin',(.46,.44,.40),.5),'skin_head':mat('a',(.46,.44,.40)),'skin_limb':mat('a',(.46,.44,.40)),'skin_body':mat('a',(.46,.44,.40)),'fringe':mat('a',(.40,.34,.24)),'cloth':mat('cloth',(.40,.34,.24),.92),'teeth':mat('teeth',(.55,.48,.30),.25),'flesh':mat('flesh',(.10,.02,.02),.25),'eye':mat('eye',(.75,.74,.70),.08),'nail':mat('nail',(.16,.13,.10),.4)}
    h=mat('hair',(.01,.009,.009),.32); ms['hair']=h; n=h.node_tree; t=n.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load('/home/claude/gh/t_hair.png'); b=n.nodes['Principled BSDF']; n.links.new(t.outputs[1],b.inputs['Alpha']); n.links.new(t.outputs[0],b.inputs['Base Color'])
    for k,p in D['parts'].items():
        if k in skip: continue
        o=mesh(k,p['P'],p['F'],ms[p['mat']]); me=o.data
        if p['mat']=='hair':
            u=me.uv_layers.new(); li=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',li); uv=p['UV'][li].copy(); uv[:,1]=1-uv[:,1]; u.data.foreach_set('uv',uv.ravel()); me.normals_split_custom_set_from_vertices([(x,-z,y) for x,y,z in p['N']])
    return D
if __name__=='__main__':
    s=scene((620,900),40); s.cycles.transparent_max_bounces=24; D=load_scene(); y=D['HC'][1]
    area((-10,18,20),(0,5,0),5200,3,(1,.95,.85)); area((14,10,-10),(0,6,0),2600,5,(.55,.7,1))
    v=[((1.5,3.5,46),(0,2.6,.4),72),((3.0,y+.2,14),(0,y-.7,.9),95),((-9,y,-20),(0,y-3,.4),80)]
    for i,(a,b,l) in enumerate(v): cam(a,b,l); shot(f'/home/claude/gh/v{i}.png')
    from PIL import Image
    c=Image.new('RGB',(1860,900)); [c.paste(Image.open(f'v{i}.png'),(620*i,0)) for i in range(3)]; c.save('c.png')
