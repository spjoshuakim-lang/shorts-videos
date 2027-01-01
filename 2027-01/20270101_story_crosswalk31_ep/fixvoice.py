"""줄 안쪽의 긴 쉼을 줄여 흐름을 맞춤: voice_raw/ (원본) → voice/. CAP=쉼 상한(기본 .30초), DROP=통째로 덜어 낼 구간, TEMPO=아주 조금 빠르게(높낮이 그대로)"""
import soundfile as sf,numpy as np,os,subprocess
from lines import LINES
TEMPO=dict(n1=1.04,n2=1.07,n4=1.06,n5=1.05,n6=1.03,n6b=1.05,n7=1.05,n8=1.06,n9=1.04,n10=1.05,n11=1.05,n12=1.06,n13=1.03,n14=1.02,n14b=1.03,n15=1.06,n16=1.04,n17=1.05,n18=1.02,d5=1.02,d6=1.03)
DROP={'n9':[(1.2,2.68)],'d3':[(.98,1.26)]}
CAP={'n1':[.14,.12,.36,.20],'n2':[.26,.12],'n4':[.42,.20],'t1':[.18,.26,.12],'d1':[.26],'o1':[.24],'d2':[.34],'n5':[.10,.40,.10],'n6':[.18],'n6b':[.40,.14],'n7':[.18,.48],'n8':[.18],'n9':[.34,.10,.36,.34,.30,.30],'o2':[.40,.20],
'd3':[.46],'d4':[.34],'n10':[.24,.14],'n11':[.40],'d5':[.40],'d6':[.12,.44,.32],'n12':[.08,.40,.12,.10],'n13':[.50],'n14':[.50,.10],'n14b':[.30,.12],'t2':[.24],'k1':[.30],'n15':[.10,.50,.28],'n16':[.20],'n17':[.18,.46],'n18':[.14,.80,.20]}
if __name__=='__main__':
    os.makedirs('voice',exist_ok=True); tot=0
    for k in LINES:
        x,s=sf.read(f'voice_raw/{k}.wav'); n=int(.02*s); fd=int(.015*s)
        for a,b in DROP.get(k,[]):
            l=x[:int(a*s)].copy(); r=x[int(b*s):].copy(); l[-fd:]*=np.linspace(1,0,fd); r[:fd]*=np.linspace(0,1,fd); x=np.concatenate([l,r])
        q=[np.sqrt((x[i:i+n]**2).mean())<.012 for i in range(0,len(x)-n,n)]
        last=max(i for i,v in enumerate(q) if not v); x=x[:min(len(x),(last+1)*n+int(.07*s))].copy(); m0=int(.05*s); x[-m0:]*=np.linspace(1,0,m0); q=q[:last+1]; g=[];a=None
        for i,v in enumerate(q+[False]):
            if v and a is None: a=i
            if not v and a is not None:
                if i-a>=7 and a>2 and i<len(q): g.append((a*n,i*n))
                a=None
        c=CAP.get(k,[]); out=[]; pos=0; f=int(.012*s); new=[]; L=0
        for j,(a,b) in enumerate(g):
            m=int((c[j] if j<len(c) else .30)*s)
            if b-a>m:
                h=m//2; l=x[pos:a+h].copy(); r0=b-(m-h); l[-f:]*=np.linspace(1,0,f); x=x.copy(); x[r0:r0+f]*=np.linspace(0,1,f); out.append(l); L+=len(l); pos=r0
            new.append((L+b-pos)/s)
        out.append(x[pos:]); y=np.concatenate(out); r=TEMPO.get(k,1); sf.write(f'voice/{k}.wav',y,s)
        if r!=1:
            sf.write('/tmp/_v.wav',y,s); subprocess.run(['ffmpeg','-y','-v','error','-i','/tmp/_v.wav','-af',f'rubberband=tempo={r}:formant=preserved','-ar',str(s),'-ac','1','-c:a','pcm_s16le',f'voice/{k}.wav'],check=True); y,_=sf.read(f'voice/{k}.wav')
        tot+=len(y)/s; print(f"{k:4s} {len(x)/s:.2f} → {len(y)/s:.2f}  쉼 끝 {[round(v/r,2) for v in new]} {LINES[k][1]}")
    print('합계',round(tot,2))
