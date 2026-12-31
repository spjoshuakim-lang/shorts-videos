"""줄 안쪽의 긴 쉼을 줄여 흐름을 맞춤: voice_raw/ (원본) → voice/. 쉼 상한은 기본 .40초, 줄마다 CAP 으로 지정"""
import soundfile as sf,numpy as np,os
from lines import LINES
CAP={'n1':[.30],'n5':[.14,.14,.50,.28],'p1':[.28,.16,.34],'n6':[.22,.52,.30],'n7':[.10,.62,.40],'h1':[.86,.10],'n8':[.56],'n9':[.40],'k1':[.34,.14],'w2':[.52],'n12':[.66],'w3':[.60],'h2':[.30,.62,.30],'h3':[.48,.42],'p2':[.30,.16,.66,.30,.18,.40],'n14':[.74]}
tot=0
for k in LINES:
    x,s=sf.read(f'voice_raw/{k}.wav'); n=int(.02*s); q=[np.sqrt((x[i:i+n]**2).mean())<.012 for i in range(0,len(x)-n,n)]; g=[];a=None
    for i,v in enumerate(q+[False]):
        if v and a is None: a=i
        if not v and a is not None:
            if i-a>=5 and a>2 and i<len(q): g.append((a*n,i*n))
            a=None
    c=CAP.get(k,[]); out=[]; pos=0; f=int(.012*s); new=[]
    L=0
    for j,(a,b) in enumerate(g):
        m=int((c[j] if j<len(c) else .40)*s)
        if b-a>m:
            h=m//2; l=x[pos:a+h].copy(); r0=b-(m-h); l[-f:]*=np.linspace(1,0,f); x=x.copy(); x[r0:r0+f]*=np.linspace(0,1,f); out.append(l); L+=len(l); pos=r0
        new.append((round((L+a-pos if a>=pos else L-h)/s,2) if a>=pos else round((L-m//2)/s,2),round((L+b-pos)/s,2)))
    out.append(x[pos:]); y=np.concatenate(out); sf.write(f'voice/{k}.wav',y,s); tot+=len(y)/s; print(f'{k:4s} {len(x)/s:.2f} → {len(y)/s:.2f}  쉼 끝',[b for a,b in new],LINES[k][1])
print('합계',round(tot,2))
