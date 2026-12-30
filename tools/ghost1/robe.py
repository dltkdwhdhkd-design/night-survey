# 수의(삼베) : 실제 옷본처럼 앞판·뒤판을 이어 붙인 T자 옷을 만들고 몸에 입혀 천 계산으로 떨어뜨린다
import bpy,sys,numpy as np
from body import *
from clay import mesh
S=.1 # dm->m
V,VT,G=build(); V=sculpt(V,13380); B,names,M=bindings(V)
F,_=faces(G,'body')
# 시작 자세: 팔을 옆으로 들기
def armrot(sd):
    a=B[f'upperarm01.{sd}']['head']; b=B[f'wrist.{sd}']['head']; d=(b-a)/np.linalg.norm(b-a); t=np.array([1. if sd=='L' else -1.,-.02,.02]); t/=np.linalg.norm(t)
    v=np.cross(d,t); c=d@t; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
RT={f'upperarm01.{s}':armrot(s) for s in 'LR'}
P0,_=pose(V,B,names,M,RT)
def partial(k):
    from scipy.spatial.transform import Rotation as Ro
    r={n:Ro.from_rotvec(Ro.from_matrix(R).as_rotvec()*k).as_matrix() for n,R in RT.items()}; return pose(V,B,names,M,r)[0]
keys=[P0[:13380],partial(.66)[:13380],partial(.33)[:13380],V[:13380]]
sh=(P0[[i for i in range(13380) if abs(P0[i,0])<2.2 and abs(P0[i,0])>1.5]][:,1]).max(); print('shoulder top',sh)
h=.112
W=5.5; top=sh+.10; hem=-5.6; body_w=2.45; sleeve_h=1.95
nb=int(round(body_w/h)); nx=2*int(round(W/h)); mid=nx//2; xs=(np.arange(nx+1)-mid)*h; ny=int(round((top-hem)/h)); ys=top-np.arange(ny+1)*h
js=int(round(sleeve_h/h)); rng=np.random.default_rng(4)
def rows(ci):            # 칸 열 ci 에서 쓰는 마지막 행
    k=ci-mid if ci>=mid else mid-1-ci
    if k<nb: return ny
    return js+int((k-nb)*.10)
def neck(x,y,front):
    ax=abs(x)
    if front: return ax<.80 and y>top-1.75*(1-ax/.80)**.9
    return ax<.74 and y>top-.20*(1-(ax/.74)**2)
cells={}
nz=lambda i,k:np.sin(i*.9+k*7)*.5+np.sin(i*.37+k*3)*.8+rng.random()*.5
for s in(1,-1):
    for i in range(nx):
        R_=rows(i); rag=int(max(0,2.2+2.0*nz(i,s))) if R_==ny else 0
        for j in range(R_-rag):
            if not neck((xs[i]+xs[i+1])/2,(ys[j]+ys[j+1])/2,s>0): cells[(i,j,s)]=1
# 찢어진 구멍
for (ci,cj,s,ra,rb) in [(mid+9,ny-24,1,1.5,4),(mid-14,ny-15,1,1.2,3),(mid+4,ny-34,-1,1.3,3.5),(mid-6,ny-12,-1,2,3)]:
    for k in list(cells):
        if k[2]==s and ((k[0]-ci)/ra)**2+((k[1]-cj)/rb)**2<1: del cells[k]
def seam(i,j):
    k=abs(i-mid)
    if j==0: return True
    if k==nb and j>=js: return j<ny-22          # 아래쪽 옆트임
    if k>nb: return j==rows(i if i>mid else i-1) or j==rows(i-1 if i>mid else i) and j>=js
    return False
slits=[(mid+6,1,18),(mid-9,1,26),(mid+15,1,12),(mid-3,-1,20),(mid+11,-1,14),(mid-15,-1,24)]
sl={(i,s):l for i,s,l in slits}
idx={};P=[];UV=[];zc=.30
def vid(i,j,s,cell):
    tag=0
    if (i,s) in sl and j>ny-sl[(i,s)]: tag=1 if cell>=i else 2
    key=(i,j,0 if seam(i,j) else s,tag)
    if key not in idx:
        x=xs[i];y=ys[j];k=abs(i-mid); low=np.clip((3.0-y)/8.5,0,1)
        if k<=nb:
            e=k/nb; prof=np.sqrt(max(0,1-e**5)) if j>=js else (np.sqrt(max(0,1-e**5))*.45+.55)
            d=1.28*(1+.45*low)*min(1,(j/6)**.5)*prof
        else:
            r=j/max(1,rows(i if i>mid else i-1)); d=1.0*np.sqrt(max(0,1-(2*r-1)**2)) if r>.5 else 1.0*min(1,(r*2)**.5)
        if tag: d*=1
        q=0 if key[2]==0 else s
        idx[key]=len(P); P.append([x*(1+.42*low*(k<=nb)),y,zc+q*d]); UV.append([x*.1,y*.1])
    return idx[key]
FR=[]
for (i,j,s) in cells:
    q=[vid(i,j,s,i),vid(i+1,j,s,i),vid(i+1,j+1,s,i),vid(i,j+1,s,i)]
    FR.append(q if s<0 else q[::-1])
P=np.array(P); rev={v:k for k,v in idx.items()}
print('robe',len(P),len(FR))
bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.gravity=(0,0,-9.8)
bo=mesh('body',keys[0]*S,F); bo.shape_key_add(name='Basis')
for k in range(1,4):
    sk=bo.shape_key_add(name=f'k{k}'); 
    sk.data.foreach_set('co',(np.c_[keys[k][:,0],-keys[k][:,2],keys[k][:,1]]*S).ravel())
t0,t1=14,54
for k in range(1,4):
    sk=bo.data.shape_keys.key_blocks[f'k{k}']; fr=lambda q:t0+(t1-t0)*q/3
    for q in range(0,4): sk.value=1. if q==k else 0.; sk.keyframe_insert('value',frame=fr(q))
c=bo.modifiers.new('c','COLLISION'); bo.collision.thickness_outer=.006; bo.collision.cloth_friction=12; bo.collision.damping=.6
ro=mesh('robe',P*S,FR); m=ro.modifiers.new('cl','CLOTH'); st=m.settings; st.quality=8; st.mass=.22; st.tension_stiffness=22; st.compression_stiffness=22; st.shear_stiffness=6; st.bending_stiffness=.06; st.tension_damping=8;st.compression_damping=8;st.shear_damping=8;st.bending_damping=.25; st.air_damping=1.5
m.collision_settings.collision_quality=3; m.collision_settings.distance_min=.006; m.collision_settings.use_self_collision=False
END=int(sys.argv[1]) if len(sys.argv)>1 else 110
m.point_cache.frame_end=END; sc.frame_end=END
import time; T=time.time()
for f in range(1,END+1):
    sc.frame_set(f)
    if f%20==0: print(f,round(time.time()-T,1),flush=True)
dg=bpy.context.evaluated_depsgraph_get(); ev=ro.evaluated_get(dg); me=ev.to_mesh(); co=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)/S; Q=np.c_[co[:,0],co[:,2],-co[:,1]]
tri=np.array([f+[-1]*(4-len(f)) for f in FR]); np.savez('robe.npz',P=Q,P0=P,F=tri,UV=np.array(UV),V=V,side=np.array([rev[i][2] for i in range(len(P))])); print(Q.min(0),Q.max(0))
