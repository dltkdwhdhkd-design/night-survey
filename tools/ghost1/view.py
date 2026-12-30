import sys; from clay import *
def robe_view(out='c.png'):
    d=np.load('robe.npz'); V=d['V']; _,_,G=load(); F,_=faces(G,'body')
    s=scene((560,900),32); sk=mat('skin',(.42,.40,.36)); cl=mat('cloth',(.42,.36,.25),.9); cl.node_tree.nodes['Principled BSDF']
    b=mesh('b',V[:13380],F,sk); b.modifiers.new('s','SUBSURF').render_levels=1
    o=mesh('r',d['P'],[[x for x in f if x>=0] for f in d['F'].tolist()],cl); o.modifiers.new('s','SUBSURF').render_levels=1; so=o.modifiers.new('t','SOLIDIFY'); so.thickness=.03
    area((-14,16,18),(0,3,0),7000,5); area((16,8,-6),(0,3,0),2500,6,(.6,.75,1))
    ims=[]
    for k,p in enumerate([(3,4,44),(40,4,8),(-8,4,-43)]): cam(p,(0,1.9,.4),75); shot(f'/home/claude/gh/v{k}.png'); ims.append(f'v{k}.png')
    from PIL import Image
    c=Image.new('RGB',(1680,900)); [c.paste(Image.open(f),(560*i,0)) for i,f in enumerate(ims)]; c.save(out)
robe_view()
