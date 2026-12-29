"""감동 반전 쇼츠 엔진 (일러스트 애니메이션 + 신경망 음성 + 합성 음악, 유료 서비스 없음).

usage (저장소 루트에서): python3 tools/story/engine.py EP_DIR 명령
  tts                 EP.LINES 를 역할별 목소리로 생성 → EP_DIR/voice/*.wav (tools/tts_cloud.py, 이미 있는 파일은 건너뜀)
  dur                 줄별 길이와 문장 중간 쉼 위치 출력 → CUTS·V·CAPS 를 맞출 때 사용
  rast [컷번호..]     EP.LAYERS(SVG) → EP_DIR/L/*.png, 자막 PNG
  still 초 초 ..      그 시각 화면을 EP_DIR/st.jpg 로 (모든 컷을 눈으로 확인할 것)
  thumb 초 '글 HTML'  EP_DIR/thumb.jpg
  render              EP_DIR/final.mp4 (호환성 높은 H.264 Main·30fps) 와 검사 결과

EP_DIR/ep.py 가 정의할 것 (tools/story/example/ep.py 참고):
  CUTS=[0, .., 끝초]            컷 경계. 컷 번호는 1부터
  VOICES={역할:('ko-KR-Chirp3-HD-이름',속도 0.92~1.05,None)} (tools/tts_google.py, 기본) 또는 (edge voice,'-4%','+0Hz')  LINES={key:(역할,문장[,이 줄만의 속도])}  V={key:시작초}
  CAPS=[(시작,끝,HTML,'n|say|big|foot')]   <b>강조</b>, <br>
  FADES=(컷,..) 부드럽게 넘어갈 컷   LAYERS={'컷_이름':svg}   (좌표 1080x1920, 배경은 -80..1160 x -140..2060)
  scene(E,c,t,l,u) -> 이미지      E.new/put/M/flakes/dust/steam/wipe/blink/talking/ease/out/grade 사용
  sound(A)                        A.add/piano/pad/chime/beep/coin/noise/wind + A.bgm/A.fx, A.bgm_env, A.silence
그림 부품은 art.py: man_*, alba_*(20대 여성), boy, grandma_head, youngman_head, recolor, dosirak, milk, coin, cup, shelves, interior, counter, store, night, ground, receipt 등.
새 이야기마다 인물·장소·소품을 바꾸고, 없는 것은 ep.py 안에 SVG 로 새로 그린다.
★ 이야기 4편이 모이면 가로 롱폼(감동 사연 모음, WIDE.md)으로 다시 쓰므로: 배경 층(_bg)은 x -620~1700 까지 넓게 그려 두고(세로 화면에는 가운데만 보임),
  저장할 때 이름_ep/ 에 ep.py·draw.py·lines.py 와 함께 voice/*.wav 도 넣는다(가로판에서 같은 음성·같은 시간표를 그대로 씀)."""
import cv2,numpy as np,sys,subprocess,os,math,importlib.util,json,tempfile,soundfile as sf
cv2.setNumThreads(1)
FPS=30; W,H=1080,1920
_c={}
def L(n):
    if n not in _c:
        p=cv2.imread(f'{OUT}/L/{n}.png',-1)
        if p.shape[2]==3: _c[n]=(p,None)
        else:
            a=p[...,3]; ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]
            if len(ys)==0: return None
            pm=(p[...,:3].astype(np.float32)*(a[...,None]/255.)).astype(np.uint8); _c[n]=(pm,a) if a.min()<255 else (pm,None)
    return _c[n]
def M(z=1,cx=540,cy=960,dx=0,dy=0,rot=0):
    m=cv2.getRotationMatrix2D((cx+80,cy+140),rot,z); m[0,2]+=dx-80; m[1,2]+=dy-140; return m
def put(im,n,m,al=1):
    p,a=L(n); 
    if a is None and al==1: im[:]=cv2.warpAffine(p,m,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE); return
    w=cv2.warpAffine(p,m,(W,H),flags=cv2.INTER_LINEAR); wa=cv2.warpAffine(a if a is not None else np.full(p.shape[:2],255,np.uint8),m,(W,H),flags=cv2.INTER_LINEAR)
    over(im,w,wa,al)
def over(im,w,wa,al=1,mask=None):
    if al<1: w=cv2.convertScaleAbs(w,alpha=al); wa=cv2.convertScaleAbs(wa,alpha=al)
    x,y,ww,hh=cv2.boundingRect(wa)
    if ww==0: return
    s=np.s_[y:y+hh,x:x+ww]; inv=cv2.cvtColor(255-wa[s],cv2.COLOR_GRAY2BGR)
    im[s]=cv2.add(cv2.multiply(im[s],inv,scale=1/255),w[s])
ease=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0),1))
out=lambda x:1-(1-min(max(x,0),1))**3
env={}
def talking(k,t):
    if k not in env: env[k]=sf.read(f'{OUT}/voice/{k}.wav')
    x,s=env[k]; i=int((t-EP.V[k])*s)
    if i<0 or i>=len(x): return False
    return np.abs(x[max(0,i-600):i+600]).mean()>.03 and int((t-EP.V[k])*7.5)%2==0
def blink(t,ts): return any(b<=t<b+.13 for b in ts)
rng=np.random.default_rng(5)
snow=rng.uniform(size=(150,5))
def flakes(im,t,lo,hi,layer):
    ov=np.zeros((H//2,W//2),np.uint8)
    for i,(x,y,s,p,q) in enumerate(snow):
        if (s>.75)!=layer: continue
        r=(1.2+2.6*s) if not layer else 5+7*(s-.75)*4
        v=90+220*s; X=(x*1200+math.sin(t*1.1+p*6)*30-t*(20+50*s))%1200-60; Y=(y*2000+t*v)%2000-40
        cv2.circle(ov,(int(X*8),int(Y*8)),int(r*8),int(130+110*q),-1,cv2.LINE_AA,4)
    ov=cv2.GaussianBlur(ov,(0,0),1.2 if not layer else 3.2); ov=cv2.resize(ov,(W,H))
    im[:]=cv2.add(im,cv2.cvtColor(cv2.convertScaleAbs(ov,alpha=.8 if not layer else .55),cv2.COLOR_GRAY2BGR))
def dust(im,t):
    ov=np.zeros((H//4,W//4,3),np.uint8)
    for x,y,s,p,q in snow[:34]:
        X=(x*1100+math.sin(t*.4+p*6)*40)/4; Y=((y*1900-t*18*s)%1900)/4; b=.35+.3*math.sin(t*1.2+q*6)
        cv2.circle(ov,(int(X*16),int(Y*16)),int((1+3.5*s)*16),(int(70*b),int(150*b),int(210*b)),-1,cv2.LINE_AA,4)
    im[:]=cv2.add(im,cv2.resize(cv2.GaussianBlur(ov,(0,0),1.6),(W,H)))
def steam(im,t,cx,cy):
    ov=np.zeros((160,120),np.uint8)
    for k in range(7):
        u=((t*.32+k/7)%1); x=60+math.sin(u*5+k*2)*9; y=150-u*130
        cv2.ellipse(ov,(int(x*16),int(y*16)),(int((6+u*12)*16),int((11+u*16)*16)),0,0,360,int(75*math.sin(math.pi*u)),-1,cv2.LINE_AA,4)
    ov=cv2.resize(cv2.GaussianBlur(ov,(0,0),7),(360,480)); y0,x0=int(cy-470),int(cx-180); s=np.s_[y0:y0+480,x0:x0+360]
    im[s]=cv2.add(im[s],cv2.cvtColor(ov,cv2.COLOR_GRAY2BGR))
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE); ROOT=os.path.dirname(os.path.dirname(HERE))
OUT=os.path.abspath(sys.argv[1]) if len(sys.argv)>1 else '.'
_s=importlib.util.spec_from_file_location('ep',OUT+'/ep.py'); EP=importlib.util.module_from_spec(_s); _s.loader.exec_module(EP)
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); d=np.sqrt(((xx-540)/760)**2+((yy-820)/1250)**2)
VIG=cv2.cvtColor((255*np.clip(1.06-.52*np.clip(d-.45,0,1)**1.4,0,1)).astype(np.uint8),cv2.COLOR_GRAY2BGR)
bot=(255*np.clip(1-.45*np.exp(-((yy-1440)/230)**2),0,1)).astype(np.uint8); VIG=cv2.multiply(VIG,cv2.cvtColor(bot,cv2.COLOR_GRAY2BGR),scale=1/255)
GR=[(rng.normal(0,5,(H//2,W//2))) for _ in range(6)]
GR=[(cv2.resize(np.clip(g,0,None).astype(np.uint8),(W,H)),cv2.resize(np.clip(-g,0,None).astype(np.uint8),(W,H))) for g in GR]
GR=[(cv2.cvtColor(a,cv2.COLOR_GRAY2BGR),cv2.cvtColor(b,cv2.COLOR_GRAY2BGR)) for a,b in GR]
r0=np.arange(256,dtype=np.float32)
def lut(b,g,r): return np.stack([np.clip(r0*k,0,255) for k in(b,g,r)],-1).astype(np.uint8)[None]
COLD=lut(1.03,.97,.88); WARM=lut(.88,.98,1.05); NEU=lut(.95,.98,1.0)
class E: pass
E.new=staticmethod(lambda:np.zeros((H,W,3),np.uint8)); E.grades=dict(cold=COLD,warm=WARM,neutral=NEU)
def grade(im,name,flicker=0,t=0):
    im=cv2.LUT(im,E.grades[name])
    if flicker: im=cv2.convertScaleAbs(im,alpha=1-.07*(math.sin(t*37)>.93)-.05*(int(t*30)%47==0))
    return im
def wipe(im,n,m,k):
    p,a=L(n); w=cv2.warpAffine(p,m,(W,H)); wa=cv2.warpAffine(a,m,(W,H)); x,y,ww,hh=cv2.boundingRect(wa); c=x+int(ww*k); w[:,c:]=0; wa[:,c:]=0; over(im,w,wa)
for _n in ('put','M','flakes','dust','steam','wipe','blink','talking','ease','out','grade','over'): setattr(E,_n,staticmethod(globals()[_n]))
def frame(i):
    t=i/FPS; C=EP.CUTS; c=max(j for j in range(1,len(C)) if C[j-1]<=t+1e-6)
    sc=lambda c,t:EP.scene(E,c,t,t-C[c-1],(t-C[c-1])/(C[c]-C[c-1]))
    im=sc(c,t); X=.35
    if c>1 and c in EP.FADES and t-C[c-1]<X:
        a=ease((t-C[c-1])/X); im=cv2.addWeighted(im,a,sc(c-1,C[c-1]-.001),1-a,0)
    im=cv2.multiply(im,VIG,scale=1/255); a,b=GR[i%6]; im=cv2.subtract(cv2.add(im,a),b)
    for j,(s,e,h,k) in enumerate(EP.CAPS):
        if s<=t<e and NOCAP is False:
            al=min((t-s)/.18+.05,(e-t)/.15,1); p,wa=L(f'cap{j}'); y=1262 if k!='foot' else 1450
            W2=np.zeros((H,W,3),np.uint8); A2=np.zeros((H,W),np.uint8); y+=int(14*(1-min((t-s)/.22,1))); W2[y:y+420]=p; A2[y:y+420]=wa; over(im,W2,A2,max(al,0))
    if t>C[-1]-.6: im=cv2.convertScaleAbs(im,alpha=max(0,1-(t-C[-1]+.6)/.55))
    return im
NOCAP=False
def run(*a,**k): return subprocess.run(a,check=True,**k)
def rast(pre):
    import base64; from art import svg; from playwright.sync_api import sync_playwright
    os.makedirs(OUT+'/L',exist_ok=True); b=base64.b64encode(open(ROOT+'/tools/assets/fonts/Gaegu-Bold.ttf','rb').read()).decode()
    with sync_playwright() as p:
        g=p.chromium.launch().new_page(viewport={'width':1240,'height':2200})
        for k,v in EP.LAYERS.items():
            if pre and k.split('_')[0] not in pre: continue
            g.set_content(f'<style>@font-face{{font-family:Gaegu;font-weight:700;src:url(data:font/ttf;base64,{b})}}body{{margin:0}}svg{{display:block}}</style><span style="font:700 1px Gaegu;position:absolute">1</span>'+svg(v)); g.evaluate('document.fonts.ready'); g.screenshot(path=f'{OUT}/L/{k}.png',omit_background=True)
        g.set_viewport_size({'width':1080,'height':420})
        for i,(s,e,h,k) in enumerate(EP.CAPS):
            col='#ffe9b8' if k=='say' else '#fff'; sz=84 if k=='big' else 68
            if k=='foot': h=f'<small>{h}</small>'
            g.set_content(f'''<style>body{{margin:0;width:1080px;height:420px;display:flex;align-items:center;justify-content:center;font:900 {sz}px/1.32 "Noto Sans CJK KR";color:{col};text-align:center;letter-spacing:-2px;word-break:keep-all;-webkit-text-stroke:14px rgba(8,10,18,.82);paint-order:stroke fill;text-shadow:0 6px 18px rgba(0,0,0,.55)}}b{{color:#ffc94d;font-weight:900}}small{{font-size:34px;font-weight:500;-webkit-text-stroke:8px rgba(8,10,18,.7)}}</style><div>{h}</div>''')
            g.screenshot(path=f'{OUT}/L/cap{i}.png',omit_background=True)
def tts():
    os.makedirs(OUT+'/voice',exist_ok=True)
    g={k:{'text':x,'voice':EP.VOICES[r][0],'speed':(sp or [EP.VOICES[r][1]])[0]} for k,(r,x,*sp) in EP.LINES.items() if 'Chirp3-HD' in EP.VOICES[r][0] and not os.path.exists(f'{OUT}/voice/{k}.wav')}
    if g:
        f=tempfile.mktemp('.json'); json.dump({'lines':g},open(f,'w'),ensure_ascii=False); run('python3','tools/tts_google.py',f,OUT+'/voice',cwd=ROOT)
    for role,(v,rate,pitch) in EP.VOICES.items():
        if 'Chirp3-HD' in v: continue
        d={k:x for k,(r,x,*_) in EP.LINES.items() if r==role and not os.path.exists(f'{OUT}/voice/{k}.wav')}
        if not d: continue
        f=tempfile.mktemp('.json'); json.dump({'voice':d},open(f,'w'),ensure_ascii=False)
        run('python3','tools/tts_cloud.py',f,OUT+'/voice',v,rate,pitch,cwd=ROOT)
def dur():
    for k in EP.LINES:
        x,s=sf.read(f'{OUT}/voice/{k}.wav'); n=int(.02*s); e=[np.sqrt((x[i:i+n]**2).mean())<.012 for i in range(0,len(x)-n,n)]
        g=[];a=None
        for i,q in enumerate(e+[False]):
            if q and a is None: a=i
            if not q and a is not None:
                if i-a>=7: g.append((round(a*.02,2),round(i*.02,2)))
                a=None
        print(k,round(len(x)/s,2),'쉼',g,EP.LINES[k][1])
def video():
    n=round(EP.CUTS[-1]*FPS); m=n//2; run('python3',HERE+'/audio.py',OUT)
    ps=[subprocess.Popen([sys.executable,__file__,OUT,'part',str(a),str(b),f'{OUT}/p{j}.mp4']) for j,(a,b) in enumerate(((0,m),(m,n)))]
    assert all([p.wait()==0 for p in ps]); open(OUT+'/c.txt','w').write('file p0.mp4\nfile p1.mp4\n')
    run('ffmpeg','-y','-v','error','-f','concat','-i',OUT+'/c.txt','-i',OUT+'/mix.wav','-map','0:v','-map','1:a','-c:v','libx264','-profile:v','main','-level','4.0','-preset','medium','-crf','21','-maxrate','5M','-bufsize','7M','-bf','0','-refs','2','-g','30','-r','30','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','160k','-ar','44100','-ac','2','-t',str(EP.CUTS[-1]),'-movflags','+faststart','-brand','mp42',OUT+'/final.mp4')
    run('ffmpeg','-v','error','-i',OUT+'/final.mp4','-f','null','-'); run('ffprobe','-v','error','-show_entries','format=duration,size','-of','csv=p=0',OUT+'/final.mp4')
if __name__=='__main__':
    c,a=sys.argv[2],sys.argv[3:]
    if c=='tts': tts()
    elif c=='dur': dur()
    elif c=='rast': rast(a)
    elif c=='still': cv2.imwrite(OUT+'/st.jpg',np.hstack([cv2.resize(frame(int(float(t)*30)),(432,768),interpolation=cv2.INTER_AREA) for t in a]))
    elif c=='thumb':
        import base64; from playwright.sync_api import sync_playwright
        NOCAP=True; b=base64.b64encode(cv2.imencode('.jpg',frame(int(float(a[0])*30)),[1,95])[1]).decode()
        with sync_playwright() as p:
            g=p.chromium.launch().new_page(viewport={'width':1080,'height':1920})
            g.set_content(f'''<body style="margin:0;background:url(data:image/jpeg;base64,{b})"><div style="position:absolute;inset:0;background:linear-gradient(transparent 50%,rgba(5,7,14,.9) 78%)"></div><div style="position:absolute;top:1160px;width:1080px;text-align:center;font:900 112px/1.25 'Noto Sans CJK KR';color:#fff;letter-spacing:-5px;-webkit-text-stroke:18px #0a0c14;paint-order:stroke fill"><style>b{{color:#ffc94d}}</style>{a[1]}</div>'''); g.screenshot(path=OUT+'/thumb.jpg',type='jpeg',quality=90)
    elif c=='render': video()
    elif c=='part':
        o=a[2]; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-threads','1',o],stdin=subprocess.PIPE)
        for i in range(int(a[0]),int(a[1])): p.stdin.write(cv2.cvtColor(frame(i),cv2.COLOR_BGR2RGB).tobytes())
        p.stdin.close(); assert p.wait()==0
