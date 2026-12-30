# 얼굴·몸 점토 미리보기 : hv.py npz(P,F) 이름:카메라 ...
import sys; from clay import *
def go(objs,views,out='c.png',res=(760,900),spp=40,light='rake',grid=None):
    s=scene(res,spp); ms={'skin':mat('s',(.46,.42,.37),.55),'eye':mat('e',(.75,.74,.7),.08),'teeth':mat('t',(.55,.48,.30),.25),'flesh':mat('f',(.10,.03,.03),.3),'nail':mat('n',(.2,.16,.12),.4),'wet':mat('w',(.45,.30,.28),.08)}
    for i,(P,F,m) in enumerate(objs): mesh(f'o{i}',P,F,ms[m])
    ims=[]
    from PIL import Image
    for i,(p,t,l) in enumerate(views):
        for o in [o for o in bpy.data.objects if o.type=='LIGHT']: bpy.data.objects.remove(o)
        p=np.array(p,float);t=np.array(t,float); f=(t-p)/np.linalg.norm(t-p); r=np.cross(f,[0,1,0]); r/=np.linalg.norm(r); D=np.linalg.norm(t-p); 
        area(t-f*8-r*9+np.array([0,8,0]),t,900,1.6); area(t-f*2+r*10+np.array([0,2,0]),t,260,3,(.6,.78,1)); area(t-f*12,t,60,5)
        cam(p,t,l); shot(f'/tmp/hv{i}.png'); ims.append(Image.open(f'/tmp/hv{i}.png').convert('RGB'))
    c=Image.new('RGB',(res[0]*len(ims),res[1])); [c.paste(x,(res[0]*i,0)) for i,x in enumerate(ims)]; c.save(out)
