"""줄 안쪽의 긴 쉼을 줄여 흐름을 맞춤: voice_raw/ (원본) → voice/. 쉼 상한은 기본 .40초, 줄마다 CAP 으로 지정"""
import soundfile as sf,numpy as np,os,shutil,sys
from lines import LINES
CAP={'k1':[.30],'c2':[.18,.40],'o2':[.42,.24],'o3':[.42],'n5':[.24,.36,.46,.30],'k2':[.42,.24],'k3':[.55],'o4':[.40,.52],'n6b':[.40],'s1':[.42,.46],'s2':[.36,.14],'s3':[.42],'k4':[.46,.52,.22],'o6':[.42],'k5':[.50,.18],'k6':[.66,.24],'n10':[.30,.20,.18],'n8':[.36]}
os.makedirs('voice_raw',exist_ok=True); tot=0
for k in LINES:
    p=f'voice_raw/{k}.wav'
    if not os.path.exists(p) or '--new' in sys.argv and os.path.getmtime(f'voice/{k}.wav')>os.path.getmtime(p)+2: shutil.copy2(f'voice/{k}.wav',p)
    x,s=sf.read(p); n=int(.02*s); q=[np.sqrt((x[i:i+n]**2).mean())<.012 for i in range(0,len(x)-n,n)]; g=[];a=None
    for i,v in enumerate(q+[False]):
        if v and a is None: a=i
        if not v and a is not None:
            if i-a>=7 and a>2 and i<len(q): g.append((a*n,i*n))
            a=None
    c=CAP.get(k,[]); out=[]; pos=0; f=int(.012*s)
    for j,(a,b) in enumerate(g):
        m=int((c[j] if j<len(c) else .40)*s)
        if b-a>m:
            h=m//2; l=x[pos:a+h].copy(); r=x[b-(m-h):].copy(); l[-f:]*=np.linspace(1,0,f); x=x.copy(); x[b-(m-h):b-(m-h)+f]*=np.linspace(0,1,f); out.append(l); pos=b-(m-h)
    out.append(x[pos:]); y=np.concatenate(out); sf.write(f'voice/{k}.wav',y,s); tot+=len(y)/s; print(k,round(len(x)/s,2),'→',round(len(y)/s,2),[(round(a/s,2),round(b/s,2)) for a,b in g])
print('합계',round(tot,2))
