import pickle,json,struct,numpy as np,sys; from tex_noise import fbm,sst
import os; LITE=bool(os.environ.get('LITE')); sf='-lite' if LITE else ''; D=pickle.load(open(f'parts{sf}.pkl','rb')); AO=pickle.load(open(f'ao{sf}.pkl','rb')); PT=D['parts']; bones=D['bones']; YO=8.19; nrm=lambda a:a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-9)
def vn(P,F):
    A=np.array([[f[0],f[1],f[2],f[3] if len(f)>3 else f[0]] for f in F]); N=np.zeros_like(P); t=A[:,3]==A[:,0]; n=np.cross(P[A[:,2]]-P[A[:,0]],P[A[:,3]]-P[A[:,1]]); n[t]=np.cross(P[A[t,1]]-P[A[t,0]],P[A[t,2]]-P[A[t,0]])
    for k in range(4): np.add.at(N,A[:,k],n*(1. if k<3 else (~t)[:,None]))
    return nrm(N)
if LITE:   # 태블릿용 : 머리카락 마디를 반으로
    for h in('hairA','hairB'):
        p=PT[h]; rg=p['ring']; m=rg*2; n=len(p['P'])//m; ks=[0,1,2]+list(range(4,rg-1,2))+[rg-1]; keep=np.concatenate([[c*m+r*2+k for r in ks for k in range(2)] for c in range(n)]); 
        for q in('P','UV','W','N','C'): p[q]=p[q][keep]
        L_=len(ks); p['F']=[[c*L_*2+i*2,c*L_*2+i*2+1,c*L_*2+i*2+3,c*L_*2+i*2+2] for c in range(n) for i in range(L_-1)]
bin_=bytearray(); views=[];accs=[]
def acc(a,ct,ty,tgt=34962,norm=False,mm=False):
    while len(bin_)%4: bin_.append(0)
    b=a.tobytes(); v=dict(buffer=0,byteOffset=len(bin_),byteLength=len(b)); 
    if tgt: v['target']=tgt
    bin_.extend(b); views.append(v); d=dict(bufferView=len(views)-1,componentType=ct,count=len(a),type=ty)
    if norm: d['normalized']=True
    if mm: d['min']=[float(x) for x in a.min(0)];d['max']=[float(x) for x in a.max(0)]
    accs.append(d); return len(accs)-1
groups={'skin_head':['head'],'skin_limb':['limbs'],'skin_body':['torso'],'flesh':['mouthin','gumU','gumL','tongue'],'cloth':[k for k in PT if PT[k]['mat']=='cloth'],'fringe':['fringe'],'hairA':['hairA'],'hairB':['hairB'],'teeth':['teeth'],'eye':['eyeL','eyeR'],'nail':['nails'],'wet':['wet'],'lash':['lash']}
meshes=[];nodes=[];mats=[];tot=0
for gi,(g,ks) in enumerate(groups.items()):
    if g=='nail':    # 손톱도 받은 손등 그림에서 색을 가져온다
        cam=json.load(open('/home/claude/night-survey/art/guide/cameras.json'))['hand_back']; p=PT['nails']; Q=p['P'].copy(); Q[:,0]=abs(Q[:,0]); toe=Q[:,1]<-1; c_,r_,u_=(np.array(cam[k]) for k in('c','right','up')); uv=np.c_[(Q-c_)@r_/cam['half']*.5+.5,.5+(Q-c_)@u_/cam['half']*.5]; nn=90; f0=uv[0*nn+0:1*nn] ; m_=uv[2*nn:3*nn]; 
        for b_ in range(0,len(uv),nn):
            if toe[b_]: uv[b_:b_+nn]=m_
        p['UV']=uv
    X=dict(P=[],N=[],U=[],C=[],J=[],W=[],I=[],m=[[],[],[]],mn=[[],[],[]]); off=0; hasm=any(PT[k].get('morph') for k in ks)
    for k in ks:
        p=PT[k]; P=p['P']; F=p['F']; N=p['N'] if p['N'] is not None else vn(P,F); UV=p['UV']; n=len(P); ao=AO.get(k,np.ones(n)); ao=.72+.28*ao if k.startswith('eye') else (.42+.58*np.minimum(ao*3,1) if k=='teeth' else ao); C=np.repeat((.16+.84*np.clip(ao*1.12,0,1)**1.25)[:,None],3,1)
        if p['mat'] in('cloth','fringe'):
            big=fbm(P,.55,4,3); m2=fbm(P*[1,.35,1],1.4,4,4); y=P[:,1]; hem=sst(-1.5,-6.2,y+(big-.5)*5); damp=sst(.48,.62,m2)
            C=C*(1-.62*hem)[:,None]*np.array([1,1,1]); C=C*(1-hem[:,None]*np.array([.0,.12,.22])); C*=(1-.42*damp)[:,None]; mil=sst(.60,.72,fbm(P,2.6,4,6)); C*=1-mil[:,None]*np.array([.42,.36,.40]); neck=np.exp(-((y-8.2)/.9)**2)*(P[:,2]>0); C*=(1-.45*neck*sst(.3,.6,m2+.15))[:,None]
        if p['mat']=='hair': 
            C=np.repeat(p['C'][:,None],3,1)
        W=p['W']; o=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,o,1); w/=np.maximum(w.sum(1,keepdims=True),1e-9); wi=np.round(w*65535).astype(int); wi[:,0]+=65535-wi.sum(1)
        mo=p.get('morph') or ([np.zeros_like(P)]*3 if hasm else None)
        if UV.ndim==3:
            key={};idx=[];FF=[]
            for fi,f in enumerate(F):
                q=[]
                for c,a in enumerate(f):
                    kk=(a,round(UV[fi,c,0],5),round(UV[fi,c,1],5))
                    if kk not in key: key[kk]=len(idx); idx.append((a,UV[fi,c]))
                    q.append(key[kk])
                FF.append(q)
            ix=np.array([a for a,_ in idx]); uv=np.array([u for _,u in idx])
        else: ix=np.arange(n);uv=UV;FF=F
        X['P'].append((P[ix]+[0,YO,0])*.1);X['N'].append(N[ix]);X['U'].append(np.c_[uv[:,0],(uv[:,1] if p['mat'] in('hair','fringe','teeth') else 1-uv[:,1])]);X['C'].append(C[ix]);X['J'].append(o[ix]);X['W'].append(wi[ix])
        if mo:
            for q in range(3): X['m'][q].append(mo[q][ix]*.1); N2=vn(P+mo[q],F)-vn(P,F) if np.abs(mo[q]).max()>0 else N; X['mn'][q].append(N2[ix] if np.abs(mo[q]).max()>0 else 0*N[ix])
        for f in FF:
            X['I'].append([f[0]+off,f[1]+off,f[2]+off]); 
            if len(f)>3: X['I'].append([f[0]+off,f[2]+off,f[3]+off])
        off+=len(ix)
    c=lambda k:np.concatenate(X[k]); I=np.array(X['I'],np.uint32).ravel(); tot+=len(I)//3
    at=dict(POSITION=acc(c('P').astype(np.float32),5126,'VEC3',mm=True),NORMAL=acc(c('N').astype(np.float32),5126,'VEC3'),TEXCOORD_0=acc(c('U').astype(np.float32),5126,'VEC2'),COLOR_0=acc(np.c_[np.clip(c('C')*255/1.3,0,255).round(),np.full(off,255)].astype(np.uint8),5121,'VEC4',norm=True),JOINTS_0=acc(c('J').astype(np.uint16),5123,'VEC4'),WEIGHTS_0=acc(c('W').astype(np.uint16),5123,'VEC4',norm=True))
    pr=dict(attributes=at,indices=acc(I,5125,'SCALAR',34963),material=gi)
    if hasm: pr['targets']=[dict(POSITION=acc(np.concatenate(X['m'][q]).astype(np.float32),5126,'VEC3',mm=True),NORMAL=acc(np.concatenate(X['mn'][q]).astype(np.float32),5126,'VEC3')) for q in range(3)]
    me=dict(name=g,primitives=[pr]); 
    if hasm: me['weights']=[0,0,0]; me['extras']=dict(targetNames=['scream','grin','shut'])
    meshes.append(me); nodes.append(dict(name=g,mesh=gi,skin=0)); mats.append(dict(name=g,doubleSided=True)); print(g,off,len(I)//3)
b0=len(nodes); bi={b['name']:i for i,b in enumerate(bones)}; ch=[[] for _ in bones]; pos=np.array([(b['pos']+np.array([0,YO,0]))*.1 for b in bones]); roots=[]
for i,b in enumerate(bones):
    p=b['parent']; t=pos[i]-(pos[bi[p]] if p else 0); nodes.append(dict(name=b['name'],translation=[float(x) for x in t])); (ch[bi[p]] if p else roots).append(b0+i)
for i,c in enumerate(ch):
    if c: nodes[b0+i]['children']=c
IB=np.tile(np.eye(4,dtype=np.float32),(len(bones),1,1)); IB[:,3,:3]=-pos
sk=dict(joints=[b0+i for i in range(len(bones))],inverseBindMatrices=acc(IB.reshape(-1,16),5126,'MAT4',None))
J=dict(asset=dict(version='2.0',generator='night-survey'),scene=0,scenes=[dict(nodes=list(range(b0))+roots)],nodes=nodes,meshes=meshes,materials=mats,skins=[sk],accessors=accs,bufferViews=views,buffers=[dict(byteLength=len(bin_))])
j=json.dumps(J,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); bin_+=b'\0'*(-len(bin_)%4); open(f'out/ghost1{sf}.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(bin_))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(bin_),b'BIN\0')+bytes(bin_))
json.dump(dict(chains=[dict(kind=c['kind'],parent=c['parent'],bones=[bones[i]['name'] for i in c['ids']],tip=[round(float(x)*.1,5) for x in (np.array(bones[c['ids'][-1]]['pos'])-bones[c['ids'][-2]]['pos'])]) for c in D['chains']]),open('out/ghost1.json','w'),separators=(',',':'))
print('tris',tot,'MB',len(bin_)/1e6)
