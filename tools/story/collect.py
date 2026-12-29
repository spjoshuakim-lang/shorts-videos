"""감동 사연 모음(가로 롱폼) 도우미. 만드는 순서와 주의할 점은 tools/story/WIDE.md 를 먼저 읽을 것.
usage (저장소 루트에서): python3 tools/story/collect.py 명령 ...
  status [개수=4]                 아직 모음에 넣지 않은, 유튜브에 올라간 이야기 목록(JSON). ready=true 면 만들 차례
  init WORK 이름 이름 ..          WORK/s1.. 에 이야기별 ep.py·draw.py·lines.py(있으면 voice) 복사, WORK/host 에 직전 모음의 host 를 본보기로 복사
  tts WORK                        없는 음성만 구글 음성으로 한꺼번에 요청(3,000자가 넘으면 나눠서)
  caps WORK s1 ..                 자막이 바뀌는 시각·길이(짧거나 긴 것에 ! 표시). SPLIT 을 맞출 때 사용
  check WORK s1 ..                소리 합성 + 가로 원판 + 모든 컷 한 장씩 → WORK/s1/st.jpg (눈으로 확인)
  render WORK                     host.SEG 의 intro, c1+s1, c2+s2, .., outro 차례로 전체 렌더 → WORK/parts
  finish WORK                     소리 잇기 + 2단계 인코딩(95MB 안쪽) → WORK/final.mp4, 챕터 시각 출력
  thumb WORK OUT.jpg '큰 글 HTML' '작은 배지' s1:초[:확대[:x이동[:y이동]]] ..   인물 칸 썸네일 1920x1080
  record 번호 이름 영상ID 이야기 ..   longform/story_collections.json 에 기록(다음 status 에서 빠짐)"""
import sys,os,re,glob,json,subprocess,shutil,importlib.util,time
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(os.path.dirname(HERE)); REC=os.environ.get('COLLECT_RECORD',ROOT+'/longform/story_collections.json')
BDS=os.environ.get('BDS_DIR') or os.path.join(os.path.dirname(ROOT),'beauty-daily-shorts'); PY=sys.executable
def records(): return json.load(open(REC,encoding='utf-8')) if os.path.exists(REC) and os.path.getsize(REC) else []
def video_id(name):
    """업로드 기록(claude-youtube 브랜치) → 없으면 log.md 의 같은 날짜 행"""
    r=subprocess.run(['git','-C',BDS,'show',f'origin/claude-youtube:out/{name}.publish.json'],capture_output=True,text=True)
    if r.returncode==0:
        d=json.loads(r.stdout); return d.get('video') if d.get('state')=='done' else None
    day=f'{name[:4]}-{name[4:6]}-{name[6:8]}'
    for l in open(ROOT+'/log.md',encoding='utf-8'):
        c=[x.strip() for x in l.strip().strip('|').split('|')]
        if c[0]==day and '시리즈 story ·' in l and re.fullmatch(r'[\w-]{11}',c[-1]): return c[-1]
def status(need=4):
    subprocess.run(['git','-C',BDS,'fetch','-q','--depth=1','origin','+refs/heads/claude-youtube:refs/remotes/origin/claude-youtube'],capture_output=True)
    rec=records(); used={s for r in rec for s in r['stories']}; new=[]; wait=[]
    for p in sorted(glob.glob(ROOT+'/20??-??/*_story_*_ep')):
        n=os.path.basename(p)[:-3]
        if n in used: continue
        v=video_id(n); y=p[:-3]+'_yt.json'; t=json.load(open(y,encoding='utf-8'))['title'] if os.path.exists(y) else ''
        (new if v else wait).append({'name':n,'video':v,'title':t,'voice':os.path.isdir(p+'/voice')})
    print(json.dumps({'next_no':max([r['no'] for r in rec],default=0)+1,'count':len(new),'need':int(need),'ready':len(new)>=int(need),'use':[x['name'] for x in new[:int(need)]],'new':new,'not_uploaded':wait},ensure_ascii=False,indent=1))
def init(work,*names):
    os.makedirs(work,exist_ok=True); assert not glob.glob(work+'/s[0-9]*'),'WORK 에 이미 s1.. 폴더가 있음'
    for i,n in enumerate(names,1):
        src=glob.glob(f'{ROOT}/20??-??/{n}_ep')[0]; d=f'{work}/s{i}'; shutil.copytree(src,d,ignore=shutil.ignore_patterns('__pycache__')); os.makedirs(d+'/voice',exist_ok=True)
        s=open(d+'/ep.py',encoding='utf-8').read()
        if 'VIEW=' not in s: open(d+'/ep.py','a',encoding='utf-8').write("\n# ---- 가로판 설정: 컷마다 화면에 담을 곳과 배경 넓히는 법 (WIDE.md) ----\nBGMODE={}\nVIEW={}\n")
        print(f's{i}',n,'음성 있음' if glob.glob(d+'/voice/*.wav') else '음성 새로 필요')
    last=[r for r in records() if os.path.isdir(f'{ROOT}/longform/{r["name"]}_src/host')]
    if last: shutil.copytree(f'{ROOT}/longform/{last[-1]["name"]}_src/host',work+'/host',ignore=shutil.ignore_patterns('__pycache__')); os.makedirs(work+'/host/voice',exist_ok=True); print('host 본보기:',last[-1]['name'],'(글·음성·그림을 이번 모음에 맞게 새로 쓸 것)')
def load(path,name):
    d=os.path.dirname(path); sys.path.insert(0,d)
    for k in ('lines','draw'): sys.modules.pop(k,None)
    s=importlib.util.spec_from_file_location(name,path); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.path.pop(0); return m
def dirs(work): return ['host']*os.path.isdir(work+'/host')+sorted((os.path.basename(p) for p in glob.glob(work+'/s[0-9]*')),key=lambda x:int(x[1:]))
def tts(work):
    jobs=[{}]; n=0
    for d in dirs(work):
        p=f'{work}/{d}/lines.py'; m=load(p if os.path.exists(p) else f'{work}/{d}/ep.py','l_'+d)
        for k,(r,x,*sp) in m.LINES.items():
            if os.path.exists(f'{work}/{d}/voice/{k}.wav'): continue
            v=m.VOICES[r]; assert 'Chirp3-HD' in v[0],f'{d} 의 {r} 목소리를 구글 Chirp3-HD 로 바꿀 것'
            if n+len(x)>2900: jobs.append({}); n=0
            jobs[-1][f'{d}_{k}']={'text':x,'voice':v[0],'speed':(sp or [v[1]])[0]}; n+=len(x)
    for i,j in enumerate(jobs):
        if not j: print('새로 만들 음성 없음'); continue
        f=f'{work}/tts_{i}.json'; json.dump({'lines':j},open(f,'w',encoding='utf-8'),ensure_ascii=False); print(len(j),'줄',sum(len(v['text']) for v in j.values()),'자',flush=True)
        subprocess.run([PY,'tools/tts_google.py',f,work+'/voice_all'],cwd=ROOT,check=True)
        for k in j: d,q=k.split('_',1); os.makedirs(f'{work}/{d}/voice',exist_ok=True); shutil.copy(f'{work}/voice_all/{k}.wav',f'{work}/{d}/voice/{q}.wav')
def caps(work,*ds):
    for d in ds or dirs(work):
        m=load(f'{work}/{d}/ep.py','c_'+d); print('==',d,'컷',m.CUTS)
        for s,e,h,k in m.CAPS: w=e-s; print(('! ' if w<.75 or w>5.6 else '  ')+f'{s:7.2f}-{e:7.2f} ({w:4.2f}) {h}')
def check(work,*ds):
    for d in ds or dirs(work):
        subprocess.run([PY,HERE+'/audio.py',f'{work}/{d}'],check=True); subprocess.run([PY,HERE+'/wide.py',f'{work}/{d}','rast'],check=True); subprocess.run([PY,HERE+'/wide.py',f'{work}/{d}','still','all'],check=True); print(f'{work}/{d}/st.jpg')
def render(work):
    from concurrent.futures import ThreadPoolExecutor
    r=lambda t:round(t*30); h=load(work+'/host/ep.py','r_host').SEG; ss=[d for d in dirs(work) if d!='host']; seg=[['intro','host',r(h['intro'][0]),r(h['intro'][1])]]
    for i,d in enumerate(ss,1): seg+=[[f'c{i}','host',r(h[f'c{i}'][0]),r(h[f'c{i}'][1])],[d,d,0,r(load(f'{work}/{d}/ep.py','r_'+d).CUTS[-1])]]
    seg.append(['outro','host',r(h['outro'][0]),r(h['outro'][1])]); json.dump(seg,open(work+'/seg.json','w')); shutil.rmtree(work+'/parts',ignore_errors=True); os.makedirs(work+'/parts'); jobs=[]
    for n,d,a,b in seg:
        x=a;j=0
        while x<b: y=min(b,x+500) if b-x>650 else b; jobs.append((d,x,y,f'{work}/parts/{n}_{j:02d}.mp4')); x=y;j+=1
    tot=sum(j[2]-j[1] for j in jobs); print(len(jobs),'조각',tot,'프레임',round(tot/30,1),'초',flush=True); t0=time.time(); done=[0]
    def one(j):
        q=subprocess.run([PY,HERE+'/wide.py',f'{work}/{j[0]}','part',str(j[1]),str(j[2]),j[3]],capture_output=True,text=True); done[0]+=j[2]-j[1]; print('FAIL '+q.stderr[-500:] if q.returncode else f'{done[0]}/{tot}',round(time.time()-t0),os.path.basename(j[3]),flush=True); return q.returncode==0
    with ThreadPoolExecutor(2) as p: ok=all(list(p.map(one,jobs)))
    print('ALLDONE' if ok else 'SOMEFAIL',flush=True); sys.exit(0 if ok else 1)
def finish(work):
    import numpy as np,soundfile as sf
    seg=json.load(open(work+'/seg.json')); mix={}; out=[]; t=0; marks=[]
    for n,d,a,b in seg:
        if d not in mix: mix[d],sr=sf.read(f'{work}/{d}/mix.wav'); assert sr==48000
        x=mix[d][a*1600:b*1600]; k=(b-a)*1600; x=np.vstack([x,np.zeros((k-len(x),2))]) if len(x)<k else x.copy(); f=1440; x[:f]*=np.linspace(0,1,f)[:,None]; x[-f:]*=np.linspace(1,0,f)[:,None]; out.append(x); marks.append((n,t)); t+=b-a
    sf.write(work+'/all.wav',np.vstack(out),48000); D=t/30; open(work+'/list.txt','w').write(''.join(f"file '{p}'\n" for n,*_ in seg for p in sorted(glob.glob(f'{work}/parts/{n}_*.mp4'))))
    v=int(min(4_000_000,95_000_000*8/D*.985-160_000)); print('길이',round(D,2),'초, 영상',v//1000,'kbps',flush=True)
    com=['-c:v','libx264','-profile:v','high','-level','4.1','-preset','slow','-tune','animation','-b:v',str(v),'-maxrate','6M','-bufsize','12M','-g','60','-bf','3','-r','30','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-passlogfile',work+'/x264']; src=['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',work+'/list.txt']
    subprocess.run(src+com+['-pass','1','-an','-f','null','/dev/null'],check=True); subprocess.run(src+['-i',work+'/all.wav','-map','0:v','-map','1:a']+com+['-pass','2','-c:a','aac','-b:a','160k','-ar','48000','-ac','2','-movflags','+faststart',work+'/final.mp4'],check=True)
    subprocess.run(['ffmpeg','-v','error','-i',work+'/final.mp4','-f','null','-'],check=True); q=subprocess.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',work+'/final.mp4'],capture_output=True,text=True).stdout.strip()
    size=os.path.getsize(work+'/final.mp4'); print('프레임',q,'/',t,'크기',size,'정상' if int(q)==t and size<99_000_000 else '확인 필요'); print('챕터(설명란용)'); [print(f'{int(m/30)//60:02d}:{int(m/30)%60:02d} {n}') for n,m in marks if n=='intro' or n=='outro' or n[0]=='c']
def frame(work,d,t,o):
    sys.argv=['wide.py',f'{work}/{d}']; s=importlib.util.spec_from_file_location('w',HERE+'/wide.py'); w=importlib.util.module_from_spec(s); s.loader.exec_module(w); import cv2; w.NOCAP=True; w.VIG[:]=255; cv2.imwrite(o,w.frame(int(float(t)*30)),[1,96])
def thumb(work,o,big,badge,*ps):
    import base64; from playwright.sync_api import sync_playwright
    n=len(ps); w=1920/n; sl=70; pan=''
    for i,q in enumerate(ps):
        d,t,z,dx,dy=(q.split(':')+['1.12','0','0'])[:5] if q.count(':')<4 else q.split(':'); f=f'{work}/th_{i}.jpg'; subprocess.run([PY,__file__,'frame',work,d,t,f],check=True); z,dx,dy=float(z),float(dx),float(dy); x0,x1=i*w,(i+1)*w
        poly=','.join(f'{x:.0f}px {y}px' for x,y in ((x0+(sl/2 if i else -10),0),(x1+(sl/2 if i<n-1 else 10),0),(x1-(sl/2 if i<n-1 else -10),1080),(x0-(sl/2 if i else 10),1080)))
        pan+=f'<div style="position:absolute;inset:0;clip-path:polygon({poly})"><img src="data:image/jpeg;base64,{base64.b64encode(open(f,"rb").read()).decode()}" style="position:absolute;width:{1920*z}px;left:{x0+w/2-960*z+dx}px;top:{dy}px"></div>'
    pan+=''.join(f'<div style="position:absolute;left:{i*w-7}px;top:-40px;width:14px;height:1160px;background:#fff6e2;transform:rotate(3.7deg)"></div>' for i in range(1,n))
    h=f'''<style>b{{color:#ffc94d;font-weight:900}}</style><body style="margin:0;width:1920px;height:1080px;overflow:hidden;background:#0a0f1c;position:relative">{pan}<div style="position:absolute;inset:0;background:linear-gradient(transparent 46%,rgba(5,8,16,.55) 62%,rgba(5,8,16,.95) 82%)"></div><div style="position:absolute;left:0;right:0;bottom:34px;text-align:center;font:900 250px/1.08 'Noto Sans CJK KR';letter-spacing:-12px;color:#fff;-webkit-text-stroke:34px #0a0c14;paint-order:stroke fill;white-space:nowrap">{big}</div><div style="position:absolute;left:44px;top:36px;background:#d0452f;color:#fff;font:900 74px/1 'Noto Sans CJK KR';padding:20px 34px 26px;border-radius:18px;letter-spacing:-2px">{badge}</div></body>'''
    with sync_playwright() as p: g=p.chromium.launch().new_page(viewport={'width':1920,'height':1080}); g.set_content(h); g.wait_for_timeout(300); g.screenshot(path=o,type='jpeg',quality=90)
    print(o,os.path.getsize(o))
def record(no,name,video,*stories):
    r=records(); assert name not in [x['name'] for x in r]; r.append({'no':int(no),'name':name,'video':video,'stories':list(stories)}); json.dump(r,open(REC,'w',encoding='utf-8'),ensure_ascii=False,indent=1); print('기록',no,name)
if __name__=='__main__':
    if len(sys.argv)<2 or sys.argv[1] not in ('status','init','tts','caps','check','render','finish','thumb','frame','record'): sys.exit(__doc__)
    a=[os.path.abspath(x) if i==0 and sys.argv[1] not in ('status','record') else x for i,x in enumerate(sys.argv[2:])]; globals()[sys.argv[1]](*a)
