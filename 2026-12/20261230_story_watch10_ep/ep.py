"""시계방에 딱 하나, 10분 틀린 시계 (2026-12-30)"""
import sys,os,math,wave; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lines import *
from draw import *
_d=os.path.dirname(os.path.abspath(__file__))
def _wav(k):
    w=wave.open(f'{_d}/voice/{k}.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768,w.getframerate()
# (컷별 대사, 앞 여백, 뒤 여백, 대사 사이)
PLAN=[(['n1'],.25,.45,[]),(['k1','n2','o1'],.2,.42,[.22,.25]),(['c1','o2','c2'],.25,.35,[.25,.28]),(['o3','n3'],.32,.42,[.45]),(['n4'],.3,.5,[]),(['n5','k2'],.35,.3,[.45]),(['k3'],.4,1.12,[]),
(['o4','n6','n6b','n7'],.12,.65,[.62,.42,.5]),(['s1','s2','o5'],.5,.3,[.28,.42]),(['s3'],.3,.9,[]),(['n8'],.3,.8,[]),(['n9'],.3,.55,[]),(['n10','k4','o6','k5'],.35,.4,[.32,.55,.42]),(['k6'],.4,3.7,[])]
TXT={'n1':['시계방에 딱 하나','<b>10분 틀린</b> 시계가<br>있었습니다'],'k1':['“아저씨! 이 시계,<br><b>10분</b> 빨라요!”'],
'n2':['동네 지각대장 꼬마가<br>알려 줘도','주인은<br><b>고치지 않았죠</b>'],'o1':['“그게 <b>맞는 거다</b>.”','“임자 있으니까,<br>손대지 마라.”'],
'c1':['“3년째 안 찾아가는 거,<br>그냥 저한테 파세요!”'],'o2':['“안 됩니다. 곧,<br><b>찾으러 올 거예요</b>.”'],'c2':['“찾는 날이,<br><b>3월 2일</b>?”','“벌써 <b>세 번</b>은<br>지났네!”'],
'o3':['“아직…<br><b>안 지났습니다</b>.”'],'n3':['시계방 주인이<br><b>날짜도 모른다고</b>','다들 웃었습니다'],'n4':['그래도 주인은<br>매일 아침','그 시계에<br><b>밥을 줬습니다</b>'],
'n5':['그리고 <b>3월 2일</b><br>입학식 아침','그 지각대장 꼬마가<br><b>교복</b>을 입고 들어왔습니다'],'k2':['“저… <b>누나가</b>, 여기<br>들렀다 가래요.”'],'k3':['“이거…<br><b>임자 있다면서요</b>.”'],
'o4':['“그래.”','“네가…<br><b>임자다</b>.”'],'n6':['접힌 꼬리표를 펴자','<b>세 글자</b>가<br>더 있었습니다'],'n6b':['<b>3년 뒤</b>, 3월 2일'],'n7':['안 찾아간 게 아니라','아직 <b>그날</b>이<br>안 온 거였습니다'],
's1':['“아저씨, 이거…<br><b>3년만</b> 맡아 주세요.”','“그때, 제 동생이<br>입학하거든요.”'],'s2':['“<b>10분만</b> 빠르게요.”','“걔가, 맨날<br>지각해서요.”'],'o5':['“고등학교 가면,<br><b>네가 찬다더니</b>.”'],
's3':['“저는 이제…”','“<b>지각할 일</b>이<br>없어서요.”'],'n8':['누나는 그날','학교 대신<br><b>공장</b>으로 떠났습니다'],'n9':['덕분에 동생은','3년 내내 <b>한 번도</b><br>지각하지 않았죠'],
'n10':['그리고 졸업한 봄','그 시계를 다시<br>맡기러 왔습니다'],'k4':['“아저씨, 이거…<br><b>하루만</b> 맡아 주세요.”','“내일, <b>누나가</b> 고등학교에<br>입학하거든요.”'],'o6':['“이번에도…<br><b>10분 빠르게</b> 두랴?”'],
'k5':['“아뇨.”','“이번엔, <b>제시간</b>에<br>맞춰 주세요.”'],'k6':['“우리 누나…”','“하나도,<br><b>안 늦었거든요</b>.”']}
SPLIT={'n1':[1.55],'n2':[2.12],'o1':[1.16],'c2':[1.82],'n3':[2.3],'n4':[2.18],'n5':[2.72],'o4':[.66],'n6':[1.9],'n7':[1.58],'s1':[3.06],'s2':[1.42],'s3':[1.18],'n8':[1.36],'n9':[1.34],'n10':[1.66],'k4':[2.84],'k5':[.86],'k6':[1.28]}
CUTS=[0]; V={}; CAPS=[]; SP={}; LEN={}
if all(os.path.exists(f'{_d}/voice/{k}.wav') for k in LINES):
    for ks,a,b,mm in PLAN:
        t=CUTS[-1]+a
        for i,k in enumerate(ks):
            x,sr=_wav(k); D=len(x)/sr; LEN[k]=D; V[k]=round(t,2); c=TXT[k]; sp=[0]+list(SPLIT.get(k,[])); assert len(sp)==len(c),k
            SP[k]=[round(V[k]+s,2) for s in sp]; m=mm[i] if i<len(ks)-1 else 0; sp.append(D+(min(m-.06,.24) if i<len(ks)-1 else min(b-.05,.45)))
            for j,h in enumerate(c):
                if h: CAPS.append((V[k]+sp[j],V[k]+sp[j+1]-(.05 if j<len(c)-1 else 0),h,'say' if LINES[k][0]!='narr' else 'n'))
            t+=D+(m if i<len(ks)-1 else b)
        CUTS.append(round(t,2))
TZ=V['k6']+LEN['k6']+.08 if V else 0   # 분침이 정각에 닿는 순간
FADES=(5,9,11,12,13)
L={}
def faces(p,f,x,y,s,st):
    for n,k in st.items(): L[f'{p}_{n}']=T(x,y,s,f(uid=f'{p}{n}',**k))
FD=lambda **k:kid(**k)
ST1=lambda **k:student(1,**k)
ST2=lambda **k:student(2,**k)
# 벽시계 추 (괘종시계 540,176 r88)
PX,PY=540,292
L['pdc']=T(PX,PY,1,pend(84,24,PC)); L['pdw']=T(PX,PY,1,pend(84,24,PW))
# 1 벽 가득한 시계 + 그 시계 하나
L['1_bg']=shop(PC,8,20); L['1_ds']=deskP(PC,1096)+cushion(PC); WX,WY,WS=540,846,.98
L['1_w']=T(WX,WY,WS,watch(8,30,L=330))+string(f'M640,1040 Q760,1090 812,1052',7)+T(838,1090,1.75,minitag(0,0,-8))
L['1_s']=T(WX,WY,WS,SECH); L['1_la']=T(540,356,1.0,timepill('8:20')); L['1_lb']=T(892,640,1.0,timepill('8:30','#c0392b'))
# 2 꼬마와 주인
L['2_bg']=L['1_bg']; L['2_fg']=counter2(PC)+T(560,1074,1,wstand(8,30,PC)); L['2_h']=T(440,985,.95,armR(YC[0],YC[1],CK,CS))
faces('2a',FD,270,660,.86,dict(o=dict(look=(6,4),turn=6,mouth='flat',brow=2),t=dict(look=(6,2),turn=6,mouth='shout',brow=-2),c=dict(eo=.1,turn=6),d=dict(look=(2,9),turn=3,mouth='sad',brow=-7,eo=.75)))
OW=dict(o=dict(eo=.62,look=(-7,9),turn=-6),c=dict(eo=.1,turn=-6),t=dict(eo=.66,look=(-9,3),turn=-6,mouth='talk'),u=dict(eo=.66,look=(-9,3),turn=-6))
faces('2b',owner,800,590,.92,OW)
# 3 손님 / 꼬리표
L['3_bg']=shop(PC,2,5); L['3_fg']=counter2(PC)+T(560,1074,1,wstand(2,15,PC))
faces('3a',shopper,280,630,.92,dict(o=dict(look=(6,2),turn=5,mouth='flat'),t=dict(look=(6,2),turn=5,mouth='talk',brow=3),c=dict(eo=.1,turn=5)))
def tagbg(P,h,m): return G(shop(P,h,m)+T(540,150,1.25,watch(h,m+10,L=520)),'b10')+string('M560,300 Q610,390 540,474',9)
L['3t_bg']=tagbg(PC,2,5); L['3t_t']=tagtop()+tagbot()+crease(); L['3t_h']=T(778,968,.95,pincer(LA[0],LA[1],'#dcc9b0','#f3c8ab','#cf9576'))
# 4 주인과 일력
L['4_bg']=G(shop(PC,2,5),'b10')+T(880,440,.95,ilr(PC,'2월','24','화요일')); L['4_p']=crowd2()
faces('4',owner,410,610,1.12,dict(o=dict(eo=.6,look=(0,3)),c=dict(eo=.1),t=dict(eo=.62,look=(0,3),mouth='talk'),d=dict(eo=.46,look=(3,9),mouth='flat')))
# 5 매일 아침 밥 주기
for i in range(3): L[f'5_b{i}']=winbg(i)
L['5_w']=T(470,720,1.0,cradleB()+watch(7,50,L=420)+cradleF()); L['5_s']=T(470,720,1.0,SECH); L['5_h']=T(732,720,1.0,pinch())
# 6 일력 → 문
L['6c_bg']=G(shopwall(PC,1150),'b4')+T(540,640,2.3,ilr(PC,'3월','2','화요일')); L['6c_p']=T(540,640,2.3,ilpage('3월','1','월요일',1,''))
L['6_bg']=doorbg(PC); L['6_bl']=T(700,62,1.15,bell())
faces('6',ST1,540,650,1.12,dict(o=dict(eo=.9,look=(0,2),mouth='flat',brow=-3),c=dict(eo=.1),t=dict(eo=.9,look=(0,2),mouth='talk',brow=-4),s=dict(eo=.85,look=(0,1),mouth='smile',brow=-2)))
# 7 내미는 시계
L['7_bg']=G(doorbg(PC),'b10'); L['7_w']=T(800,520,1.0,dangleT(8,20))
faces('7',ST1,390,640,1.1,dict(o=dict(eo=1.0,look=(8,6),turn=6,mouth='flat',brow=-5),c=dict(eo=.1,turn=6),t=dict(eo=.95,look=(8,6),turn=6,mouth='talk',brow=-6)))
# 8 네가 임자다 / 꼬리표를 펴다
L['8_bg']=G(shop(PW,8,10),'b10')
faces('8',owner,540,640,1.2,dict(o=dict(eo=.55,look=(-2,3),mouth='smile'),c=dict(eo=.1,mouth='smile'),t=dict(eo=.6,look=(-2,3),mouth='talk')))
L['8t_bg']=tagbg(PW,8,10); L['8t_t']=tagtop(); L['8t_m']=tagmid(); L['8t_b']=tagbot(); L['8t_c']=crease(); L['8t_h']=T(730,972,1.0,pincer(OG,OD,'#30373f',SK,SKS,'#f1cfae'))
L['8t_sd']=rc(540-TW,TY0+TH1,TW*2,TH2,'#4a3614')
# 9 3년 전
L['9_bg']=shop(PW,6,40); L['9_fg']=counter2(PW)+T(96,1080,.82,bundle())+T(560,1074,1,wstand(6,40,PW,0)); L['9_h']=T(440,1040,.95,armR(SC[0],SC[1],CK,CS,0))
faces('9a',sis,290,650,.9,dict(o=dict(eo=.85,look=(6,2),turn=5,mouth='flat',brow=-4),t=dict(eo=.85,look=(6,2),turn=5,mouth='talk',brow=-4),c=dict(eo=.1,turn=5,mouth='smile'),s=dict(eo=.8,look=(6,3),turn=5,mouth='smile')))
faces('9b',owner,800,590,.92,OW)
L['9_fr']='<radialGradient id="fr" gradientUnits="userSpaceOnUse" cx="540" cy="720" r="1080"><stop offset=".52" stop-color="#fff3d8" stop-opacity="0"/><stop offset="1" stop-color="#fff3d8" stop-opacity=".92"/></radialGradient><rect x="-700" y="-240" width="2500" height="2500" fill="url(#fr)"/>'
# 10 누나
L['10_bg']=G(shop(PW,6,40),'b10')
faces('10',sis,540,640,1.25,dict(o=dict(eo=.72,look=(3,5),mouth='flat',wet=1,brow=-8),t=dict(eo=.72,look=(3,5),mouth='talk',wet=1,brow=-8),c=dict(eo=.1,mouth='smile',brow=-8),s=dict(eo=.56,look=(0,4),mouth='smile',wet=1,brow=-9)))
# 11 떠나는 버스
L['11_bg']=dawn(); L['11_b']=T(690,1010,.98,busrear()); L['11_k']=T(250,1240,.98,kidback())
# 12 학교 앞
L['12_bg']=school(8,20); L['12_w']=T(480,960,1,wrist(8,30))
# 13 다시 온 동생
L['13_bg']=shop(PW,6,0); L['13_fg']=counter2(PW)+T(560,1074,1,wstand(6,10,PW,0)); L['13_h']=T(440,1040,.95,armR(UC[0],UC[1],CK,CS,0))
faces('13a',ST2,290,570,.98,dict(o=dict(eo=.85,look=(7,3),turn=6,mouth='smile'),c=dict(eo=.1,turn=6,mouth='smile'),t=dict(eo=.9,look=(7,3),turn=6,mouth='talk')))
faces('13b',owner,800,590,.92,dict(o=dict(eo=.62,look=(-8,2),turn=-6,mouth='smile'),c=dict(eo=.1,turn=-6,mouth='smile'),t=dict(eo=.66,look=(-9,3),turn=-6,mouth='talk')))
L['13_bl']=G(shop(PW,6,0),'b10')
faces('13c',owner,540,640,1.2,dict(o=dict(eo=.62,look=(-6,4),mouth='flat'),c=dict(eo=.1),t=dict(eo=.66,look=(-6,4),mouth='talk')))
faces('13d',ST2,540,620,1.2,dict(o=dict(eo=.85,look=(4,2),mouth='smile',brow=-7,wet=1),c=dict(eo=.1,mouth='smile',brow=-7),t=dict(eo=.9,look=(4,2),mouth='talk',brow=-7,wet=1)))
# 14 제시간 / 야간 학교 앞의 누나
WQ=(480,800)
L['14_bg']=G(shop(PW,6,0),'b10')+G(deskP(PW,1090),'b4')+T(806,250,1,wc(0,0,134,6,0,'round',PW,0)); L['14_w']=T(*WQ,1.05,strap(1,1,420)+case(0)+dial())
L['14_hh']=T(*WQ,1.05,HH); L['14_mh']=T(*WQ,1.05,MH); L['14_gl']=T(*WQ,1.05,'<circle r="13" fill="#26313f"/><circle r="5" fill="#d9dde0"/>'+GLASS); L['14_h']=T(WQ[0]+276,WQ[1],1.05,pinch())
L['14n_bg']=nightgate()
for n,k in dict(o=dict(eo=.5,look=(0,10),mouth='smile',wet=1),c=dict(eo=.1,mouth='smile'),u=dict(eo=.8,look=(0,0),mouth='smile',wet=1)).items(): L['14n_'+n]=T(540,680,.94,sisuni(uid='n'+n,**k)+lookwatch())
LAYERS=L
def MR(m,px,py,deg): # m 뒤에 (px,py) 중심 시계 방향 회전을 더함
    r=math.radians(deg); c,s=math.cos(r),math.sin(r); x,y=px+80,py+140; R=np.array([[c,-s,x-c*x+s*y],[s,c,y-s*x-c*y],[0,0,1]]); return (np.vstack([m,[0,0,1]])@R)[:2]
def SY(m,y0,k): y=y0+140; return (np.vstack([m,[0,0,1]])@np.array([[1,0,0],[0,k,y*(1-k)],[0,0,1]]))[:2]
def hl(E,im,m,x0,y0,x1,y1,w,k,col=(.36,.84,1.0)):
    import cv2
    pt=lambda x,y:m[:,:2]@np.array([x+80,y+140])+m[:,2]; a=pt(x0,y0); b=pt(x0+(x1-x0)*k,y0+(y1-y0)*k); q=np.zeros(im.shape[:2],np.uint8); sc=np.hypot(m[0,0],m[0,1])
    cv2.line(q,(int(a[0]),int(a[1])),(int(b[0]),int(b[1])),255,int(w*sc),cv2.LINE_AA); x,y,ww,hh=cv2.boundingRect(q); s=np.s_[y:y+hh,x:x+ww]; al=q[s][...,None]/255.; im[s]=(im[s]*(1-al*(1-np.array(col)))).astype(np.uint8)
RN=np.random.default_rng(8).uniform(size=(46,5))
def petals(im,t):
    import cv2
    for x,y,s,p,q in RN:
        X=(x*1300-t*(26+40*s)+40*math.sin(t*1.2+p*6))%1240-80; Y=(y*2100+t*(70+90*s))%2000-60; r=5+7*s; cv2.ellipse(im,(int(X*8),int(Y*8)),(int(r*8),int(r*5)),t*60*(q-.5)+p*360,0,360,(214,196,250),-1,cv2.LINE_AA,3)
def scene(E,c,t,l,u):
    import cv2
    im=E.new(); P=E.put; M=E.M; br=math.sin(t*1.9)*2.2; ez=E.ease; out=E.out; pop=lambda x:0 if x<=0 else 1 if x>=1 else 1+2.0*(x-1)**3+1.0*(x-1)**2
    S0=CUTS[7]-.5; tk=min(t,S0) if t<CUTS[7] else t   # 무음 동안 시계가 멈춤
    sw=11*math.sin(tk*math.pi); sec=int(tk)*6+(6*out((tk%1)/.12) if tk%1<.12 else 6)
    def face(p,k,m,bl=(),o='o',tkk='t'): P(im,f'{p}_'+('c' if E.blink(l,bl) else tkk if k and E.talking(k,t) else o),m)
    def bg(n,m,pn): P(im,n,m); P(im,pn,MR(m,PX,PY,sw))
    if c==1:
        a=SP['n1'][1]; k=ez((l-.9)/1.3); z=1.06+.06*u+.05*k; m=M(z,540,560,0,40-60*k); bg('1_bg',M(1.0+.03*u,540,300,0,30-40*k),'pdc')
        if k>0: im[:]=cv2.GaussianBlur(im,(0,0),.4+1.5*k)
        P(im,'1_ds',m); P(im,'1_w',m); P(im,'1_s',MR(m,WX,WY,sec+168))
        for n,(x,y),d in(('1_la',(540,356),.0),('1_lb',(892,640),.62)):
            q=(t-a-d)/.3
            if q>0: P(im,n,M(z*(.5+.5*pop(q)) if n=='1_lb' else (1+.03*u)*(.5+.5*pop(q)),x,y,0,(30-40*k)*(n=='1_la')+(-20)*(n=='1_lb')),min(1,q*2.5))
        g='cold'
    elif c==2:
        z=1.0+.05*u+.05*ez((t-V['o1']+.2)/1.0); vx,vy=540,820; m=M(z,vx,vy); bg('2_bg',M(1.0+.03*u,vx,vy),'pdc'); w=t>SP['o1'][1]; j=4*math.sin(t*40)*(E.talking('k1',t))
        face('2b','o1',M(z,vx,vy,0,-br),(1.9,4.3,6.2,9.2),'u' if t>V['o1']-.3 or t<V['k1']+.9 else 'o'); face('2a','k1',M(z,vx,vy,0,br+j*.6),(3.2,5.6,7.4),'d' if w else 'o'); P(im,'2_fg',m)
        h=out((l-.1)/.35)-ez((t-SP['o1'][1]-.25)/.45); P(im,'2_h',M(z,vx,vy,-300*(1-h)+j,40*(1-h)+br)); g='cold'
    elif c==3:
        q=V['c2']-.16
        if t<q:
            z=1.0+.06*l/6; vx,vy=540,820; m=M(z,vx,vy); bg('3_bg',M(1.0+.03*u,vx,vy),'pdc'); face('3a','c1',M(z,vx,vy,0,br+(3*math.sin(t*22) if E.talking('c1',t) else 0)),(1.7,4.4),'o'); face('2b','o2',M(z,vx,vy,0,-br),(1.2,3.1,5.0),'u'); P(im,'3_fg',m)
        else:
            w=t-q; z=1.02+.07*ez(w/3.6); m=M(z,540,760); P(im,'3t_bg',M(1.0+.03*w/3.6,540,400)); P(im,'3t_t',MR(m,540,470,1.2*math.sin(t*1.5))); e=out(w/.4); P(im,'3t_h',MR(M(z,540,760,60*(1-e),240*(1-e)),540,470,1.2*math.sin(t*1.5)))
            k=ez((t-V['c2']-.75)/.45); 
            if k>0: 
                hl(E,im,MR(m,540,470,1.2*math.sin(t*1.5)),318,804,762,804,140,k,(.62,.90,1.0)); P(im,'3t_h',MR(m,540,470,1.2*math.sin(t*1.5)))
        g='cold'
    elif c==4:
        z=1.0+.06*ez(u); m=M(z,560,620); P(im,'4_bg',M(1.0+.035*ez(u),620,520)); face('4','o3',M(z,560,620,0,br),(1.5,4.6),'d' if t>SP['n3'][1]-.1 else 'o'); k=out((t-V['n3']+.1)/.7)
        if k>0: P(im,'4_p',M(1.0+.03*u,540,1100,0,360*(1-k)+(7*abs(math.sin(t*9)) if t>SP['n3'][1]-.2 else 0)))
        g='cold'
    elif c==5:
        D=CUTS[5]-CUTS[4]; w=D/3; i=min(int(l/w),2); z=1.0+.045*u; m=M(z,480,720); P(im,f'5_b{i}',M(1.02+.02*u,540,500)); q=(l-i*w)/.32
        if i>0 and q<1: b=E.new(); P(b,f'5_b{i-1}',M(1.02+.02*u,540,500)); im[:]=cv2.addWeighted(im,ez(q),b,1-ez(q),0)
        r=6.5*math.sin(l*11); P(im,'5_w',M(z,480,720,0,br)); P(im,'5_s',MR(M(z,480,720,0,br),470,720,sec)); P(im,'5_h',MR(M(z,480,720,0,br+2.5*math.sin(l*11)),732,720,r)); g='cold' if i<2 else 'neutral'
    elif c==6:
        q=SP['n5'][1]-.12
        if t<q:
            z=1.0+.05*l/3; m=M(z,540,640); P(im,'6c_bg',m); k=(l-.42)/.6
            if k<1:
                kk=max(k,0)**1.6; a=1 if k<.45 else max(0,1-(k-.45)/.5); mm=MR(M(z,540,640,240*kk,-520*kk),320,340,34*kk); P(im,'6c_p',mm,a)
        else:
            w=t-q; e=out(w/.7); z=.93+.07*e+.05*ez(w/7); m=M(z,540,760,0,90*(1-e)); P(im,'6_bg',M(1.0+.04*ez(w/7),540,640)); d=16*math.exp(-w*1.1)*math.sin(w*13); P(im,'6_bl',MR(M(1.0+.04*ez(w/7),540,640),700,10,d))
            face('6','k2',M(z,540,760,0,90*(1-e)+br+7*abs(math.sin(w*6.0))*(w<.9)),(1.4,4.0,6.0))
        g='neutral'
    elif c==7:
        fz=t>S0; e=out((l-.05)/.55); z=1.0+.06*ez(l/3.2); m=M(z,560,700); P(im,'7_bg',M(1.0+.03*ez(l/3.2),540,600)); tt=min(t,S0); br2=math.sin(tt*1.9)*2.2; ps=2.6*math.sin((tt-CUTS[6])*2.6)*math.exp(-(tt-CUTS[6])*.35)
        P(im,'7_'+('c' if E.blink(l,(1.1,)) else 't' if E.talking('k3',t) else 'o'),M(z,560,700,0,br2)); P(im,'7_w',MR(M(z,560,700,420*(1-e),-30*(1-e)),800,520,ps-9*(1-e))); g='neutral'
    elif c==8:
        q=V['n6']-.35
        if t<q: z=1.02+.05*ez(l/2.6); P(im,'8_bg',M(1.0+.03*u,540,640)); face('8','o4',M(z,540,700,0,br),(1.75,)); E.dust(im,t)
        else:
            w=t-q; a=SP['n6'][0]+.55; k=ez((t-a)/1.05); z=1.03-.03*k+.05*ez((t-V['n6b'])/6); m=M(z,540,760,0,30-60*k); P(im,'8t_bg',M(1.0+.02*w/10,540,400)); rr=.8*math.sin(t*1.4); mr=MR(m,540,470,rr); hd=MR(M(z,540,760,40*(1-out(w/.45)),30-60*k+260*(1-out(w/.45))+z*TH2*k),540,470,rr)
            P(im,'8t_t',mr)
            if k>0: ms=SY(mr,TY0+TH1,max(k,.004)); P(im,'8t_m',ms); (P(im,'8t_sd',ms,.62*(1-k)) if k<1 else None)
            mb=MR(M(z,540,760,0,30-60*k+z*TH2*k),540,470,rr); P(im,'8t_b',mb); 
            if k<.5: P(im,'8t_c',mb,1-2*k)
            h=ez((t-V['n6b']+.05)/.6)
            if h>0: hl(E,im,mr,322,TY0+TH1+112,758,TY0+TH1+112,146,h)
            x=ez((t-V['n6b']-.9)/.7); hd=MR(M(z,540,760,40*(1-out(w/.45))+120*x,30-60*k+260*(1-out(w/.45))+z*TH2*k+1050*x),540,470,rr); P(im,'8t_h',hd); E.dust(im,t)
        g='warm'
    elif c==9:
        z=1.0+.04*u+.05*ez((t-V['o5']+.2)/1.0); vx,vy=540,820; m=M(z,vx,vy); bg('9_bg',M(1.0+.03*u,vx,vy),'pdw'); k='s1' if t<V['s2']-.1 else 's2'
        face('9b','o5',M(z,vx,vy,0,-br),(1.6,4.9,8.6,11.0),'u' if t>V['s2'] else 'o'); face('9a',k,M(z,vx,vy,0,br),(2.7,6.0,9.6),'s' if V['s2']-.1<t<V['o5']+1.2 else 'o'); P(im,'9_fg',m); P(im,'9_h',M(z,vx,vy,0,br*.4)); P(im,'9_fr',M(1.0),.62); E.dust(im,t); g='warm'
    elif c==10:
        z=1.0+.07*ez(u); P(im,'10_bg',M(1.0+.03*u,540,640)); e=V['s3']+LEN['s3']; face('10','s3',M(z,540,700,0,br),(.95,e-CUTS[9]+.55),'s' if t>e-.12 else 'o'); P(im,'9_fr',M(1.0),.62); E.dust(im,t); g='warm'
    elif c==11:
        q=l/(CUTS[11]-CUTS[10]); z=1.0+.04*ez(u); m=M(z,540,900); P(im,'11_bg',m); s=1.10-.42*ez(q)*1.0; j=1.6*math.sin(t*31)*(1-q*.6); mb=M(z*s,690,1010,(540-690)*.55*(1-s/1.10)*1.0,-96*(1-s/1.10)*2.0+j); P(im,'11_b',mb)
        P(im,'11_k',MR(M(z,540,900,0,-5*abs(math.sin(l*4.2))),250,1240,1.6*math.sin(l*4.2))); E.flakes(im,t,0,1,False); E.flakes(im,t,0,1,True); g='warm'
    elif c==12:
        e=out((l-.1)/.7); z=1.0+.055*ez(u); m=M(z,540,640); P(im,'12_bg',m); petals(im,t); P(im,'12_w',MR(M(z,540,800,-520*(1-e),260*(1-e)+br*1.5),0,960,-6*(1-e))); g='warm'
    elif c==13:
        a=V['o6']-.32; b=V['k5']-.22
        if t<a:
            w=l/11; z=1.0+.05*w; vx,vy=540,820; m=M(z,vx,vy); bg('13_bg',M(1.0+.03*w,vx,vy),'pdw'); face('13b',None,M(z,vx,vy,0,-br),(1.9,5.2,8.0)); face('13a','k4',M(z,vx,vy,0,br),(2.9,6.8,9.5)); P(im,'13_fg',m); h=out((l-.25)/.6); P(im,'13_h',M(z,vx,vy,-260*(1-h),30*(1-h)+br*.4))
        elif t<b: z=1.0+.05*ez((t-a)/3); P(im,'13_bl',M(1.02,540,640)); face('13c','o6',M(z,540,700,0,br),(CUTS[12]*0+a-CUTS[12]+1.0,))
        else: z=1.0+.06*ez((t-b)/4); P(im,'13_bl',M(1.05,440,640)); face('13d','k5',M(z,540,700,0,br),(b-CUTS[12]+1.35,))
        E.dust(im,t); g='warm'
    else:
        q=TZ+.62
        def setw(im):
            z=1.0+.05*ez(l/4); m=M(z,540,760); P(im,'14_bg',M(1.0+.02*l/4,540,600)); k=ez((t-V['k6']-.85)/(TZ-V['k6']-.85)); mn=60*(1-k); P(im,'14_w',m); P(im,'14_hh',MR(m,*WQ,180+mn/6*.5)); P(im,'14_mh',MR(m,*WQ,mn)); P(im,'14_gl',m)
            r=(9*math.sin(l*9) if 0<k<1 else 0); P(im,'14_h',MR(M(z,540,760,150*ez((t-TZ-.02)/.5),(2*math.sin(l*9) if 0<k<1 else 0)+60*ez((t-TZ-.02)/.5)),WQ[0]+276,WQ[1],r)); E.dust(im,t)
        def night(im):
            w=t-q; z=1.0+.05*ez(w/4); P(im,'14n_bg',M(1.0+.03*ez(w/4),540,500)); n='c' if E.blink(w,(1.25,)) else 'o' if w<1.3 else 'u'; P(im,'14n_'+n,M(z,540,760,0,br)); E.dust(im,t)
        if t<q: setw(im)
        else:
            k=(t-q)/.6; night(im)
            if k<1: b=E.new(); setw(b); im[:]=cv2.addWeighted(im,ez(k),b,1-ez(k),0)
        g='warm'
    return E.grade(im,g,False,t)
def sound(A):
    from scipy.signal import lfilter
    a,p=A.add,A.piano; C=CUTS; SR=A.SR; B_,F=A.bgm,A.fx; rng=np.random.default_rng(31); f=lambda m:440*2**((m-69)/12); memo={}; s=C[7]
    def lp(x,k): return lfilter([1-k],[1,-k],x)
    def gtr(m,d=3.0,v=.3,soft=.55): # 뜯는 기타 (카플러스-스트롱)
        key=(m,d,soft)
        if key not in memo:
            N=max(2,int(round(SR/f(m)-.5))); n=int(d*SR*1.03)+N; x=np.zeros(n); e=lp(rng.uniform(-1,1,N),soft); q=int(N*.18); e=e-.55*np.roll(e,q); x[:N]=e-e.mean(); g=.9965 if m<52 else .9945 if m<64 else .992
            den=np.zeros(N+2); den[0]=1; den[N]=-g*.5; den[N+1]=-g*.5; y=lfilter([1.0],den,x); r=f(m)*(N+.5)/SR; t=np.arange(int(d*SR))*r; y=np.interp(t,np.arange(len(y)),y); y=y/(np.abs(y).max()+1e-9); y+=.35*lp(y,.9); tt=np.arange(len(y))/SR; memo[key]=y*np.minimum(tt/.002,1)*np.minimum((d-tt)/.25,1)*.42
        return memo[key]*v
    def pizz(m,v=.3): y=gtr(m,1.2,1.0,.78); return y*np.exp(-np.arange(len(y))/SR*7)*v*1.7
    def box(m,v=.2,d=2.8): # 오르골
        key=('b',m,d)
        if key not in memo: x=np.arange(int(d*SR))/SR; memo[key]=(sum(g*np.sin(2*np.pi*f(m)*r*x+i)*np.exp(-x*q) for i,(r,g,q) in enumerate(((1,1.0,1.9),(2.0,.12,3.4),(3.93,.20,7),(6.72,.07,13),(9.8,.03,21))))+A.noise(d,2500,9000,240)[:len(x)]*.10)*np.minimum(x/.002,1)*np.minimum((d-x)/.2,1)
        return memo[key]*v
    def bow(ms,d,g,at=.9): # 느린 현
        t=np.arange(int(d*SR))/SR; o=0
        for m in ms:
            for dt in(-.05,.04):
                vib=.0035*np.sin(2*np.pi*4.8*t+rng.random()*6)*np.minimum(t/1.2,1); ph=2*np.pi*f(m+dt)*np.cumsum(1+vib)/SR
                for k in(1,2,3,4,5): o=o+np.sin(k*ph+rng.random()*6)/k**1.9
        return o*g*np.minimum(t/at,1)*np.minimum((d-t)/1.0,1)
    H=lambda q=.006:rng.uniform(-q,q)
    pn=lambda m,v,d=3.5:p(m,d,v)
    def mel(fn,t0,ns,v,**k): [a(B_,fn(m,v*rng.uniform(.88,1.0),**k),max(t0+o+H(),0)) for o,m in ns]
    # 박자 = 초침. 1초에 한 박, 마디는 모두 정수 초에서 시작
    # 1) 차가운 앞부분 (가단조): 오르골과 낮은 피아노
    Am=(45,(57,60,64)); Fm=(41,(57,60,65)); Dm=(38,(57,62,65)); E7=(40,(56,62,64)); Cc=(48,(55,60,64)); Gg=(43,(55,59,62)); Em=(40,(55,59,64)); Fj=(41,(57,60,64)); Gb=(47,(55,59,62))
    def bed(t0,ch,v=.26,off=.5,d=4,low=1):
        if low: a(B_,p(ch[0],4.2,v*1.15),t0)
        for i in range(d*2):
            if i%4!=0: a(B_,p(ch[1][(i-1)%3],2.4,v*(.55 if i%2 else .70)),t0+i*off+H())
    for i,ch in enumerate((Am,Fm,Dm,E7)): bed(i*4,ch,.24)
    for i,b in enumerate(([(0,76),(1,72),(1.5,71),(2,69),(3,64)],[(0,77),(1,72),(2,69),(2.5,72),(3,77)],[(0,74),(.5,77),(1,81),(2,77),(3,74)],[(0,76),(1,74),(2,71),(3,68)])): mel(box,i*4,b,.24)
    # 2) 손님: 장난스러운 피치카토. '아직... 안 지났습니다' 에서 비워 둠
    q0=int(round(C[3]))
    for i,ch in enumerate((Am,Dm)):
        t0=16+i*4
        for o,m in((0,ch[0]),(1,ch[1][0]),(1.5,ch[1][1]),(2,ch[0]+7 if ch is Am else ch[0]+12),(3,ch[1][2]),(3.5,ch[1][1])): a(B_,pizz(m,.42),t0+o+H()); a(B_,pizz(m+12,.12),t0+o+H())
        mel(box,t0,[(.5,76),(2.5,72),(3,76)] if i==0 else [(.5,77),(2.5,74),(3,69)],.15)
    a(B_,p(41,5,.30),q0); a(B_,p(57,4,.18),q0+.5); a(B_,p(64,4,.18),q0+1)
    for i,(o,m) in enumerate(((3,40),(4,56),(4.5,59),(5,62),(6,52))): a(B_,pizz(m,.36),q0+o)
    # 3) 매일 아침: 밥 주는 소리에 맞춘 기타
    w0=int(round(C[4]))
    for i,ch in enumerate((Fj,Gg)):
        t0=w0+i*2+(i>0)*.0
        for j,k in enumerate((0,1,2,1)): a(B_,gtr(ch[1][k],2.6,.30),t0+j*.5+H()); a(B_,gtr(ch[1][k]+12,2.0,.09),t0+j*.5+.25+H())
        a(B_,gtr(ch[0],3.4,.36,.7),t0)
    mel(box,w0,[(0,81),(1,84),(2,83),(3,79),(3.5,83)],.20)
    # 4) 3월 2일 아침: 맑은 피아노 → 잦아듦
    m0=w0+4
    for i,ch in enumerate((Cc,Gb,Am,Fj)): 
        t0=m0+i*3
        a(B_,p(ch[0],4,.24),t0); [a(B_,p(ch[1][k%3]+(12 if k==3 else 0),3,.17),t0+.5+k*.5+H()) for k in range(4)]
    mel(pn,m0,[(0,79),(1,76),(2,72),(3,74),(4,79),(6,76),(7,72),(8,71),(9,69)],.22,d=3.4)
    a(B_,bow((57,60,64),max(s-1.0-(m0+8),2),.008),m0+8)
    # 5) 네가 임자다 (무음 뒤, 다장조)
    g0=int(s)+1; u=V['n6b']
    for i,m in enumerate((41,53,57,60,64,69)): a(B_,p(m,4.6,.32),g0+i*.05)
    a(B_,bow((53,57,60,64),g0+4.4-s,.012,1.4),s+.05)
    ua=SP['n6'][0]+.55
    for i,m in enumerate((67,71,74,79,83,86)): a(B_,box(m,.13),ua+i*.17)
    a(B_,p(43,4,.24),ua); a(B_,p(59,3.4,.18),ua+.35); a(B_,p(62,3.4,.18),ua+.7)
    for i,m in enumerate((36,48,55,60,64,72,76)): a(B_,p(m,4.8,.34),u+i*.045)
    a(B_,box(84,.26),u+.02); a(B_,box(91,.14),u+.55); a(B_,box(88,.16),u+1.24); a(B_,bow((55,60,64,72),C[8]-u+.8,.013,.6),u-.05)
    v0=int(round(V['n7'])); 
    for i,ch in enumerate((Am,Fj)): a(B_,p(ch[0],4,.26),v0+i*2); [a(B_,p(ch[1][k],3,.18),v0+i*2+.5+k*.5+H()) for k in range(3)]
    mel(pn,v0,[(0,76),(1,79),(2,84),(3,81)],.26,d=3.6)
    # 6) 3년 전: 오르골 자장가 (3박)
    r0=int(round(C[8])); n6=int((V['s3']-r0)//3)
    LU=[(Cc,[(0,79),(1,84),(1.5,83),(2,79)]),(Am,[(0,81),(1,76),(2,72)]),(Fj,[(0,77),(1,81),(1.5,84),(2,81)]),(Gg,[(0,83),(1,79),(2,74)]),(Em,[(0,79),(1,76),(2,71)])]
    for i in range(n6):
        ch,b=LU[i%5]; t0=r0+i*3; mel(box,t0,b,.25); a(B_,gtr(ch[0],3.4,.26,.75),t0); a(B_,gtr(ch[1][1],2.6,.15),t0+1); a(B_,gtr(ch[1][2],2.6,.15),t0+2)
        a(B_,bow(ch[1],4.0,.0055),t0)
    e3=V['s3']
    for i,m in enumerate((38,57,60,65,69)): a(B_,p(m,5.0,.26),e3+.05+i*.06)
    a(B_,box(81,.16),e3+1.1); a(B_,box(77,.13),e3+LEN['s3']+.05); a(B_,box(76,.12),e3+LEN['s3']+.6)
    # 7) 버스: 현이 차오름
    b0=C[10]; e7=C[11]; h7=(e7-b0)/4
    for i,(ch,ms) in enumerate(((Fj,(53,57,60,65)),(Gg,(55,59,62,67)),(Em,(52,59,64,67)),(Am,(57,60,64,69)))):
        t0=b0+i*h7; a(B_,bow(ms+(ms[-1]+12,),h7+1.0,.013+.0015*i,.35),t0); a(B_,p(ch[0]-0,3.6,.30),t0); a(B_,p(ch[1][1],3,.18),t0+h7*.5)
    for o,m in((0,84),(.5,83),(1,79),(1.6,81),(2,79),(2.6,76),(3,72),(3.5,76)): a(B_,p(m,3.2,.30),b0+o*h7)
    # 8) 학교: 밝은 기타
    d0=int(round(C[11])); 
    for i,ch in enumerate((Cc,Fm,Gg)):
        t0=d0+i*2
        if t0<C[12]-.6: a(B_,gtr(ch[0],3,.38,.7),t0); [a(B_,gtr(ch[1][(0,1,2,1,0,1,2,1)[k]]+(12 if k%4==2 else 0),2.2,.26 if k%2==0 else .19),t0+k*.25+H()) for k in range(1,8)]
    mel(box,d0,[(0,84),(.5,88),(1,91),(2,89),(2.5,84),(3,81),(4,83)],.17)
    # 9) 다시 시계방: 피아노와 현
    k0=int(round(C[12])); hv=[(Cc,[(0,76),(1,79),(2,84),(3,83)]),(Gb,[(0,79),(1.5,74),(3,79)]),(Am,[(0,81),(1,84),(2,76)]),(Fj,[(0,77),(2,81),(3,84)])]
    for i,(ch,b) in enumerate(hv):
        t0=k0+i*4; g=1 if i<3 else .7
        if t0>C[13]-1: break
        a(B_,p(ch[0],4.4,.26*g),t0); [a(B_,gtr(ch[1][(0,1,2,1,2,1)[k]],2.6,.22*g),t0+.5+k*.5+H()) for k in range(6)]; mel(pn,t0,b,.24*g,d=3.4); a(B_,bow(ch[1],4.9,.0085),t0)
    # 10) 제시간: 분침이 정각에 닿는 순간 다장조로 풀림
    x0=V['k6']; tz=TZ
    a(B_,bow((53,57,60,64),tz-C[13]+.5,.012,.8),C[13]); [a(B_,p(m,4,.22),C[13]+.2+i*.06) for i,m in enumerate((41,57,60,65))]
    for i in range(5): a(B_,box((77,76,74,72,71)[i],.13),x0+.9+i*.4)
    for i,m in enumerate((36,48,55,60,64,67,72,76)): a(B_,p(m,5.0,.34),tz+i*.05)
    a(B_,bow((48,55,60,64,72),C[14]-tz+.5,.017,.5),tz-.05)
    for i,(o,m) in enumerate(((.55,79),(1.0,84),(1.5,88),(2.0,91),(2.75,96))): a(B_,box(m,.20-.015*i),tz+o); a(B_,p(m-12,3.4,.20),tz+o)
    A.bgm_env=([0,C[4],s-1.7,s-.64,s-.62,s-.02,s,C[8],C[9]+.2,C[10],C[11],C[12],C[13],tz-.1,tz,C[-1]],[1.5,1.35,1.15,0,0,0,1.15,1.0,.95,1.15,1.05,1.0,1.0,1.0,1.2,1.15]); A.silence=[(s-.5,s)]
    # ---- 효과음 ----
    def tick(t0,g,k=0):
        x=np.arange(int(.05*SR))/SR; w=(2650,2150)[k]; y=(np.sin(2*np.pi*w*x)*np.exp(-x*160)+.6*np.sin(2*np.pi*w*1.62*x)*np.exp(-x*220))*np.minimum(x/.0006,1); a(F,y,t0,g); a(F,A.noise(.02,3000,9000,320),t0,g*.8)
    def tock(t0,g): x=np.arange(int(.12*SR))/SR; a(F,np.sin(2*np.pi*290*x)*np.exp(-x*55)*np.minimum(x/.002,1),t0,g); a(F,A.noise(.05,400,2200,90),t0,g*.7)
    def ticks(t0,t1,g):
        i=math.ceil(t0)
        while i<t1-.02:
            tick(i,g,i%2); tock(i+.006,g*.9); [tick(i+d,g*w,j%2) for j,(d,w) in enumerate(((.031,.34),(.054,.22),(.5,.30),(.523,.16)))]; i+=1
    ticks(0,C[1],.050); ticks(C[1],C[3],.030); ticks(C[3],C[4],.042); ticks(C[4],C[5],.022); ticks(C[5],C[6],.028); ticks(C[6],s-.55,.050); ticks(C[7],C[8],.018); ticks(C[8],C[9],.024); ticks(C[9],C[10],.034); ticks(C[12],C[13],.022); ticks(C[13],tz-.4,.036); ticks(tz+.4,C[14]-.6,.024)
    def pop(t0,g,m=84): x=np.arange(int(.22*SR))/SR; a(F,np.sin(2*np.pi*(f(m)*x+500*x*x))*np.exp(-x*22)*np.minimum(x/.003,1),t0,g)
    def step(t0,g): a(F,A.noise(.12,180,2400,26),t0,g); a(F,A.noise(.05,2000,6000,60),t0+.03,g*.35)
    def paper(t0,g,d=.35): n=int(d*SR); x=np.arange(n)/n; e=np.repeat(rng.uniform(.1,1,n//500+1),500)[:n]; a(F,A.noise(d,1500,8500,1.0)*np.sin(np.pi*x)**.8*lp(e,.99),t0,g)
    def tear(t0,g,d=.5): n=int(d*SR); x=np.arange(n)/n; e=np.repeat(rng.uniform(.2,1,n//160+1),160)[:n]; a(F,A.noise(d,1800,9500,.6)*lp(e,.9)*np.minimum(x/.08,1)*(1-x)**.6,t0,g)
    def scr(t0,d,g): n=int(d*SR); k=int(.012*SR); e=np.repeat(rng.uniform(.25,1,n//k+1),k)[:n]; x=np.arange(n)/SR; a(F,A.noise(d,2600,8200,.01)*lp(e,.995)*np.minimum(x/.02,1)*np.minimum((d-x)/.03,1),t0,g)
    def ratchet(t0,d,g,r=30): [ (a(F,A.noise(.018,1800,7000,260),t0+i/r,g*rng.uniform(.7,1)),a(F,np.sin(2*np.pi*3100*np.arange(int(.02*SR))/SR)*np.exp(-np.arange(int(.02*SR))/SR*260),t0+i/r,g*.35)) for i in range(int(d*r))]
    def jingle(t0,g): # 문에 달린 종
        for i,o in enumerate((0,.13,.24,.40,.52,.74,1.02)):
            x=np.arange(int(1.1*SR))/SR; w=1860*(1+.012*(i%3)); a(F,sum(np.sin(2*np.pi*w*r*x)*np.exp(-x*q)*k for r,q,k in((1,5,1),(2.41,8,.5),(3.9,13,.25)))*np.minimum(x/.0015,1),t0+o,g*(.82**i))
    def crowd(t0,t1,g):
        d=t1-t0; n=int(d*SR); x=np.arange(n)/SR; o=np.zeros(n)
        for lo,hi in((200,560),(300,850),(420,1250)): z=A.noise(d,lo,hi,.0001); k=np.arange(0,d+.3,.14); m=np.interp(x,k,np.convolve(rng.uniform(0,1,len(k)),(.25,.5,.25),'same')); o+=z*m**1.7*(.55+.45*np.abs(np.sin(2*np.pi*2.6*x+rng.random()*6)))
        a(F,o*np.minimum(x/.3,1)*np.minimum((d-x)/.4,1),t0,g)
    def bird(t0,g):
        for j in range(rng.integers(2,5)): d=.09; x=np.arange(int(d*SR))/SR; w=rng.uniform(3000,4200); a(F,np.sin(2*np.pi*(w*x+rng.uniform(4000,9000)*x*x*(1 if j%2 else -1)))*np.sin(np.pi*x/d)**2,t0+j*.13,g)
    def bell(t0,m,g,d=3.6): x=np.arange(int(d*SR))/SR; a(F,sum(np.sin(2*np.pi*f(m)*r*x)*np.exp(-x*q)*k for r,q,k in((.5,1.0,.35),(1,1.1,1),(2.0,1.8,.55),(2.76,2.6,.40),(4.07,4,.22),(5.4,6,.12)))*np.minimum(x/.002,1)*np.minimum((d-x)/.4,1),t0,g)
    pop(SP['n1'][1],.07,79); pop(SP['n1'][1]+.62,.10,86)
    [step(C[1]-.32+i*.13,.13) for i in range(3)]; jingle(C[1]-.36,.012)
    paper(V['c2']-.2,.10,.4); scr(V['c2']+.75,.4,.045); paper(C[3]-.1,.05,.25); crowd(SP['n3'][1]-.35,C[4]+.1,.13)
    wd=(C[5]-C[4])/3
    for i in range(3): ratchet(C[4]+i*wd+.18,.42,.055); ratchet(C[4]+i*wd+.78,.34,.045)
    a(F,A.noise(wd,900,6500,.0001)*np.hanning(int(wd*SR)),C[4]+wd,.016); bird(C[4]+2*wd+.3,.020); bird(C[4]+2*wd+1.0,.016)
    tear(C[5]+.40,.15,.55); dj=SP['n5'][1]-.16; jingle(dj,.030); a(F,A.noise(.5,140,900,5),dj-.05,.10); [step(dj+.35+i*.36,.13) for i in range(3)]; bird(C[5]+1.6,.014)
    paper(C[6]+.12,.05,.4)
    paper(V['n6']-.35,.07,.35); paper(ua,.13,1.0); scr(u,.55,.05)
    a(F,A.wind(C[9]-C[8]),C[8],.035)
    d=C[11]-C[10]+.6; n=int(d*SR); x=np.arange(n)/SR; eng=A.noise(d,45,170,.0001)*(.7+.3*np.sin(2*np.pi*13*x))+.35*np.sin(2*np.pi*(52*x+1.2*np.sin(2*np.pi*.4*x)))*(.6+.4*np.sin(2*np.pi*26*x)); a(F,eng*np.minimum(x/.4,1)*np.exp(-x*.42)*np.minimum((d-x)/.8,1),C[10]-.1,.15); a(F,A.wind(d),C[10],.10)
    for i,m in enumerate((76,72,74,67)): bell(C[11]+.25+i*.55,m,.018,2.4)
    [bird(C[11]+o,.020) for o in(.5,2.1,3.6)]
    jingle(C[12]+.02,.020); [step(C[12]+.25+i*.4,.10) for i in range(3)]
    ratchet(x0+.9,tz-x0-1.0,.042,20); tick(tz-.02,.12,0); bell(tz+.03,55,.060,4.0); bell(tz+.03,67,.022,3.4)
if __name__=='__main__':
    print(CUTS); [print(k,v,round(LEN[k],2)) for k,v in V.items()]
