import pickle,json,struct,numpy as np,sys,os,subprocess
nm=sys.argv[1]; tag='-lite' if len(sys.argv)>2 else ''; O=pickle.load(open(nm+tag.replace('-','_')+'.pkl','rb')); si=None; bin_=bytearray(); views=[];accs=[];meshes=[];nodes=[];mats=[]
def acc(a,ct,ty,tgt=34962,norm=False,mm=False):
    while len(bin_)%4: bin_.append(0)
    b=a.tobytes(); views.append(dict(buffer=0,byteOffset=len(bin_),byteLength=len(b),target=tgt)); bin_.extend(b); d=dict(bufferView=len(views)-1,componentType=ct,count=len(a),type=ty)
    if norm: d['normalized']=True
    if mm: d['min']=[float(x) for x in a.min(0)];d['max']=[float(x) for x in a.max(0)]
    accs.append(d); return len(accs)-1
Q={}
SP=10. if nm=='ext' else 6.5
for m,g in O.items():          # 공간별로 잘라 안 보이는 덩어리는 그리지 않게
    c=g['P'][g['F']].mean(1); k=np.floor((c[:,2]+(20.5 if nm=='ext' else 13))/SP).clip(0,3).astype(int); k=np.where(c[:,0]>11,k+4,k) if nm=='ext' else k
    if m in('ground','black','night','decal','crack','paper','floor','ceil','wire','mirror') and nm=='ext': k[:]=0
    for q in np.unique(k): F=g['F'][k==q]; i,v=np.unique(F.ravel(),return_inverse=True); Q[(m,int(q))]=dict(P=g['P'][i],N=g['N'][i],U=g['U'][i],U2=g['U2'][i],C=g['C'][i],F=v.reshape(-1,3))
for k,((m,q),g) in enumerate(Q.items()):
    P=g['P']; assert np.isfinite(P).all() and np.isfinite(g['N']).all(),m; N=g['N']/np.maximum(np.linalg.norm(g['N'],axis=1,keepdims=True),1e-9); s=1. if m=='ewall' else 2.
    if m=='wire': s=9.
    C=np.c_[np.clip(g['C']/s*255,0,255),np.full(len(P),255)].round().astype(np.uint8); at=dict(POSITION=acc(P.astype(np.float32),5126,'VEC3',mm=True),NORMAL=acc(N.astype(np.float32),5126,'VEC3'),TEXCOORD_0=acc(g['U'].astype(np.float32),5126,'VEC2'),TEXCOORD_1=acc(g['U2'].astype(np.float32),5126,'VEC2'),COLOR_0=acc(C,5121,'VEC4',norm=True))
    meshes.append(dict(name=f'{m}_{q}',primitives=[dict(attributes=at,indices=acc(g['F'].astype(np.uint32).ravel(),5125,'SCALAR',34963),material=k)])); nodes.append(dict(mesh=k,name=f'{m}_{q}')); mats.append(dict(name=f'{m}_{q}',doubleSided=False))
j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=mats,buffers=[dict(byteLength=len(bin_))],bufferViews=views,accessors=accs); jb=json.dumps(j,separators=(',',':')).encode(); jb+=b' '*(-len(jb)%4); bin_+=b'\0'*(-len(bin_)%4); open(f'{nm}_raw.glb','wb').write(struct.pack('<4sII',b'glTF',2,28+len(jb)+len(bin_))+struct.pack('<I4s',len(jb),b'JSON')+jb+struct.pack('<I4s',len(bin_),b'BIN\0')+bytes(bin_))
D='/home/claude/night-survey/models/'+nm; os.makedirs(D,exist_ok=True); gp='/tmp/t3/node_modules/.bin/gltfpack'
subprocess.run([gp,'-i',f'{nm}_raw.glb','-o',f'{D}/{nm}{tag}.glb','-cc','-kn','-km','-kv','-vpf','-vtf','-vn','10']+(['-si',si] if si else []),check=True); print(os.path.getsize(f'{D}/{nm}{tag}.glb')/1e6,'MB')
