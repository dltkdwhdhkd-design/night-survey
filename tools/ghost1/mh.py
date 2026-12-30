import numpy as np, json, os
R='/home/claude/ext/mh/makehuman/data/'
def load():
    V=[];VT=[];groups={};cur=None
    for l in open(R+'3dobjs/base.obj'):
        p=l.split()
        if not p: continue
        if p[0]=='v': V.append(list(map(float,p[1:4])))
        elif p[0]=='vt': VT.append(list(map(float,p[1:3])))
        elif p[0]=='g': cur=p[1]; groups.setdefault(cur,[])
        elif p[0]=='f':
            groups[cur].append([tuple(int(x)-1 for x in q.split('/')[:2]) for q in p[1:]])
    return np.array(V),np.array(VT),groups
def target(V,name,w):
    f=R+'targets/'+name+'.target'
    if not os.path.exists(f): raise Exception(f)
    for l in open(f):
        if l[0]=='#' or not l.strip(): continue
        i,x,y,z=l.split(); V[int(i)]+=w*np.array([float(x),float(y),float(z)])
def lr(V,name,w,w2=None):
    a,b=name.rsplit('/',1)
    target(V,f'{a}/l-{b}',w); target(V,f'{a}/r-{b}',w if w2 is None else w2)
def skeleton(V):
    s=json.load(open(R+'rigs/default.mhskel')); J={k:V[v].mean(0) for k,v in s['joints'].items()}
    B={}
    for n,b in s['bones'].items(): B[n]=dict(parent=b['parent'],head=J[b['head']],tail=J[b['tail']])
    W=json.load(open(R+'rigs/default_weights.mhw'))['weights']
    return B,W
