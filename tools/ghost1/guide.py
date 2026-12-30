import re,numpy as np,cv2,pickle
src=open('tex.py').read().replace('cache=True','cache=False'); exec(src[:src.index("# ── 핏줄")])
AO=pickle.load(open('ao.pkl','rb')); G='/home/claude/night-survey/art/guide/'; import os; os.makedirs(G,exist_ok=True)
import json; cams={}
def samp(img,u,v): h,w=img.shape[:2]; return img[np.clip((v%1*h).astype(int),0,h-1),np.clip((u%1*w).astype(int),0,w-1)]
def ortho(name,parts,c,right,up,half,n=1536,extra=()):
    right,up=nrm(np.array(right,float)),nrm(np.array(up,float)); fw=np.cross(right,up); T=[];A=[]
    for k in parts:
        p=PT[k]; F=np.array(p['F']); N=vn(p); P=p['P']; q=np.c_[(P-c)@right/half*.5+.5,.5-(P-c)@up/half*.5]; ao=AO.get(k,np.ones(len(P)))
        uv=p['UV'] if p['UV'].ndim==3 else p['UV'][F]; mid={'head':0,'limbs':1,'torso':2,'eyeL':3,'eyeR':3,'nails':5}.get(k,4)
        for t in([0,1,2],[0,2,3]):
            f=F[:,t]; fk=(np.linalg.norm(P[f].mean(1)-c,axis=1)<half*1.75) if name.startswith('hand') else np.ones(len(f),bool); f=f[fk]; T.append(q[f]); A.append(np.dstack([N[f],ao[f][...,None],uv[fk][:,t],np.full((*f.shape,1),mid),((P[f]-c)@fw)[...,None]]))
    O,M=raster(np.concatenate(T),np.concatenate(A).astype(np.float64),n,False); m=M>0; N=nrm(O[...,:3]); L=nrm(right*-.35+up*.55+fw*1.); sh=.52+.48*np.clip(N@L,0,1); sh*=.35+.65*np.clip(O[...,3]*1.15,0,1)
    alb=np.zeros((n,n,3)); 
    for i,f in enumerate(('head_c','limbs_c','torso_c','eye_c','flesh_c')):
        k=m&(np.round(O[...,6])==i); tx=cv2.imread(f'out/{f}.webp')[:,:,:3]/255.; alb[k]=samp(tx,O[...,4][k],1-O[...,5][k])
    alb[m&(np.round(O[...,6])==5)]=[.10,.13,.16]
    col=np.where(m[...,None],np.clip(alb*1.25,0,1)*sh[...,None],.5); clay=np.where(m[...,None],.72*sh[...,None],.5)
    cv2.imwrite(G+name+'.png',(np.clip(clay,0,1)*np.ones(3)*255).astype(np.uint8)); cv2.imwrite(G+name+'_color.png',(col*255).astype(np.uint8)); cams[name]=dict(c=list(map(float,c)),right=right.tolist(),up=up.tolist(),half=half)
fy=(eL[1]+eR[1])/2-.15
ortho('face_front',['head','torso','eyeL','eyeR','mouthin','teeth'],np.array([0,fy,1.]),[1,0,0],[0,1,0],1.62)
ortho('face_side',['head','torso','eyeL','eyeR','mouthin'],np.array([0,fy,.75]),[0,0,1],[0,1,0],1.62)
B_={b['name']:b for b in D['bones']}; w=B_['wrist.L']['pos']; hd=nrm(B_['finger3-1.L']['pos']-w); ac=B_['finger5-1.L']['pos']-B_['finger2-1.L']['pos']; nn=nrm(np.cross(hd,ac)); nn=nn if nn[1]>0 else -nn; r_=nrm(np.cross(hd,nn)); cc=w+hd*1.05
ortho('hand_back',['limbs','torso','nails'],cc,r_,hd,1.75); ortho('hand_palm',['limbs','torso','nails'],cc,-r_,hd,1.75)
json.dump(cams,open(G+'cameras.json','w'))
