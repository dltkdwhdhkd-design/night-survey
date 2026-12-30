from kit import *; import kit
L,W,H,TH=26.,2.7,2.75,.16; X0,X1=-W/2,W/2; Z0=-L/2
wuv=lambda z,y,o=0: [(z+13+o)/5.8,(H-y)/H]
def wall(x,nx,z0,z1,y0,y1,o=0):
    n=max(1,int(np.ceil((z1-z0)/2.9)))
    for k in range(n): a,b=z0+(z1-z0)*k/n,z0+(z1-z0)*(k+1)/n; quad('wall',[[x,y0,a],[x,y0,b],[x,y1,b],[x,y1,a]],[nx,0,0],[wuv(a,y0,o),wuv(b,y0,o),wuv(b,y1,o),wuv(a,y1,o)])
def reveal(x,nx,z0,z1,y0,y1,o=0,sill=True):   # 벽 두께
    x2=x-nx*TH
    for z,n in((z0,1),(z1,-1)): quad('wall',[[x,y0,z],[x2,y0,z],[x2,y1,z],[x,y1,z]],[0,0,n],[wuv(z,y0,o),wuv(z+TH*n,y0,o),wuv(z+TH*n,y1,o),wuv(z,y1,o)])
    quad('wall',[[x,y1,z0],[x,y1,z1],[x2,y1,z1],[x2,y1,z0]],[0,-1,0],[wuv(z0,y1,o),wuv(z1,y1,o),wuv(z1,y1+TH,o),wuv(z0,y1+TH,o)])
    if sill: quad('wall',[[x,y0,z0],[x,y0,z1],[x2,y0,z1],[x2,y0,z0]],[0,1,0],[wuv(z0,y0,o),wuv(z1,y0,o),wuv(z1,y0-TH,o),wuv(z0,y0-TH,o)])
# ───── 마룻바닥
bw=W/26
for i in range(26):
    z=Z0-R.uniform(0,2); x=X0+(i+.5)*bw
    while z<L/2:
        ln=R.uniform(2.,3.9); a,b=max(z,Z0),min(z+ln,L/2); z+=ln
        if b-a<.05: continue
        hole=(i in(17,18) and a<-3.1<b) or (i==6 and a<4.6<b) or (i==21 and a<9.2<b)
        segs=[(a,b)]
        if hole: c=-3.1 if i in(17,18) else 4.6 if i==6 else 9.2; w_=.55 if i==17 else .38; segs=[(a,c-w_+R.normal()*.06),(c+w_+R.normal()*.06,b)]
        k=int(R.integers(0,8)); vo=R.random()
        for sa,sb in segs:
            if sb-sa<.08: continue
            t=rx(R.normal()*.0006)@rz(R.normal()*.006); y=-.011+R.normal()*.0009
            if hole and i==6 and sb<4.6: t=rx(.045); y+=(sb-sa)*.0225
            box('floor',(bw-.0028,.022,sb-sa-.002),(x,y,(sa+sb)/2),t,.0022,np.ones(3)*R.uniform(.80,1.12),uv=lambda ax,sg,q,s,k=k,vo=vo,zc=(sa+sb)/2:[(k+.5+np.clip((q[0] if ax!=0 else q[1]*3)/bw,-.492,.492))/8,(q[2]+zc)/2.+vo],skip='y-')
for k in range(34): box('trim',(W,.07,.05),(0,-.058,Z0+.3+k*.78),bev=.003,col=(.45,.42,.38),skip='y-')
kit.DS=.4
quad('floor',[[X0,-.26,Z0],[X1,-.26,Z0],[X1,-.26,-Z0],[X0,-.26,-Z0]],[0,1,0],[[0,0],[1,0],[1,9],[0,9]],(.10,.09,.075))
kit.DS=1.
# ───── 왼쪽 벽과 창 9짝
def sash(x,z,y,w,h,m=3,kz=2,st=.042,dp=.030,panes=None,col=(1,1,1)):
    for s in(-1,1): box('trim',(dp,h,st),(x,y,z+s*(w-st)/2),col=col)
    for s in(-1,1): box('trim',(dp,st*(1.35 if s<0 else 1),w-2*st),(x,y+s*(h-st)/2,z),col=col)
    iw,ih=w-2*st,h-2*st
    for k in range(1,kz): box('trim',(dp*.75,ih,.018),(x,y,z-iw/2+iw*k/kz),bev=.003,col=col)
    for k in range(1,m): box('trim',(dp*.75,.018,iw),(x,y-ih/2+ih*k/m,z),bev=.003,col=col)
    for a in range(kz):
        for b in range(m):
            pz=z-iw/2+iw*(a+.5)/kz; py=y-ih/2+ih*(b+.5)/m; pw,ph=iw/kz-.012,ih/m-.012; st_=(panes or {}).get((a,b),0)
            if st_==1: continue            # 빠진 유리
            if st_==2: shard(x,py,pz,pw,ph); continue
            if st_==3: plank((.006,ph+.05,pw+.05),(x+.018*(1 if x<0 else -1),py+R.normal()*.01,pz),rx(R.normal()*.05),.001); continue
            o=R.random(2)*.3; quad('glass',[[x,py-ph/2,pz-pw/2],[x,py-ph/2,pz+pw/2],[x,py+ph/2,pz+pw/2],[x,py+ph/2,pz-pw/2]],[1 if x<0 else -1,0,0],[[o[0],o[1]+.6],[o[0]+.6,o[1]+.6],[o[0]+.6,o[1]],[o[0],o[1]]],lm=False)
PI=2.88; WZ=[Z0+.52+PI*(k+.5)-.04 for k in range(9)]; ww=1.94; wy0,wy1=.92,2.18; zz=Z0
for k,zc in enumerate(WZ):
    a,b=zc-ww/2,zc+ww/2; wall(X0,1,zz,a,0,H); wall(X0,1,a,b,0,wy0); wall(X0,1,a,b,wy1,H); reveal(X0,1,a,b,wy0,wy1); zz=b
    box('trim',(TH+.06,.035,ww+.10),(X0-TH/2+.02,wy0+.012,zc),bev=.006); box('trim',(.05,.05,ww),(X0-.05,wy1-.025,zc)); [box('trim',(.09,wy1-wy0,.045),(X0-.06,(wy0+wy1)/2,zc+s*(ww-.045)/2)) for s in(-1,1)]
    [box('trim',(.02,.075,ww+.16),(X0+.010,y,zc),bev=.004) for y in(wy1+.035,)]; [box('trim',(.02,wy1-wy0+.05,.075),(X0+.010,(wy0+wy1)/2+.01,zc+s*(ww/2+.037)),bev=.004) for s in(-1,1)]
    p1={};p2={}
    for q in(p1,p2):
        for c in range(2):
            for d in range(3): u=R.random(); q[(c,d)]=1 if u<.05 else 2 if u<.13 else 3 if u<.17 else 0
    if k==4: p1={(0,0):1,(1,0):2,(0,1):2,(1,1):0,(0,2):0,(1,2):0}
    sl=[0,0,.0,.34,0,0,.12,0,0][k]; sash(X0-.045,zc-ww/4+.012+sl,(wy0+wy1)/2+.015,ww/2+.03,wy1-wy0-.075,panes=p1); sash(X0-.085,zc+ww/4-.012,(wy0+wy1)/2+.015,ww/2+.03,wy1-wy0-.075,panes=p2)
wall(X0,1,zz,L/2,0,H); wall_skirt=[(Z0,L/2)]
for k in range(10): a,b=Z0+k*2.6,Z0+(k+1)*2.6; box('trim',(.016,.115,2.598),(X0+.008,.056,(a+b)/2),bev=.004,skip='x-y-')
quad('night',[[X0-7,-2.2,-24],[X0-7,-2.2,24],[X0-7,8.0,24],[X0-7,8.0,-24]],[1,0,0],[[0,1],[2,1],[2,0],[0,0]],lm=False)
# ───── 오른쪽 벽 : 교실 셋
def door(z0,w,h,x,openz=0.,rot=0.,seed=0):
    q=np.random.default_rng(seed); zc=z0+w/2+openz; st=.085; dp=.034; h=h-.015; G=lambda dy,dz:(x,dy,zc+dz)
    [box('trim',(dp,h,st),G(h/2,s*(w-st)/2)) for s in(-1,1)]; [box('trim',(dp,t,w-2*st),G(y,0)) for y,t in((.07,.14),(.86,.10),(h-.045,.09))]
    box('trim',(dp*.75,.028,w-2*st),G((.91+h-.09)/2,0),bev=.003); box('trim',(dp*.75,h-1.0,.028),G((.91+h-.09)/2,0),bev=.003)
    n=6; iw=w-2*st
    for k in range(n): box('trim',(.014,.68,iw/n-.003),G(.475,-iw/2+iw*(k+.5)/n),bev=.003)
    for a in(-1,1):
        for b in range(2):
            u=q.random(); ph=(h-.09-.91)/2-.03; pw=iw/2-.028; py=.91+ph/2+.01+b*(ph+.035); pz=zc+a*iw/4
            if u<.14: shard(x,py,pz,pw,ph); continue
            o=q.random(2)*.4; quad('glass',[[x,py-ph/2,pz-pw/2],[x,py-ph/2,pz+pw/2],[x,py+ph/2,pz+pw/2],[x,py+ph/2,pz-pw/2]],[-1,0,0],[[o[0],o[1]+.5],[o[0]+.5,o[1]+.5],[o[0]+.5,o[1]],[o[0],o[1]]],lm=False)
    box('metal',(.012,.13,.034),(x-.022,.98,zc-(w/2-.045)),bev=.003,col=(.55,.5,.42)); 
MOD=8.62; zz=Z0
def slipper(c,yaw,tip=0.,col=(1,1,1)):      # 실내화
    n=16;m=12; P=[];U=[]; ln=.235; rt=ry(yaw)@rz(tip)
    for i in range(n+1):
        t=i/n; w=.040*(np.sin(np.pi*min(1,max(.0,t*.94+.03)))**.42)*(1-.14*np.cos(t*np.pi*2+.4)); hh=.018+.042*np.exp(-((t-.72)/.17)**2)*(t<1)+.030*np.exp(-((t-.05)/.14)**2)
        for k in range(m+1): a=k/m*2*np.pi; y=np.sin(a); P.append([ (t-.5)*ln, .004 if y<0 else y**.8*hh, np.cos(a)*w]); U.append([t*.2+.03,k/m*.1+.8])
    s=m+1; F=[[i*s+k,i*s+k+1,(i+1)*s+k+1,(i+1)*s+k] for i in range(n) for k in range(m)]; P=np.array(P); N=np.zeros_like(P)
    for f in F: N[f]+=np.cross(P[f[1]]-P[f[0]],P[f[2]]-P[f[0]])
    N/=np.linalg.norm(N,axis=1,keepdims=True)+1e-9; 
    if (N*(P-[0,.015,0])).sum()<0: N=-N;F=[f[::-1] for f in F]
    add('board',P@rt.T+np.array(c),N@rt.T,U,F,col); 
def rack(z0,w,x):      # 신발장
    h=.84;d=.30;t=.018; xc=x-d/2; [box('trim',(d,h,t),(xc,h/2+.02,z)) for z in(z0+t/2,z0+w-t/2)]; [box('trim',(d,t,w-2*t),(xc,.05+k*(h-.06)/3,z0+w/2)) for k in range(4)]; box('trim',(d+.02,.022,w+.03),(xc,h+.03,z0+w/2)); box('trim',(.008,h,w),(x-.006,h/2+.02,z0+w/2),bev=.001,skip='x+'); nc=6
    [box('trim',(d-.01,(h-.06)/3-t,.012),(xc,.05+(j+.5)*(h-.06)/3,z0+w*k/nc),bev=.002) for k in range(1,nc) for j in range(3)]
    for j in range(3):
        for k in range(nc):
            if R.random()<.17: y=.05+j*(h-.06)/3+t/2; cz=z0+w*(k+.5)/nc; cl=np.array([.80,.77,.68])*R.uniform(.55,.95); [slipper((xc-.01+R.normal()*.01,y,cz+s*.052),np.pi+R.normal()*.12,0,cl) for s in((-1,1) if R.random()<.7 else (1,))]
for md in range(3):
    kit.DS=1.; b0=Z0+.07+md*MOD; o=2.9+md*1.7; d1=(b0+.40,b0+1.36); wn=(b0+1.95,b0+6.67); d2=(b0+7.26,b0+8.22); dh=2.04; tr=(2.13,2.55)
    for (a,b),isd in((d1,1),(wn,0),(d2,1)):
        wall(X1,-1,zz,a,0,H,o); zz=b
        if isd: wall(X1,-1,a,b,dh,tr[0],o); wall(X1,-1,a,b,tr[1],H,o); reveal(X1,-1,a,b,0,dh,o,False)
        else: wall(X1,-1,a,b,0,.98,o); wall(X1,-1,a,b,2.02,tr[0],o); wall(X1,-1,a,b,tr[1],H,o); reveal(X1,-1,a,b,.98,2.02,o)
        reveal(X1,-1,a,b,*tr,o); xx=X1+.05; n=1 if isd else 4
        for k in range(n):
            w_=(b-a)/n; sash(xx,a+w_*(k+.5),(tr[0]+tr[1])/2,w_,tr[1]-tr[0],1,2,.034,panes={(0,0):int(R.random()<.12),(1,0):2*int(R.random()<.12)})
            if not isd: sash(X1+(.045 if k%2 else .085),a+w_*(k+.5),1.50,w_+.03,1.02,2,2,.045,panes={(int(R.integers(0,2)),int(R.integers(0,2))):int(R.choice([0,0,1,2,3]))})
        if isd:
            [box('trim',(TH+.03,dh,.05),(X1+TH/2-.005,dh/2,z)) for z in(a+.025,b-.025)]; box('trim',(TH+.03,.06,b-a),(X1+TH/2-.005,dh-.03,(a+b)/2)); box('trim',(TH+.05,.018,b-a),(X1+TH/2,.006,(a+b)/2),bev=.004)
        [box('trim',(.02,(dh if isd else 1.10)+.04,.07),(X1-.010,dh/2 if isd else 1.50,z),bev=.004) for z in(a-.035,b+.035)]; box('trim',(.02,.07,b-a+.14),(X1-.010,dh+.055 if isd else 2.075,(a+b)/2),bev=.004)
        if not isd: box('trim',(TH+.05,.032,b-a+.08),(X1+TH/2-.02,.985,(a+b)/2),bev=.006)
    op=[(.0,.0),(.52,0),(0,.0)][md]; door(d1[0]+.03,.90,dh-.055,X1+.055,op[0]*0+(.50 if md==1 else 0),seed=md*7+1); door(d2[0]+.03,.90,dh-.055,X1+.055,-.34 if md==0 else 0,seed=md*7+2)
    # 팻말
    for z in(d1[0]+.10,): sv=(md*128+5)/512; add_n=[0,0,1]; u0,v0=cell(12); box('metal',(.20,.012,.012),(X1-.10,2.36,z),bev=.002); box('board',(.34,.115,.014),(X1-.22,2.27,z),bev=.002,col=(.85,.82,.72)); [quad('paper',[[X1-.385,2.215,z+s*.0085],[X1-.055,2.215,z+s*.0085],[X1-.055,2.325,z+s*.0085],[X1-.385,2.325,z+s*.0085]],[0,0,s],[[u0+(.01 if s>0 else .99)/4,v0+(sv+.24)/4],[u0+(.99 if s>0 else .01)/4,v0+(sv+.24)/4],[u0+(.99 if s>0 else .01)/4,v0+sv/4],[u0+(.01 if s>0 else .99)/4,v0+sv/4]],lm=False) for s in(1,-1)]
    rack(wn[0]+.05,1.52,X1-.018); rack(wn[0]+1.62,1.52,X1-.018); 
    if md!=1: rack(wn[0]+3.19,1.48,X1-.018)
    for a,b in((b0-.07,d1[0]),(d1[1],d2[0]),(d2[1],b0+MOD)): box('trim',(.016,.115,b-a-.15),(X1-.008,.056,(a+b)/2),bev=.004,skip='x+y-')
    # 교실 안
    kit.DS=.30
    xa=X1+TH; xb=xa+5.6; za,zb=b0-.05,b0+MOD-.10; quad('floor',[[xa,-.004,za],[xb,-.004,za],[xb,-.004,zb],[xa,-.004,zb]],[0,1,0],[[0,0],[0,2.8],[10,2.8],[10,0]],(.55,.52,.48),div=2); quad('wall',[[xb,0,za],[xb,0,zb],[xb,H,zb],[xb,H,za]],[-1,0,0],[wuv(za,0),wuv(zb,0),wuv(zb,H),wuv(za,H)],(.62,.62,.62)); quad('ceil',[[xa,H,za],[xb,H,za],[xb,H,zb],[xa,H,zb]],[0,-1,0],[[0,0],[4.6,0],[4.6,7],[0,7]],(.6,.6,.6))
    for z,n in((za,1),(zb,-1)): quad('wall',[[xa,0,z],[xb,0,z],[xb,H,z],[xa,H,z]],[0,0,n],[wuv(0,0,md),wuv(5.6,0,md),wuv(5.6,H,md),wuv(0,H,md)],(.7,.7,.7))
    wall_in=[(xa,za,zb)]; box('trim',(3.4,1.25,.04),((xa+xb)/2,1.55,za+.03),bev=.006); quad('board',[[(xa+xb)/2-1.64,.98,za+.055],[(xa+xb)/2+1.64,.98,za+.055],[(xa+xb)/2+1.64,2.12,za+.055],[(xa+xb)/2-1.64,2.12,za+.055]],[0,0,1],[[0,0],[1,0],[1,1],[0,1]],(.10,.17,.125))
    for k in range(3): zc=za+1.6+k*2.7; quad('night',[[xb-.01,.95,zc-.95],[xb-.01,.95,zc+.95],[xb-.01,2.2,zc+.95],[xb-.01,2.2,zc-.95]],[-1,0,0],[[.05,.62],[.35,.62],[.35,.12],[.05,.12]],(1.5,1.5,1.5),lm=False); [box('trim',(.05,1.3,.05),(xb-.03,1.57,zc+s),bev=0,lmap=False,col=(.4,.4,.4)) for s in(-.95,-.48,0,.48,.95)]; [box('trim',(.05,.05,1.95),(xb-.03,y,zc),bev=0,lmap=False,col=(.4,.4,.4)) for y in(.94,1.57,2.2)]
kit.DS=1.
wall(X1,-1,zz,L/2,0,H,2.9+3.4)
# ───── 책상과 걸상
kit.DS=.45
def frame(pts,rot,c,col=(.40,.42,.40)): tube('metal',np.array(pts)@rot.T+np.array(c),.011,6,col)
def desk(c,rot=I3,b=.004):
    c=np.array(c,float); box('trim',(.62,.022,.42),c+rot@[0,.70,0],rot,b,(1.15,1.05,.95)); box('trim',(.56,.10,.012),c+rot@[0,.63,.17],rot,.002); box('metal',(.54,.008,.30),c+rot@[0,.585,0],rot,.001,(.5,.52,.5)); 
    for s in(-1,1): frame([[s*.27,.69,-.17],[s*.27,.02,-.19],[s*.27,.012,-.17],[s*.27,.012,.17],[s*.27,.02,.19],[s*.27,.69,.17]],rot,c)
    frame([[-.27,.16,.17],[.27,.16,.17]],rot,c)
def chair(c,rot=I3,b=.004):
    c=np.array(c,float); box('trim',(.36,.016,.36),c+rot@[0,.40,0],rot,b,(1.15,1.05,.95)); box('trim',(.36,.16,.014),c+rot@(np.array([0,.70,-.19])),rot@rx(-.12),b,(1.15,1.05,.95))
    for s in(-1,1): frame([[s*.165,.80,-.205],[s*.165,.40,-.165],[s*.165,.012,-.19]],rot,c); frame([[s*.165,.39,-.16],[s*.165,.39,.15],[s*.165,.012,.17]],rot,c); frame([[s*.165,.12,-.18],[s*.165,.12,.165]],rot,c)
for md in range(3):
    b0=Z0+.07+md*MOD
    for i in range(3):
        for j in range(4):
            if R.random()<.30: continue
            c=(X1+TH+1.0+i*1.5+R.normal()*.12,0,b0+2.3+j*1.45+R.normal()*.12); a=R.normal()*.25+(np.pi if R.random()<.06 else 0); desk(c,ry(a),0); 
            if R.random()<.7: chair((c[0]+R.normal()*.1,0,c[2]+.48),ry(np.pi+a+R.normal()*.4),0)
chair((-.62,.17,-4.4),ry(.7)@rz(np.pi/2*.985)); desk((.72,0,5.9),ry(1.45)); chair((-.88,0,7.8),ry(2.3))
kit.DS=1.
# ───── 천장 텍스
nx,nz=9,43; tw,tl=.3,L/43; miss={(3,14),(4,14),(4,15),(5,15),(3,15),(2,14),(6,29),(6,30),(1,35),(7,6),(8,6),(5,37)}; hang={(5,14):('z',.55),(2,15):('x',-.75),(7,29):('z',-.42),(1,34):('z',.9)}
for i in range(nx):
    for j in range(nz):
        if (i,j) in miss: continue
        k=int(R.choice(16,p=np.array([1.6 if q in(0,2,3,5,7,8,10,12,13,15) else .7 for q in range(16)])/np.sum([1.6 if q in(0,2,3,5,7,8,10,12,13,15) else .7 for q in range(16)]))); x,z=X0+(i+.5)*tw,Z0+(j+.5)*tl; u0,v0=k%4/4,k//4/4; nb=any((i+a,j+b) in miss or (i+a,j+b) in hang for a in(-1,0,1) for b in(-1,0,1)); uv=lambda ax,sg,q,s:[u0+(.5+q[0]/tw*.98)/4 if ax!=0 else u0+.004+(q[1]+.01)*.5,v0+(.5+q[2]/tl*.98)/4 if ax!=2 else v0+.004+(q[1]+.01)*.5]
        if (i,j) in hang:
            ax,a=hang[(i,j)]; rot=rz(a) if ax=='z' else rx(a); pv=np.array([-np.sign(a)*tw/2 if ax=='z' else 0,0,np.sign(a)*tl/2 if ax=='x' else 0]); box('ceil',(tw-.004,.012,tl-.004),np.array([x,H,z])+pv-rot@pv,rot,.001,uv=uv); continue
        s=0 if not nb else R.normal()*.012; box('ceil',(tw-.003,.012,tl-.003),(x,H+.006-abs(s)*.4,z),rz(s)@rx(s*.6),.0015 if nb else .0009,np.ones(3)*R.uniform(.90,1.05),uv=uv,skip='y+' if nb else 'y+x+x-z+z-')
kit.DS=.3
for k in range(58): box('trim',(W+.2,.06,.035),(0,H+.045,Z0+.2+k*.45),bev=0,col=(.5,.46,.40),skip='y+x+x-')
quad('trim',[[X0-.1,H+.30,Z0],[X1+.1,H+.30,Z0],[X1+.1,H+.30,-Z0],[X0-.1,H+.30,-Z0]],[0,-1,0],[[0,0],[2.7,0],[2.7,26],[0,26]],(.20,.18,.16))
kit.DS=1.
for x in(X0+.014,X1-.014): [box('trim',(.028,.045,2.598),(x,H-.022,Z0+1.3+k*2.6),bev=.004) for k in range(10)]
# ───── 형광등, 전선
def lamp(z,rot=I3,c=None,tubes=(1,1)):
    c=np.array([0,H-.05,z]) if c is None else np.array(c,float); box('metal',(.15,.045,1.26),c,rot,.004,(1.1,1.1,1.05)); [box('metal',(.15,.055,.022),c+rot@[0,-.035,s*.605],rot,.003) for s in(-1,1)]
    for s,on in zip((-1,1),tubes):
        if on: tube('tube',np.array([[s*.043,-.045,-.585],[s*.043,-.045,.585]])@rot.T+c,.0145,10,(.80,.80,.74)); [tube('metal',np.array([[s*.043,-.045,e*.565],[s*.043,-.045,e*.592]])@rot.T+c,.0155,10,(.6,.6,.6)) for e in(-1,1)]
for k,z in enumerate((-10.6,-6.3,-1.5,2.4,6.7,11.)):
    if k==2: lamp(z,rx(.62)@rz(.10),(.10,H-.46,z+.12),(1,0)); wire=lambda a,b,s:[np.array(a)*(1-t)+np.array(b)*t-np.array([0,np.sin(t*np.pi)*s,0]) for t in np.linspace(0,1,14)]; tube('wire',wire((.10,H+.03,z-.45),(.10,H-.10,z-.40),-.0),.004,5); tube('wire',wire((.05,H+.03,z+.55),(.09,H-.72,z+.62),.10),.004,5)
    else: lamp(z,tubes=(1,int(k!=4)))
cat=lambda a,b,s,n=18:[np.array(a)*(1-t)+np.array(b)*t-np.array([0,4*t*(1-t)*s,0]) for t in np.linspace(0,1,n)]
tube('wire',cat((-.35,H+.02,-4.7),(-.15,H+.02,-3.7),.62),.0045,5); tube('wire',cat((.35,H+.02,4.7),(.5,H-.92,4.95),-.12),.004,5); tube('wire',cat((-.62,H+.02,8.1),(-.5,H+.02,8.6),.36),.004,5)
for k in range(9): tube('metal',[[X1-.022,H-.10,Z0+k*2.89],[X1-.022,H-.10,Z0+(k+1)*2.89]],.0105,8,(.75,.74,.70)); box('metal',(.012,.03,.035),(X1-.012,H-.10,Z0+k*2.89+.6),bev=.002)
for k,z in enumerate((-8.2,.5,9.1)): tube('metal',[[X1-.022,H-.10,z],[X1-.022,1.42,z]],.0095,8,(.75,.74,.70)); box('metal',(.03,.115,.075),(X1-.017,1.36,z),bev=.004,col=(1.1,1.08,.98)); box('board',(.012,.03,.018),(X1-.036,1.36,z),rz(.25),.002,(.5,.48,.42))
# ───── 소품
def ext(c):   # 소화기
    lathe('metal',[[.001,.0],[.062,.0],[.068,.012],[.068,.36],[.060,.405],[.030,.43],[.020,.445],[.020,.475],[.001,.476]],c,(.62,.085,.06),22); c=np.array(c); box('metal',(.03,.02,.13),c+[0,.485,.03],bev=.003,col=(.25,.24,.23)); box('metal',(.022,.012,.12),c+[0,.515,.035],rx(-.22),.003,(.25,.24,.23)); tube('wire',cat(c+[0,.47,-.02],c+[.076,.13,0],-.10,14),.008,7)
ext((X1-.10,0,d2[1]+.17-MOD)); ext((X0+.12,0,1.85))
hz=Z0+.07+MOD-.02; box('metal',(.14,.92,.62),(X0+.07,1.02,-5.72+.0),bev=.006,col=(.66,.10,.075)); box('metal',(.012,.84,.54),(X0+.146,1.02,-5.72),bev=.004,col=(.70,.11,.08)); box('metal',(.016,.10,.03),(X0+.158,1.0,-5.50),bev=.003,col=(.5,.5,.48)); u0,v0=cell(12); quad('paper',[[X0+.1535,1.20,-5.86],[X0+.1535,1.20,-5.58],[X0+.1535,1.32,-5.58],[X0+.1535,1.32,-5.86]],[1,0,0],[[u0+.49/4,v0+.99/4],[u0+.01/4,v0+.99/4],[u0+.01/4,v0+.76/4],[u0+.49/4,v0+.76/4]],lm=False)
pz=[WZ[k]+PI/2 for k in range(8)]      # 창 사이 기둥
def pin(i,z,y,w,h,rot=0.,curl=.06,side=0,seed=0):
    x=(X0+.006) if side==0 else (X1-.006); B=np.array([[0,1 if side==0 else -1,0],[0,0,-1],[-1 if side==0 else 1,0,0]],float); card('paper',i,(x,y,z),w,h,B@ry(rot),curl,div=6,seed=seed)
box('trim',(.022,.78,.86),(X0+.011,1.52,pz[0]),bev=.005); box('board',(.008,.70,.78),(X0+.022,1.52,pz[0]),bev=.001,col=(.060,.085,.055)); [pin(i,pz[0]+dz,y,.27,.27,a,.05,0,i) or None for i,dz,y,a in((0,-.20,1.68,.04),(1,.15,1.70,-.06),(4,-.17,1.36,-.10),(8,.20,1.37,.05))]
def shift(n,dx):  # 게시판 위 종이를 앞으로
    for q in M['paper']['P'][-n:]: q[:,0]+=dx
shift(4,.024); pin(5,pz[2],1.52,.50,.50,.015,.03,0,20); pin(2,pz[3]-.13,1.55,.30,.30,-.07,.09,0,21); pin(3,pz[3]+.20,1.40,.30,.30,.10,.10,0,22); pin(7,pz[4]+.02,1.60,.40,.40,.02,.05,0,23); pin(11,pz[6],1.55,.52,.52,-.01,.02,0,24); pin(6,X1*0+Z0+.07+MOD+1.65,1.45,.36,.36,.03,.06,1,25); pin(9,Z0+.07+1.65,1.50,.34,.34,-.03,.05,1,26); pin(10,Z0+.07+2*MOD+6.97,1.48,.38,.38,.02,.05,1,27)
# 전신 거울
mz=pz[5]; box('trim',(.035,1.62,.62),(X0+.0175,1.02,mz),bev=.006,col=(.8,.72,.6)); quad('mirror',[[X0+.0362,.29,mz-.25],[X0+.0362,.29,mz+.25],[X0+.0362,1.75,mz+.25],[X0+.0362,1.75,mz-.25]],[1,0,0],[[0,1],[.5,1],[.5,0],[0,0]],lm=False)
# 시계, 스피커
a=np.linspace(0,2*np.pi,33); u0,v0=cell(13); cx,cy,cz=X1-.045,2.33,Z0+.07+MOD-.02; lathe('metal',[[.001,0],[.150,0],[.160,.012],[.160,.032],[.148,.036]],(X1-.004,cy,cz),(.35,.32,.3),30,rz(np.pi/2)); P=[[cx+.010,cy,cz]]+[[cx+.010,cy+np.cos(t)*.148,cz+np.sin(t)*.148] for t in a]; U=[[u0+.125,v0+.125]]+[[u0+.125-np.sin(t)*.121*-1,v0+.125-np.cos(t)*.121] for t in a]; add('paper',P,np.tile([-1.,0,0],(len(P),1)),U,[[0,k+2,k+1] for k in range(32)])
box('trim',(.16,.24,.34),(X0+.08,2.46,pz[4]),bev=.006); [box('trim',(.006,.012,.28),(X0+.163,2.38+k*.026,pz[4]),bev=.001,col=(.5,.45,.4)) for k in range(7)]
# 양동이, 대걸레
bk=(X1-.20,0,Z0+.07+MOD+8.36); lathe('metal',[[.001,.004],[.095,.004],[.10,.0],[.128,.25],[.134,.258],[.128,.262],[.122,.25],[.092,.012],[.001,.012]],(X0+.28,0,-9.05),(.62,.66,.66),24); tube('trim',[[X0+.26,.06,-9.05],[X0+.05,1.32,-9.22]],.013,8); [tube('wire',cat((X0+.27,.10,-9.05),(X0+.27+R.normal()*.05,.03,-9.05+R.normal()*.06),-.03,6),.005,4,(9,8.5,7)) for _ in range(26)]
# 양 끝 : 문
for z,n in((Z0,1),(-Z0,-1)):
    for a,b,y0,y1 in((X0,-.86,0,H),(.86,X1,0,H),(-.86,.86,2.12,H)): quad('wall',[[a,y0,z],[b,y0,z],[b,y1,z],[a,y1,z]],[0,0,n],[wuv(a,y0,1),wuv(b,y0,1),wuv(b,y1,1),wuv(a,y1,1)])
    [box('trim',(.07,2.12,.10),(s*.825,1.06,z+n*.0),bev=.005) for s in(-1,1)]; box('trim',(1.72,.07,.10),(0,2.085,z),bev=.005)
    for s in(-1,1):
        aj=.62 if (z<0 and s>0) else .02; rot=ry(-s*aj*n); hg=np.array([s*.785,0,z-n*.01]); g=lambda dx,y,dz=0:hg+rot@np.array([-s*dx,y,dz]); [box('trim',(.09,2.03,.038),g(dx,1.02),rot) for dx in(.045,.725)]; [box('trim',(.60,t,.038),g(.385,y),rot) for y,t in((.09,.17),(.92,.12),(2.0,.07))]; box('trim',(.59,.68,.014),g(.385,.52),rot,.003); q=[g(.09,.98),g(.68,.98),g(.68,1.965),g(.09,1.965)]; quad('glass',q,rot@[0,0,n],[[0,1],[.7,1],[.7,0],[0,0]],lm=False); box('metal',(.02,.16,.03),g(.70,1.08,n*.03),rot,.004,(.7,.6,.35))
    quad('black',[[-1.0,0,z-n*1.6],[1.0,0,z-n*1.6],[1.0,H,z-n*1.6],[-1.0,H,z-n*1.6]],[0,0,n],[[0,0]]*4,lm=False); quad('floor',[[-1,-.004,z],[1,-.004,z],[1,-.004,z-n*1.6],[-1,-.004,z-n*1.6]],[0,1,0],[[0,0],[2,0],[2,.8],[0,.8]],(.3,.28,.25),lm=False); [quad('black',[[s,0,z],[s,0,z-n*1.6],[s,H,z-n*1.6],[s,H,z]],[-s,0,0],[[0,0]]*4,lm=False) for s in(-1,1)]
# ───── 낙엽, 종이, 유리, 얼룩, 거미줄
for k in range(190):
    w=int(R.integers(0,9)); z=WZ[w]+R.normal()*1.0 if R.random()<.75 else R.uniform(Z0+.2,-Z0-.2); x=X0+.05+abs(R.normal())*(.45 if R.random()<.7 else 1.1); 
    if abs(x)>1.28 or abs(z)>12.9: continue
    s=R.uniform(.05,.10); card('debris',int(R.integers(0,4)),(x,.006+R.random()*.006,z),s,s*1.1,ry(R.uniform(0,6.3))@rx(R.normal()*.12)@rz(R.normal()*.12),.55,np.ones(3)*R.uniform(.7,1.4),3,seed=k)
for k in range(34):
    z=R.uniform(-12.4,12.4); x=R.uniform(-1.1,.85); i=int(R.choice([14,15,14,15,8,10,1,6,9])); s=.21; card('paper',i,(x,.007+k*.00025,z),s,s*1.38 if i>=14 else s,ry(R.uniform(0,6.3)),.16,np.ones(3)*R.uniform(.7,1.),5,seed=200+k)
for k in(4,1,7): [card('decal',4+int(R.integers(0,2)),(X0+.22+R.random()*.35,.0040+q*.0006,WZ[k]+R.normal()*.35),.55,.55,ry(R.uniform(0,6.3)),0) for q in range(3)]
for k in range(26): s=R.uniform(.5,1.5); card('decal',int(R.choice([8,9,10,12,13])),(R.uniform(-1.1,1.1),.0022+k*.00008,R.uniform(-12.6,12.6)),s,s,ry(R.uniform(0,6.3)),0,np.ones(3)*.9)
for k in range(22): side=int(R.random()<.5); x=(X0+.0025) if side==0 else (X1-.0025); s=R.uniform(.35,1.0); B=np.array([[0,1 if side==0 else -1,0],[0,0,-1],[-1 if side==0 else 1,0,0]],float); y=R.choice([R.uniform(.15,.7),R.uniform(2.2,2.6)]); card('decal',int(R.integers(8,11)),(x,y,R.uniform(-12.3,12.3)),s,min(s,.5) if y>2 else s*.8,B@ry(R.choice([0,np.pi])),0)
st=.62
for k in range(15): sd=1 if k%2 else -1; card('decal',14,(-.18+sd*.085+.10*np.sin(k*.5),.0045,11.2-k*st),.115,.27,ry((.10 if sd>0 else -.10)+np.pi*0),0,np.ones(3)*(1-.03*k),flip=sd)
BR=np.array([[0,-1,0],[0,0,-1],[1,0,0]],float)
for z,y,i,s,a in((Z0+.07+MOD+7.60,1.34,6,.21,.12),(Z0+.07+MOD+7.92,1.46,7,.21,-.2),(Z0+.07+2.6,1.36,7,.20,.3),(Z0+.07+MOD+3.2,1.62,6,.21,-.1)): card('decal',i,(X1+.0515-.0,y,z),s,s*1.1,BR@ry(a),0,(2.6,2.4,2.2))
card('decal',7,(X0+.0375,1.12,mz+.05),.20,.23,np.array([[0,1,0],[0,0,-1],[-1,0,0]],float)@ry(.15),0)
for (x,z,a) in((X0,-12.98,0),(X1,-6.9,1),(X0,3.2,0),(X1,12.95,1),(X0,-1.35,0)): s=R.uniform(.45,.75); sx=1 if x<0 else -1; u0,v0=cell(11); sz=1 if z<0 else -1; P=[[x,H,z],[x+sx*s,H,z+sz*.02],[x+sx*s*.95,H-s*.95,z+sz*s*.35],[x,H-s,z+sz*.02]]; quad('decal',P,[0,-.2,sz],[[u0,v0],[u0+.25,v0],[u0+.25,v0+.25],[u0,v0+.25]],lm=False)
# ───── 조명 지도 배치

finish('school')
