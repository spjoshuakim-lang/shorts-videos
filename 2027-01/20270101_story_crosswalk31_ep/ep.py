"""초록불엔 거북이처럼 걷고, 빨간불엔 뛰는 남자 (2027-01-01)"""
import sys,os,math,wave; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lines import *
from draw import *
_d=os.path.dirname(os.path.abspath(__file__))
def _wav(k):
    w=wave.open(f'{_d}/voice/{k}.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768,w.getframerate()
# (컷별 대사, 앞 여백, 뒤 여백, 대사 사이)
PLAN=[(['n1'],.12,.42,[]),(['n2'],.26,.26,[]),(['n4'],.24,.42,[]),(['t1','d1'],.18,.30,[.34]),(['o1','d2','n5'],.22,.45,[.28,.42]),(['n6','n6b','n7'],.28,.50,[.22,.42]),
(['n8','n9','o2'],.34,.40,[.48,.40]),(['d3','d4'],.66,.95,[.52]),(['n10','n11'],.32,.40,[.34]),(['d5','d6'],.34,.75,[.50]),(['n12','n13'],.36,.48,[.46]),(['n14','n14b','t2'],.34,.32,[.72,.34]),(['k1','n15'],.28,.62,[.50]),(['n16','n17','n18'],.42,3.0,[.38,.50])]
TXT={'n1':['초록불엔, <b>거북이</b>처럼<br>걷다가…','<b>빨간불</b>이 켜지면','<b>뛰는 남자</b>가 있었습니다'],'n2':['매일 아침 <b>8시</b>','신입 경찰인<br>제가 지키는','<b>횡단보도</b>에서요'],
'n4':['초록불은 <b>23초</b>','남자는 늘<br><b>절반도</b> 못 갔습니다'],'t1':['“아저씨!”','“다리도 <b>멀쩡하면서!</b>”','“빨리 좀, 건넙시다!”'],'d1':['“죄송합니다…<br>죄송합니다.”'],
'o1':['“선생님!”','“이러시면, <b>위험해요!</b>”'],'d2':['“며칠만…”','“<b>며칠만 더</b>,<br>걸어 볼게요.”'],'n5':['그러고는, 수첩에…','<b>숫자 하나</b>를 적었습니다'],
'n6':['그런데,<br><b>이상했습니다</b>'],'n6b':['남자의 걸음이…','매일 조금씩<br><b>빨라지는</b> 겁니다'],'n7':['그러다, <b>하얀 줄 네 개</b>를<br>남기고…','더는, 빨라지지 않았죠'],
'n8':['그날, 남자가 떨어뜨린<br><b>수첩</b>을 주웠습니다'],'n9':['<b>48초</b>','<b>36초</b>','그리고…','<b>31초</b>','31초, <b>31초</b>','31초, 31초, <b>31초</b>'],'o2':['“이거… 대체,<br>뭐예요?”'],
'd3':['“그거…”','“<b>제 걸음</b>이 아니에요.”'],'d4':['“<b>우리 딸</b>,<br>걸음이에요.”'],'n10':['다리 수술을 받은<br><b>여덟 살 딸</b>이','저녁마다<br><b>병원 복도</b>에서','걷는 연습을 했습니다'],
'n11':['아빠는, 그 걸음을<br><b>외웠다가</b>…','아침마다 여기서<br><b>똑같이</b> 걸어 본 겁니다'],'d5':['“빨간불이 켜질 때…”','“우리 애가 <b>어디쯤</b><br>서 있게 될지.”','“알아야 했거든요.”'],
'd6':['“처음엔,<br><b>한가운데</b>였어요.”','“이제…”','“<b>네 줄</b>만, 남았어요.”'],'n12':['딸이 다시,<br><b>학교</b>에 가는 날','신호등은<br>아직 <b>23초</b>였습니다'],'n13':['그래서, 남은 <b>네 줄</b>은…','<b>제가</b>, 맡았습니다'],
'n14':['빨간불이 켜지고…','<b>8초</b>'],'n14b':['경적은<br><b>한 번도</b> 울리지 않았습니다'],'t2':['“<b>천천히</b> 와라!”','“괜찮아, <b>천천히!</b>”'],'k1':['“아빠!”','“나, <b>다 건넜어!</b>”'],
'n15':['그날, 아빠의 초시계는…','<b>0초</b>, 그대로였습니다'],'n16':['지금 그 초록불은<br><b>31초</b>입니다'],'n17':['딸은 이제<br><b>뛰어서</b> 건너지만…','시간은, 그대로 뒀어요'],'n18':['누군가는 아직…','<b>31초</b>가 필요하니까요']}
SPLIT={'n1':[2.31,3.42],'n2':[1.44,3.07],'n4':[1.77],'t1':[.70,1.90],'o1':[.92],'d2':[1.12],'n5':[1.64],'n6b':[1.45],'n7':[2.61],'n9':[1.17,2.29,3.02,4.13,5.29],'d3':[1.34],'n10':[1.71,3.43],'n11':[2.19],'d5':[1.45,3.0],'d6':[2.08,2.87],'n12':[2.04],'n13':[1.88],'n14':[1.59],'t2':[.96],'k1':[.80],'n15':[2.13],'n17':[2.15],'n18':[2.02]}
KIND={'d4':'big'}
CUTS=[0]; V={}; CAPS=[]; SP={}; LEN={}
if all(os.path.exists(f'{_d}/voice/{k}.wav') for k in LINES):
    for ks,a,b,mm in PLAN:
        t=CUTS[-1]+a
        for i,k in enumerate(ks):
            x,sr=_wav(k); D=len(x)/sr; LEN[k]=D; V[k]=round(t,2); c=TXT[k]; sp=[0]+list(SPLIT.get(k,[])); assert len(sp)==len(c),k
            SP[k]=[round(V[k]+s,2) for s in sp]; m=mm[i] if i<len(ks)-1 else 0; sp.append(D+(min(m-.06,.24) if i<len(ks)-1 else min(b-.05,.45)))
            for j,h in enumerate(c): CAPS.append((V[k]+sp[j],V[k]+sp[j+1]-(.05 if j<len(c)-1 else 0),h,KIND.get(k,'say' if LINES[k][0] in('cop','dad','taxi','kid') else 'n')))
            t+=D+(m if i<len(ks)-1 else b)
        CUTS.append(round(t,2))
FADES=(9,10,11,14)
L={}
FY=1300; FS=.6
def F(n,svg,foot): L[n]=T(540,FY-foot*FS,FS,svg)                     # 작은 전신: 발이 (540,1300)
def faces(p,f,x,y,s,st):
    for n,k in st.items(): L[f'{p}_{n}']=T(x,y,s,f(uid=f'{p}{n}',**k))
def blur(P,z=1.9,x=540,y=620,f='b10',ex=''): return G(f'<g transform="translate({540-x*z},{700-y*z}) scale({z})">{street(P,sig=0)}{ex}</g>',f)
# 길 네 벌과 흐린 배경
for k,P in(('C',PC),('W',PW),('N',PN),('S',PS)): L['s'+k+'_bg']=street(P,lv={'C':46,'W':60,'N':30,'S':40}[k])
L['sD_bg']=street(PC,lv=96)
L['bC_bg']=blur(PC); L['bW_bg']=blur(PW); L['bS_bg']=blur(PS); L['bCl_bg']=blur(PC,1.9,330,640); L['bWr_bg']=blur(PW,1.7,760,600)
L['sg_r']=sigon(1); L['sg_g']=sigon(0)
def cars(lit,u): return carR(4,1.42,car(*TXC,taxi=1,lit=lit,u=u+'a'))+carL(12,-1.42,car(*CAR2,lit=lit,u=u+'b'))
L['cars_0']=cars(0,'x'); L['cars_1']=cars(1,'y')
# 전신들
PH=(-1,-.5,0,.5,1)
for i,ph in enumerate(PH): F(f'dw_{i}',dadfull(ph,uid=f'w{i}',eo=.55,look=(0,7)),1190)
F('dw_s',dadfull(0,uid='ws',eo=.98,look=(6,-5),brow=1,mouth='sad'),1190); F('dw_r0',dadfull(1,run=1,uid='r0',eo=.9,look=(0,2),brow=1,mouth='talk'),1190); F('dw_r1',dadfull(-1,run=1,uid='r1',eo=.9,look=(0,2),brow=1,mouth='talk'),1190)
F('dw_n',dadfull(0,uid='wn',eo=.6,look=(0,6),brow=1,mouth='sad'),1190)
for i,ph in enumerate((-1,0,1)): F(f'dg_{i}',dadfull(ph,uid=f'g{i}',eo=.6,look=(-9,7),turn=-8,brow=1,mouth='smile'),1190)
MV='<filter id="mv" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="3 9"/></filter>'
CZ=[dict(c='#5c6d8c',d='#3a4763',hi='#8294b4'),dict(c='#a5686f',d='#6e3f47',hi='#cf969b',fem=1,bag='#caa25c'),dict(c='#55705f',d='#33483b',hi='#7f9b89',hair='#4a3a34'),dict(c='#8f8a86',d='#5f5a58',hi='#b9b4af',fem=1,hair='#3a2a26',bag='#4d5a78')]
for i,q in enumerate(CZ):
    for j,ph in enumerate((-1,1)): L[f'cz_{i}{j}']=MV+f'<g filter="url(#mv)">{T(540,FY-1190*FS,FS,citizen(ph=ph,uid=f"c{i}{j}",**q))}</g>'
GP=((1,0),(.3,1),(-.2,0),(.6,-1)) # 목발 - 왼발 - 모으기 - 오른발
for i,(c,l) in enumerate(GP): F(f'gw_{i}',girlfull(c,l,uid=f'gw{i}',mouth='firm' if i%2 else 'smile',eo=.95,look=(0,4)),900)
F('gn_a',girlfull(.3,0,pack=1,uid='gna',mouth='flat',brow=-8,eo=1,look=(7,1),turn=4),900); F('gn_b',girlfull(.5,.4,pack=1,uid='gnb',mouth='smile',brow=-3,eo=.95,look=(0,2)),900)
for i,l in enumerate((1,-1)): F(f'gr_{i}',girlfull(0,l,crutches=0,brace=0,run=1,uid=f'gr{i}',mouth='grin',eo=.95,fly=.8),900)
F('gr_s',girlfull(0,0,crutches=0,brace=0,uid='grs',mouth='flat',eo=1,look=(13,-2),turn=12),900)
for i,l in enumerate((-.8,0,.8)): F(f'gh_{i}',girlfull(0,l,crutches=0,brace=0,armp=1,uid=f'gh{i}',mouth='smile',eo=.9,look=(12,-3),turn=10),900)
for i,l in enumerate((-.8,0,.8)): F(f'og_{i}',gran(l,uid=f'og{i}',eo=.55,look=(0,6),mouth='flat'),1040)
GS=.82 # 가까이서 나란히 걷는 두 사람
for i,l in enumerate((-.8,0,.8)): L[f'oG_{i}']=T(690,FY-1040*GS,GS,gran(l,uid=f'oG{i}',eo=.5,look=(-9,7),turn=-7,mouth='smile')); L[f'gH_{i}']=T(352,FY-900*GS+14,GS,girlfull(0,l,crutches=0,brace=0,armp=1,uid=f'gH{i}',mouth='smile',eo=.95,look=(12,-7),turn=10))
L['14c_sg']=T(900-SGX*.80,-34,.80,sigbox()); L['14c_on']=T(900-SGX*.80,-34,.80,sigon(0))
F('cs',copfull('stop',uid='cs1',eo=.95,look=(8,3),turn=6,mouth='smile'),1190)
# 2 경찰 (거수경례) / 6 갸웃 / 7 수첩을 보며
BUST=(540,650,1.22)
faces('2',cop,*BUST,dict(o=dict(eo=.95,look=(6,2),turn=4),c=dict(eo=.1),f=dict(eo=.95,look=(0,1),mouth='smile'),k=dict(eo=.1,mouth='smile')))
L['2_arm']=T(*BUST,salute()); L['2_z']=G(T(540,520,.95,citizen(uid='zz',**CZ[2])),'b10')
faces('6',cop,*BUST,dict(o=dict(eo=.72,look=(-12,4),turn=-9,brow=3),c=dict(eo=.1,turn=-9)))
faces('7',cop,*BUST,dict(o=dict(eo=.5,look=(0,10),brow=-3),u=dict(eo=.95,look=(9,0),turn=7,brow=-5),t=dict(eo=.95,look=(9,0),turn=7,brow=-5,mouth='talk'),c=dict(eo=.1,turn=7,brow=-5)))
# 3 큰 신호등
SB=2.5
L['3_sg']=T(540-SGX*SB,560-290*SB,SB,sigbox()); L['3_on']=T(540-SGX*SB,560-290*SB,SB,sigon(0))
L['hl_line']=ln(f'M{gx(8,-1.02):.0f},{gy(8):.0f} H{gx(8,1.02):.0f}','#ffd24d',9).replace('/>',' stroke-dasharray="4 24"/>')
# 4 택시 기사 / 고개 숙이는 아빠
L['4_bg']=cabin(PC); faces('4',lambda **k:taximan(**k),540,590,1.12,dict(o=dict(angry=1,eo=.72,look=(-5,2)),t=dict(angry=2,eo=.85,look=(-5,2)),c=dict(angry=1,eo=.1))); L['4_fg']=taxidoor(PC)+taxilamp()+sillarm()
L['4b_b']=T(540,690,1.2,suit(1500,'sb')); L['4b_lit']=''.join(rg(f'lt{q}',((0,'#fff6d4',.95),(.2,'#ffeaa8',.5),(1,'#ffe08a',0)))+f'<circle cx="{x}" cy="{y}" r="{r}" fill="url(#lt{q})"/>' for q,(x,y,r) in enumerate(((60,900,380),(1030,820,340),(300,930,200))))
faces('4b',lambda **k:dadhead(**k),540,690,1.2,dict(o=dict(eo=.45,look=(0,10),brow=1,mouth='sad'),t=dict(eo=.45,look=(0,10),brow=1,mouth='talk'),c=dict(eo=.1,brow=1,mouth='sad'),ct=dict(eo=.1,brow=1,mouth='talk')))
# 5 보도 위 두 사람 / 수첩에 적는 손
faces('5c',cop,286,690,.95,dict(o=dict(eo=.95,look=(10,-1),turn=8,brow=2),t=dict(eo=.95,look=(10,-1),turn=8,brow=2,mouth='talk'),c=dict(eo=.1,turn=8),w=dict(eo=.9,look=(10,1),turn=8,brow=-3)))
faces('5d',dad,804,620,.98,dict(o=dict(eo=.5,look=(-6,9),turn=-5,brow=1,mouth='sad'),t=dict(eo=.55,look=(-9,3),turn=-7,brow=1,mouth='talk'),c=dict(eo=.1,turn=-5,brow=1,mouth='sad'),u=dict(eo=.6,look=(-9,3),turn=-7,brow=1,mouth='flat')))
NT=(520,640,-5)
L['5n_b']=holdnote()+T(NT[0],NT[1],1,smallnote(),NT[2]); L['5n_w']=T(NT[0],NT[1],1,hnum(NUM[2],124,-194,112,seed=7),NT[2]); L['5n_f']=holdthumb()+ln('M330,880 Q300,930 262,950','#1d2027',0)+T(196,1076,.66,bigwatch('45.2'),-10); L['5n_p']=T(540,960,1,penhand())
# 6 날마다 / 하얀 줄 네 개
DAYS=(6,8,13,16,20,23,26,28,29,30); PPOS=(7.7,8.5,9.3,10.0,10.7,11.3,11.9)
for d in DAYS: L[f'cal_{d}']=T(540,960,1,calpage(d))
L['6l_bg']=fourlines(PC)+''.join(stripeG(i) for i in range(4))+leavesG(PC,18,7); L['6l_d']=dadlegs(); L['6l_r']=rg('rr',((0,'#ff3b2e',.55),(1,'#ff3b2e',0)))+'<ellipse cx="900" cy="420" rx="760" ry="620" fill="url(#rr)"/>'
for i in range(4): a,y0,b,y1=stripe4(i); L[f'6l_{i}']=G(pa(f'M{540-a},{y0} H{540+a} L{540+b},{y1} H{540-b}Z','#ffcf4a'),'b10')+stripeG(i,'#ffe9a6')+tx(540,(y0+y1)/2+(y1-y0)*.36,(y1-y0)*.98,'#b0711a',str(4-i) if 0 else str(i+1))
# 7 떨어진 수첩
L['7g_bg']=dropbg(PC); L['7g_n']=T(500,700,1,cover()); L['7g_b']=pickB(); L['7g_f']=pickF(); L['7p_bg']=dropbg(PC,0); L['7p_n']=notepage(); L['7p_t']=thumbG(1)+thumbG(-1)
for i in(0,7,12,13,14): L[f'7p_r{i}']=ring(i)
# 8 아빠 얼굴 / 머리끈
faces('8',dad,540,660,1.42,dict(o=dict(eo=.42,look=(0,11),brow=1,mouth='sad'),u=dict(eo=.62,look=(-3,2),brow=1,mouth='flat'),t=dict(eo=.62,look=(-3,2),brow=1,mouth='talk'),c=dict(eo=.1,brow=1,mouth='sad')))
faces('8w',dad,540,660,1.42,dict(o=dict(eo=.6,look=(0,7),brow=1,mouth='smile',wet=1),c=dict(eo=.1,brow=1,mouth='smile'),t=dict(eo=.6,look=(0,7),brow=1,mouth='smile',wet=1,tear=.8)))
L['8t_h']=wristL()+bigtie()
# 9 병원 복도 / 나란한 발걸음
L['9_bg']=corridor()
for i,(c,l) in enumerate(GP): F(f'gg_{i}',girlgown(cr=c,lg_=l,uid=f'gg{i}',mouth='firm',eo=.95,look=(0,5),brow=-2),900)
for i,l in enumerate((0,1,0,-1)): F(f'dh_{i}',dadfull(l,uid=f'dh{i}',eo=.6,look=(-8,8),turn=-6,brow=1,mouth='flat' if i%2 else 'smile'),1190)
L['9a_bg']=floorH(); L['9a_s']=tapeH(); L['9b_bg']=roadH(); L['9b_s']=stripeH()
for n,s in(('gf',sideleg('girl',1)),('gn',sideleg('girl',0,1)),('df',sideleg('dad',1)),('dn',sideleg('dad')),('cf',sidecrutch(1)),('cn',sidecrutch())): L['9l_'+n]=T(540,1100,1,s)
L['9_sp']=rc(-700,628,2600,16,'#fffaf0')
# 10 혼자 서 있는 아이
L['10_hl']=''.join(rg(f'hb{q}',((0,'#fff1bf',.85),(.3,'#ffe39a',.35),(1,'#ffd98a',0)))+f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="url(#hb{q})"/>' for q,(x,y,a,b) in enumerate(((820,812,420,170),(200,1046,460,200))))
for i in range(4): p0,p1=12+i+.22,12+i+.78; L[f'10_s{i}']=G(pa(f'M{gx(p0,-1):.0f},{gy(p0):.0f} H{gx(p0,1):.0f} L{gx(p1,1):.0f},{gy(p1):.0f} H{gx(p1,-1):.0f}Z','#ffd35c'),'b4')+pa(f'M{gx(p0,-1):.0f},{gy(p0):.0f} H{gx(p0,1):.0f} L{gx(p1,1):.0f},{gy(p1):.0f} H{gx(p1,-1):.0f}Z','#fff0b8')
# 11 학교 가는 날 / 길 한가운데
faces('11g',lambda **k:girl(**k),330,830,1.0,dict(o=dict(eo=1,look=(12,-8),turn=8,mouth='smile',brow=-3),d=dict(eo=1,look=(-6,-12),mouth='flat',brow=-7),c=dict(eo=.1,turn=8,mouth='smile'),e=dict(eo=.1,mouth='flat',brow=-7)))
faces('11d',dad,806,600,.98,dict(o=dict(eo=.58,look=(-9,9),turn=-7,brow=2,mouth='smile'),s=dict(eo=.7,look=(-12,-5),turn=-9,brow=1,mouth='flat'),c=dict(eo=.1,turn=-7,brow=2,mouth='smile')))
L['11_sg']=T(196-SGX*.86,-30,.86,sigbox()); L['11_on']=T(196-SGX*.86,-30,.86,sigon(0))
L['11c_bg']=blur(PW,1.5,540,700,'b10')+G(T(742,1010,1.15,car(*TXC,taxi=1,lit=1,u='h1'))+f'<g transform="translate(330,1120) scale(-1.3,1.3)">{car(*CAR2,lit=1,u="h2")}</g>','b4')
faces('11c',lambda **k:copfull('stop',**k),540,560,.76,dict(o=dict(eo=.98,look=(0,0),mouth='flat',brow=3),c=dict(eo=.1,mouth='flat',brow=3)))
# 12 여덟을 세는 동안
for n in range(1,9): L[f'12_{n}']=bignum(n)
L['12t_bg']=cabin(PW,1); faces('12t',lambda **k:taximan(**k),500,590,1.12,dict(o=dict(eo=.5,look=(-5,3),mouth='smile'),t=dict(grin=1,eo=.5,look=(-5,3)),c=dict(grin=1,eo=.1))); L['12t_fg']=taxidoor(PW,1)+taxilamp(1); L['12t_arm']=sillarm(1)
# 13 다 건넜어 / 초시계
faces('13',lambda **k:girl(**k),540,690,1.5,dict(o=dict(eo=1,look=(0,-2),mouth='smile',brow=-3),t=dict(eo=1,look=(0,-2),mouth='grin',brow=-4),c=dict(eo=.1,mouth='grin',brow=-4)))
L['13h_w']=T(540,900,1,bigwatch('0.00')); L['13h_c']=cord(); L['13h_h']=handdown()+tie3(596,326)
# 14 봄
L['14_sg']=L['3_sg']; L['14_pt']=petals(30,3); L['14_pt2']=petals(22,8)
LAYERS=L
# ---------- 그리기 도우미: 투명한 층은 필요한 부분만 잘라 빠르게 합성 ----------
_s={}
def spr(n):
    import cv2
    if n not in _s:
        p=cv2.imread(f'{_d}/L/{n}.png',-1); a=p[...,3]; ys=np.where(a.any(1))[0]; xs=np.where(a.any(0))[0]; y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1; a=a[y0:y1,x0:x1].copy(); q=(p[y0:y1,x0:x1,:3].astype(np.float32)*(a[...,None]/255.)).astype(np.uint8)
        pyr=[(q,a,1.0)]
        while min(a.shape)>80 and len(pyr)<3: q=cv2.resize(q,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA); a=cv2.resize(a,(q.shape[1],q.shape[0]),interpolation=cv2.INTER_AREA); pyr.append((q,a,pyr[-1][2]*.5))
        _s[n]=(pyr,x0,y0)
    return _s[n]
def PUT(im,n,m,al=1):
    import cv2
    if al<=0.004: return
    pyr,x0,y0=spr(n); sc=math.hypot(m[0,0],m[1,0]); k=0
    while k+1<len(pyr) and sc<=pyr[k+1][2]*1.05: k+=1
    q,a,f=pyr[k]; h,w=a.shape; fx,fy=pyr[0][1].shape[1]/w,pyr[0][1].shape[0]/h
    A=np.array([[m[0,0]*fx,m[0,1]*fy,m[0,0]*x0+m[0,1]*y0+m[0,2]],[m[1,0]*fx,m[1,1]*fy,m[1,0]*x0+m[1,1]*y0+m[1,2]]],np.float64)
    c=A@np.array([[0,w,0,w],[0,0,h,h],[1,1,1,1]],np.float64); X0,Y0=max(int(math.floor(c[0].min()))-1,0),max(int(math.floor(c[1].min()))-1,0); X1,Y1=min(int(math.ceil(c[0].max()))+1,1080),min(int(math.ceil(c[1].max()))+1,1920)
    if X1<=X0 or Y1<=Y0: return
    A[0,2]-=X0; A[1,2]-=Y0; W_=cv2.warpAffine(q,A,(X1-X0,Y1-Y0),flags=cv2.INTER_LINEAR); Wa=cv2.warpAffine(a,A,(X1-X0,Y1-Y0),flags=cv2.INTER_LINEAR)
    if al<1: W_=cv2.convertScaleAbs(W_,alpha=al); Wa=cv2.convertScaleAbs(Wa,alpha=al)
    s=np.s_[Y0:Y1,X0:X1]; im[s]=cv2.add(cv2.multiply(im[s],cv2.cvtColor(255-Wa,cv2.COLOR_GRAY2BGR),scale=1/255),W_)
def MR(m,px,py,deg):
    r=math.radians(deg); c,s=math.cos(r),math.sin(r); x,y=px+80,py+140; R=np.array([[c,-s,x-c*x+s*y],[s,c,y-s*x-c*y],[0,0,1]]); return (np.vstack([m,[0,0,1]])@R)[:2]
SEG7={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg'}
def seg7(im,t,cx,cy,h,col=(150,240,70),glow=.8): # 신호등 남은 시간 (BGR)
    import cv2
    w=h*.52; gap=h*.24; X=cx-(len(t)*w+(len(t)-1)*gap)/2; y0=cy-h/2; o=np.zeros(im.shape[:2],np.uint8); th=max(2,int(h*.135)); P=lambda x,y:(int(x*8),int(y*8))
    for ch in t:
        q={'a':((X,y0),(X+w,y0)),'b':((X+w,y0),(X+w,y0+h/2)),'c':((X+w,y0+h/2),(X+w,y0+h)),'d':((X,y0+h),(X+w,y0+h)),'e':((X,y0+h/2),(X,y0+h)),'f':((X,y0),(X,y0+h/2)),'g':((X,y0+h/2),(X+w,y0+h/2))}
        for k in SEG7[ch]: a,b=q[k]; cv2.line(o,P(*a),P(*b),255,th,cv2.LINE_AA,3)
        X+=w+gap
    p=int(h*.9); x0,y0_,x1,y1=max(int(cx-h*1.3)-p,0),max(int(cy-h*.5)-p,0),min(int(cx+h*1.3)+p,1080),min(int(cy+h*.5)+p,1920)
    if x1<=x0 or y1<=y0_: return
    s=np.s_[y0_:y1,x0:x1]; g=cv2.GaussianBlur(o[s],(0,0),h*.16).astype(np.float32)[...,None]/255*glow; r=im[s].astype(np.float32); c=np.array(col,np.float32); r=r+c*g*.7; k=o[s][...,None]/255.; im[s]=np.clip(r*(1-k)+(c*.55+255*.45)*k,0,255).astype(np.uint8)
def scene(E,c,t,l,u):
    import cv2
    im=E.new(); P=lambda n,m,al=1:PUT(im,n,m,al); BGP=lambda n,m:E.put(im,n,m); M=E.M; ez=E.ease; out=E.out; br=math.sin(t*1.9)*2.2; C0=CUTS[c-1]; C1=CUTS[c]
    cam=dict(z=1,cx=540,cy=640,dx=0,dy=0)
    def CM(): return M(cam['z'],cam['cx'],cam['cy'],cam['dx'],cam['dy'])
    def scr(x,y): return cam['cx']+(x-cam['cx'])*cam['z']+cam['dx'],cam['cy']+(y-cam['cy'])*cam['z']+cam['dy']
    def fig(n,p,mx,s=1,dy=0,al=1,rot=0): X,Y=scr(gx(p,mx),gy(p)); z=gs(p)*cam['z']/FS*s; m=M(z,540,FY,X-540,Y-FY+dy*z); P(n,m if not rot else MR(m,540,FY,rot),al)
    def sig(red,txt=''):
        P('sg_r' if red else 'sg_g',CM(),.93+.07*math.sin(t*9))
        if txt: X,Y=scr(SGX,SGT); seg7(im,txt,X,Y,62*cam['z'],(150,240,70) if not red else (70,80,255))
    def face(p,k,m,bl=(),o='o',tk='t'): P(f'{p}_'+('c' if E.blink(l,bl) else tk if k and E.talking(k,t) else o),m)
    walk=lambda ph:f'dw_{int(round((math.sin(ph)+1)*2))}'
    S0=V['d3']-.62; g='cold'
    if c==1:
        q,q2=SP['n1'][1]-.05,SP['n1'][2]-.06; red=t>=q; r=max(0,(t-q2)/(C1-q2)); cam.update(z=1.26+.04*ez(l/2.4)+.04*ez((t-q)/.25)*(t>q),cx=640,cy=590); sh=7*math.exp(-(t-q)*6)*math.sin(t*70) if red else 0; cam.update(dx=-84+sh,dy=78)
        BGP('sC_bg',CM()); P('cars_1' if red else 'cars_0',CM()); sig(red,'' if red else str(max(1,int(round(23*(1-l/(q+.02)))))))
        ppl=[(-2.55,5.9,-.62,0),(-2.2,5.4,.55,1),(-1.95,6.2,-.28,2),(-1.7,5.7,.82,3),(-1.35,6.1,-.85,1),(-1.15,5.6,.34,0),(-.85,6.4,-.5,3),(-.62,6.6,.66,2)]; D=[]
        for i,(t0,v,mx,k) in enumerate(ppl):
            p=(t-t0)*v
            if 0<p<19.5: D.append((p,f'cz_{k}{int(t*4.6+i*.5)%2}',mx,-16*abs(math.sin(t*4.6*math.pi+i*.5*math.pi)),1))
        if t<q: p=5.5+2.1*(l/q); D.append((p,walk(l*3.3),0,0,1))
        elif t<q2: D.append((7.6,'dw_s',0,-22*math.exp(-(t-q)*7)*abs(math.sin((t-q)*16)),1))
        else: p=7.6+11.6*r**1.25; D.append((p,f'dw_r{int(t*6.4)%2}',-.34*r,-46*abs(math.sin(t*6.4*math.pi)),1+1.15*r**2))
        for p,n,mx,dy,s in sorted(D): fig(n,p,mx,s,dy)
    elif c==2:
        z=1.0+.05*u; BGP('bC_bg',M(1.02+.03*u,540,600)); x=-700+l*330; P('2_z',M(1,540,600,x,60)); m=M(z,540,700,0,br); q=SP['n2'][1]-.10; k=out((t-q)/.30)
        P('2_'+('k' if E.blink(l,(3.1,)) else 'f') if t>q else '2_'+('c' if E.blink(l,(.85,)) else 'o'),m)
        if t>q: P('2_arm',MR(M(z,540,700,0,br+330*(1-k)),300,1060,-46*(1-k)),min(1,k*2.5))
    elif c==3:
        q=SP['n4'][1]-.12
        if t<q: w=t-C0; z=1.0+.06*ez(w/2); BGP('bC_bg',M(1.05,540,500,30,-60)); m=M(z,540,560,0,0); P('3_sg',m); P('3_on',m,.9+.1*math.sin(t*9)); seg7(im,str(23-int(max(0,w-.75)/.62)),540,560+(SGT-290)*SB*z,64*SB*z)
        else:
            w=t-q; cam.update(z=1.34+.07*ez(w/2.4),cx=640,cy=640,dx=-96,dy=52); BGP('sC_bg',CM()); P('cars_1',CM()); sig(1); k=ez((w-.35)/.5)
            if k>0: X0,Y=scr(gx(8,-1.02),gy(8)); X1,_=scr(gx(8,1.02),gy(8)); cv2.line(im,(int(X0*8),int(Y*8)),(int((X0+(X1-X0)*k)*8),int(Y*8)),(77,210,255),11,cv2.LINE_AA,3)
            fig('dw_s' if w<.55 else 'dw_n',7.55,0,1,br*2)
    elif c==4:
        q=V['d1']-.20
        if t<q:
            tk=E.talking('t1',t); z=1.0+.05*ez(l/3); sh=3.5*math.sin(t*46) if tk else 0; m=M(z,540,640,sh,0); BGP('4_bg',M(1.0)); face('4','t1',M(z,540,640,sh,92+br+(-5 if tk else 0)),(3.0,)); P('4_fg',M(z,540,640,sh*.4,92))
        else:
            w=t-q; b=(.5-.5*math.cos(min(max((w-.10)/.95,0),1)*2*math.pi))+(.5-.5*math.cos(min(max((w-1.18)/1.0,0),1)*2*math.pi))*.9; BGP('bCl_bg',M(1.05+.02*w,540,600)); P('4b_lit',M(1.0),.8+.2*math.sin(t*8)); m=M(1.0,540,700,0,br); P('4b_b',m); tk=E.talking('d1',t); cl=b>.35
            P('4b_'+('ct' if cl and tk else 'c' if cl else 't' if tk else 'o'),M(1.0+.06*b,540,700,0,br+96*b))
    elif c==5:
        q=V['n5']-.26
        if t<q:
            z=1.0+.05*l/6; BGP('bC_bg',M(1.02+.02*l/6,540,600)); d2=t>V['d2']-.2; P('5d_'+('c' if E.blink(l,(1.6,4.4)) else ('t' if E.talking('d2',t) else 'u') if d2 else 'o'),M(z,540,760,0,-br)); face('5c','o1',M(z,540,760,0,br),(2.3,5.0),'w' if d2 else 'o')
        else:
            w=t-q; z=1.03+.05*ez(w/3.6); cx,cy=560,560; m=M(z,cx,cy,0,br*.6); BGP('bC_bg',M(1.25,540,600,0,-60)); P('5n_b',m); a=SP['n5'][1]-.10; k=min(max((t-a)/1.05,0),1)
            if k>0: E.wipe(im,'5n_w',m,k)
            P('5n_f',m); jx,jy=(9*math.sin(t*31),15*math.sin(t*23)) if 0<k<1 else (0,0); px,py=626+172*k+jx,430-16*k+jy
            if t<a: e=ez((t-a+.55)/.5); px,py=px+90*(1-e),py+110*(1-e)
            if k>=1: e=ez((t-a-1.12)/.5); px,py=px+70*e,py+80*e
            P('5n_p',M(z,cx,cy,(px-540)*1.0,(py-960)*1.0+br*.6))
    elif c==6:
        q,q2=V['n6b']-.16,V['n7']-.30
        if t<q: z=1.06+.05*ez(l/2); BGP('bC_bg',M(1.06,500,600,-30,0)); P('6_'+('c' if E.blink(l,(.55,)) else 'o'),MR(M(z,540,700,0,br),540,1000,-3.2*ez(l/.7)))
        elif t<q2:
            T1=LEN['n6b']+.10; st=T1/len(PPOS); i=min(int((t-q)/st),len(PPOS)-1); w=(t-q)-i*st; cam.update(z=1.34-.18*ez((t-q)/T1),cx=640,cy=640,dx=-96+40*ez((t-q)/T1),dy=52); BGP('sC_bg' if i<3 else 'sD_bg',CM()); P('cars_1',CM()); sig(1)
            for j in range(i+1):
                p=PPOS[j]+.10; X0,Y=scr(gx(p,-1.0),gy(p)); X1,_=scr(gx(p,1.0),gy(p)); k=out(w/.22) if j==i else 1; cv2.line(im,(int(X0*8),int(Y*8)),(int((X0+(X1-X0)*k)*8),int(Y*8)),(77,210,255) if j==i else (150,200,222),9 if j==i else 5,cv2.LINE_AA,3)
            if i and w<.12: fig('dw_n',PPOS[i-1],0,1,0,1-w/.12)
            fig('dw_n',PPOS[i],0,1,-20*math.exp(-w*13),min(1,.25+w/.10)); pk=1+.16*math.exp(-w*14); P(f'cal_{DAYS[i]}',M(pk*1.05,540,960,190-540,270-960),1)
        else:
            w=t-q2; z=1.0+.05*ez(w/5); m=M(z,540,700); BGP('6l_bg',m); T2=SP['n7'][1]; P('6l_r',m,.42+.10*math.sin(t*5)*(t>T2))
            for i in range(4):
                a=t-(V['n7']+.72+i*.40)
                if a>0: P(f'6l_{i}',m,min(1,a/.14)*(1 if t<T2 else max(.55,1-(t-T2)*.5)))
            j=0 if t<T2+.10 else 1 if t<T2+.72 else 2; tl=math.sin(min(max((t-T2-.05)/.55,0),1)*math.pi)+math.sin(min(max((t-T2-.70)/.55,0),1)*math.pi); P('6l_d',M(z,540,700,0,-16*tl+10*tl)); w2=t-(T2+(.10 if j==1 else .72)) if j else 9; P(f'cal_{(28,29,30)[j]}',M(1.05*(1+.16*math.exp(-w2*14)),540,960,190-540,250-960))
    elif c==7:
        q,q2=V['n9']-.34,V['o2']-.26
        if t<q:
            BGP('7g_bg',M(1.0+.03*l/3,540,700)); f=min(l/.34,1); bo=-26*math.sin(min(max((l-.34)/.2,0),1)*math.pi); h=ez((l-.95)/.75); up=ez((l-2.25)/.8); dy=-520*(1-f*f)+bo-150*up; an=14-40*(1-f)-5*up; z=1.0+.14*up+.25*(1-f)
            P('7g_n',MR(M(z,500,700,0,dy),500,700,an)); r=math.radians(an); lx,ly=196,206; hx,hy=500+(lx*math.cos(r)-ly*math.sin(r))*z,700+dy+(lx*math.sin(r)+ly*math.cos(r))*z
            if l>.95: P('7g_b',M(1,0,0,hx+430*(1-h),hy+520*(1-h))); P('7g_f',M(1,0,0,hx+430*(1-h),hy+520*(1-h)))
        elif t<q2:
            w=t-q; e=out(w/.34); z=.98+.05*ez(w/3)+.10*ez((t-SP['n9'][3]+.3)/2.4); cx,cy=560,760+330*ez((t-SP['n9'][3]+.3)/2.4); m=M(z,cx,cy,0,900*(1-e)+br); BGP('7p_bg',M(1.0)); P('7p_n',MR(m,540,800,-1.5)); P('7p_t',MR(m,540,800,-1.5))
            for i,a in((0,SP['n9'][0]),(7,SP['n9'][1]),(12,SP['n9'][3]),(13,SP['n9'][4]),(14,SP['n9'][5])):
                k=(t-a-.10)/.34
                if k>0: E.wipe(im,f'7p_r{i}',MR(m,540,800,-1.5),min(k,1))
        else: w=t-q2; z=1.05+.05*ez(w/2.4); BGP('bC_bg',M(1.06,560,600,20,0)); m=M(z,540,700,0,br); face('7','o2',m,(w*0+(q2-C0)+1.5,),'o' if w<.22 else 'u')
    elif c==8:
        q=V['d4']-.24; q2=V['d4']+LEN['d4']+.12; tt=t if t<S0 else S0 if t<S0+.5 else t
        if t<q:
            z=1.0+.06*ez((tt-C0)/3.6); BGP('bCl_bg',M(1.05+.02*z,540,600)); m=M(z,540,700,0,math.sin(tt*1.9)*2.2); st=t<V['d3']+1.12; P('8_'+('c' if V['d3']+1.0<t<V['d3']+1.16 else 't' if E.talking('d3',t) and not(t<V['d3']+.12) else 'o' if st else 'u'),m); g='cold'
        elif t<q2: w=t-q; z=1.02+.09*ez(w/2.6); BGP('bW_bg',M(1.05,540,600)); P('8t_h',M(z,520,700,-60*(1-out(w/.45)),50*(1-out(w/.45))+br)); E.dust(im,t); g='warm'
        else: w=t-q2; z=1.04+.03*w; BGP('bW_bg',M(1.06,500,600)); P('8w_'+('c' if w<.10 else 'o'),M(z,540,700,0,br)); E.dust(im,t); g='warm'
    elif c==9:
        q=V['n11']-.18; PC_=1.18 # 한 걸음 주기(초)
        if t<q:
            w=l/(q-C0); BGP('9_bg',M(1.0+.05*w,540,470)); i=int(l/PC_*4)%4; f=(l/PC_*4)%1; lift=-10*math.sin(f*math.pi); pu=lambda y:(y-470)/990
            for n,x,y,s in((f'dh_{i}',756,1010+46*w,.60+.05*w),(f'gg_{i}',430,1130+70*w,.84+.08*w)): z=s/FS; P(n,M(z,540,FY,x-540,y-FY+lift*z))
            E.dust(im,t)
        else:
            w=t-q; ph=(l/PC_/2)%1; sp=300/(PC_*2); e=out(w/.40)
            def leg(ph0): # 발 위치: 디딜 때 뒤로 흐르고, 반 주기 동안 앞으로 옮김
                x=(ph+ph0)%1
                if x<.5: k=x/.5; return 150-300*k,0,0
                k=(x-.5)/.5; kk=k*k*(3-2*k); return -150+300*kk,-46*math.sin(k*math.pi),(-16*math.sin(k*math.pi) if k<.5 else -16*math.sin(k*math.pi)*(1-k)*1.2)
            A=E.new(); B=E.new(); off=-(l*300/PC_)%300
            E.put(A,'9a_bg',M(1)); [PUT(A,'9a_s',M(1,0,0,off-300+k_,0)) for k_ in(0,900)]; E.put(B,'9b_bg',M(1)); [PUT(B,'9b_s',M(1,0,0,off-300+k_,0)) for k_ in(0,900)]
            (x1,y1,r1),(x2,y2,r2)=leg(0),leg(.5)
            for I,bx,by,f,n,sc in((A,520,566,'9l_gf','9l_gn',1.0),(B,540,1146,'9l_df','9l_dn',1.0)):
                if I is A: PUT(I,'9l_cf',MR(M(1,540,1100,bx-120+x2*.9-540,by-12+y2*.6-1100),540,1100,0))
                PUT(I,f,MR(M(sc,540,1100,bx-46+x1-540,by-10+y1-1100),540,1100,r1)); PUT(I,n,MR(M(sc,540,1100,bx+x2-540,by+y2-1100),540,1100,r2))
                if I is A: PUT(I,'9l_cn',M(1,540,1100,bx+150+x1*.9-540,by+4+y1*.6-1100))
            A=cv2.LUT(A,E.grades['neutral']); S_=640; dy=int(700*(1-e)); im[:S_]=A[:S_]; im[S_:]=B[S_:]
            if e<1: im[:S_]=cv2.addWeighted(A[:S_],e,np.zeros_like(A[:S_]),1-e,0); im[S_:]=cv2.addWeighted(B[S_:],e,np.zeros_like(B[S_:]),1-e,0)
            P('9_sp',M(1.0)); E.dust(im,t)
        g='warm'
    elif c==10:
        q=V['d6']-.30; a1=SP['d5'][1]-.12; a2=SP['d6'][1]-.05; k=ez((t-a1)/.75); kk=ez((t-a2)/1.15); e=ez((t-a1+.25)/1.5); z=1.24+.03*(t-C0)+.52*e-.34*kk; cam.update(z=z,cx=640-100*e,cy=640+250*e-10*kk,dx=-88*(1-e),dy=60-200*e+20*kk); BGP('sN_bg',CM()); P('cars_1',CM()); sig(1); P('10_hl',CM(),.85+.15*math.sin(t*3.1)); sw=br
        for i in range(4):
            b=t-(SP['d6'][2]-.10+i*.16)
            if b>0: P(f'10_s{i}',CM(),min(1,b/.2))
        p=7.7+(11.75-7.7)*kk; st=int((p-7.7)/.5)%4 if 0<kk<1 else -1; dy=-9*abs(math.sin((p-7.7)*math.pi)) if 0<kk<1 else 0
        if k<1: fig('dw_n',7.7,0,1,sw,1-k)
        if k>0: fig('gn_a' if kk<=0 else ('gn_b' if kk>=1 else f'gw_{st}'),p,0,1,sw*.6+dy,k)
        if t>SP['d6'][2]: E.dust(im,t)
        g='neutral'
    elif c==11:
        q=V['n13']-.28
        if t<q:
            z=1.0+.05*l/5; BGP('bWr_bg',M(1.03+.02*l/5,540,600)); P('11_sg',M(1)); P('11_on',M(1),.9+.1*math.sin(t*9)); seg7(im,'23',196,-30+SGT*.86,58)
            s=t>SP['n12'][1]-.15; P('11d_'+('c' if E.blink(l,(1.3,)) else 's' if s else 'o'),M(z,540,800,0,-br)); P('11g_'+('c' if E.blink(l,(.9,)) else 'e' if E.blink(l,(3.5,)) else 'd' if s else 'o'),M(z,540,800,0,br)); E.dust(im,t)
        else:
            w=t-q; z=1.10-.08*out(w/.5)+.05*ez(w/3.6); BGP('11c_bg',M(1.02+.03*ez(w/3.6),540,760)); k=out(w/.38); P('11c_'+('c' if E.blink(w,(1.5,)) else 'o'),M(z,540,760,0,br+40*(1-k)),min(1,k*1.6)); E.dust(im,t)
        g='warm'
    elif c==12:
        q=V['t2']-.24; r0=V['n14']+.35; r1=q-.05; n8=max(1,8-int((t-SP['n14'][1]+.05)/((r1-SP['n14'][1])/8))) if t>=SP['n14'][1]-.05 else 9
        if t<q:
            w=l/(q-C0); red=t>V['n14']+.55; e=ez((t-SP['n14'][1]+.45)/1.1); cam.update(z=1.16+.24*e+.05*w,cx=640-80*e,cy=640+370*e,dx=-70*(1-e),dy=52-160*e); BGP('sW_bg',CM()); P('cars_1',CM()); sig(red,'' if red else '1')
            if n8<9: a=(t-SP['n14'][1]+.05)%((r1-SP['n14'][1])/8); P(f'12_{n8}',M(1.0+.10*math.exp(-a*10),540,230,-110,-36),min(1,a/.08)*.94)
            p=11.7+4.0*min(max((t-C0)/(q-C0),0),1); pc=.92; i=int(l/pc*4)%4; f=(l/pc*4)%1; fig('cs',12.9,-1.24,.98,0); fig(f'dg_{(1,2,1,0)[i]}',p-.15,.62,1,-9*math.sin(f*math.pi)); fig(f'gw_{i}',p,-.02,1.06,-10*math.sin(f*math.pi)); E.dust(im,t)
        else:
            w=t-q; z=1.0+.05*ez(w/2.4); m=M(z,540,640,0,92); BGP('12t_bg',M(1)); face('12t','t2',M(z,540,640,0,92+br),(9,),'o' if w<.1 else 't'); P('12t_fg',m); P('12t_arm',MR(M(z,540,640,0,92+br),770,900,6*math.sin(t*8)),1); E.dust(im,t)
        g='warm'
    elif c==13:
        q=V['n15']-.28
        if t<q: z=1.0+.05*ez(l/2.4); hp=-26*abs(math.sin((t-SP['k1'][1])*6.2))*math.exp(-max(0,t-SP['k1'][1])*.9) if t>SP['k1'][1] else 0; BGP('bW_bg',M(1.04,540,600)); m=M(z,540,760,0,br+hp); tk=E.talking('k1',t); P('13_'+('c' if E.blink(l,(.62,)) else 't' if tk or t>SP['k1'][1]+.3 else 'o'),m); E.dust(im,t)
        else: w=t-q; z=1.0+.08*ez(w/4.4); BGP('bW_bg',M(1.15,540,700,0,-60)); m=M(z,540,800,0,br); P('13h_h',m); sw=1.9*math.sin(w*2.1)*math.exp(-w*.25); mm=MR(m,556,600,sw); P('13h_w',mm); P('13h_c',mm); E.dust(im,t)
        g='warm'
    else:
        q=V['n17']-.30; q2=V['n18']-.34
        if t<q: w=t-C0; z=1.0+.06*ez(w/3); BGP('bS_bg',M(1.05,540,500,30,-60)); m=M(z,540,560); P('3_sg',m); P('3_on',m,.9+.1*math.sin(t*9)); seg7(im,str(31-int(max(0,w-1.15)/.62)),540,560+(SGT-290)*SB*z,64*SB*z)
        else:
            n=max(3,int(29-(t-q)*2.0)); st=.44
            if t<q2:
                w=t-q; cam.update(z=1.22+.05*w/4,cx=640,cy=640,dx=-62-10*w/4,dy=72); BGP('sS_bg',CM()); sig(0,str(n)); ta=SP['n17'][1]-.15; pg=4.3+w*.55
                if t<ta: p=3.0+8.0*ez((w+.3)/(ta-q+.3)); G1=(p,f'gr_{int(t*6)%2}',-.42,-36*abs(math.sin(t*6*math.pi)))
                else: G1=(11.0,'gr_s',-.42,-14*abs(math.sin(min((t-ta)*9,math.pi))))
                i=(2,1,0,1)[int(w/st)%4]; O1=(pg,f'og_{i}',.16,-4*abs(math.sin(w/st*math.pi)))
                for p,n_,mx,dy in sorted((G1,O1)): fig(n_,p,mx,1.0 if n_[0]=='g' else 1.02,dy)
            else:
                w=t-q2; zz=1.0+.055*ez(w/7); BGP('bS_bg',M(1.04+.05*ez(w/7),540,640)); P('14c_sg',M(1)); P('14c_on',M(1),.9+.1*math.sin(t*9)); seg7(im,str(n),900,-34+SGT*.80,54)
                i=(0,1,2,1)[int(w/st)%4]; hp=-7*abs(math.sin(w/st*math.pi)); m=M(zz,540,1100,0,hp); P(f'oG_{i}',m); P(f'gH_{i}',M(zz,540,1100,0,hp*.8))
            for j,(ln_,sp) in enumerate((('14_pt',70),('14_pt2',110))): y=(t*sp)%1920; x=30*math.sin(t*.7+j*2); P(ln_,M(1,540,960,x,y)); P(ln_,M(1,540,960,x,y-1920))
        E.dust(im,t); g='warm'
    return E.grade(im,g,False,t)
def sound(A):
    from scipy.signal import lfilter
    a,p=A.add,A.piano; C=CUTS; SR=A.SR; B_,F_=A.bgm,A.fx; rng=np.random.default_rng(101); f=lambda m:440*2**((m-69)/12); memo={}; S0=V['d3']-.62
    def lp(x,k): return lfilter([1-k],[1,-k],x)
    H=lambda q=.006:rng.uniform(-q,q)
    def gtr(m,d=3.0,v=.3,soft=.55): # 뜯는 줄
        key=(m,d,soft)
        if key not in memo:
            N=max(2,int(round(SR/f(m)-.5))); n=int(d*SR*1.03)+N; x=np.zeros(n); e=lp(rng.uniform(-1,1,N),soft); q=int(N*.22); e=e-.5*np.roll(e,q); x[:N]=e-e.mean(); g=.9965 if m<52 else .9945 if m<64 else .992
            den=np.zeros(N+2); den[0]=1; den[N]=-g*.5; den[N+1]=-g*.5; y=lfilter([1.0],den,x); r=f(m)*(N+.5)/SR; t=np.arange(int(d*SR))*r; y=np.interp(t,np.arange(len(y)),y); y=y/(np.abs(y).max()+1e-9); y+=.35*lp(y,.9); tt=np.arange(len(y))/SR; memo[key]=y*np.minimum(tt/.002,1)*np.minimum((d-tt)/.25,1)*.42
        return memo[key]*v
    def pizz(m,v=.3): y=gtr(m,1.2,1.0,.78); return y*np.exp(-np.arange(len(y))/SR*7)*v*1.7
    def mar(m,v=.3,d=1.3): # 나무 건반: 발걸음 소리 같은 악기
        x=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f(m)*x)*np.exp(-x*5.2)+.30*np.sin(2*np.pi*f(m)*3.93*x+.4)*np.exp(-x*15)+.07*np.sin(2*np.pi*f(m)*9.2*x)*np.exp(-x*34)+A.noise(d,300,2600,110)[:len(x)]*.10)*np.minimum(x/.0025,1)*np.minimum((d-x)/.1,1)*v
    def box(m,v=.2,d=2.8):
        key=('b',m,d)
        if key not in memo: x=np.arange(int(d*SR))/SR; memo[key]=(sum(g*np.sin(2*np.pi*f(m)*r*x+i)*np.exp(-x*q) for i,(r,g,q) in enumerate(((1,1.0,1.9),(2.0,.12,3.4),(3.93,.20,7),(6.72,.07,13))))+A.noise(d,2500,9000,240)[:len(x)]*.08)*np.minimum(x/.002,1)*np.minimum((d-x)/.2,1)
        return memo[key]*v
    def cl(m,d,v): # 클라리넷: 홀수 배음, 살짝 떨림
        x=np.arange(int(d*SR))/SR; vib=.004*np.sin(2*np.pi*5.1*x)*np.minimum(x/.5,1); ph=2*np.pi*f(m)*np.cumsum(1+vib)/SR; o=sum(g*np.sin(k*ph) for k,g in((1,1.0),(2,.05),(3,.36),(4,.04),(5,.17),(7,.08),(9,.03)))
        return lp(o+A.noise(d,1500,6000,.01)[:len(x)]*.010,.45)*np.minimum(x/.06,1)*np.minimum((d-x)/.12,1)*v*(.9+.1*np.sin(np.pi*x/d))
    def bow(ms,d,g,at=.9):
        t=np.arange(int(d*SR))/SR; o=0
        for m in ms:
            for dt in(-.05,.04):
                vib=.0035*np.sin(2*np.pi*4.8*t+rng.random()*6)*np.minimum(t/1.2,1); ph=2*np.pi*f(m+dt)*np.cumsum(1+vib)/SR
                for k in(1,2,3,4,5): o=o+np.sin(k*ph+rng.random()*6)/k**1.9
        return o*g*np.minimum(t/at,1)*np.minimum((d-t)/min(1.0,d*.4),1)
    def steps(t0,ch,b,v,n=4,ins='p'): # 왼발·오른발: 낮은음과 다섯째음이 번갈아
        for k in range(n):
            m=ch[0] if k%2==0 else ch[1]; a(B_,(p(m,b*2.4,v*(1 if k%2==0 else .78)) if ins=='p' else gtr(m,b*3,v*(1.25 if k%2==0 else 1),.68)),max(0,t0+k*b+H()))
            if k%2: [a(B_,(p(q,b*2,v*.40) if ins=='p' else gtr(q,b*2.4,v*.50)),t0+k*b+j*.012+H()) for j,q in enumerate(ch[2])]
    def mel(fn,t0,b,ns,v): [a(B_,fn(m,d*b*1.02,v*rng.uniform(.9,1.0)) if fn is cl else fn(m,v*rng.uniform(.9,1.0)),max(0,t0+o*b+H())) for o,m,d in ns]
    Cm=(48,43,(60,63,67)); Ab=(44,51,(60,63,68)); Fm=(41,48,(60,65,68)); G7=(43,50,(59,62,65)); Eb=(51,46,(63,67,70)); CmW=(48,43,(63,67,72)); AbW=(44,51,(63,68,72)); Bb=(46,53,(62,65,70)); EbG=(43,51,(63,67,70)); Bs=(46,53,(63,65,70))
    # 1) 거북이 걸음: 끝내 닿지 못하는 세 걸음 (다단조) → 빨간불 → 후다닥
    q,q2=SP['n1'][1]-.05,SP['n1'][2]-.06; b=q/4
    for k,m in enumerate((48,43,48,43)): a(B_,pizz(m,.55),k*b); a(B_,mar(m+12,.26),k*b)
    for k,m in enumerate((67,70,72)): a(B_,mar(m,.34),k*b); a(B_,pizz(m,.20),k*b+.005)
    a(B_,p(36,3,.34),q); a(B_,p(42,2.4,.20),q); a(B_,bow((54,57,60),1.2,.010,.08),q)
    r=(60,62,63,65,67,68,70,72,74,75,77,79,80,82,84,86,87,89)
    for k,m in enumerate(r): t_=q2+.04+k*.094; (a(B_,pizz(m,.40),t_),a(B_,mar(m,.16),t_),a(B_,pizz(48 if k%4==0 else 43,.34),t_) if k%2==0 else 0) if t_<C[1]-.05 else 0
    # 2) 경찰과 신호등: 낮은 피아노 걸음에 클라리넷의 물음
    b=(C[3]-C[1])/16
    for i,ch in enumerate((Cm,Ab,Fm,G7)): steps(C[1]+i*4*b,ch,b,.27)
    for i,ns in enumerate(([(0,67,1),(1,70,1),(2,72,1.6)],[(0,75,1),(1,74,1),(2,72,1),(3,68,.9)],[(0,68,1),(1,72,1),(2,74,1.6)],[(0,71,1),(1,74,2.2)])): mel(cl,C[1]+i*4*b,b,ns,.15)
    # 3) 빵빵: 짧게 튀는 낮은 줄 → 사과는 피아노 몇 음
    q=V['d1']-.2
    for k in range(int((q-C[3])/.30)): a(B_,pizz((36,43,42,43)[k%4],.50),C[3]+.1+k*.30); a(B_,mar((48,55,54,55)[k%4],.13),C[3]+.1+k*.30)
    for o,m,g in((.0,48,.26),(.55,63,.15),(1.1,62,.15),(1.65,60,.14)): a(B_,p(m,3.4,g),q+o)
    # 4) 며칠만 더: 피아노, 연필이 멎으면 세 걸음
    b=.62; x0=C[4]+.1
    for i,ch in enumerate((Ab,Cm)): steps(x0+i*4*b,ch,b,.21)
    for o,m in((1,67),(3,68),(5,70),(7,67)): a(B_,box(m+12,.10),x0+o*b)
    q=V['n5']-.1; a(B_,p(41,4,.22),q); a(B_,bow((48,53,56),3.6,.0075,1.2),q); [a(B_,mar(m,.26),SP['n5'][1]+1.15+k*.27) for k,m in enumerate((67,70,72))]
    # 5) 날마다 조금씩: 하루에 한 음씩 올라가고, 네 줄 앞에서 같은 음만
    for k,m in enumerate((70,69,70,72)): a(B_,pizz(m,.34),V['n6']+.1+k*.16)
    a(B_,p(43,3,.18),C[5]+.1); q=V['n6b']-.16; st=(LEN['n6b']+.10)/len(PPOS); sc=(60,62,63,65,67,68,70)
    for i,m in enumerate(sc): t_=q+i*st; a(B_,mar(m,.34+.02*i),t_); a(B_,pizz(m+12,.20),t_); a(B_,pizz(36+(0,7)[i%2],.44),t_); a(B_,pizz(m,.18),t_+st/2)
    q=V['n7']; a(B_,bow((48,51,55),LEN['n7']+.4,.0085,1.0),q-.25); a(B_,p(36,4,.22),q-.25)
    for k,m in enumerate((67,70,72,74)): t_=q+.72+k*.40; a(B_,mar(m,.40),t_); a(B_,box(m+12,.11),t_)
    T2=SP['n7'][1]
    for o in(.10,.72): a(B_,mar(58,.34),T2+o); a(B_,p(46,2.6,.20),T2+o); a(B_,p(57,2.6,.11),T2+o)
    # 6) 수첩: 드문 피아노와 오르골. 31초 세 번은 같은 음
    x0=C[6]; 
    for o,m,g in((.45,48,.22),(1.2,63,.13),(1.9,67,.12),(2.7,44,.19)): a(B_,p(m,4.2,g),x0+o)
    for k,(t_,m) in enumerate(((SP['n9'][0],79),(SP['n9'][1],75),(SP['n9'][3],70),(SP['n9'][4],70),(SP['n9'][5],70))): a(B_,box(m,.17),t_+.12); a(B_,p(m-12,3,.14),t_+.12); a(B_,p((44,41,43,43,43)[k],3.4,.17),t_+.12)
    a(B_,bow((43,50,53,59),S0-V['n9']-1.2,.0085,2.6),V['n9']+1.3)
    # 7) 우리 딸 걸음: 내림마장조로 풀림
    a(B_,p(36,4.4,.20),V['d3']+.05); a(B_,p(60,4,.12),SP['d3'][1]); k=V['d4']-.24
    for i,m in enumerate((39,51,58,63,67,70,75,79,82)): a(B_,p(m,4.6,.27 if i<3 else .20),k+i*.055)
    a(B_,bow((51,58,63,67,70),C[8]-k+1.0,.0125,.7),k); [a(B_,box(m,.12),k+.9+i*.42) for i,m in enumerate((79,82,84,87))]
    # 8) 나란한 두 걸음: 걸음 주기(1.18초)에 맞춘 피아노, 클라리넷이 네 걸음을 처음으로 끝까지
    b=.59; x0=C[8]
    for i,ch in enumerate((Eb,CmW,AbW,Bb)): steps(x0+i*4*b,ch,b,.27); a(B_,bow(ch[2],4*b+.8,.0075),x0+i*4*b)
    steps(x0+16*b,Eb,b,.22,2)
    for i,ns in enumerate(([(0,67,1),(1,70,1),(2,72,1),(3,75,1)],[(0,74,1.5),(1.5,72,.5),(2,70,2)],[(0,72,1),(1,75,1),(2,77,1),(3,75,1)],[(0,74,1.5),(1.5,70,.5),(2,65,2)])): mel(cl,x0+i*4*b,b,ns,.16); mel(lambda m,v:box(m+12,v),x0+i*4*b,b,ns,.06)
    # 9) 혼자 서 있는 아이: 얇은 현과 높은 오르골 → 네 줄 앞까지
    x0=C[9]; a(B_,bow((48,55,63),3.2,.0085,1.2),x0); a(B_,p(48,4.4,.20),x0+.2); q=SP['d5'][1]-.12; a(B_,p(44,4.6,.24),q); a(B_,bow((44,56,60,63,67),V['d6']-q+.6,.010,1.0),q); [a(B_,box(m,.15),q+.25+i*.72) for i,m in enumerate((84,82,79,75,77,74))]
    q=SP['d6'][1]-.05; a(B_,p(46,4,.20),q); a(B_,bow((46,58,62,65),C[10]-q+.5,.011,1.0),q); [a(B_,mar(m,.22),q+.12+i*.26) for i,m in enumerate((58,60,62,65))]
    for k,m in enumerate((67,70,72,74)): t_=SP['d6'][2]-.10+k*.16; a(B_,mar(m,.34),t_); a(B_,box(m+12,.13),t_)
    # 10) 학교 가는 날: 기타로 밝게, 길 한가운데에서 현이 차오름
    x0=C[10]; q=V['n13']-.28; b=(q-x0)/8
    for i,ch in enumerate((Eb,AbW)): steps(x0+i*4*b,ch,b,.30,ins='g')
    for i,ns in enumerate(([(0,67,1),(1,70,1),(2,72,1),(3,75,1)],[(0,77,1.5),(1.5,75,.5),(2,72,1.6)])): mel(cl,x0+i*4*b,b,ns,.17)
    a(B_,p(39,5,.34),q); a(B_,p(51,5,.24),q); a(B_,bow((51,58,63,67,70,75),C[11]-q+.7,.0135,.6),q); [a(B_,p(m,3.4,.24),q+.35+i*.44) for i,m in enumerate((70,75,77,79,82,79,77))]
    # 11) 8초: 한 걸음에 한 음, 여덟 걸음
    x0=C[11]; r1=V['t2']-.29; t8=SP['n14'][1]-.05; sb=(r1-t8)/8; a(B_,bow((46,53,58,63),t8-x0+.6,.009,.8),x0); a(B_,p(46,4,.20),x0+.1)
    for k,(m,lo) in enumerate(((67,51),(70,46),(72,51),(75,46),(74,44),(72,51),(75,46),(77,46))): t_=t8+k*sb; a(B_,p(m,3,.27),t_); a(B_,box(m+12,.13),t_); a(B_,p(lo,2.4,.24),t_); a(B_,mar(lo+12,.16),t_)
    for k,(ms,o,d) in enumerate((((51,58,63,67),0,2),((48,60,63,67),2,2),((44,56,60,63,68),4,2),((46,58,62,65,70),6,2.6))): a(B_,bow(ms,d*sb+.5,.0085+.0016*k,.35),t8+o*sb)
    for i,m in enumerate((46,53,58,63,65,70)): a(B_,gtr(m,2.6,.30,.6),V['t2']-.24+i*.05)
    a(B_,bow((58,63,65,70),C[12]-V['t2']+.6,.010,.4),V['t2']-.2)
    # 12) 다 건넜어: 네 번째 음에 닿음
    k=SP['k1'][1]-.04; a(B_,p(39,5,.40),k); a(B_,p(51,5,.28),k); a(B_,bow((51,58,63,67,70,75),3.0,.016,.25),k)
    for i,m in enumerate((63,67,70,75,79,82,87)): a(B_,p(m,3.6,.26),k+i*.06); a(B_,box(m+12 if m<80 else m,.10),k+i*.06)
    q=V['n15']-.28; b=(C[13]-q)/8
    for i,ch in enumerate((AbW,Bb)): steps(q+i*4*b,ch,b,.20); a(B_,bow(ch[2],4*b+.8,.008),q+i*4*b)
    for o,m,d in((0,72,1),(1,75,1),(2,77,2),(4,74,1.5),(5.5,72,.5),(6,70,2)): a(B_,box(m,.17),q+o*b); a(B_,p(m,3,.15),q+o*b)
    # 13) 봄: 기타와 클라리넷으로 가볍게, 마지막은 할머니 걸음으로 느려짐
    x0=C[13]; q2=V['n18']-.34; b=(q2-x0)/12
    for i,ch in enumerate((Eb,CmW,AbW)): steps(x0+i*4*b,ch,b,.30,ins='g')
    for i,ns in enumerate(([(0,67,1),(1,70,1),(2,72,1),(3,75,1)],[(0,74,1.5),(1.5,72,.5),(2,70,1),(3,72,1)],[(0,72,1),(1,75,1),(2,77,1),(3,79,1)])): mel(cl,x0+i*4*b,b,ns,.16); mel(lambda m,v:box(m+12,v),x0+i*4*b,b,ns,.07)
    bs=(.62,.66,.74); t0=q2
    for i,(ch,ns) in enumerate(((Bs,[(0,77,1),(1,75,1),(2,74,1),(3,70,1)]),(Eb,[(0,67,1),(1,70,1),(2,72,1),(3,75,1)]))): b=bs[i]; steps(t0,ch,b,.24,ins='g'); a(B_,bow(ch[2],4*b+1.2,.0095),t0); [ (a(B_,box(m,.17),t0+o*b),a(B_,p(m,3.4,.17),t0+o*b)) for o,m,d in ns]; t0+=4*b
    t0=min(t0,C[14]-2.2)
    for i,m in enumerate((39,51,58,63,67,70,77)): a(B_,gtr(m,4,.27,.6),t0+i*.08)
    a(B_,box(87,.13),t0+.75); a(B_,bow((51,58,63,67),3.0,.010,.5),t0)
    A.bgm_env=([0,SP['n1'][1]-.06,SP['n1'][2]-.07,SP['n1'][2]-.05,C[1],C[1]+.2,C[3]-.1,C[3]+.1,V['d1']-.3,V['d1'],C[5],C[6],V['n9'],S0-1.05,S0-.12,S0-.02,S0+.44,S0+.46,V['d4']-.26,V['d4']-.2,C[8],C[9]-.4,C[9]+.3,C[10],V['n13']-.3,C[11],SP['n14'][1],V['t2']-.3,C[12],C[13],C[14]],[1.3,1.3,1.1,1.35,1.3,1.1,1.1,1.1,1.0,.95,1.15,1.1,1.05,1.0,.30,0,0,.9,.9,1.3,1.15,1.1,1.0,1.1,1.15,1.05,1.15,1.2,1.15,1.1,1.1]); A.silence=[(S0,S0+.5)]
    # ---- 효과음 ----
    def traffic(t0,t1,g,lo=70,hi=420): d=t1-t0; n=int(d*SR); x=np.arange(n)/SR; z=A.noise(d,lo,hi,.0001)[:n]; w=.7+.3*np.sin(2*np.pi*x/5.3+1); a(F_,z*w*np.minimum(x/.4,1)*np.minimum((d-x)/.4,1),t0,g)
    def step(t0,g,hard=0): a(F_,A.noise(.09,250 if not hard else 500,2400 if not hard else 5200,48),t0,g); x=np.arange(int(.09*SR))/SR; a(F_,np.sin(2*np.pi*(120 if not hard else 170)*x)*np.exp(-x*52),t0,g*.7)
    def tap(t0,g): x=np.arange(int(.10*SR))/SR; a(F_,(np.sin(2*np.pi*640*x)*np.exp(-x*70)+.5*np.sin(2*np.pi*1420*x)*np.exp(-x*110))*np.minimum(x/.0015,1),t0,g); a(F_,A.noise(.05,900,5200,90),t0,g*.5)
    def horn(t0,d,g,r=1.0): x=np.arange(int(d*SR))/SR; o=sum(w*np.sin(2*np.pi*h*r*k*x) for h in(392,494) for k,w in((1,.8),(2,.6),(3,.45),(4,.28),(5,.18),(6,.10))); a(F_,np.tanh(o*.9)*np.minimum(x/.012,1)*np.minimum((d-x)/.05,1),t0,g)
    def whistle(t0,d,g): x=np.arange(int(d*SR))/SR; tr=.5+.5*np.sign(np.sin(2*np.pi*27*x)); w=2750+70*tr; o=np.sin(2*np.pi*np.cumsum(w)/SR)+.25*np.sin(4*np.pi*np.cumsum(w)/SR); a(F_,(o*(.55+.45*lp(tr,.985))+A.noise(d,2000,6500,.01)[:len(x)]*.20)*np.minimum(x/.02,1)*np.minimum((d-x)/.05,1),t0,g)
    def tick(t0,g,hz=1900): x=np.arange(int(.035*SR))/SR; a(F_,np.sin(2*np.pi*hz*x)*np.exp(-x*120)*np.minimum(x/.001,1),t0,g)
    def dong(t0,g,hz=330): x=np.arange(int(.5*SR))/SR; a(F_,(np.sin(2*np.pi*hz*x)+.4*np.sin(2*np.pi*hz*1.5*x))*np.exp(-x*8)*np.minimum(x/.004,1),t0,g)
    def paper(t0,g,d=.35): n=int(d*SR); x=np.arange(n)/n; e=np.repeat(rng.uniform(.1,1,n//500+1),500)[:n]; a(F_,A.noise(d,1500,8500,1.0)[:n]*np.sin(np.pi*x)**.8*lp(e,.99),t0,g)
    def slap(t0,g): a(F_,A.noise(.10,700,6500,55),t0,g); x=np.arange(int(.09*SR))/SR; a(F_,np.sin(2*np.pi*150*x)*np.exp(-x*48),t0,g*.8)
    def scrib(t0,d,g): n=int(d*SR); x=np.arange(n)/SR; e=np.abs(np.sin(2*np.pi*4.4*x))**.6*lp(np.repeat(rng.uniform(.3,1,n//900+1),900)[:n],.98); a(F_,A.noise(d,1800,7600,.01)[:n]*e*np.minimum(x/.03,1)*np.minimum((d-x)/.05,1),t0,g)
    def bird(t0,g,r=1.0):
        for j in range(3): d=.085; x=np.arange(int(d*SR))/SR; w=(3300+1100*np.sin(np.pi*x/d)+260*j)*r; a(F_,np.sin(2*np.pi*np.cumsum(w)/SR)*np.sin(np.pi*x/d)**1.4,t0+j*.125,g*(1-.2*j))
    def whoosh(t0,d,g): n=int(d*SR); x=np.arange(n)/n; a(F_,lp(A.noise(d,200,2600,.01)[:n],.3)*np.sin(np.pi*x)**2,t0,g)
    def breeze(t0,t1,g): d=t1-t0; a(F_,A.wind(d),t0,g)
    # 1 횡단보도: 바쁜 발소리, 깜빡이는 초, 빨간불과 경적, 뛰는 구두
    q,q2=SP['n1'][1]-.05,SP['n1'][2]-.06; traffic(0,C[3],.11)
    t=.02
    while t<1.75: step(t,rng.uniform(.020,.05)*(1-.35*t),1); t+=rng.uniform(.035,.075)
    for k in range(4): step(.10+k*.57,.085,1)
    for k in range(9): tick(.05+k*.25,.035,1500)
    dong(q+.02,.13,300); horn(q+.16,.20,.040); horn(q+.46,.34,.046); horn(q+.62,.42,.026,1.12)
    k=0
    while q2+k*.078*2<C[1]-.05: step(q2+k*.156,.07+.016*k,1); k+=1
    whoosh(C[1]-.62,.7,.16)
    # 2·3
    a(F_,A.noise(.12,900,4200,40),SP['n2'][1]-.02,.06); [tick(V['n4']-.05+k*.62,.05,1500) for k in range(3)]; dong(SP['n4'][1]-.10,.10,300); traffic(C[3],C[5],.085)
    # 4 경적
    horn(C[3]+.02,.16,.060); horn(V['t1']+.62,.16,.030); horn(V['t1']+1.66,.30,.045); d=V['d1']-C[3]-.2; x=np.arange(int(d*SR))/SR; a(F_,lp(np.sign(np.sin(2*np.pi*31*x)),.97)*(.8+.2*np.sin(2*np.pi*6*x))*np.minimum((d-x)/.3,1),C[3],.035)
    horn(V['d1']+.55,.22,.018,1.12)
    # 5 수첩
    breeze(C[4],C[5],.05); tick(V['n5']-.05,.13,2400); scrib(SP['n5'][1]-.10,1.05,.13)
    # 6 달력과 걸음
    traffic(C[5],C[6],.06); q=V['n6b']-.16
    for i in range(7): paper(q+i*st-.03,.055,.16); step(q+i*st+.02,.09,1)
    for o in(.10,.72): paper(T2+o-.03,.055,.16); step(T2+o-.06,.10,1)
    # 7 툭 떨어진 수첩
    breeze(C[6],V['n9'],.07); slap(C[6]+.34,.30); a(F_,A.noise(.06,900,5000,60),C[6]+.54,.06); paper(C[6]+1.62,.08,.4); paper(V['n9']-.34,.10,.5)
    for t_ in(SP['n9'][0],SP['n9'][1],SP['n9'][3],SP['n9'][4],SP['n9'][5]): scrib(t_+.10,.32,.085)
    # 9 목발과 구두, 같은 박자
    x0=C[8]; qq=V['n11']-.18; k=0
    while x0+k*1.18<C[9]-.15:
        t_=x0+k*1.18
        if t_<qq: [tap(t_+.02+o,.10) for o in(0,.03)]; step(t_+.30,.055); step(t_+.89,.055); step(t_+.32,.03,1); step(t_+.90,.03,1)
        else: [tap(t_+.02+o,.09) for o in(0,.02)]; step(t_+.02,.08,1)
        k+=1
    d=C[9]-C[8]; x=np.arange(int(d*SR))/SR; a(F_,np.sin(2*np.pi*120*x)*.5+A.noise(d,200,900,.0001)[:len(x)],C[8],.010)
    # 10
    dong(C[9]+.05,.09,300); traffic(C[9],C[10],.07,50,260); breeze(C[9],C[10],.05); q=SP['d6'][1]-.05
    for k in range(4): [tap(q+.10+k*.28+o,.07) for o in(0,.03)]
    # 11
    bird(C[10]+.5,.020); bird(C[10]+2.1,.016,1.12); [tick(C[10]+.3+k*1.0,.022,1500) for k in range(4)]; breeze(C[10],C[11],.04); whistle(V['n13']-.20,.26,.050); whistle(V['n13']+.10,.0001+.52,.045); step(V['n13']-.34,.10,1)
    d=.9; x=np.arange(int(d*SR))/SR; a(F_,A.noise(d,1400,3600,2.4)[:len(x)]*np.minimum(x/.1,1),V['n13']+.05,.020)
    # 12 경적 없는 8초
    dong(V['n14']+.55,.09,300); q=V['t2']-.24; k=0
    while C[11]+k*.92<q-.05: t_=C[11]+k*.92; [tap(t_+.02+o,.085) for o in(0,.03)]; step(t_+.25,.06); step(t_+.70,.06); k+=1
    bird(V['t2']+1.25,.014)
    # 13
    [step(SP['k1'][1]+o,.07) for o in(.02,.36,.66)]; bird(V['k1']+.1,.018); breeze(C[12],C[14],.045); tick(V['n15']+.9,.03,2400)
    # 14 봄
    for o,r in((.5,1),(1.9,1.1),(4.2,.95),(6.6,1.08),(9.3,1)): bird(C[13]+o,.018,r)
    [tick(C[13]+.5+k*.5,.018,1500) for k in range(5)]; q=V['n17']-.30; t=q
    while t<SP['n17'][1]-.2: step(t,.055,1); t+=1/6
    t=V['n18']-.34
    while t<C[14]-.9: step(t,.040); step(t+.05,.030); t+=.44
    k=0
    while V['n18']-.34+k*.88<C[14]-.9: tap(V['n18']-.34+k*.88+.06,.05); k+=1
if __name__=='__main__':
    print(CUTS); [print(k,v,round(LEN[k],2)) for k,v in V.items()]
