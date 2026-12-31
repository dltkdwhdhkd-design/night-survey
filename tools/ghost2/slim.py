import pickle,numpy as np
D=pickle.load(open('parts.pkl','rb')); B=D['bones']; o={}
for k in('robe','collar','head','limbs','torso','hairA'):
    p=D['parts'][k]; W=p['W']; i=np.argsort(-W,1)[:,:4]; w=np.take_along_axis(W,i,1); o[k+'_P']=p['P']; o[k+'_i']=i; o[k+'_w']=w/np.maximum(w.sum(1,keepdims=True),1e-9)
    F=p['F']; o[k+'_F']=np.array([list(f)+[-1]*(4-len(f)) for f in F])
np.savez('slim.npz',names=np.array([b['name'] for b in B]),pos=np.array([b['pos'] for b in B]),parent=np.array([b['parent'] or '' for b in B]),**o); print('ok')
