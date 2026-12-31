"""해돋이 사진마다 딴 데만 본 남편 (2026-12-31)"""
import sys,os,math,wave; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lines import *
from draw import *
_d=os.path.dirname(os.path.abspath(__file__))
def _wav(k):
    w=wave.open(f'{_d}/voice/{k}.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768,w.getframerate()
# (컷별 대사, 앞 여백, 뒤 여백, 대사 사이)
PLAN=[(['n1','n2'],.12,.40,[.22]),(['n3','n4'],.30,.62,[.34]),(['n5','p1'],.28,.38,[.30]),(['n6','n6b'],.32,.62,[.42]),(['n7','w1'],.40,.45,[.62]),(['h1','n8'],.95,.75,[1.15]),
(['n9','k1','w2'],.30,.70,[.30,.62]),(['n10','k2'],.42,.75,[1.02]),(['n11','n12'],.42,.95,[.42]),(['w3','h2'],.40,.30,[.75]),(['h3'],.62,.95,[]),(['n13','p2'],.55,.45,[.62]),(['n14'],.62,3.5,[])]
TXT={'n1':['남편은<br><b>해돋이 사진</b>마다','혼자, <b>딴 데</b>를<br>봤습니다'],'n2':['30년 동안 찍은','<b>서른 장</b> 전부요'],
'n3':['우리 부부는 새벽마다','<b>두부</b>를 만듭니다'],'n4':['남편은 저한테<br><b>눈길 한 번</b> 안 주고','<b>안경</b>만 닦았죠'],
'n5':['쉬는 날은<br>1년에 <b>딱 하루</b>','1월 1일이면<br><b>바닷가</b>에 갔습니다'],'p1':['“아버님! 또,<br><b>딴 데</b> 보시네!”','“여기요, 여기!”'],
'n6':['어떤 해는 <b>왼쪽</b>','어떤 해는 <b>오른쪽</b>','꼭, <b>누굴 찾는</b><br>사람처럼요'],'n6b':['속이 상해서','사진은 받자마자<br><b>서랍</b>에 넣어 버렸습니다'],
'n7':['그러다<br><b>12월 31일</b> 밤','30년을 참다가','결국, 물었습니다'],'w1':['“거기… <b>보고 싶은<br>사람</b>이라도, 있어요?”'],'h1':['“…응.”','“<b>있지</b>.”'],'n8':['대답은…','<b>그게 다</b>였습니다'],
'n9':['사진을 다<br><b>버리려고</b> 꺼냈는데','손자가 물었습니다'],'k1':['“할머니!”','“할아버지,<br><b>누구 보는</b> 거야?”'],'w2':['“할미는…”','“<b>모르는 사람</b>이야.”'],
'n10':['아이가 손가락으로','그 <b>눈길</b>을<br>따라갔습니다'],'k2':['“에이,<br><b>할머니잖아!</b>”'],'n11':['제가 <b>왼쪽</b>에 선 해엔<br><b>왼쪽</b>을','<b>오른쪽</b>에 선 해엔<br><b>오른쪽</b>을'],'n12':['서른 장 전부…','<b>저를</b> 보고 있었습니다'],
'w3':['“맨날 보는 얼굴을…”','“뭐 하러<br>거기까지 가서 봐요.”'],'h2':['“가게선, 안경에<br><b>김이 서려서</b>…”','“닦아도, 닦아도…”','“당신이 <b>안 보여</b>.”'],'h3':['“거기선…”','“<b>환하게</b>,<br>보이거든.”'],
'n13':['그리고<br><b>1월 1일</b> 아침'],'p2':['“자, 여기 보세요!”','“하나, 둘…”','“아이고!”','“이번엔, <b>두 분 다</b>…<br>딴 데 보시네!”'],'n14':['서른한 번째 사진엔…','<b>앞을 본 사람</b>이<br>아무도 없습니다']}
SPLIT={'n1':[1.92],'n2':[1.60],'n3':[2.36],'n4':[2.50],'n5':[2.54],'p1':[2.42],'n6':[1.22,2.80],'n6b':[1.34],'n7':[2.26,3.80],'h1':[1.26],'n8':[1.24],'n9':[2.14],'k1':[1.26],'w2':[1.26],'n10':[1.56],'n11':[2.70],'n12':[1.94],'w3':[1.92],'h2':[3.04,4.42],'h3':[1.20],'p2':[1.06,3.06,3.62],'n14':[2.14]}
KIND={'k2':'big'}
CUTS=[0]; V={}; CAPS=[]; SP={}; LEN={}
if all(os.path.exists(f'{_d}/voice/{k}.wav') for k in LINES):
    for ks,a,b,mm in PLAN:
        t=CUTS[-1]+a
        for i,k in enumerate(ks):
            x,sr=_wav(k); D=len(x)/sr; LEN[k]=D; V[k]=round(t,2); c=TXT[k]; sp=[0]+list(SPLIT.get(k,[])); assert len(sp)==len(c),k
            SP[k]=[round(V[k]+s,2) for s in sp]; m=mm[i] if i<len(ks)-1 else 0; sp.append(D+(min(m-.06,.24) if i<len(ks)-1 else min(b-.05,.45)))
            for j,h in enumerate(c): CAPS.append((V[k]+sp[j],V[k]+sp[j+1]-(.05 if j<len(c)-1 else 0),h,KIND.get(k,'say' if LINES[k][0]!='narr' else 'n')))
            t+=D+(m if i<len(ks)-1 else b)
        CUTS.append(round(t,2))
FADES=(5,7,11,12,13)
L={}
def faces(p,f,x,y,s,st):
    for n,k in st.items(): L[f'{p}_{n}']=T(x,y,s,f(uid=f'{p}{n}',**k))
# 1 겹쳐 떨어지는 해돋이 사진 (남편 쪽만 보임)
P1=[(2025,-1),(2020,1),(2016,-1),(2011,1),(2007,-1),(2003,1),(1998,-1),(1996,1)]
L['1_bg']=woodtop(TC_)
for i,(y,s) in enumerate(P1): L[f'1_p{i}']=T(540+s*400,664,1,prt(y,s,f'a{i}',w=1780,h=1200,z=1.62,cy=30))
# 2 두부 가게
L['2_bg']=shopbg(PC); L['2_fg']=stove(PC)+T(300,1006,1,holdtofu(PC))+T(748,1092,1,paddle())+T(700,806,1,grip())
faces('2h',lambda **k:hus(apron=1,**k),812,600,.92,dict(o=dict(eo=.6,look=(-9,3),turn=-6),c=dict(eo=.1,turn=-6))); L['2_f']=T(812,600,.92,lensfog(-6,uid='f2'))
faces('2w',lambda **k:wife(apron=1,**k),290,640,.9,dict(o=dict(eo=.62,look=(3,8),mouth='flat'),s=dict(eo=.85,look=(10,0),turn=7,mouth='flat',brow=4),c=dict(eo=.1,mouth='flat')))
L['2b_bg']=G(shopbg(PC),'b10')+G(T(170,800,.66,wife(h=2000,apron=1,uid='2bw',eo=.8,look=(9,-1),turn=6,mouth='flat')),'b4')
faces('2b',lambda **k:hus(apron=1,**k),580,640,1.34,dict(o=dict(eo=.66,look=(-11,3)),c=dict(eo=.1)))
for n,s in(('l',-1),('r',1)): L['2b_f'+n]=T(580,640,1.34,lensfog(0,s,uid='b'+n))
HBX,HBY=580+57*1.34,640+8*1.34; L['2b_h']=T(HBX-14,HBY-20,1.5,clothhand())
# 3 바닷가 / 사진사
L['3_bg']=sea(BC); L['3_ph']=T(880,1210,1.02,camback())
faces('3w',wifefull,300,560,.60,dict(o=dict(eo=.85,mouth='smile'),c=dict(eo=.1,mouth='smile'),s=dict(eo=.8,mouth='flat',look=(9,0),turn=7,brow=4)))
faces('3h',husfull,590,540,.60,dict(o=dict(eo=.62,look=(-11,1),turn=-9),c=dict(eo=.1,turn=-9)))
L['3b_bg']=G(village(BC),'b4'); L['3b_u']=upperarm(752,1016,900,1176); L['3b_a']=wavearm(884,800,900,1176)
faces('3b',lambda **k:camman(**k),470,620,1.14,dict(o=dict(eo=.72,look=(3,1),turn=3,grin=1),t=dict(eo=.8,look=(3,1),turn=3,mouth='talk'),c=dict(eo=.1,turn=3,grin=1)))
# 4 왼쪽·오른쪽 / 서랍     9 다시 보는 같은 두 장
Y4=((2007,-1),(2011,1)); W4=((90,64,990,612),(90,672,990,1220))
def frames(sh): return ''.join(rc(x0-22+6,y0-22+16,x1-x0+44,y1-y0+44,'#05070c',5,f'opacity="{sh}" filter="url(#b22)"')+rc(x0-22,y0-22,x1-x0+44,y1-y0+44,'#fbf8ef',6,'stroke="#d8d0bd" stroke-width="2"') for x0,y0,x1,y1 in W4)
L['4_bg']=woodtop(TC_); L['9_bg']=woodtop(TW_)
for i,(y,s) in enumerate(Y4):
    L[f'4_c{i}']=T(540,960,1,pic(y,s,f'c{i}')); x0,y0,x1,y1=W4[i]
    L[f'4_w{i}']=rc(x0-22+6,y0-22+16,x1-x0+44,y1-y0+44,'#05070c',5,'opacity=".45" filter="url(#b22)"')+rc(x0-22,y0-22,x1-x0+44,y1-y0+44,'#fbf8ef',6,'stroke="#d8d0bd" stroke-width="2"')
L['4_q']=tx(0,0,190,'#ffd24d','?',KR,x2='stroke="#1a1410" stroke-width="22" paint-order="stroke" stroke-linejoin="round"').replace('x="0" y="0"','x="540" y="960"')
L['4d_dr']=drawer(RC); L['4d_ct']=cabtop(RC); L['4d_p']=T(500,890,.36,pback(),-8); L['4d_h']=T(560,860,1,droparm())
# 5 12월 31일 밤, 텔레비전 앞
L['5_bg']=livroom(RC); L['5_fg']=lowtable(RC); L['5_gl']=tvglow(); L['5_h']=T(812,986,.92,wipe2()); L['5_h2']=T(812,986,.92,wipe2f())
faces('5w',wife,262,650,.92,dict(o=dict(eo=.6,mouth='flat',look=(0,7)),t=dict(eo=.62,mouth='talk',look=(3,7)),c=dict(eo=.1,mouth='flat'),d=dict(eo=.5,mouth='flat',look=(-3,9),brow=-6)))
faces('5h',lambda **k:hus(gl=0,**k),812,620,.92,dict(o=dict(eo=.5,look=(0,8)),c=dict(eo=.1)))
# 6 있지 / 그게 다였습니다
L['6_bg']=G(livroom(RC,cal=0),'b10'); L['6_h']=T(540,1130,1.12,wipe2()); L['6_h2']=T(540,1130,1.12,wipe2f())
faces('6',lambda **k:hus(gl=0,**k),540,600,1.26,dict(o=dict(eo=.52,look=(0,8)),c=dict(eo=.1),t=dict(eo=.56,look=(-3,6),mouth='talk'),u=dict(eo=.6,look=(-6,3))))
faces('6w',wife,540,640,1.28,dict(o=dict(eo=.62,look=(2,6),mouth='flat',brow=-7,wet=1),c=dict(eo=.1,mouth='flat',brow=-7),d=dict(eo=.46,look=(-3,10),mouth='flat',brow=-9,wet=1)))
# 7 버리려던 사진과 손자
L['7_bg']=livroom(RC,cal=1); L['7_fg']=lowtable(RC,fruit=0)+T(872,1046,1,bin_(RC)); L['7_p']=T(300,1070,1,holdback())
faces('7k',tot,300,730,.92,dict(o=dict(eo=.9,look=(0,10),mouth='flat'),t=dict(eo=.98,look=(8,-4),turn=6,mouth='talk',brow=-3),c=dict(eo=.1),u=dict(eo=1.0,look=(8,-4),turn=6,mouth='flat',brow=-3)))
faces('7w',wife,790,610,.92,dict(o=dict(eo=.6,look=(5,9),mouth='flat',brow=-4),s=dict(eo=.8,look=(-9,5),turn=-7,mouth='flat',brow=-4),c=dict(eo=.1,mouth='flat')))
faces('7c',wife,540,640,1.28,dict(o=dict(eo=.6,look=(9,5),turn=7,mouth='flat',brow=-8,wet=1),t=dict(eo=.6,look=(9,5),turn=7,mouth='talk',brow=-8,wet=1),c=dict(eo=.1,turn=7,mouth='flat',brow=-8)))
# 8 손가락이 눈길을 따라감 (2011년 사진: 남편 왼쪽, 아내 오른쪽)
B8=2.2; OA,OB=(540+222*B8,640),(540-222*B8,640)
for n,(ox,oy) in(('a',OA),('b',OB)): L['8_p'+n]=T(ox,oy,B8,prt(2011,1,'e'+n,sh=0))
L['8_h']=T(540,960,1.25,kidhand())
# 9 서른 장
for i in range(6): L[f'9g_{i}']=gridrow(i)
# 10 아내와 남편 / 안경 너머
L['10_bg']=G(livroom(RW,cal=0),'b10')
faces('10',wife,540,640,1.28,dict(o=dict(eo=.66,look=(5,3),mouth='flat',brow=-7,wet=1),t=dict(eo=.66,look=(5,3),mouth='talk',brow=-7,wet=1),c=dict(eo=.1,mouth='smile',brow=-7),s=dict(eo=.6,look=(5,3),mouth='smile',brow=-7,wet=1)))
def shopw(u,**k): return shopbg(PW)+T(790,664,1.0,wife(uid=u,apron=1,**k))
L['10p_s']=shopw('pa',eo=.55,look=(-4,9),mouth='flat'); L['10p_s2']=shopw('pb',eo=.75,look=(0,3),mouth='smile'); L['10p_bg']=G(shopw('pc',eo=.55,look=(-4,9),mouth='flat'),'b22')
L['10p_m']=lensmask(); L['10p_fr']=bigspecs()+lensglare(); L['10p_g']=specgrip(); L['10p_c']=f'<g transform="translate(790,640) scale(-1.7,1.7)">{clothhand()}</g>'
# 11 환하게
L['11_bg']=G(sea(BW,sx=250,crowd=0),'b10')
faces('11',wife,560,640,1.34,dict(a=dict(eo=.72,look=(-11,-1),turn=-10,mouth='flat'),c=dict(eo=.1,turn=-4,mouth='smile'),b=dict(eo=.8,look=(0,1),mouth='smile'),d=dict(eo=.62,look=(0,1),mouth='smile')))
L['11_l']=rg('gl',((0,'#fff3c4',.85),(.4,'#ffd98a',.42),(1,'#ffc060',0)))+'<ellipse cx="250" cy="560" rx="900" ry="980" fill="url(#gl)"/>'; L['11_r']=rg('gr',((0,'#fff0c0',.55),(1,'#ffd98a',0)))+'<ellipse cx="452" cy="660" rx="170" ry="260" fill="url(#gr)"/>'
# 12 1월 1일
L['12_bg']=sea(BW); L['12_ph']=T(880,1210,1.02,camback())
faces('12w',wifefull,300,560,.60,dict(o=dict(eo=.85,mouth='smile'),c=dict(eo=.1,mouth='smile')))
faces('12h',husfull,590,540,.60,dict(o=dict(eo=.62,look=(-11,1),turn=-9,mouth='smile'),c=dict(eo=.1,turn=-9,mouth='smile')))
L['12v_bg']=T(540,690,1.17,pic(2026,-1,'va',st=0)); L['12v_b_bg']=T(540,690,1.17,pic(2026,-1,'vb',both=1,st=0)); L['12v_f']=finder()
L['12c_bg']=G(village(BW,1),'b4'); L['12c_cam']=T(540,1150,1.24,camera())
faces('12c',lambda **k:camman(cam=0,**k),540,620,1.22,dict(o=dict(eo=.55,look=(-2,1),grin=1),t=dict(eo=.8,look=(-2,1),mouth='talk'),c=dict(eo=.1,grin=1)))
# 13 서른한 번째 사진
FX,FY=540,612
L['13_bg']=shopbg(PW)+stove(PW,1400)+T(270,1316,1.05,tofu(330,90,70,5,2,PW)); L['13_w']=ln(f'M-700,{FY-236} Q540,{FY-214} 1800,{FY-236}','#efe3cc',5,.9)+wallprints()
L['13_p']=T(FX,FY,.84,prt(2026,-1,'zz',both=1))+T(FX,FY-.84*446,1.7,clip(0,0))
LAYERS=L
def MR(m,px,py,deg):
    r=math.radians(deg); c,s=math.cos(r),math.sin(r); x,y=px+80,py+140; R=np.array([[c,-s,x-c*x+s*y],[s,c,y-s*x-c*y],[0,0,1]]); return (np.vstack([m,[0,0,1]])@R)[:2]
def dots(im,p0,p1,k,col=(77,210,255),w=9,gap=30,ph=0):
    import cv2
    d=math.hypot(p1[0]-p0[0],p1[1]-p0[1]); n=max(int(d*k/gap),0)
    for i in range(n+1):
        q=(i*gap+ph%gap)/max(d,1)
        if q>k: break
        x,y=p0[0]+(p1[0]-p0[0])*q,p0[1]+(p1[1]-p0[1])*q; cv2.circle(im,(int(x*8),int(y*8)),int((w+4)*8),(20,30,44),-1,cv2.LINE_AA,3); cv2.circle(im,(int(x*8),int(y*8)),int(w*8),col,-1,cv2.LINE_AA,3)
def beam(im,p0,p1,k,w=10,al=1.0): # 금빛 눈길
    import cv2
    if k<=0: return
    q=np.zeros(im.shape[:2],np.uint8); a=(int(p0[0]*8),int(p0[1]*8)); b=(int((p0[0]+(p1[0]-p0[0])*k)*8),int((p0[1]+(p1[1]-p0[1])*k)*8)); cv2.line(q,a,b,255,int(w),cv2.LINE_AA,3)
    x,y,ww,hh=cv2.boundingRect(q); pad=60; x0,y0=max(x-pad,0),max(y-pad,0); s=np.s_[y0:min(y+hh+pad,1920),x0:min(x+ww+pad,1080)]; g=cv2.GaussianBlur(q[s],(0,0),w*1.6)
    r=im[s].astype(np.float32); G_=np.minimum(g.astype(np.float32)*1.9,255)[...,None]/255*al; r=r+(np.array([110,205,255],np.float32)-r*.0)*G_*.75; c=q[s][...,None]/255.*al; r=r*(1-c)+np.array([150,232,255],np.float32)*c; im[s]=np.clip(r,0,255).astype(np.uint8)
def scene(E,c,t,l,u):
    import cv2
    im=E.new(); P=E.put; M=E.M; br=math.sin(t*1.9)*2.2; ez=E.ease; out=E.out; C0=CUTS[c-1]
    S0=V['k2']-.5
    def face(p,k,m,bl=(),o='o',tk='t'): P(im,f'{p}_'+('c' if E.blink(l,bl) else tk if k and E.talking(k,t) else o),m)
    def win(i,n,m,al=1): # 창(사진 한 장) 안에 내용 그리기
        x0,y0,x1,y1=W4[i]; b=E.new(); P(b,n,m); im[y0:y1,x0:x1]=b[y0:y1,x0:x1]
    if c==1:
        P(im,'1_bg',M(1.02)); z=1.0+.055*ez(l/3.4)
        def one(i,a,sh=1):
            s=P1[i][1]; k=out(a/.26) if i else 1; r=(0,1.6,-1.4,1.2,-1.9,1.5,-1.0,.8)[i]; dx=s*0; P(im,f'1_p{i}',MR(M((z if i==0 else 1.0+.02*a)*(1.16-.16*k),500 if s<0 else 580,560,s*90*(1-k),-130*(1-k)),540,660,r-3*s*(1-k)),min(1,k*2.4))
        one(0,l); T0=V['n2']-.10; st=(LEN['n2']+.12)/7
        for i in range(1,8):
            a=t-(T0+(i-1)*st)
            if a>0: one(i,a)
        g='neutral'
    elif c==2:
        q=V['n4']-.17
        if t<q:
            z=1.02+.05*u*2; m=M(z,560,720); P(im,'2_bg',M(1.0+.03*u*2,560,500)); wv=5*math.sin(l*2.3)
            P(im,'2w_'+('c' if E.blink(l,(1.0,)) else 's' if l>2.1 else 'o'),M(z,560,720,0,br)); P(im,'2h_'+('c' if E.blink(l,(1.9,)) else 'o'),M(z,560,720,0,-br)); P(im,'2_f',M(z,560,720,0,-br),.93+.05*math.sin(l*2)); P(im,'2_fg',m)
            E.steam(im,t,800,1090); E.steam(im,t+1.3,690,1060); E.steam(im,t+2.1,880,1070)
        else:
            w=t-q; z=1.0+.05*ez(w/4.6); m=M(z,580,640,0,br); P(im,'2b_bg',M(1.0+.02*ez(w/4.6),540,600)); P(im,'2b_'+('c' if E.blink(w,(3.05,)) else 'o'),m)
            tw=SP['n4'][1]-q; a=w-tw+.12; e=out((a+.35)/.35)-ez((a-.92)/.34) # 손이 들어왔다 나감
            fr=.98 if a<.12 else max(.05,.98-(a-.12)*3.4) if a<1.35 else min(.95,.05+(a-1.35)*1.05); fl=.98-.05*math.sin(w*3)
            P(im,'2b_fl',m,fl); P(im,'2b_fr',m,fr)
            if a>-.35: P(im,'2b_h',M(z,580,640,300*(1-e)+20*math.sin(a*15)*e,420*(1-e)+14*math.cos(a*15)*e+br))
            E.steam(im,t,300,1330); E.steam(im,t+1.1,840,1360); E.steam(im,t+1.9,560,1400)
        g='cold'
    elif c==3:
        q=V['p1']-.14
        if t<q:
            w=l/(q-C0); z=1.0+.07*w; vx,vy=450,760; P(im,'3_bg',M(1.0+.035*w,620,600)); m=lambda d=0:M(z,vx,vy,0,d)
            P(im,'3w_'+('c' if E.blink(l,(1.4,3.9)) else 'o'),m(br*.4)); P(im,'3h_'+('c' if E.blink(l,(2.6,)) else 'o'),m(-br*.4)); P(im,'3_ph',M(1.0+.11*w,900,1300,10*w,br*1.2))
        else:
            w=t-q; z=1.0+.045*ez(w/3.6); m=M(z,500,680,0,br+(2.5*math.sin(t*20) if E.talking('p1',t) else 0)); P(im,'3b_bg',M(1.0+.02*w/3.6,540,600)); P(im,'3b_u',m); P(im,'3b_a',MR(m,900,1176,8*math.sin(w*8.5))); face('3b','p1',m,(1.75-0+(q-C0),))
        g='neutral'
    elif c==4:
        q=V['n6b']-.26
        if t<q:
            P(im,'4_bg',M(1.0+.02*l/5,540,640))
            for i,(ts,s) in enumerate(((C0-.2,-1),(SP['n6'][1]-.16,1))):
                a=t-ts
                if a<=0: continue
                k=out(a/.32); 
                b=im.copy(); P(im,f'4_w{i}',M(1.0),min(1,k*2)); zc=1.45+.03*min(a/4,1); hx=486 if s<0 else 594; cy=(W4[i][1]+W4[i][3])/2+44
                win(i,f'4_c{i}',M(zc,540-s*222,960-26,hx-(540-s*222),cy-934))
                if k<1: im[:]=cv2.addWeighted(im,k,b,1-k,0)
                a2=t-(SP['n6'][i]+.42); y=cy-8
                if a2>0: dots(im,(hx+s*165,y),((118 if s<0 else 962),y),ez(a2/.55),ph=(t*46)%30)
                a3=t-SP['n6'][2]-.12*i+.05
                if a3>0: kk=out(a3/.24); P(im,'4_q',M(.55+.45*kk+.05*math.sin(t*5+i),540,960,(168 if s<0 else 912)-540,y-92-960-0),min(1,kk*2))
        else:
            w=t-q; T1=SP['n6b'][1]-q; e=out((w+.05)/.5); cl=ez((w-(T1+1.32))/.75); z=1.0+.03*ez(w/4); m=M(z,540,800); P(im,'4_bg',M(1.0,540,640)); dy=-708*cl
            P(im,'4d_dr',M(z,540,800,0,dy)); rel=T1+.18; fall=out((w-rel)/.22); P(im,'4d_p',M(z*(1.16-.16*max(fall,0)),500,890,(330*(1-e)),-300*(1-e)-26*(1-max(fall,0))+dy))
            back=ez((w-rel-.12)/.5); P(im,'4d_h',M(z,540,800,330*(1-e)+760*back,-300*(1-e)-26-330*back)); P(im,'4d_ct',m)
        g='cold'
    elif c==5:
        k=ez((l-.55)/2.3); z=2.05-1.02*k+.05*u; m=M(z,560+(-20)*k,300+320*k,-20*(1-k)*0,250*(1-k)); P(im,'5_bg',m); mm=lambda d:(lambda a:(a.__setitem__((1,2),a[1,2]+d),a)[1])(m.copy())
        face('5w','w1',mm(br),(1.6+(C0*0)+2.4,7.4),'d' if t<V['w1']-.45 else 'o'); face('5h',None,mm(-br),(3.4,6.6)); P(im,'5_h',mm(-br)); P(im,'5_h2',M(z,560-20*k,300+320*k,5*math.sin(l*9),250*(1-k)-br+4*math.cos(l*9))); P(im,'5_fg',m)
        P(im,'5_gl',M(1.0),max(0,min(1,.72+.18*math.sin(t*7.3)+.10*math.sin(t*17)))*k); g='cold'
    elif c==6:
        q=V['n8']-.42
        if t<q:
            z=1.0+.07*ez(l/4); m=M(z,540,700,0,br); P(im,'6_bg',M(1.0+.02*l/4,540,600)); st=t<V['h1']-.25; face('6','h1',m,(.45,),'o' if st else 'u'); hz=1 if st else 0; P(im,'6_h',m); P(im,'6_h2',M(z,540,700,6*math.sin(l*9)*hz,5*math.cos(l*9)*hz+br))
        else:
            w=t-q; z=1.0+.06*ez(w/3.6); m=M(z,540,700,0,br); P(im,'6_bg',M(1.04+.02*w/3.6,500,600)); P(im,'6w_'+('c' if 1.55<w<1.72 or w>99 else 'd' if w>1.72 else 'o'),m)
        P(im,'5_gl',M(1.0),max(0,min(1,.72+.18*math.sin(t*7.3)+.10*math.sin(t*17)))); g='cold'
    elif c==7:
        q=V['w2']-.42
        if t<q:
            z=1.0+.05*l/8; m=M(z,540,760); P(im,'7_bg',M(1.0+.03*l/8,540,600)); asks=t>V['k1']-.25
            P(im,'7w_'+('c' if E.blink(l,(1.7,5.3)) else 's' if asks else 'o'),M(z,540,760,0,br)); face('7k','k1',M(z,540,760,0,-br+(-5*abs(math.sin(t*9)) if E.talking('k1',t) else 0)),(2.5,),'u' if asks else 'o'); P(im,'7_fg',m); P(im,'7_p',MR(M(z,540,760,0,-br),300,1070,2.2*math.sin(l*1.7)))
        else:
            w=t-q; z=1.0+.06*ez(w/3.6); P(im,'6_bg',M(1.03,560,600)); face('7c','w2',M(z,540,700,0,br),(q-C0+.35,q-C0+2.75))
        P(im,'5_gl',M(1.0),max(0,min(1,.45+.14*math.sin(t*7.3)))); g='cold'
    elif c==8:
        tt=t if t<S0 else S0 if t<S0+.5 else t   # 무음 동안 화면도 멈춤
        w=tt-C0; k=ez((t-(V['k2']-.10))/.30); zo=ez((t-V['k2']-1.02)/.95); S=2.06+.05*min(w/4,1)*(k<=0)+(1.98-2.06)*k-.86*zo; fx=-190+(222+190)*k-222*zo; fy=-14+6*k+20*zo; sc=(540,640)
        cam=lambda o:M(S/B8,o[0],o[1],sc[0]-fx*S-o[0],sc[1]-fy*S-o[1]); P(im,'9_bg' if k>0 else '4_bg',M(1.0)); P(im,'8_pa',cam(OA)); P(im,'8_pb',cam(OB))
        pt=lambda x,y:(sc[0]+(x-fx)*S,sc[1]+(y-fy)*S); mv=ez((tt-SP['n10'][1]-.05)/(LEN['n10']-1.56+.05)); X=-128+(196)*mv+(222+34-68)*k; Y=2+128*k; e=out((w-.25)/.55)
        a,b=pt(-128,0),pt(-128+196*mv,2); hot=k>0; tt_=pt(X,Y); tip=(tt_[0]+520*(1-e),tt_[1]+560*(1-e))
        if mv>0: (beam(im,a,pt(222-96,2),1,12) if zo>0 or k>=1 else dots(im,a,b,1,ph=0,w=10,gap=34))
        ho=ez((t-V['k2']-.95)/.5); P(im,'8_h',M(1.0*(1-.12*zo),540,960,tip[0]-540+330*ho,tip[1]-960+640*ho+(3*math.sin(tt*6) if e>=1 and mv<=0 else 0)))
        if k>0: E.dust(im,t)
        g='warm' if k>.5 else 'cold'
    elif c==9:
        q=V['n12']-.30
        if t<q:
            P(im,'9_bg',M(1.0+.02*l/5,540,640))
            for i,s in enumerate((-1,1)):
                a=t-(SP['n11'][i]+(.02 if i==0 else -.05)); k=ez(a/.95); cy0=(W4[i][1]+W4[i][3])/2; P(im,f'4_w{i}',M(1.0)); zc=1.47+(.77-1.47)*k; hx0=486 if s<0 else 594; hx1=540-s*222*.77; hx=hx0+(hx1-hx0)*k; cy=cy0+44-14*k
                win(i,f'4_c{i}',M(zc,540-s*222,934,hx-(540-s*222),cy-934))
                if a>.35: p0,p1=(hx+s*112*zc,cy-4),(hx+s*(444-122)*zc,cy); kk=ez((a-.35)/.7); beam(im,p0,p1,kk,16,.9); dots(im,p0,p1,kk,w=8,gap=26)
        else:
            w=t-q; z=2.5-1.5*ez(w/2.7); m=M(z,540,648); P(im,'9_bg',M(1.0+.25*(z-1),540,640)); 
            for i in range(6): P(im,f'9g_{i}',m)
            for i in range(30):
                x,y,an=cell(i); s=SD[YS[i]]; a=t-SP['n12'][1]+.35-(abs(i%5-2)+abs(i//5-2.5))*.13; k=ez(a/.35)
                if k>0:
                    X,Y=540+(x-540)*z,648+(y-648)*z; 
                    if -80<X<1160 and -80<Y<2000: r=math.radians(an); f=lambda px,py:(X+(px*math.cos(r)-py*math.sin(r))*.15*z,Y+(px*math.sin(r)+py*math.cos(r))*.15*z); beam(im,f(-s*222+s*104,-22),f(s*222-s*112,-16),k,8*max(1,z*.8))
        E.dust(im,t); g='warm'
    elif c==10:
        q=V['h2']-.42
        if t<q:
            z=1.0+.05*ez(l/4); P(im,'10_bg',M(1.0+.02*l/4,540,600)); face('10','w3',M(z,540,700,0,br),(.7,3.95),'s' if t>V['w3']+LEN['w3']-.1 or SP['w3'][1]-.55<t<SP['w3'][1] else 'o'); E.dust(im,t)
        else:
            w=t-V['h2']; h=out((t-q)/.5); z=1.0+.035*ez((t-q)/6); m=M(z,540,640,0,0); mg=M(z,540,640,3*math.sin(t*1.7),90*(1-h)+br*1.5); P(im,'10p_bg',M(z*1.02,540,640))
            sh=E.new(); P(sh,'10p_s2' if w>3.95 else '10p_s',m); X=np.arange(1080,dtype=np.float32)[None,:]; Yv=np.arange(0,1920,8,dtype=np.float32)[:,None]
            f=np.full((240,1080),.10,np.float32); f=np.maximum(f,.10+.84*ez((w-.95)/1.5)) if w<2.95 else np.full((240,1080),.94,np.float32)
            for tw in(3.0,3.72):
                d=w-(tw+(X-560)/460*.42+.05*np.sin(Yv/46.)); f=np.where((d>0)&(X>520),np.minimum(f,.06+.90*(1-np.exp(-np.maximum(d-.10,0)*2.3))),f)
            fog=cv2.resize(f,(1080,1920),interpolation=cv2.INTER_LINEAR)[...,None]; fc=np.array([238,244,248],np.float32); sh=(sh*(1-fog)+fc*fog)
            ms=np.zeros((1920,1080,3),np.uint8); P(ms,'10p_m',mg); al=ms[...,:1]/255.; im[:]=(im*(1-al)+sh*al).astype(np.uint8); P(im,'10p_fr',mg); P(im,'10p_g',mg)
            wp=w-2.72; 
            if 0<wp<1.95:
                en=out(wp/.28)-ez((wp-1.55)/.38); ph=(np.interp(wp,[.28,.70,1.0,1.42],[0,1,0,1])); P(im,'10p_c',M(1.0,790,640,-560*(1-en)+(-205+ph*330),620*(1-en)+26*math.sin(wp*16)))
            E.steam(im,t,250,1340); E.steam(im,t+1.2,820,1370)
        g='warm'
    elif c==11:
        z=1.0+.075*ez(u); on=t>V['h3']+.35; k=ez((t-V['h3']-.1)/1.7); P(im,'11_bg',M(1.0+.03*u,300,600)); P(im,'11_l',M(1.0+.02*math.sin(t*2)),.35+.6*k); m=M(z,560,700,0,br); bl=V['h3']+.35
        P(im,'11_'+('c' if bl-.07<t<bl+.08 or E.blink(l,(3.6,)) else 'b' if on else 'a'),m); P(im,'11_r',m,.10+.32*k); fr=l/.7
        if fr<1: P(im,'10p_fr',M(1.0+1.6*ez(fr),526,640),1-ez(fr))
        E.dust(im,t); g='warm'
    elif c==12:
        q=V['p2']-.18; q2=SP['p2'][2]-.16; fl=q2-.42
        if t<q:
            w=l/(q-C0); z=1.0+.07*w; vx,vy=450,760; P(im,'12_bg',M(1.0+.035*w,620,600)); m=lambda d=0:M(z,vx,vy,0,d); P(im,'12w_'+('c' if E.blink(l,(1.3,)) else 'o'),m(br*.4)); P(im,'12h_o',m(-br*.4)); P(im,'12_ph',M(1.0+.11*w,900,1300,10*w,br*1.2)); E.dust(im,t)
        elif t<q2:
            w=t-q; z=1.0+.04*w/3; sx,sy=5*math.sin(t*2.1),4*math.sin(t*2.9); m=M(z,540,640,sx,sy); a=fl-.62; P(im,'12v_bg',m); k=ez((t-a)/.22)
            if k>0: P(im,'12v_b_bg',m,k)
            P(im,'12v_f',M(1.0)); 
            if t>fl: d=t-fl; im[:]=cv2.addWeighted(im,1,np.full_like(im,255),max(0,1-d/.30)*.95,0)
        else:
            w=t-q2; z=1.0+.05*ez(w/3.2); lau=(4*abs(math.sin(t*11)) if E.talking('p2',t) or w>2.6 else 0); m=M(z,540,700,0,br-lau); P(im,'12c_bg',M(1.0+.02*w/3,540,600)); face('12c','p2',m,(q2-C0+2.9,)); P(im,'12c_cam',MR(M(z,540,700,0,br-lau),560,800,1.4*math.sin(w*5))); E.dust(im,t)
        g='warm'
    else:
        D=CUTS[-1]-C0; k=ez((l-.9)/(D-2.6)); zf=1.24-.62*k; zw=2.0-1.0*k; P(im,'13_bg',M(1.25-.25*k,FX,FY)); P(im,'13_w',M(zw,FX,FY,0,0)); P(im,'13_p',MR(M(zf,FX,FY,0,4*math.sin(l*1.4)*.5),FX,FY-370,.7*math.sin(l*1.3)))
        E.steam(im,t,230,1500); E.steam(im,t+1.4,860,1530); E.steam(im,t+2.3,560,1560); E.dust(im,t); g='warm'
    return E.grade(im,g,False,t)
def sound(A):
    from scipy.signal import lfilter
    a,p=A.add,A.piano; C=CUTS; SR=A.SR; B_,F=A.bgm,A.fx; rng=np.random.default_rng(77); f=lambda m:440*2**((m-69)/12); memo={}; S0=V['k2']-.5
    def lp(x,k): return lfilter([1-k],[1,-k],x)
    H=lambda q=.007:rng.uniform(-q,q)
    def gtr(m,d=3.0,v=.3,soft=.55): # 뜯는 기타 (카플러스-스트롱)
        key=(m,d,soft)
        if key not in memo:
            N=max(2,int(round(SR/f(m)-.5))); n=int(d*SR*1.03)+N; x=np.zeros(n); e=lp(rng.uniform(-1,1,N),soft); q=int(N*.22); e=e-.5*np.roll(e,q); x[:N]=e-e.mean(); g=.9965 if m<52 else .9945 if m<64 else .992
            den=np.zeros(N+2); den[0]=1; den[N]=-g*.5; den[N+1]=-g*.5; y=lfilter([1.0],den,x); r=f(m)*(N+.5)/SR; t=np.arange(int(d*SR))*r; y=np.interp(t,np.arange(len(y)),y); y=y/(np.abs(y).max()+1e-9); y+=.35*lp(y,.9); tt=np.arange(len(y))/SR; memo[key]=y*np.minimum(tt/.002,1)*np.minimum((d-tt)/.25,1)*.42
        return memo[key]*v
    def pizz(m,v=.3): y=gtr(m,1.2,1.0,.78); return y*np.exp(-np.arange(len(y))/SR*7)*v*1.7
    def box(m,v=.2,d=2.8): # 오르골
        key=('b',m,d)
        if key not in memo: x=np.arange(int(d*SR))/SR; memo[key]=(sum(g*np.sin(2*np.pi*f(m)*r*x+i)*np.exp(-x*q) for i,(r,g,q) in enumerate(((1,1.0,1.9),(2.0,.12,3.4),(3.93,.20,7),(6.72,.07,13))))+A.noise(d,2500,9000,240)[:len(x)]*.08)*np.minimum(x/.002,1)*np.minimum((d-x)/.2,1)
        return memo[key]*v
    def bow(ms,d,g,at=.9): # 느린 현
        t=np.arange(int(d*SR))/SR; o=0
        for m in ms:
            for dt in(-.05,.04):
                vib=.0035*np.sin(2*np.pi*4.8*t+rng.random()*6)*np.minimum(t/1.2,1); ph=2*np.pi*f(m+dt)*np.cumsum(1+vib)/SR
                for k in(1,2,3,4,5): o=o+np.sin(k*ph+rng.random()*6)/k**1.9
        return o*g*np.minimum(t/at,1)*np.minimum((d-t)/min(1.0,d*.4),1)
    def acc(m,d,v): # 아코디언: 살짝 어긋난 두 리드, 떨림
        t=np.arange(int(d*SR))/SR; o=0
        for c,w in((1,1.0),(1.0052,.8),(2.003,.35)):
            for k in range(1,9): o=o+w*np.sin(2*np.pi*f(m)*c*k*t+rng.random()*6)/k**(1.25 if k%2 else 1.55)
        return lp(o,.55)*(.82+.18*np.sin(2*np.pi*5.2*t))*np.minimum(t/.07,1)*np.minimum((d-t)/.13,1)*v*.10
    # 왈츠 한 마디: 낮은음 - 화음 - 화음
    Bm=(47,(54,59,62)); G_=(43,(55,59,62)); Em=(40,(55,59,64)); Fs=(42,(58,61,64)); D_=(38,(57,62,66)); A7=(45,(55,61,64)); Dn=(50,(57,62,66)); Fm=(42,(57,61,66)); Gm7=(43,(54,59,62)); Ac=(49,(57,61,64)); Bh=(47,(57,62,66))
    def waltz(t0,ch,b,v=.26,ins='g',up=0):
        if ins=='p': a(B_,p(ch[0],b*3.2,v*1.1),t0+H()); [a(B_,p(m,b*1.7,v*.52),t0+b*q+H()) for q in(1,2) for m in ch[1]]
        else:
            a(B_,gtr(ch[0],b*3.4,v*1.25,.7),t0+H()); [a(B_,gtr(m,b*2.2,v*(.55 if q==1 else .48)),t0+b*q+i*.012+H()) for q in(1,2) for i,m in enumerate(ch[1])]
        if up: a(B_,gtr(ch[1][2]+12,b*2,v*.30),t0+b*2.5)
    def mel(fn,t0,b,ns,v,**k): [a(B_,fn(m,*( (dd*b*1.02,) if fn is acc else ()),v*rng.uniform(.9,1.0),**k) if fn is acc else fn(m,v*rng.uniform(.88,1.0),**k),max(t0+o*b+H(),0)) for o,m,dd in ns]
    pn=lambda m,v,d=3.4:p(m,d,v)
    # 1) 사진: 바닷가 아코디언의 짧은 물음 (나단조 왈츠)
    n1=4; b=(C[1]-.1)/(n1*3)
    for i,ch in enumerate((Bm,G_,Em,Fs)): waltz(.10+i*3*b,ch,b,.30)
    for i,ns in enumerate(([(0,78,1.5),(1.5,76,.5),(2,74,1)],[(0,71,2),(2,74,1)],[(0,76,1.5),(1.5,74,.5),(2,71,1)],[(0,73,1.4)])): mel(acc,.10+i*3*b,b,ns,.62)
    # 2) 두부 가게: 낮은 피아노와 오르골
    n2=4; b=(C[2]-C[1])/(n2*3)
    for i,ch in enumerate((Bm,Em,G_,Fs)): waltz(C[1]+i*3*b,ch,b,.20,'p')
    for i,ns in enumerate(([(0,83,1),(1,78,1)],[(0,79,1),(2,76,1)],[(0,78,1),(1,74,1)],[(0,73,1),(2,70,1)])): mel(box,C[1]+i*3*b,b,ns,.15)
    # 3) 바닷가: 조금 밝은 왈츠, 아코디언
    n3=5; b=(C[3]-C[2])/(n3*3)
    for i,ch in enumerate((D_,Bm,G_,A7,Bm)): waltz(C[2]+i*3*b,ch,b,.30,up=1)
    for i,ns in enumerate(([(0,74,1),(1,78,1),(2,81,1)],[(0,83,2),(2,81,1)],[(0,79,1),(1,78,1),(2,76,1)],[(0,76,1.6)],[])): mel(acc,C[2]+i*3*b,b,ns,.46)
    # 4) 왼쪽, 오른쪽: 뜯는 물음표
    for k,(t0,ms) in enumerate(((SP['n6'][0]+.42,(71,74,78,83)),(SP['n6'][1]+.42,(74,78,81,86)))):
        for i,m in enumerate(ms): a(B_,pizz(m,.40),t0+i*.13); a(B_,pizz(m-12,.24),t0+i*.13)
    for i,ch in enumerate((Bm,Em)): a(B_,gtr(ch[0],3.4,.36,.7),(C[3],SP['n6'][1]-.05)[i]); [a(B_,gtr(m,2.6,.14),(C[3],SP['n6'][1]-.05)[i]+.25+j*.05) for j,m in enumerate(ch[1])]
    q3=SP['n6'][2]; [a(B_,pizz(m,.46),q3+.05+i*.16) for i,m in enumerate((70,76,82))]; a(B_,p(42,3.5,.22),q3)
    q=V['n6b']; [a(B_,p(m,4.2,g),q+o) for m,g,o in((47,.24,0),(54,.13,.7),(62,.15,1.4),(43,.22,2.0),(59,.13,2.7))]
    # 5) 12월 31일 밤: 드문드문 피아노
    x0=C[4]
    for o,m,g in((.3,40,.22),(1.1,59,.13),(1.9,64,.13),(2.9,47,.20),(3.6,62,.13),(4.4,66,.12),(5.3,43,.18),(5.9,59,.10)): a(B_,p(m,4.4,g),x0+o)
    a(B_,bow((47,54,59),C[5]-x0-1.2,.0075,1.6),x0+1.0)
    h=SP['h1'][1]; q=V['n8']-.35
    for i,m in enumerate((35,47,54,61)): a(B_,p(m,5.2,(.26,.20,.13,.11)[i]),h+.42+i*.02)
    for o,m,g in((.0,42,.18),(.9,57,.11),(1.8,61,.10)): a(B_,p(m,4.4,g),q+o)
    # 6) 버리려던 사진: 첫 가락이 오르골로 느리게
    b=.62; x0=C[6]+.2
    for o,m in((0,78),(1.5,76),(2,74),(3,71),(5,74),(6,76),(7.5,74),(8,71),(9,73),(12,78),(13.5,76),(14,73),(15,70)): a(B_,box(m,.15),x0+o*b)
    for i,ch in enumerate((Bm,G_,Em,Fs,Bm)): 
        if x0+i*3*b<C[7]-1.2: a(B_,p(ch[0],3.6,.17),x0+i*3*b); a(B_,p(ch[1][1],3,.09),x0+i*3*b+b); a(B_,p(ch[1][2],3,.09),x0+i*3*b+2*b)
    # 7) 손가락: 풀리지 않고 올라가다 멈추는 음계
    y0,y1=SP['n10'][1]+.05,V['n10']+LEN['n10']+.02; sc=(66,67,69,71,73,74,76,78,79,81,82)
    a(B_,bow((42,54,58,64),S0-C[7]+.4,.0085,2.2),C[7]+.1); a(B_,p(42,4,.22),V['n10'])
    for i,m in enumerate(sc): u=y0+(y1-y0)*(i/(len(sc)-1))**.92; a(B_,pizz(m,.30+.012*i),u); a(B_,box(m+12,.05+.006*i),u)
    # 8) 할머니잖아: 라장조로 풀림
    k=V['k2']-.06
    for i,m in enumerate((62,66,69,74,78,81,86,90)): a(B_,gtr(m,3,.24,.6),k+i*.045); a(B_,box(m+12 if m<80 else m,.07),k+i*.045+.01)
    a(B_,p(38,5,.34),k); a(B_,p(50,5,.24),k); a(B_,bow((50,57,62,66),C[8]-k+1.0,.013,.7),k)
    # 9) 서른 장: 첫 가락이 장조로, 피아노·현·기타
    b=(C[9]-C[8])/15
    for i,ch in enumerate((D_,Gm7,Em,A7,D_)): waltz(C[8]+i*3*b,ch,b,.32,up=1); a(B_,bow((ch[1][0],ch[1][1],ch[1][2],ch[1][1]+12),3*b+.8,.0115+.0012*i,.5),C[8]+i*3*b)
    for i,ns in enumerate(([(0,78,1.5),(1.5,79,.5),(2,81,1)],[(0,83,2),(2,81,1)],[(0,79,1.5),(1.5,78,.5),(2,76,1)],[(0,76,1),(1,78,1),(2,81,1)],[(0,86,3)])): mel(pn,C[8]+i*3*b,b,ns,.34); mel(box,C[8]+i*3*b,b,[(o,m+12 if m<82 else m,d) for o,m,d in ns],.07)
    for i in range(12): a(B_,box((74,78,81,86,90,93)[i%6],.05),SP['n12'][1]-.35+i*.11)
    # 10) 부부: 낮은 기타와 현, 김이 서리는 대목은 얇게
    b=(C[10]-C[9])/18
    for i,ch in enumerate((Bh,Fm,Gm7,D_,Em,A7)): waltz(C[9]+i*3*b,ch,b,.20 if i<3 else .17); a(B_,bow(ch[1],3*b+.9,.0085),C[9]+i*3*b)
    for i,ns in enumerate(([(0,81,2),(2,78,1)],[(0,76,1.5),(2,73,1)],[(0,74,2)],[(0,78,1),(2,74,1)],[(0,71,2),(2,74,1)],[(0,76,2)])): mel(box if i>2 else pn,C[9]+i*3*b,b,ns,.17 if i<=2 else .12)
    # 11) 환하게: 차오르는 현
    x0=C[10]; d=C[11]-C[10]
    for i,(ms,o) in enumerate((((50,57,62,66,69),0),((43,55,59,66,71),d*.5))): a(B_,bow(ms+(ms[-1]+12,),d*.5+1.3,.017,.45),x0+o); a(B_,p(ms[0]-12,4.4,.32),x0+o); a(B_,p(ms[0],4.4,.24),x0+o)
    for i,m in enumerate((74,78,81,86,85,81,83,86)): a(B_,p(m,3.4,.28),x0+.25+i*d/8.6); a(B_,box(m+12 if m<80 else m,.08),x0+.25+i*d/8.6)
    # 12) 1월 1일: 아코디언 왈츠. 찰칵에서 멈칫, '아이고'에서 다시
    fl=SP['p2'][2]-.58; b=(V['p2']-.18-C[11])/6
    for i,ch in enumerate((D_,Bh)): waltz(C[11]+i*3*b,ch,b,.34,up=1)
    for i,ns in enumerate(([(0,78,1.5),(1.5,79,.5),(2,81,1)],[(0,83,1),(1,81,1),(2,78,1)])): mel(acc,C[11]+i*3*b,b,ns,.50)
    b2=(fl-(V['p2']-.18))/6
    for i,ch in enumerate((Gm7,A7)): waltz(V['p2']-.18+i*3*b2,ch,b2,.30,up=1)
    mel(acc,V['p2']-.18,b2,[(0,79,1),(1,78,1),(2,76,1),(3,76,1),(4,78,1),(5,79,.7)],.42)
    x1=SP['p2'][2]-.10; b3=(C[12]-x1)/6
    for i,ch in enumerate((D_,A7)): waltz(x1+i*3*b3,ch,b3,.32,up=1)
    mel(acc,x1,b3,[(0,81,1),(1,86,1),(2,85,.5),(2.5,83,.5),(3,81,1.5),(4.5,79,.5),(5,78,1)],.46)
    # 13) 마지막 사진: 기타와 오르골, 느려지며 라장조
    x0=C[12]; bs=(.64,.66,.70,.80); t0=x0+.1
    for i,(ch,ns) in enumerate(((D_,[(0,78),(1.5,79),(2,81)]),(Gm7,[(0,83),(2,81)]),(A7,[(0,79),(1.5,78),(2,76)]),(D_,[(0,74),(1,78),(2,81)]))):
        b=bs[i]; waltz(t0,ch,b,.26); a(B_,bow(ch[1],3*b+1.2,.0085),t0); [ (a(B_,box(m,.17),t0+o*b),a(B_,p(m,3.4,.16),t0+o*b)) for o,m in ns]; t0+=3*b
    for i,m in enumerate((38,50,57,62,66,69,74)): a(B_,gtr(m,4,.26,.6),min(t0,C[13]-2.3)+i*.07)
    a(B_,box(86,.15),min(t0,C[13]-2.3)+.62); a(B_,box(90,.10),min(t0,C[13]-2.3)+1.05); a(B_,bow((50,57,62,66),3.0,.010,.6),min(t0,C[13]-2.3))
    h=SP['h1'][1]
    A.bgm_env=([0,C[1]-.3,C[1]+.3,C[2],C[3],C[4]-.4,C[4]+.4,V['w1']-.5,V['w1'],V['h1']-.9,V['h1']-.7,h+.38,h+.42,C[6],C[7],S0-1.0,S0-.12,S0-.02,S0+.42,S0+.44,C[8],C[9],C[9]+.5,C[10]-.3,C[10]+.3,C[11],fl-.02,fl+.10,x1-.05,x1,C[12],C[12]+.4,C[13]],[1.25,1.2,1.05,1.1,1.15,1.05,.95,.9,.45,.45,0,0,1.0,1.0,1.15,1.15,.35,0,0,1.25,1.15,1.1,.95,.9,1.15,1.1,1.05,.0,.0,1.1,1.0,1.0,1.05]); A.silence=[(S0,S0+.5)]
    # ---- 효과음 ----
    def waves(t0,t1,g,per=4.6,ph=0):
        d=t1-t0; n=int(d*SR); x=np.arange(n)/SR; z=A.noise(d,180,2600,.0001)[:n]; hi=A.noise(d,1800,7000,.0001)[:n]; e=(.5+.5*np.sin(2*np.pi*x/per+ph))**2.2; a(F,(z*(.25+.75*e)+hi*.35*np.roll(e,int(.35*SR)))*np.minimum(x/.5,1)*np.minimum((d-x)/.5,1),t0,g)
    def gull(t0,g,r=1.0):
        for j,(o,d) in enumerate(((0,.30),(.38,.22),(.66,.20))): x=np.arange(int(d*SR))/SR; w=(1500-520*x/d+260*np.sin(np.pi*x/d))*r; ph=2*np.pi*np.cumsum(w)/SR; a(F,(np.sin(ph)+.5*np.sin(2*ph)+.25*np.sin(3*ph))*np.sin(np.pi*x/d)**.7,t0+o,g*(.8**j))
    def slap(t0,g): a(F,A.noise(.10,700,6500,55),t0,g); x=np.arange(int(.09*SR))/SR; a(F,np.sin(2*np.pi*150*x)*np.exp(-x*48),t0,g*.8)
    def paper(t0,g,d=.35): n=int(d*SR); x=np.arange(n)/n; e=np.repeat(rng.uniform(.1,1,n//500+1),500)[:n]; a(F,A.noise(d,1500,8500,1.0)[:n]*np.sin(np.pi*x)**.8*lp(e,.99),t0,g)
    def shutter(t0,g): a(F,A.noise(.035,1200,9000,120),t0,g); a(F,A.noise(.05,300,2600,90),t0+.012,g*1.1); a(F,A.noise(.04,1000,8000,130),t0+.085,g*.85); a(F,A.noise(.06,250,1800,80),t0+.095,g*.8)
    def slide(t0,d,g): n=int(d*SR); x=np.arange(n)/n; e=np.repeat(rng.uniform(.5,1,n//240+1),240)[:n]; a(F,A.noise(d,120,1500,.01)[:n]*lp(e,.97)*np.sin(np.pi*np.minimum(x*.9+.05,1))**.6,t0,g)
    def thud(t0,g): x=np.arange(int(.3*SR))/SR; a(F,np.sin(2*np.pi*(96*x-60*x*x))*np.exp(-x*17)*np.minimum(x/.002,1),t0,g); a(F,A.noise(.10,250,2200,42),t0,g*.6)
    def boil(t0,t1,g):
        t=t0
        while t<t1-.2: d=rng.uniform(.03,.08); x=np.arange(int(d*SR))/SR; w=rng.uniform(220,620); a(F,np.sin(2*np.pi*(w*x+w*4*x*x))*np.sin(np.pi*x/d)**1.5,t,g*rng.uniform(.4,1)); t+=rng.exponential(.055)+.01
    def rub(t0,g,d=.16): n=int(d*SR); x=np.arange(n)/n; a(F,A.noise(d,1800,7000,.01)[:n]*np.sin(np.pi*x),t0,g)
    def squeak(t0,g,r=1): d=.075; x=np.arange(int(d*SR))/SR; a(F,np.sin(2*np.pi*(1500*r*x+4200*x*x))*np.sin(np.pi*x/d)**1.5,t0,g)
    def tv(t0,t1,g):
        d=t1-t0; n=int(d*SR); x=np.arange(n)/SR; o=np.zeros(n)
        for lo,hi in((260,620),(500,1100)): z=A.noise(d,lo,hi,.0001)[:n]; k=np.arange(0,d+.3,.13); m=np.interp(x,k,np.convolve(rng.uniform(0,1,len(k)),(.25,.5,.25),'same')); o+=z*m**1.8
        a(F,o*np.minimum(x/.6,1)*np.minimum((d-x)/.4,1),t0,g)
    def bigbell(t0,g,d=6.5): # 텔레비전 너머 제야의 종. 맥놀이
        x=np.arange(int(d*SR))/SR; o=0
        for r,q,w in((1,.42,1.0),(1.006,.42,.8),(2.02,.9,.55),(2.74,1.4,.38),(3.02,1.6,.30),(4.1,2.4,.18),(5.6,4,.10)): o=o+np.sin(2*np.pi*118*r*x)*np.exp(-x*q)*w
        a(F,o*np.minimum(x/.006,1)*np.minimum((d-x)/1.2,1),t0,g); a(F,A.noise(.12,200,1800,40),t0,g*.5)
    def step(t0,g): a(F,A.noise(.14,300,3200,24),t0,g)
    # 1
    waves(0,C[1]-.1,.050,ph=-1.2); gull(.55,.016); st=(LEN['n2']+.12)/7
    paper(.0,.05,.3)
    for i in range(7): slap(V['n2']-.10+i*st+.10,.26)
    # 2
    boil(C[1],V['n4']-.2,.030); boil(V['n4']-.2,C[2],.014); a(F,A.noise(C[2]-C[1],2500,9000,.0001)*np.hanning(int((C[2]-C[1])*SR)),C[1],.010)
    tw=SP['n4'][1]-.12
    for i in range(6): rub(tw+.05+i*.21,.055); 
    squeak(tw+.30,.020); squeak(tw+.72,.018,1.1)
    # 3
    waves(C[2],V['p1']-.14,.085); waves(V['p1']-.14,C[3],.045,ph=1.5); gull(C[2]+1.2,.030); gull(C[2]+3.6,.022,.92); 
    # 4
    slap(C[3]+.08,.24); slap(SP['n6'][1]-.08,.24); q=V['n6b']-.26; T1=SP['n6b'][1]; paper(q+.1,.06,.4); slap(T1+.36,.30); slide(T1+1.34,.66,.15); thud(T1+2.02,.42)
    # 5·6
    tv(C[4],V['h1']-.4,.045); tv(V['h1']-.4,h+.4,.018); tv(h+.9,C[6],.020)
    t=C[4]+2.4
    while t<V['h1']-.6: rub(t,.030,.2); t+=.62 if (t<V['w1']-.4 or t>V['w1']+2.2) else 3.0
    bigbell(h+.44,.078)
    # 7
    tv(C[6],C[7]-1.2,.014); paper(C[6]+.15,.08,.5); paper(V['k1']-.3,.05,.3)
    # 8
    paper(C[7]+.12,.05,.3); 
    # 9
    paper(C[8]+.05,.05,.4); [slap(SP['n12'][0]-.28+i*.02,.02) for i in range(1)]
    # 10
    q=V['h2']; boil(q-.4,C[10]-.1,.012)
    for i in range(3): rub(q+3.0+i*.17,.050); rub(q+3.72+i*.17,.050)
    squeak(q+3.22,.018); squeak(q+3.95,.018,1.08)
    # 11·12
    waves(C[10],V['p2']-.18,.070,5.0,-1.4); waves(V['p2']-.18,C[12],.040); gull(C[11]+.4,.026); gull(C[11]+1.9,.020,.93)
    shutter(fl-.02,.50); a(F,A.noise(.5,2500,8000,9),fl+.02,.05)
    # 13
    slap(C[12]+.12,.14); boil(C[12]+.4,C[13]-1.0,.010); waves(C[12]+3.5,C[13],.016)
if __name__=='__main__':
    print(CUTS); [print(k,v,round(LEN[k],2)) for k,v in V.items()]
