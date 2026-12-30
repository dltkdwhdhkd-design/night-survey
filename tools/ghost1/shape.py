from mh import *
V,VT,G=load()
t=lambda n,w:target(V,n,w)
# 바탕: 마르고 키 큰, 젊음과 늙음이 섞인 동양 여성
t('macrodetails/asian-female-young',.45);t('macrodetails/asian-female-old',.55)
t('macrodetails/universal-female-young-minmuscle-minweight',.45);t('macrodetails/universal-female-old-minmuscle-minweight',.55)
t('macrodetails/height/female-young-minmuscle-minweight-maxheight',.35);t('macrodetails/height/female-old-minmuscle-minweight-maxheight',.35)
print('height dm',np.ptp(V[:13380,1]))
np.savez('base0.npz',V=V)
import collections
print({k:len(v) for k,v in G.items() if not k.startswith('joint')})
ids=lambda g:sorted({a for f in G[g] for a,_ in f})
for g in ['body','helper-l-eye','helper-upper-teeth','helper-lower-teeth','helper-tongue','helper-hair','helper-skirt']:
    i=ids(g);print(g,len(i),i[0],i[-1],V[i].min(0).round(2),V[i].max(0).round(2))
B,W=skeleton(V)
for b in ['head','jaw','neck01','eye.L','shoulder01.L','wrist.L','finger3-3.L','upperleg01.L','foot.L','root','spine01','oris01','oris05','special04']:
    print(b,B[b]['parent'],B[b]['head'].round(2),B[b]['tail'].round(2))
