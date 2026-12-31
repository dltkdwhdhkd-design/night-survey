import pickle,json,struct,numpy as np
Z=np.load('slim.npz'); names=list(Z['names']); pos=(Z['pos']+[0,8.19,0])*.1; O={}
for k in('veil','uni','rag','gat'): O.update(pickle.load(open(f'wear_{k}.pkl','rb')))
b_=bytearray();views=[];accs=[]
def acc(a,ct,ty,tgt=34962,norm=False,mm=False):
    while len(b_)%4: b_.append(0)
    b=a.tobytes(); v=dict(buffer=0,byteOffset=len(b_),byteLength=len(b)); 
    if tgt: v['target']=tgt
    b_.extend(b); views.append(v); d=dict(bufferView=len(views)-1,componentType=ct,count=len(a),type=ty)
    if norm: d['normalized']=True
    if mm: d['min']=[float(x) for x in a.min(0)];d['max']=[float(x) for x in a.max(0)]
    accs.append(d); return len(accs)-1
use=sorted({int(j) for p in O.values() for j,w in zip(p['i'].ravel(),p['w'].ravel()) if w>1e-3}); ix={j:i for i,j in enumerate(use)}; meshes=[];nodes=[];tot=0
for n,p in O.items():
    F=[]; 
    for f in p['F']: F.append(f[:3]); len(f)>3 and F.append([f[0],f[2],f[3]])
    P=p['P']; T=np.array(F); N=np.zeros_like(P); q=np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]])
    for k in range(3): np.add.at(N,T[:,k],q)
    N/=np.maximum(np.linalg.norm(N,axis=1,keepdims=True),1e-9); J=np.vectorize(lambda j:ix.get(int(j),0))(p['i']); w=np.where(p['w']>1e-3,p['w'],0); w/=w.sum(1,keepdims=True); wi=np.round(w*65535).astype(int); wi[:,0]+=65535-wi.sum(1); m=len(P)
    at=dict(POSITION=acc(((P+[0,8.19,0])*.1).astype(np.float32),5126,'VEC3',mm=True),NORMAL=acc(N.astype(np.float32),5126,'VEC3'),TEXCOORD_0=acc(p['UV'].astype(np.float32),5126,'VEC2'),COLOR_0=acc(np.c_[np.sqrt(np.clip(p['C'],0,1))*255,np.full(m,255)].round().astype(np.uint8),5121,'VEC4',norm=True),JOINTS_0=acc(J.astype(np.uint16),5123,'VEC4'),WEIGHTS_0=acc(wi.astype(np.uint16),5123,'VEC4',norm=True))
    meshes.append(dict(name=n,primitives=[dict(attributes=at,indices=acc(T.astype(np.uint32).ravel(),5125,'SCALAR',34963),material=len(nodes))])); nodes.append(dict(name=n,mesh=len(nodes),skin=0)); tot+=len(T)
b0=len(nodes); nodes+=[dict(name=names[j],translation=[float(x) for x in pos[j]]) for j in use]; IB=np.tile(np.eye(4,dtype=np.float32),(len(use),1,1)); IB[:,3,:3]=-pos[use]
J=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=[dict(name=n,doubleSided=True) for n in O],skins=[dict(joints=[b0+i for i in range(len(use))],inverseBindMatrices=acc(IB.reshape(-1,16),5126,'MAT4',None))],accessors=accs,bufferViews=views,buffers=[dict(byteLength=0)])
b_+=b'\0'*(-len(b_)%4); J['buffers'][0]['byteLength']=len(b_); j=json.dumps(J,separators=(',',':')).encode(); j+=b' '*(-len(j)%4); open('out/wear.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(j)+len(b_))+struct.pack('<I4s',len(j),b'JSON')+j+struct.pack('<I4s',len(b_),b'BIN\0')+bytes(b_)); print('뼈',len(use),'tris',tot)
