import json,glob,subprocess,numpy as np,soundfile as sf,os
R='/home/claude/long'; seg=json.load(open(R+'/seg.json')); SR=48000
# 소리 이어 붙이기 (프레임 단위로 정확히)
mix={d:sf.read(f'{R}/{d}/mix.wav')[0] for d in ('host','s1','s2','s3','s4')}; out=[]; t=0; marks={}
for name,d,a,b in seg:
    x=mix[d][a*1600:b*1600]; n=(b-a)*1600
    if len(x)<n: x=np.vstack([x,np.zeros((n-len(x),2))])
    f=int(.03*SR); x=x.copy(); x[:f]*=np.linspace(0,1,f)[:,None]; x[-f:]*=np.linspace(1,0,f)[:,None]; marks[name]=t; out.append(x); t+=b-a
sf.write(R+'/all.wav',np.vstack(out),SR); print('총',t,'프레임',round(t/30,2),'초')
open(R+'/list.txt','w').write(''.join(f"file '{p}'\n" for name,d,a,b in seg for p in sorted(glob.glob(f'{R}/parts/{name}_*.mp4'))))
T=lambda f:f'{int(f/30)//60:02d}:{int(f/30)%60:02d}'
json.dump({k:[v,T(v)] for k,v in marks.items()},open(R+'/marks.json','w'),ensure_ascii=False); print({k:T(v) for k,v in marks.items()})
