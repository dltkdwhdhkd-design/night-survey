# f1·f2 를 방마다 잘라 한 파일로 : exp2.py [lite]
import pickle,json,struct,numpy as np,sys,os,subprocess
lite=len(sys.argv)>1; MAP=json.load(open('map.json')); FL=3.3; bin_=bytearray(); views=[];accs=[];meshes=[];nodes=[];mats=[]
def acc(a,ct,ty,tgt=34962,norm=False,mm=False):
    while len(bin_)%4: bin_.append(0)
    b=a.tobytes(); views.append(dict(buffer=0,byteOffset=len(bin_),byteLength=len(b),target=tgt)); bin_.extend(b); d=dict(bufferView=len(views)-1,componentType=ct,count=len(a),type=ty)
    if norm: d['normalized']=True
    if mm: d['min']=[float(x) for x in a.min(0)];d['max']=[float(x) for x in a.max(0)]
    accs.append(d); return len(accs)-1
def put(name,g):
    P=g['P']; assert np.isfinite(P).all() and np.isfinite(g['N']).all(),name; N=g['N']/np.maximum(np.linalg.norm(g['N'],axis=1,keepdims=True),1e-9); s=9. if name.startswith('wire') else 2.; C=np.c_[np.clip(g['C']/s*255,0,255),np.full(len(P),255)].round().astype(np.uint8)
    at=dict(POSITION=acc(P.astype(np.float32),5126,'VEC3',mm=True),NORMAL=acc(N.astype(np.float32),5126,'VEC3'),TEXCOORD_0=acc(g['U'].astype(np.float32),5126,'VEC2'),TEXCOORD_1=acc(g['U2'].astype(np.float32),5126,'VEC2'),COLOR_0=acc(C,5121,'VEC4',norm=True)); k=len(meshes)
    meshes.append(dict(name=name,primitives=[dict(attributes=at,indices=acc(g['F'].astype(np.uint32).ravel(),5125,'SCALAR',34963),material=k)])); nodes.append(dict(mesh=k,name=name)); mats.append(dict(name=name))
def write(nm,out):
    global bin_
    j=dict(asset=dict(version='2.0'),scene=0,scenes=[dict(nodes=list(range(len(nodes))))],nodes=nodes,meshes=meshes,materials=mats,buffers=[dict(byteLength=len(bin_))],bufferViews=views,accessors=accs); jb=json.dumps(j,separators=(',',':')).encode(); jb+=b' '*(-len(jb)%4); bin_+=b'\0'*(-len(bin_)%4); open(nm,'wb').write(struct.pack('<4sII',b'glTF',2,28+len(jb)+len(bin_))+struct.pack('<I4s',len(jb),b'JSON')+jb+struct.pack('<I4s',len(bin_),b'BIN\0')+bytes(bin_)); os.makedirs(os.path.dirname(out),exist_ok=True)
    subprocess.run(['/tmp/t3/node_modules/.bin/gltfpack','-i',nm,'-o',out,'-cc','-kn','-km','-kv','-vpf','-vtf','-vn','10'],check=True); print(out,os.path.getsize(out)/1e6,'MB',len(nodes))
if __name__=='__main__':
    for f in(1,2):
        for m,g in pickle.load(open(f'f{f}{"_lite" if lite else ""}.pkl','rb')).items():
            c=g['P'][g['F']].mean(1); k=np.full(len(c),'',dtype=object); cor=c[:,0]<1.44; k[cor]=[f'c{f}{int(np.clip((z+20)/8,0,4))}' for z in c[cor,2]]
            if m=='night': k[cor]=f'n{f}'
            for r in MAP['rooms']:
                if r['f']==f-1 and r['id'][0:2]!=f'c{f}': k[(~cor)&(c[:,2]>=r['z0'])&(c[:,2]<r['z1'])]=r['id']+('_' if r['st'] else '_')+str(f)
            k[(k=='')]=np.where(c[k=='',2]<0,f'c{f}0',f'c{f}4')
            for q in np.unique(k.astype(str)): F=g['F'][k==q]; i,v=np.unique(F.ravel(),return_inverse=True); put(f'{m}__{q}',dict(P=g['P'][i],N=g['N'][i],U=g['U'][i],U2=g['U2'][i],C=g['C'][i],F=v.reshape(-1,3)))
    write('bld_raw.glb','/home/claude/night-survey/models/bld/bld'+('-lite' if lite else '')+'.glb')
