from mh import *
NECK=.34
def build():
    V,VT,G=load()
    t=lambda n,w:target(V,n,w)
    t('macrodetails/asian-female-young',.5);t('macrodetails/asian-female-old',.5)
    t('macrodetails/universal-female-young-minmuscle-minweight',.45);t('macrodetails/universal-female-old-minmuscle-minweight',.55)
    t('macrodetails/height/female-young-minmuscle-minweight-maxheight',.3);t('macrodetails/height/female-old-minmuscle-minweight-maxheight',.3)
    # 여윈 얼굴
    t('head/head-fat-decr',.9);t('head/head-oval',.4);t('head/head-scale-horiz-decr',.15)
    t('head/head-age-incr',.15)
    for n,w in [('cheek/cheek-volume-decr',.8),('cheek/cheek-inner-decr',.35),('cheek/cheek-bones-incr',.75),
                ('eyes/eye-bag-incr',.6),('eyes/eye-bag-in',.6),('eyes/eye-push1-in',.5),('eyes/eye-push2-in',.4),('eyes/eye-height2-incr',.5),('eyes/eye-scale-incr',.6),
                ('eyes/eye-corner2-down',.35),
                ('armslegs/hand-fingers-length-incr',1.0),('armslegs/hand-fingers-diameter-decr',.6),('armslegs/hand-scale-incr',.4),
                ('armslegs/lowerarm-fat-decr',1.0),('armslegs/upperarm-fat-decr',1.0),('armslegs/lowerarm-scale-vert-incr',.6),
                ('armslegs/lowerleg-fat-decr',.8),('armslegs/upperleg-fat-decr',.8)]: lr(V,n,w)
    t('eyes/l-eye-trans-down',.25)            # 좌우를 조금 어긋나게
    t('eyes/r-eye-height2-incr',.35)
    t('mouth/mouth-scale-horiz-incr',.45);t('mouth/mouth-upperlip-volume-decr',.9);t('mouth/mouth-lowerlip-volume-decr',.9);t('mouth/mouth-angles-down',.12)
    t('mouth/mouth-laugh-lines-in',.2)
    t('nose/nose-width1-decr',.5);t('nose/nose-width2-decr',.6);t('nose/nose-width3-decr',.9);t('nose/nose-point-width-decr',.4);t('nose/nose-volume-decr',.4);t('nose/nose-scale-horiz-decr',.45);t('nose/nose-scale-depth-decr',.35);t('nose/nose-hump-decr',.5);t('nose/nose-scale-vert-decr',.45);t('mouth/mouth-trans-up',.35);t('mouth/mouth-scale-depth-decr',.6)
    t('forehead/forehead-temple-decr',.8);t('neck/neck-scale-vert-incr',.7);t('neck/neck-scale-horiz-decr',.6);t('neck/neck-scale-depth-decr',.5);t('neck/neck-double-decr',.6)
    t('torso/torso-scale-depth-decr',.4);t('torso/torso-muscle-pectoral-decr',.6);t('stomach/stomach-tone-incr',.2)
    for e in('left','right'): t(f'expression/units/asian/eye-{e}-opened-up',.9)
    t('expression/units/asian/eyebrows-left-inner-up',.5);t('expression/units/asian/eyebrows-right-inner-up',.35)
    t('expression/units/asian/neck-platysma',.5)
    # 목 늘이기: 머리는 통째로, 목은 뼈 비중만큼 나눠 올린다
    B,W=skeleton(V); r=np.zeros(len(V)); tot=np.zeros(len(V))
    k={'neck01':.28,'neck02':.55,'neck03':.8}
    kids={n for n in B}; 
    def under(n):
        while n: 
            if n=='head': return True
            n=B[n]['parent']
        return False
    for n,w in W.items():
        q=1. if under(n) else k.get(n,0.)
        for i,x in w: r[i]+=q*x; tot[i]+=x
    r=np.where(tot>0,r/np.maximum(tot,1e-9),0)
    i=np.arange(len(V)); h=(i>=13380)
    ax=np.clip((V[:,1]-9.0)/(10.14-9.0),0,1); near=(abs(V[:,0])<.32)&(V[:,2]<.72)
    r=np.where(h,np.where(near,ax,np.where(V[:,1]>9.2,1.,0.)),r)
    V[:,1]+=NECK*r; V[:,2]+=.10*r
    return V,VT,G
def g(P,c,s): 
    s=np.broadcast_to(np.array(s,float),(3,)); return np.exp(-(((P-np.array(c))/s)**2).sum(1))
def sculpt(V,nb):
    """얼굴과 몸을 직접 깎는 단계 (단위 dm)"""
    B,_=skeleton(V); P=V[:nb]
    eL,eR=B['eye.L']['head'],B['eye.R']['head']; m=(B['oris01']['head']+B['oris05']['head'])/2
    D=np.zeros_like(P); 
    for e,s in((eL,1),(eR,-1)):
        inn=e+[-.13*s,.10,.12]; D[:,2]-=.075*g(P,inn,(.10,.09,.25))
        D[:,2]-=.050*g(P,e+[.02*s,-.19,.12],(.17,.055,.25))      # 눈밑 골
        D[:,2]-=.035*g(P,e+[.10*s,.17,.05],(.20,.05,.25))
        D[:,2]+=.018*g(P,e+[.02*s,.235,.12],(.24,.05,.25))       # 눈썹뼈
        D[:,0]+=s*.045*g(P,e+[.24*s,-.22,-.05],(.12,.07,.25)); D[:,2]+=.04*g(P,e+[.19*s,-.25,.05],(.13,.06,.25)) # 광대
        c=np.array([s*.45,m[1]+.20,1.45]); D[:,0]-=s*.075*g(P,c,(.20,.21,.3)); D[:,2]-=.05*g(P,c,(.17,.21,.3)) # 볼 꺼짐
        D[:,0]-=s*.09*g(P,[s*.66,eL[1]+.22,1.1],(.2,.2,.35))     # 관자
        # 목 힘줄
        for k in np.linspace(0,1,14):
            a=np.array([s*.50,9.95+NECK,.72])*(1-k)+np.array([s*.12,8.72,1.02])*k
            D[:,2]+=.022*g(P,a,(.055,.10,.22)); D[:,0]+=s*.010*g(P,a,(.055,.10,.22))
        # 쇄골과 그 위 골
        for k in np.linspace(0,1,16):
            a=np.array([s*.14,8.62,1.02])*(1-k)+np.array([s*1.35,8.86,.62])*k
            D[:,2]+=.05*g(P,a,(.09,.055,.30)); D[:,1]+=.02*g(P,a,(.09,.05,.3)); D[:,2]-=.06*g(P,a+[0,.15,0],(.09,.08,.3)); D[:,2]-=.035*g(P,a-[0,.14,0],(.09,.07,.3))
    D[:,2]-=.045*g(P,[0,m[1]-.13,1.95],(.36,.22,.45))      # 튀어나온 입가를 누른다
    # 갈비
    tm=(P[:,1]>5.2)&(P[:,1]<8.5)&(abs(P[:,0])<1.6)
    ph=(P[:,1]+.38*abs(P[:,0]))/.30*2*np.pi/1.0
    n=P*[1,0,1.0]-[0,0,.35]; n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-9
    w=tm*np.clip((8.5-P[:,1])/.5,0,1)*np.clip((P[:,1]-5.2)/.6,0,1)*np.clip(abs(P[:,0])/.35,0.15,1)
    D+=n*(.028*np.sin(ph)*w)[:,None]
    # 손가락 마디 굵게
    for sd in 'LR':
        for f in range(1,6):
            for j in range(2,4):
                b=B[f'finger{f}-{j}.{sd}']; ax=b['tail']-b['head']; ax/=np.linalg.norm(ax)
                q=P-b['head']; rad=q-(q@ax)[:,None]*ax; D+=rad*(.30*np.exp(-(q**2).sum(1)/.085**2))[:,None]
                mid=(b['head']+b['tail'])/2; q=P-mid; rad=q-(q@ax)[:,None]*ax; D-=rad*(.22*np.exp(-(q**2).sum(1)/.10**2))[:,None]
        for f in range(1,5):
            b=B[f'metacarpal{f}.{sd}']
            up=np.array([0.25*(1 if sd=='L' else -1),.55,.0]); up/=np.linalg.norm(up)
            for k in np.linspace(.1,1,8):
                a=b['head']*(1-k)+b['tail']*k; q=P-a; side=(q@up)>0
                D+=up*(.024*np.exp(-(q**2).sum(1)/.10**2)*side)[:,None]
    P+=D; return V
def bindings(V,nb=13380):
    B,W=skeleton(V); names=list(B); M=np.zeros((len(V),len(names)))
    for j,n in enumerate(names):
        for i,x in W.get(n,[]): M[i,j]=x
    M/=np.maximum(M.sum(1,keepdims=True),1e-9); return B,names,M
def pose(V,B,names,M,rot):
    '''rot: {뼈: 회전행렬(모델축)} 확인용 스키닝'''
    order=[];
    def add(n):
        if n in order: return
        p=B[n]['parent']
        if p: add(p)
        order.append(n)
    for n in names: add(n)
    A={}
    for n in order:
        p=B[n]['parent']; R0,t0=A[p] if p else (np.eye(3),np.zeros(3)); h=B[n]['head']; R=R0@rot.get(n,np.eye(3)); A[n]=(R,R0@h+t0-R@h)
    out=np.zeros_like(V); s=M.sum(1)>0
    for j,n in enumerate(names):
        w=M[:,j]; k=w>0
        if k.any(): R,t=A[n]; out[k]+=w[k,None]*(V[k]@R.T+t)
    out[~s]=V[~s]; return out,A
def rx(a): a=np.radians(a); c,s=np.cos(a),np.sin(a); return np.array([[1,0,0],[0,c,-s],[0,s,c]])
def ry(a): a=np.radians(a); c,s=np.cos(a),np.sin(a); return np.array([[c,0,s],[0,1,0],[-s,0,c]])
def rz(a): a=np.radians(a); c,s=np.cos(a),np.sin(a); return np.array([[c,-s,0],[s,c,0],[0,0,1]])
def faces(G,g): return [[a for a,_ in f] for f in G[g]],[[b for _,b in f] for f in G[g]]
if __name__=='__main__':
    V,VT,G=build(); V=sculpt(V,13380)
    np.savez('body.npz',V=V); print(np.ptp(V[:13380,1]))
