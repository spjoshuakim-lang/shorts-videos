"""engine.py 가 부르는 소리 합성기: python3 audio.py EP_DIR → EP_DIR/mix.wav (모두 직접 합성, 샘플·저작권 음원 없음)"""
import sys,os,subprocess,importlib.util
import numpy as np, soundfile as sf
from scipy.signal import butter,lfilter,resample_poly,fftconvolve
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); OUT=os.path.abspath(sys.argv[1])
_s=importlib.util.spec_from_file_location('ep',OUT+'/ep.py'); EP=importlib.util.module_from_spec(_s); _s.loader.exec_module(EP)
CUTS,V=EP.CUTS,EP.V; SR=48000; D=CUTS[-1]; N=int(D*SR); rng=np.random.default_rng(3)
f=lambda m:440*2**((m-69)/12)
bgm=np.zeros(N+SR*8); fx=np.zeros(N+SR*8); vo=np.zeros(N+SR*8)
def add(b,x,t,g=1):
    i=int(t*SR); x=x[:len(b)-i]; b[i:i+len(x)]+=x*g
def filt(x,lo=None,hi=None):
    if hi: b,a=butter(2,hi/(SR/2)); x=lfilter(b,a,x)
    if lo: b,a=butter(2,lo/(SR/2),'high'); x=lfilter(b,a,x)
    return x
def piano(m,d=3.5,vel=.5):
    t=np.arange(int(d*SR))/SR; o=0
    for k in range(1,8):
        fk=f(m)*k*np.sqrt(1+.0004*k*k); o=o+np.sin(2*np.pi*fk*t+k)*np.exp(-t*(1.0+.55*k))/k**(1.9-.4*vel)
    n=filt(rng.normal(size=len(t))*np.exp(-t*60),hi=900)*.12
    return (o+n)*np.minimum(t/.006,1)*np.minimum((d-t)/.3,1)*vel*.4
def pad(ms,d,g=.1):
    t=np.arange(int(d*SR))/SR; o=0
    for m in ms:
        for dt in(-.06,.05): 
            for k in(1,2,3,4): o=o+np.sin(2*np.pi*f(m+dt)*k*t+rng.random()*6)/k**2.2
    return o*g*np.minimum(t/1.6,1)*np.minimum((d-t)/1.6,1)
def bars(t0,t1,chs,vel,mel=None,B=.75):
    """chs=[(저음,a,b,c)..] MIDI 화음 4박 반복, mel=[[(박,MIDI)..] 마디별]"""
    t=t0;i=0
    while t<t1-.2:
        ch=chs[i%len(chs)]
        for j,k in enumerate((0,1,2,3)):
            if t+j*B<t1: add(bgm,piano(ch[k],3.6,vel*(1 if j==0 else .72)),t+j*B)
        if mel and i<len(mel):
            for (o,m) in mel[i]:
                if t+o*B<t1: add(bgm,piano(m,3.8,vel*1.15),t+o*B)
        t+=4*B;i+=1
def wind(d): 
    x=filt(rng.normal(size=int(d*SR)),120,600); t=np.arange(len(x))/SR
    return x*(.6+.4*np.sin(t*1.3))*np.minimum(t/.5,1)*np.minimum((d-t)/.6,1)
def chime():
    o=np.zeros(SR*2)
    for k,m in enumerate((76,72,79)):
        t=np.arange(int(1.3*SR))/SR; add(o,(np.sin(2*np.pi*f(m)*t)+.3*np.sin(2*np.pi*f(m)*2.76*t)*np.exp(-t*6))*np.exp(-t*4)*np.minimum(t/.004,1),k*.2)
    return o
def beep(): t=np.arange(int(.11*SR))/SR; return np.sin(2*np.pi*2350*t)*np.minimum(t/.003,1)*np.minimum((.11-t)/.01,1)
def coin_():
    t=np.arange(int(.7*SR))/SR; q=rng.uniform(.93,1.08); return sum(np.sin(2*np.pi*q*a*t)*np.exp(-t*b)*g for a,b,g in((3150,14,1),(5230,18,.7),(7420,24,.5),(9800,34,.3)))
def nz(d,lo,hi,dec): x=filt(rng.normal(size=int(d*SR)),lo,hi); t=np.arange(len(x))/SR; return x*np.minimum(t/.01,1)*np.exp(-t*dec)
class A: pass
A.bgm,A.fx,A.SR=bgm,fx,SR; A.bgm_env=None; A.silence=[]
for n in ('add','piano','pad','bars','chime','beep','wind'): setattr(A,n,staticmethod(globals()[n]))
A.coin=staticmethod(coin_); A.noise=staticmethod(nz)
EP.sound(A)
ir=rng.normal(size=int(2.4*SR))*np.exp(-np.arange(int(2.4*SR))/SR*2.6); ir=filt(ir,200,4500); ir/=np.sqrt((ir**2).sum())
bgm=A.bgm+.45*fftconvolve(A.bgm,ir)[:len(A.bgm)]
if A.bgm_env: bgm*=np.interp(np.arange(len(bgm))/SR,*A.bgm_env)
for k,t in V.items():
    x,s=sf.read(f'{OUT}/voice/{k}.wav'); x=resample_poly(x,SR,s); r=np.sqrt((x[abs(x)>.01]**2).mean()); add(vo,x,t,getattr(EP,'GAIN',{}).get(k,.125)/r)
    e=[c for c in CUTS if c>t][0]
    if t+len(x)/SR>e+.01: print('주의: 음성이 컷을 넘음',k,round(t+len(x)/SR,2),'>',e)
    for q,u in V.items():
        if q!=k and t<u<t+len(x)/SR-.05: sys.exit(f'음성 겹침: {k} / {q}')
e=fftconvolve(abs(vo),np.ones(int(.25*SR))/(.25*SR),'same'); duck=1-.5*np.clip(e/.05,0,1)
if np.abs(bgm).max()>0: bgm=bgm/np.abs(bgm).max()*.34
mix=(bgm*duck+fx)[:N]
for a,b in A.silence: # 완전 무음 구간(목소리 제외)
    i,j,h=int(a*SR),int(b*SR),int(.15*SR); mix[max(0,i-h):i]*=np.linspace(1,0,i-max(0,i-h)); mix[i:j]=0
mix+=vo[:N]; fade=int(1.2*SR); mix[-fade:]*=np.linspace(1,0,fade)
st=np.stack([mix,mix],1); st[24:,1]=.92*st[24:,1]+.08*bgm[:N-24]; sf.write(OUT+'/raw.wav',np.tanh(st*1.15)*.8,SR)
subprocess.run(['ffmpeg','-y','-v','error','-i',OUT+'/raw.wav','-af','loudnorm=I=-15:TP=-1.5:LRA=11','-ar','48000',OUT+'/mix.wav'],check=True)
