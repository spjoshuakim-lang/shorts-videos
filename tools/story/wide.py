"""감동 사연 모음(가로 1920x1080) 엔진: 세로 쇼츠의 ep.py(그림·장면·소리)를 가로 화면으로 다시 그림. 유료 서비스 없음.
usage: python3 tools/story/wide.py EP_DIR 명령
  rast [컷번호..]        EP.LAYERS(SVG) → EP_DIR/W/*.png (가로로 넓힌 원판), 자막 PNG
  still 초 초 ..|all     EP_DIR/st.jpg (3열 바둑판, all = 컷마다 한 장)
  part 시작 끝 out.mp4   프레임 구간 렌더(중간 파일, 소리 없음)
소리는 세로판과 같이 tools/story/audio.py EP_DIR → mix.wav, 음성 길이는 engine.py EP_DIR dur
ep.py 에 더 정의할 것
  VIEW={컷:(가운데x,가운데y,배율)|함수(t,l,u)}  세로판 좌표(0..1080, 0..1920) 중 화면에 담을 곳. 기본 (540,760,.92)
  BGMODE={층이름:'reflect'|'wide'|'keep'}      배경을 옆으로 넓히는 법. 기본: 이름에 _bg 가 있으면 reflect(거울), 나머지는 keep
  FADEIN=초, FADEOUT=초                        앞뒤 어둡게
scene 안에서 E.pt(m,x,y) 는 세로판 좌표를 화면 좌표로 바꿔 줌."""
import cv2,numpy as np,sys,os,math,subprocess,importlib.util,re,soundfile as sf
cv2.setNumThreads(1)
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); ROOT=os.path.dirname(os.path.dirname(HERE))
W,H,FPS=1920,1080,30; OX,OY,RW,RH=620,140,2320,1840
OUT=os.path.abspath(sys.argv[1])
_s=importlib.util.spec_from_file_location('ep',OUT+'/ep.py'); EP=importlib.util.module_from_spec(_s); _s.loader.exec_module(EP)
VIEW=[540,760,.92]
def setview(c,t,l,u):
    v=getattr(EP,'VIEW',{}).get(c,(540,760,.92)); VIEW[:]=v(t,l,u) if callable(v) else v
_c={}
def L(n):
    if n not in _c:
        p=cv2.imread(f'{OUT}/W/{n}.png',-1)
        if p is None: raise SystemExit('층 없음: '+n)
        if p.shape[2]==3: _c[n]=(p,None)
        else:
            a=p[...,3]
            if a.min()==255: _c[n]=(p[...,:3].copy(),None)
            else: _c[n]=((p[...,:3].astype(np.float32)*(a[...,None]/255.)).astype(np.uint8),a)
    return _c[n]
def M(z=1,cx=540,cy=960,dx=0,dy=0,rot=0):
    m=cv2.getRotationMatrix2D((float(cx),float(cy)),float(rot),float(z)); m[0,2]+=dx; m[1,2]+=dy; return m
def full(m):
    vx,vy,s=VIEW; A=m[:,:2]; b=m[:,2]; o=np.zeros((2,3)); o[:,:2]=s*A; o[:,2]=s*(b-A@np.array([OX,OY]))+np.array([W/2-s*vx,H/2-s*vy]); return o
def pt(m,x,y):
    vx,vy,s=VIEW; q=m[:,:2]@np.array([x,y])+m[:,2]; return W/2+s*(q[0]-vx),H/2+s*(q[1]-vy)
def over(im,w,wa,al=1):
    if al<1: w=cv2.convertScaleAbs(w,alpha=al); wa=cv2.convertScaleAbs(wa,alpha=al)
    x,y,ww,hh=cv2.boundingRect(wa)
    if ww==0: return
    s=np.s_[y:y+hh,x:x+ww]; inv=cv2.cvtColor(255-wa[s],cv2.COLOR_GRAY2BGR); im[s]=cv2.add(cv2.multiply(im[s],inv,scale=1/255),w[s])
def put(im,n,m,al=1):
    p,a=L(n); f=full(m)
    if a is None and al==1: im[:]=cv2.warpAffine(p,f,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return
    w=cv2.warpAffine(p,f,(W,H),flags=cv2.INTER_LINEAR); wa=cv2.warpAffine(a if a is not None else np.full(p.shape[:2],255,np.uint8),f,(W,H),flags=cv2.INTER_LINEAR); over(im,w,wa,al)
def wipe(im,n,m,k):
    p,a=L(n); f=full(m); w=cv2.warpAffine(p,f,(W,H)); wa=cv2.warpAffine(a,f,(W,H)); x,y,ww,hh=cv2.boundingRect(wa); c=x+int(ww*k); w[:,c:]=0; wa[:,c:]=0; over(im,w,wa)
ease=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0),1))
out=lambda x:1-(1-min(max(x,0),1))**3
env={}
def talking(k,t):
    if k not in env: env[k]=sf.read(f'{OUT}/voice/{k}.wav')
    x,s=env[k]; i=int((t-EP.V[k])*s)
    if i<0 or i>=len(x): return False
    return np.abs(x[max(0,i-600):i+600]).mean()>.03 and int((t-EP.V[k])*7.5)%2==0
def blink(t,ts): return any(b<=t<b+.13 for b in ts)
rng=np.random.default_rng(5); snow=rng.uniform(size=(250,5))
def flakes(im,t,lo,hi,layer):
    ov=np.zeros((H//2,W//2),np.uint8)
    for x,y,s,p,q in snow:
        if (s>.75)!=layer: continue
        r=(1.2+2.6*s) if not layer else 5+7*(s-.75)*4; v=90+220*s
        X=(x*2100+math.sin(t*1.1+p*6)*30-t*(20+50*s))%2100-90; Y=(y*1180+t*v)%1180-50; cv2.circle(ov,(int(X*8),int(Y*8)),int(r*8),int(130+110*q),-1,cv2.LINE_AA,4)
    ov=cv2.GaussianBlur(ov,(0,0),1.2 if not layer else 3.2); ov=cv2.resize(ov,(W,H)); im[:]=cv2.add(im,cv2.cvtColor(cv2.convertScaleAbs(ov,alpha=.8 if not layer else .55),cv2.COLOR_GRAY2BGR))
def dust(im,t):
    ov=np.zeros((H//4,W//4,3),np.uint8)
    for x,y,s,p,q in snow[:46]:
        X=(x*1960+math.sin(t*.4+p*6)*40)/4; Y=((y*1100-t*18*s)%1100)/4; b=.35+.3*math.sin(t*1.2+q*6); cv2.circle(ov,(int(X*16),int(Y*16)),int((1+3.5*s)*16),(int(70*b),int(150*b),int(210*b)),-1,cv2.LINE_AA,4)
    im[:]=cv2.add(im,cv2.resize(cv2.GaussianBlur(ov,(0,0),1.6),(W,H)))
def petals(im,E,t):
    ov=np.zeros((H//2,W//2,3),np.uint8); r=np.random.default_rng(3)
    for x,y,s,p in r.uniform(size=(80,4)):
        X=(x*1100+math.sin(t*1.2+p*6)*26-t*18*(1+s))%1080-50; Y=(y*620+t*(38+50*s))%600-20; cv2.ellipse(ov,(int(X*16),int(Y*16)),(int((3+4*s)*16),int((2+2*s)*16)),int(t*70*(p-.5)+p*180),0,360,(200,190,250),-1,cv2.LINE_AA,4)
    im[:]=cv2.add(im,cv2.resize(cv2.convertScaleAbs(ov,alpha=.8),(W,H)))
def steam(im,t,cx,cy):
    ov=np.zeros((160,120),np.uint8)
    for k in range(7):
        u=((t*.32+k/7)%1); x=60+math.sin(u*5+k*2)*9; y=150-u*130; cv2.ellipse(ov,(int(x*16),int(y*16)),(int((6+u*12)*16),int((11+u*16)*16)),0,0,360,int(75*math.sin(math.pi*u)),-1,cv2.LINE_AA,4)
    s=VIEW[2]; w,h=int(360*s),int(480*s); ov=cv2.resize(cv2.GaussianBlur(ov,(0,0),7),(w,h)); X,Y=pt(M(),cx,cy); y0,x0=int(Y-470*s),int(X-180*s)
    a,b,c,d=max(y0,0),min(y0+h,H),max(x0,0),min(x0+w,W)
    if a<b and c<d: im[a:b,c:d]=cv2.add(im[a:b,c:d],cv2.cvtColor(ov[a-y0:b-y0,c-x0:d-x0],cv2.COLOR_GRAY2BGR))
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=np.sqrt(((xx-960)/1330)**2+((yy-500)/800)**2)
VIG=255*np.clip(1.05-.5*np.clip(d-.5,0,1)**1.4,0,1); VIG=VIG*np.clip(1-.52*np.clip((yy-760)/300,0,1)**1.3,0,1); VIG=cv2.cvtColor(VIG.clip(0,255).astype(np.uint8),cv2.COLOR_GRAY2BGR)
r0=np.arange(256,dtype=np.float32)
def lut(b,g,r): return np.stack([np.clip(r0*k,0,255) for k in(b,g,r)],-1).astype(np.uint8)[None]
class E: pass
E.new=staticmethod(lambda:np.zeros((H,W,3),np.uint8)); E.grades=dict(cold=lut(1.03,.97,.88),warm=lut(.88,.98,1.05),neutral=lut(.95,.98,1.0)); E.W,E.H=W,H
def grade(im,name,flicker=0,t=0):
    im=cv2.LUT(im,E.grades[name])
    if flicker: im=cv2.convertScaleAbs(im,alpha=1-.07*(math.sin(t*37)>.93)-.05*(int(t*30)%47==0))
    return im
for _n in ('put','M','flakes','dust','petals','steam','wipe','blink','talking','ease','out','grade','over','pt'): setattr(E,_n,staticmethod(globals()[_n]))
if hasattr(EP,'petals'): EP.petals=petals
NOCAP=False
def frame(i):
    t=i/FPS; C=EP.CUTS; c=max(j for j in range(1,len(C)) if C[j-1]<=t+1e-6)
    def sc(c,t): l=t-C[c-1]; u=l/(C[c]-C[c-1]); setview(c,t,l,u); return EP.scene(E,c,t,l,u)
    im=sc(c,t); X=.35
    if c>1 and c in EP.FADES and t-C[c-1]<X: a=ease((t-C[c-1])/X); im=cv2.addWeighted(im,a,sc(c-1,C[c-1]-.001),1-a,0)
    if c not in getattr(EP,'NOVIG',()): im=cv2.multiply(im,VIG,scale=1/255)
    if not NOCAP:
        for j,(s,e,h,k) in enumerate(EP.CAPS):
            if s<=t<e and k!='foot':
                al=min((t-s)/.18+.05,(e-t)/.15,1); p,wa=L(f'cap{j}'); y=838+int(12*(1-min((t-s)/.22,1))); hh=min(220,H-y); W2=np.zeros((H,W,3),np.uint8); A2=np.zeros((H,W),np.uint8); W2[y:y+hh]=p[:hh]; A2[y:y+hh]=wa[:hh]; over(im,W2,A2,max(al,0))
    fi,fo=getattr(EP,'FADEIN',.5),getattr(EP,'FADEOUT',.6); k=min(1,t/fi if fi else 1,max(0,(C[-1]-t-.04)/fo) if fo else 1)
    return im if k>=1 else cv2.convertScaleAbs(im,alpha=k)
def widen(s):
    s=s.replace('x="-80"','x="-620"').replace('width="1240"','width="2320"'); s=re.sub(r'(?<=[MLTQCSH ])-80(?=[, ZVHL])','-620',s); return re.sub(r'(?<=[MLTQCS ])1160(?=,)|(?<=H)1160(?![\d.])','1700',s)
def rast(pre):
    import base64; from art import DEFS; from playwright.sync_api import sync_playwright
    os.makedirs(OUT+'/W',exist_ok=True); b=base64.b64encode(open(ROOT+'/tools/assets/fonts/Gaegu-Bold.ttf','rb').read()).decode(); mode=getattr(EP,'BGMODE',{})
    with sync_playwright() as p:
        br=p.chromium.launch(); g=br.new_page(viewport={'width':RW,'height':RH}); g.set_content(f'<style>@font-face{{font-family:Gaegu;font-weight:700;src:url(data:font/ttf;base64,{b})}}body{{margin:0;overflow:hidden}}svg{{display:block}}</style><span style="font:700 1px Gaegu;position:absolute;opacity:0">1가</span><div id="c"></div>'); g.evaluate('document.fonts.ready')
        for k,v in EP.LAYERS.items():
            if pre and k.split('_')[0] not in pre: continue
            md=mode.get(k,'reflect' if '_bg' in k else 'keep'); x,w=(-80,1240) if md=='reflect' else (-OX,RW); v=widen(v) if md=='wide' else v
            g.evaluate('s=>{document.getElementById("c").innerHTML=s}',f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{RH}" viewBox="{x} {-OY} {w} {RH}">{DEFS}{v}</svg>')
            f=f'{OUT}/W/{k}.png'; g.screenshot(path=f,omit_background=True,clip={'x':0,'y':0,'width':w,'height':RH})
            if md=='reflect': q=cv2.imread(f,-1)[:,45:-45]; cv2.imwrite(f,cv2.copyMakeBorder(q,0,0,OX-35,RW-1150-(OX-35),cv2.BORDER_REFLECT_101),[cv2.IMWRITE_PNG_COMPRESSION,2])
        if not pre or 'cap' in pre:
            g=br.new_page(viewport={'width':W,'height':220})
            for i,(s,e,h,k) in enumerate(EP.CAPS):
                col='#ffe9b8' if k=='say' else '#fff'; sz=84 if k=='big' else 66; h=re.sub(r'\s*<br>\s*',' ',h)
                g.set_content(f'''<style>body{{margin:0;width:1920px;height:220px;display:flex;align-items:center;justify-content:center;font:900 {sz}px/1.28 "Noto Sans CJK KR";color:{col};text-align:center;letter-spacing:-1.5px;word-break:keep-all;-webkit-text-stroke:13px rgba(8,10,18,.84);paint-order:stroke fill;text-shadow:0 5px 16px rgba(0,0,0,.55)}}b{{color:#ffc94d;font-weight:900}}div{{max-width:1780px}}</style><div>{h}</div>'''); g.screenshot(path=f'{OUT}/W/cap{i}.png',omit_background=True)
        br.close()
if __name__=='__main__':
    c,a=sys.argv[2],sys.argv[3:]
    if c=='rast': rast(a)
    elif c=='still':
        if a==['all']: a=[EP.CUTS[i]+(EP.CUTS[i+1]-EP.CUTS[i])*.55 for i in range(len(EP.CUTS)-1)]
        def tile(t): # 한 컷이 오류여도 나머지 컷은 보이게
            try: return cv2.resize(frame(int(float(t)*30)),(800,450),interpolation=cv2.INTER_AREA)
            except Exception as e: c=max(j for j in range(1,len(EP.CUTS)) if EP.CUTS[j-1]<=float(t)); print(f'컷 {c} ({float(t):.1f}초) 오류: {type(e).__name__} {str(e)[:160]}',flush=True); q=np.zeros((450,800,3),np.uint8); cv2.putText(q,f'cut {c} ERROR',(200,240),0,2,(80,80,255),4); return q
        f=[tile(t) for t in a]; f+=[np.zeros_like(f[0])]*(-len(f)%3); cv2.imwrite(OUT+'/st.jpg',np.vstack([np.hstack(f[i:i+3]) for i in range(0,len(f),3)]))
    elif c=='part':
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','15','-pix_fmt','yuv420p','-threads','1',a[2]],stdin=subprocess.PIPE)
        for i in range(int(a[0]),int(a[1])): p.stdin.write(cv2.cvtColor(frame(i),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); assert p.wait()==0
