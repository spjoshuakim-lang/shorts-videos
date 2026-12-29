"""감동 사연 모음 — 여는 화면, 사연 제목 화면, 끝 화면 (2026-12-29)"""
import sys,os,math,wave; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import importlib.util as _iu
_d=os.path.dirname(os.path.abspath(__file__))
def _m(n): s=_iu.spec_from_file_location('host_'+n,f'{_d}/{n}.py'); m=_iu.module_from_spec(s); s.loader.exec_module(m); return m
_l=_m('lines'); LINES,VOICES=_l.LINES,_l.VOICES; H=_m('draw')
def _len(k):
    w=wave.open(f'{_d}/voice/{k}.wav'); return w.getnframes()/w.getframerate()
LEN={k:_len(k) for k in LINES}
PLAN=[(['h1','h2','h3','h4'],1.0,.8,.75),(['h5'],.4,.9,0),(['h6'],1.3,1.7,0),(['t1'],.7,.9,0),(['t2'],.7,.9,0),(['t3'],.7,.9,0),(['t4'],.7,.9,0),(['o1','o2','o3'],1.0,6.0,.6)]
TXT={'h1':'저녁 7시마다 걸려 오는, <b>모르는 번호</b>','h2':'매일 <b>3분씩</b> 늦는, 막차','h3':'꼭 <b>500원</b>이 모자란, 손님','h4':'눈밭에 엎어 둔, <b>빨간 대야 네 개</b>',
'h5':['사람들은 몰랐습니다','그 안에, 어떤 <b>마음</b>이 들어 있었는지'],'h6':'오늘은, <b>네 개의 창문</b>을 열어 봅니다','o1':'불 켜진 창문마다, 저마다의 이야기가 있습니다','o2':['오늘, 당신의 창문에는','어떤 이야기가 켜져 있나요?','댓글로 들려주세요'],'o3':'구독하시면, 매일 새로운 이야기를 전해 드릴게요'}
SPLIT={'h5':[1.96],'o2':[2.34,4.42]}
CUTS=[0]; V={}; CAPS=[]
for ks,a,b,m in PLAN:
    t=CUTS[-1]+a
    for i,k in enumerate(ks):
        V[k]=round(t,2); D=LEN[k]; c=TXT.get(k,[]); c=[c] if isinstance(c,str) else c; sp=[0]+SPLIT.get(k,[])+[D+min(.45,(m if i<len(ks)-1 else b)-.1)]
        for j,h in enumerate(c): CAPS.append((V[k]+sp[j],V[k]+sp[j+1]-(.05 if j<len(c)-1 else 0),h,'n'))
        t+=D+(m if i<len(ks)-1 else b)
    CUTS.append(round(t,2))
FADES=(2,3); FADEIN=.9; FADEOUT=1.6
SEG={'intro':(0,CUTS[3]),'c1':(CUTS[3],CUTS[4]),'c2':(CUTS[4],CUTS[5]),'c3':(CUTS[5],CUTS[6]),'c4':(CUTS[6],CUTS[7]),'outro':(CUTS[7],CUTS[8])}
VIEW={c:(540,540,1.0) for c in range(1,9)}
L={'0_bg':H.facade()}
for n in range(1,5):
    x=H.WX[n-1]; L[f'0_d{n}']=H.window(n,x,H.WY,H.WW,H.WH,0); L[f'0_g{n}']=H.glow(x,H.WY,H.WW,H.WH); L[f'0_w{n}']=H.window(n,x,H.WY,H.WW,H.WH)
    L[f'c_w{n}']=H.window(n,760,150,620,718); L[f'c_g{n}']=H.glow(760,150,620,718)
L['0_t']=H.title('감동 사연 모음','네 개의 창문, 네 개의 마음')
L['0_e']=H.title('지금 뜨는 이야기','매일 새로운 이야기',y=440,s=128,sub=50)
for n,(a,b) in enumerate((('첫 번째 이야기',['저녁 7시의','전화']),('두 번째 이야기',['늘 3분 늦는','막차']),('세 번째 이야기',['편의점','1,800원']),('마지막 이야기',['빨간 대야','네 개'])),1): L[f'c_t{n}']=H.card(a,b)
LAYERS=L; BGMODE={k:'keep' for k in L}
def scene(E,c,t,l,u):
    import cv2
    im=E.new(); P=E.put; M=E.M; ez=E.ease; out=E.out
    def wins(m,on):
        P(im,'0_bg',m)
        for n in range(1,5):
            k=on(n); P(im,f'0_d{n}',m)
            if k>0: P(im,f'0_g{n}',m,min(k,1)*(.92+.08*math.sin(t*2.1+n))); P(im,f'0_w{n}',m,min(k,1))
    if c==1:
        m=M(1.0+.02*u,540,470); wins(m,lambda n:out((t-V[f'h{n}']+.25)/.45)); E.flakes(im,t,0,0,False); E.flakes(im,t,0,0,True)
    elif c==2: wins(M(1.02+.03*ez(u),540,470),lambda n:1); E.flakes(im,t,0,0,False); E.flakes(im,t,0,0,True)
    elif c==3:
        wins(M(1.05+.02*u,540,470),lambda n:1); im=cv2.GaussianBlur(im,(0,0),7); im=cv2.convertScaleAbs(im,alpha=1-.52*ez(l/.7)); E.flakes(im,t,0,0,False); E.flakes(im,t,0,0,True); k=out((l-.35)/.9); P(im,'0_t',M(.96+.04*k+.01*u,540,470,0,18*(1-k)),k)
    elif c<8:
        n=c-3; P(im,'0_bg',M(1.25+.03*u,540,560)); im=cv2.convertScaleAbs(cv2.GaussianBlur(im,(0,0),9),alpha=.72); m=M(1.0+.03*ez(u),1070,510); k=ez(l/.5)*ez((CUTS[c]-t)/.35)
        P(im,f'c_g{n}',m,.95); P(im,f'c_w{n}',m); E.flakes(im,t,0,0,False); E.flakes(im,t,0,0,True); q=out((l-.25)/.6); P(im,f'c_t{n}',M(1,540,540,-40*(1-q),0),q); im=cv2.convertScaleAbs(im,alpha=k)
    else:
        e=V['o3']+LEN['o3']+.4; wins(M(1.05-.05*ez(u),540,470),lambda n:1); k=ez((t-e)/.8)
        if k>0: im=cv2.addWeighted(im,1-k,cv2.convertScaleAbs(cv2.GaussianBlur(im,(0,0),7),alpha=.5),k,0)
        E.flakes(im,t,0,0,False); E.flakes(im,t,0,0,True)
        if k>0: q=out((t-e-.1)/.8); P(im,'0_e',M(.96+.04*q,540,470,0,16*(1-q)),q)
        im=cv2.convertScaleAbs(im,alpha=ez(l/.7))
    return E.grade(im,'neutral',False,t)
def sound(A):
    a,p=A.add,A.piano; C=CUTS; SR=A.SR; B_,F=A.bgm,A.fx; f=lambda m:440*2**((m-69)/12)
    def box(m,v=.2,d=2.8):
        x=np.arange(int(d*SR))/SR; return sum(g*np.sin(2*np.pi*f(m)*r*x)*np.exp(-x*q) for r,g,q in ((1,1,1.9),(2.005,.32,3.4),(3.01,.10,5),(5.42,.09,10)))*np.minimum(x/.004,1)*np.minimum((d-x)/.1,1)*v
    ch=[(38,(57,62,66)),(43,(59,62,67)),(35,(57,62,66)),(43,(59,62,66)),(40,(55,59,62)),(45,(57,61,64))]
    ml=[[(0,78),(2,81)],[(0,83),(2,81)],[(0,78),(2,74)],[(0,76),(1,78),(2,76)],[(0,71),(2,74)],[(0,73),(2,76)],[(0,81),(1,78),(2,74)],[(0,79),(2,83)]]
    def theme(t0,t1,full,B,j0=0):
        t=t0; j=j0
        while t<t1-.4:
            b,c=ch[j%6]; a(B_,p(b,3.6,.26*full),t); a(B_,p(c[0],3,.18*full),t+B); a(B_,p(c[1],3,.15*full),t+1.5*B); a(B_,p(c[2],3,.18*full),t+2*B); a(B_,A.pad((b+12,)+c,3*B+1.6,.013*full),t)
            for o,m in ml[j%8]: a(B_,box(m,.17),t+o*B)
            t+=3*B; j+=1
    # 여는 화면: 창문이 켜질 때마다 한 음씩
    a(B_,A.pad((50,57,62),C[1]+1.0,.02),0)
    for i,(m,b) in enumerate(((74,38),(78,43),(81,35),(86,45))):
        t=V[f'h{i+1}']-.25; a(B_,p(b,4.5,.34),t); a(B_,box(m,.26),t); a(B_,box(m-12,.10),t+.02); a(F,A.noise(.06,900,4000,60),t,.10)
        a(B_,p(b+12,3,.16),t+1.3); a(B_,p(b+19,3,.13),t+1.95)
    theme(C[1]+.1,C[2]-.1,.8,.72,2); q=C[2]+.3
    for i,m in enumerate((38,50,57,62,66,69,74,78,81)): a(B_,p(m,4.6,.3),q+i*.075); (a(B_,box(m+12,.08),q+.15+i*.075) if m>60 else None)
    theme(q+2.2,C[3]-.3,.7,.72)
    # 제목 화면
    for n in range(4):
        t=C[3+n]+.25; r=(0,2,-3,0)[n]
        for i,(m,v) in enumerate(((62,.26),(66,.24),(69,.24),(74,.3))): a(B_,p(m+r,3.6,v),t+i*.2); a(B_,box(m+r+12,.13),t+i*.2+.02)
        a(B_,p(38+r,4,.3),t); a(B_,A.pad((50+r,57+r,62+r),3.4,.022),t); a(B_,box(81+r,.12),t+2.0); a(B_,box(78+r,.10),t+2.6); a(F,A.chime(),t,.018)
    # 끝 화면
    e=C[8]-3.4; theme(C[7]+.3,e,1.0,.74)
    for i,m in enumerate((38,50,57,62,66,69,74)): a(B_,p(m,4.6,.32),e+i*.08)
    a(B_,box(86,.15),e+.65); a(B_,box(81,.11),e+1.35)
    for i in range(4): a(F,A.wind(C[3] if i==0 else 0.1),0,.12) if i==0 else None
    a(F,A.wind(C[8]-C[7]),C[7],.12)
    ev=[0]; vv=[1]
    for n in range(3,8): ev+=[C[n]-.45,C[n]-.03,C[n]+.12]; vv+=[1,0,1]
    A.bgm_env=(ev+[C[8]],vv+[1])
