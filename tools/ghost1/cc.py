import numpy as np, scipy.sparse as sp
def catmull(n,F):
    """F: 면 목록(3~4각). 반환 S(새점x옛점), 새 면, 면별 모서리(부모면,코너가중) 로 UV 도 나눈다"""
    E={};FE=[]
    for fi,f in enumerate(F):
        for a,b in zip(f,f[1:]+f[:1]): E.setdefault((min(a,b),max(a,b)),[]).append(fi)
    ek=list(E); ei={e:i for i,e in enumerate(ek)}; nf=len(F); ne=len(ek)
    r,c,v=[],[],[]
    def add(i,j,w): r.append(i);c.append(j);v.append(w)
    fo=n+ne
    FP=sp.lil_matrix((nf,n))
    fr=[];fc=[];fv=[]
    for i,f in enumerate(F):
        for a in f: fr.append(i);fc.append(a);fv.append(1/len(f))
    FP=sp.csr_matrix((fv,(fr,fc)),(nf,n))
    er,ecc,ev=[],[],[]
    vf=[[] for _ in range(n)]; ve=[[] for _ in range(n)]; bd=[[] for _ in range(n)]
    for i,f in enumerate(F):
        for a in f: vf[a].append(i)
    I=sp.identity(n,format='csr')
    M1r,M1c,M1v=[],[],[]; Fr,Fc,Fv=[],[],[]
    for (a,b),i in ei.items():
        fs=E[(a,b)]; ve[a].append(b); ve[b].append(a)
        if len(fs)==2:
            for x in(a,b): M1r.append(i);M1c.append(x);M1v.append(.25)
            for x in fs: Fr.append(i);Fc.append(x);Fv.append(.25)
        else:
            for x in(a,b): M1r.append(i);M1c.append(x);M1v.append(.5)
            bd[a].append(b);bd[b].append(a)
    Ep=sp.csr_matrix((M1v,(M1r,M1c)),(ne,n))+sp.csr_matrix((Fv,(Fr,Fc)),(ne,nf))@FP
    Vr,Vc,Vv=[],[],[];Gr,Gc,Gv=[],[],[]
    for a in range(n):
        k=len(vf[a])
        if k==0: Vr.append(a);Vc.append(a);Vv.append(1.);continue
        if bd[a]:
            if len(bd[a])==2:
                Vr.append(a);Vc.append(a);Vv.append(.75)
                for x in bd[a]: Vr.append(a);Vc.append(x);Vv.append(.125)
            else: Vr.append(a);Vc.append(a);Vv.append(1.)
        else:
            for x in vf[a]: Gr.append(a);Gc.append(x);Gv.append(1/k/k)
            Vr.append(a);Vc.append(a);Vv.append((k-3)/k+1/k)
            for x in ve[a]: Vr.append(a);Vc.append(x);Vv.append(1/k/k)
    Vp=sp.csr_matrix((Vv,(Vr,Vc)),(n,n))+sp.csr_matrix((Gv,(Gr,Gc)),(n,nf))@FP
    S=sp.vstack([Vp,Ep,FP]).tocsr(); NF=[];par=[]
    for i,f in enumerate(F):
        L=len(f)
        for k in range(L):
            a=f[k];p=f[k-1];q=f[(k+1)%L]
            NF.append([a,n+ei[(min(a,q),max(a,q))],fo+i,n+ei[(min(a,p),max(a,p))]]); par.append((i,k))
    return S,NF,par
def sub_uv(UF,par):
    out=[]
    for (i,k) in par:
        u=np.array(UF[i]); L=len(u); a=u[k]; out.append([a,(a+u[(k+1)%L])/2,u.mean(0),(a+u[k-1])/2])
    return out
