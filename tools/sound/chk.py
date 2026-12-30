import json,numpy as np,scipy.io.wavfile as wf,scipy.signal as ss,matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt,sys
M=json.load(open('meta.json')); 
for k,m in M.items():
    sr,x=wf.read(f'wav/{k}.wav'); x=x/32768.; y=x if x.ndim==1 else x.mean(1); X=np.abs(np.fft.rfft(y))**2; f=np.fft.rfftfreq(len(y),1/sr); b=[X[(f>=a)&(f<c)].sum() for a,c in((0,120),(120,400),(400,2000),(2000,6000),(6000,22000))]; b=np.array(b)/sum(b)*100
    s=''
    if m['loop']: p=int(.3*sr); L=round(m['len']*sr); s='이음 차 %.4f'%np.abs(y[p-200:p+200]-y[p+L-200:p+L+200]).max()
    print(f"{k:14s}{m['len']:6.1f}s 최대{np.abs(x).max():.2f} rms{20*np.log10(np.sqrt((x**2).mean())+1e-9):6.1f} 잘림{(np.abs(x)>.985).mean()*100:.2f}% 대역{b.round(0).astype(int).tolist()} {s}")
ks=sys.argv[1:]; fig,ax=plt.subplots(len(ks)//4+(len(ks)%4>0),4,figsize=(22,3.6*((len(ks)+3)//4)))
for a,k in zip(ax.ravel(),ks): sr,x=wf.read(f'wav/{k}.wav'); y=x if x.ndim==1 else x.mean(1); y=y/32768.; f,t,Z=ss.spectrogram(y,sr,nperseg=2048 if len(y)>sr*1.5 else 512,noverlap=1024 if len(y)>sr*1.5 else 400); a.pcolormesh(t,f,10*np.log10(Z+1e-12),vmin=-110,vmax=-35,cmap='magma'); a.set_ylim(0,6500); a.set_title(k)
plt.tight_layout(); plt.savefig('c.png',dpi=60)
