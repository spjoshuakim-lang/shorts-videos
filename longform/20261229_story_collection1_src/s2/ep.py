"""늘 3분 늦는 막차 (2026-12-26)"""
import sys,os,math,wave; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lines import *
from draw import *
_d=os.path.dirname(os.path.abspath(__file__))
def _wav(k):
    w=wave.open(f'{_d}/voice/{k}.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768,w.getframerate()
# (컷별 대사, 앞 여백, 뒤 여백)
PLAN=[(['n1'],.9,.6),(['p1'],.45,.5),(['d1'],.5,.6),(['n2'],.45,.7),(['n3'],.4,.9),(['n4'],.5,.75),(['n5'],.5,1.5),(['n6','n7'],.45,.7),(['w1'],.5,.5),(['n8'],.45,1.1),(['n9'],.9,1.0),(['n10'],.4,.3),(['p2','n11'],.35,.7),(['n12'],1.0,3.0)]
TXT={'n1':['밤 11시 막차는','매일 <b>3분씩</b> 늦었습니다'],'p1':['“기사님, 또 3분이에요.”','“대체 뭘<br>기다리시는 거예요?”'],'d1':['“죄송합니다.<br>신호가 좀 걸려서요.”'],
'n2':['<b>거짓말</b>이었습니다','버스는 늘, 빌딩 앞 정류장에<br>문을 연 채 서 있었으니까요'],'n3':['민원은 쌓였고','기사는 시말서를 썼습니다'],'n4':['그래도 다음 날','또 <b>3분</b>'],
'n5':['그날 밤, 그 승객이<br>처음으로 창밖을 봤습니다'],'n6':['불 꺼진 빌딩에서','청소 일을 마친 아주머니가<br>절뚝이며 뛰어오고 있었습니다'],'n7':['일이 끝나는 시간은','<b>11시 2분</b>'],
'w1':['“아이고,<br>오늘도 안 놓쳤네.”','“제가 운이 참 좋아요.”'],'n8':['기사는, 그냥 웃기만 했습니다'],'n9':['봄이 되고','기사는 정년퇴직을 했습니다'],'n10':['새 기사의 첫날','11시 정각,<br>문이 닫히려던 순간'],
'p2':['“기사님, 잠깐만요.”','“이 버스는 원래,<br><b>3분 늦게</b> 가요.”'],'n11':['가장 크게 화를 내던<br><b>그 승객</b>이었습니다'],'n12':['막차는 오늘도','<b>3분</b> 늦습니다']}
SPLIT={'p1':[2.08],'p2':[1.48],'n4':[1.52]}
CUTS=[0]; V={}; CAPS=[]
if os.path.exists(f'{_d}/voice/d1.wav') and all(os.path.exists(f'{_d}/voice/{k}.wav') for k in LINES):
    for ks,a,b in PLAN:
        t=CUTS[-1]+a
        for i,k in enumerate(ks):
            x,sr=_wav(k); n=int(.02*sr); D=len(x)/sr; q=[np.sqrt((x[j:j+n]**2).mean())<.012 for j in range(0,len(x)-n,n)]
            V[k]=round(t,2); gaps=[];st=None
            for j,z in enumerate(q):
                if z and st is None: st=j
                if not z and st is not None:
                    if st*.02>.3 and (j-st)*.02>=.1 and j*.02<D-.4: gaps.append((j-st,j*.02))
                    st=None
            c=TXT[k]; sp=list(SPLIT[k]) if k in SPLIT else sorted(g[1] for g in sorted(gaps,reverse=True)[:len(c)-1]); sp=[0]+sp
            if len(sp)!=len(c):
                import re; w=[len(re.sub('<.*?>','',h)) for h in c]; sp=[D*sum(w[:j])/sum(w) for j in range(len(c))]; print('쉼 부족→비례',k)
            sp.append(D+(.35 if i<len(ks)-1 or b<.6 else .55))
            for j,h in enumerate(c): CAPS.append((V[k]+sp[j],V[k]+sp[j+1]-(.05 if j<len(c)-1 else 0),h,'say' if LINES[k][0]!='narr' else 'n'))
            t+=D+(.4 if i<len(ks)-1 else b)
        CUTS.append(round(t,2))
FADES=(8,11,14)
G=lambda s,f='b10':f'<g filter="url(#{f})">{s}</g>'
def eyes(p,f,x,y,s,**k):
    for n,e in(('o',{}),('c',dict(eo=.1)),('t',dict(mouth='talk'))): L[f'{p}_{n}']=T(x,y,s,f(**{**k,**e}))
L={}
L['1_bg']=street(0); L['1_bus']=bus(0); L['1_st']=stop(1200)
L['2_bg']=businside(0); eyes('2',rider,400,640,1.25,eo=.8,brow=8,look=(6,3),turn=6,uid='r'); L['2_fg']=G(T(1010,2170,2.35,driverback()))
L['3_bg']=cockpit(0); eyes('3',driver,540,680,1.25,eo=.55,mouth='flat',look=(3,3),uid='d'); L['3_wh']=wheel()
L['4_bg']=street(0); L['4_bus']=bus(0)+stop(1200)
L['5_bg']=desk(); L['5_n1']=note(300,300,-14,'또 3분 지연'); L['5_n2']=note(800,260,9,'막차 매일 늦음'); L['5_n3']=note(860,1180,-8,'왜 안 가나요'); L['5_s']=simal(); L['5_h']=T(700,900,1.5,penhand())
for i,t in enumerate(('23:00','23:01','23:02','23:03')): L[f'6_{i}']=clock(t)
L['7_bg']=lobby(); L['7_w']=winframe()
for n,e in(('a',dict(eo=.8,look=(0,5),turn=2)),('b',dict(eo=1.0,look=(-10,1),turn=-14)),('c',dict(eo=.1,turn=-4))): L['7_'+n]=T(720,760,1.4,rider(uid='r3'+n,**e))
L['8_bg']=lobby(); L['8_r0']=T(540,1370,1.2,runner(0)); L['8_r1']=T(540,1370,1.2,runner(1))
L['9_bg']=businside(1); eyes('9',lady,540,660,1.3,eo=.62,mouth='smile',uid='l')
L['10_bg']=cockpit(1); L['10_m']=mirror()
for n,e in(('o',.5),('c',.1)): L['10_'+n]=f'<clipPath id="mr"><rect x="126" y="356" width="828" height="508" rx="90"/></clipPath><g clip-path="url(#mr)">{T(540,660,1.3,driver(eo=e,mouth="smile",uid="d2"))}<path d="M200,356 L360,864 H470 L310,356Z" fill="#fff" opacity=".1"/></g>'
L['11_bg']=street(1)+tree(130)+tree(1420)+tree(-420)+bus(1,True)+stop(1200)
L['12_bg']=button(); L['12_h']=T(560,930,1.35,pointing())
L['13_bg']=businside(1); eyes('13',rider,560,660,1.3,eo=.95,look=(4,0),uid='r4'); L['13_fg']=G(T(1080,2230,2.35,driverback()))
L['14_bg']=street(1)+tree(130)+tree(1420)+tree(-420)+bus(1)+stop(1200); L['14_r0']=T(300,1330,.85,runner(0)); L['14_r1']=T(300,1330,.85,runner(1))
LAYERS=L
BGMODE={**{k:'wide' for k in ('1_bg','4_bg','5_bg','6_0','6_1','6_2','6_3','7_bg','7_w','8_bg','11_bg','12_bg','14_bg')}}
VIEW={1:(560,870,.86),4:(620,850,.88),5:(560,800,.92),6:(540,690,.95),8:(520,930,.84),10:(540,660,.95),11:(560,870,.86),12:(540,790,.95),14:(560,925,.86)}
def petals(im,E,t):
    return E.petals(im,E,t)
def _petals_v(im,E,t):
    import cv2; ov=np.zeros((960,540,3),np.uint8); r=np.random.default_rng(3)
    for x,y,s,p in r.uniform(size=(46,4)):
        X=(x*640+math.sin(t*1.2+p*6)*26-t*18*(1+s))%620-40; Y=(y*1020+t*(38+50*s))%1000-20
        cv2.ellipse(ov,(int(X*16),int(Y*16)),(int((3+4*s)*16),int((2+2*s)*16)),int(t*70*(p-.5)+p*180),0,360,(200,190,250),-1,cv2.LINE_AA,4)
    im[:]=cv2.add(im,cv2.resize(cv2.convertScaleAbs(ov,alpha=.8),(1080,1920)))
def scene(E,c,t,l,u):
    im=E.new(); P=E.put; M=E.M; br=math.sin(t*1.9)*2.2; ez=E.ease
    def face(p,k,z,cx,cy,bl=()): P(im,f'{p}_'+('c' if E.blink(l,bl) else 't' if k and E.talking(k,t) else 'o'),M(z,cx,cy,0,br))
    if c==1:
        z=1.0+.05*u; dx=-1750*(1-E.out(l/2.2)); P(im,'1_bg',M(z,540,1000)); P(im,'1_bus',M(z,540,1000,dx)); P(im,'1_st',M(z,540,1000)); E.flakes(im,t,0,0,False); E.flakes(im,t,0,0,True); g='neutral'
    elif c==2:
        z=1.02+.05*u; P(im,'2_bg',M(1+.02*u)); face('2','p1',z,500,900,(1.9,3.6)); P(im,'2_fg',M(1.0+.03*u,900,1300,-10*u,br)); g='cold'
    elif c==3:
        z=1.02+.05*u; P(im,'3_bg',M(1+.02*u)); face('3',None,z,540,900,(.3,2.2,2.5)); P(im,'3_wh',M(z,540,900,0,br*.4)); g='cold'
    elif c==4:
        z=1.05+.38*ez(u); P(im,'4_bg',M(z,800,980)); P(im,'4_bus',M(z,800,980)); E.flakes(im,t,0,0,False); E.flakes(im,t,0,0,True); g='neutral'
    elif c==5:
        z=1.0+.05*u; P(im,'5_bg',M(z))
        for i,n in enumerate(('5_n1','5_n2','5_n3')):
            k=E.out((l-.25-i*.4)/.35)
            if k>0: P(im,n,M(z*(1.5-.5*k),540,800,0,-160*(1-k)),min(k*1.5,1))
        k=E.out((l-1.7)/.5)
        if l>1.7: P(im,'5_s',M(z,540,800,0,900*(1-k))); P(im,'5_h',M(z,540,800,14*math.sin(t*7)*k,900*(1-k)+7*math.sin(t*11)*k))
        g='cold'
    elif c==6:
        i=0 if l<.9 else 1 if l<1.5 else 2 if l<2.1 else 3; P(im,f'6_{i}',M(1.0+.10*ez(u),540,640)); g='neutral'
    elif c==7:
        k=ez((l-1.0)/.4); P(im,'7_bg',M(1.02+.03*u,540,900,-14*u)); P(im,'7_w',M(1.0+.03*u,540,900)); z=1.0+.05*u
        P(im,'7_a' if l<1.0 else '7_c' if l<1.13 else '7_b',M(z,720,900,0,br)); g='cold'
    elif c==8:
        P(im,'8_bg',M(1.0+.09*u,520,1100)); f=int(l*3.6)%2; x=-420+760*u; b=abs(math.sin(l*3.6*math.pi))
        P(im,f'8_r{f}',M(1.0+.12*u,540,1420,x,-16*b+(12 if f else 0),(3 if f else -1))); E.dust(im,t); g='warm'
    elif c==9:
        z=1.02+.05*u; P(im,'9_bg',M(1+.02*u)); E.dust(im,t); P(im,'9_'+('c' if E.blink(l,(1.6,3.4)) else 't' if E.talking('w1',t) else 'o'),M(z,540,900,0,br*2.4)); g='warm'
    elif c==10:
        z=1.0+.08*ez(u); P(im,'10_bg',M(1.0)); E.dust(im,t); P(im,'10_m',M(z,540,610)); P(im,'10_c' if E.blink(l,(1.0,2.9)) else '10_o',M(z,540,610,0,br*.5)); g='warm'
    elif c==11:
        P(im,'11_bg',M(1.02+.06*u,520,900)); petals(im,E,t); g='warm'
    elif c==12:
        k=ez((l-.4)/2.6); P(im,'12_bg',M(1.0+.05*u,540,800)); P(im,'12_h',M(1.0+.05*u,540,800,150*(1-k),330*(1-k)+34)); g='neutral'
    elif c==13:
        z=1.0+.06*u; P(im,'13_bg',M(1+.02*u)); E.dust(im,t); face('13','p2',z,560,900,(1.3,4.6,6.2)); P(im,'13_fg',M(1.0+.02*u,900,1300,40*u,br)); g='warm'
    else:
        z=1.12-.10*ez(u); P(im,'14_bg',M(z,560,1000)); f=int(l*3.4)%2; q=min(l/(CUTS[-1]-CUTS[-2]-1.0),1); x=-760+1160*q; b=abs(math.sin(l*3.4*math.pi))*(q<1)
        P(im,f'14_r{f}',M(z,560,1000,x*z,-11*b)); petals(im,E,t); g='warm'
    return E.grade(im,g,c==2,t)
def sound(A):
    a,p=A.add,A.piano; C=CUTS; s=C[7]-1.0
    cold=[(40,55,59,64),(36,55,60,64),(43,55,59,62),(38,54,57,62)]
    A.bars(.4,C[6]+1.0,cold,.4,[[],[(2,71)],[],[(1,69),(3,66)],[(2,71)],[(0,72),(2,71)],[(2,67)],[(1,66)],[(2,71)],[(0,76)],[(2,74)],[(0,69)],[(2,71)]],B=.8)
    warm=[(43,59,62,67),(38,57,62,66),(40,59,64,67),(36,60,64,67)]
    mel=[[(0,79),(2,78)],[(0,74)],[(0,76),(2,79)],[(0,76),(3,74)],[(0,83),(2,81)],[(0,78)],[(0,79),(2,76)],[(0,74)]]
    A.bars(C[7]+.1,C[-1]-1.8,warm,.5,mel*3,B=.8)
    t=C[7]; i=0
    while t<C[-1]-3: a(A.bgm,A.pad(tuple(warm[i%4][1:])+(warm[i%4][0]+12,),4.8,.011+.0011*i),t); t+=3.2; i+=1
    a(A.bgm,A.pad((43,59,62,67),3,.02),C[-1]-3)
    A.bgm_env=([0,s-1.2,s,s+.02,C[7]-.02,C[7]],[1,1,0,0,0,1]); A.silence=[(C[7]-.5,C[7])]
    F=A.fx; hiss=lambda d=1.0:A.noise(d,900,7000,3.2)
    def eng(t0,d,g): n=int(d*A.SR); x=np.arange(n)/A.SR; a(F,(np.sin(2*np.pi*46*x)+.6*np.sin(2*np.pi*92*x+np.sin(x*9))+.3*np.sin(2*np.pi*138*x))*np.minimum(x/.4,1)*np.minimum((d-x)/.4,1),t0,g)
    eng(0,C[3],.03); eng(C[3],C[4]-C[3],.035); eng(C[5],C[7]-C[5]-.7,.02); eng(C[8],C[10]-C[8],.02); eng(C[10],C[11]-C[10],.03); eng(C[12],C[14]-C[12],.02)
    a(F,A.wind(4.5),0,.2); a(F,hiss(),2.0,.10); a(F,A.wind(C[4]-C[3]),C[3],.18)
    for i in range(3): a(F,A.noise(.18,300,3000,22),C[4]+.3+i*.4,.35)
    for i in range(8): a(F,A.noise(.14,2500,8000,20),C[4]+2.2+i*.17,.04)
    for x in(.9,1.5,2.1): a(F,A.beep(),C[5]+x,.05)
    t=C[7]+.1
    while t<C[8]-.2: a(F,A.noise(.13,150,1600,26),t,.32); t+=1/3.6
    a(F,A.noise(.5,500,2500,5),C[8]+.05,.10); a(F,A.chime(),C[8]+.1,.05); a(F,hiss(),C[10]+.2,.07); a(F,A.chime(),C[11]+.3,.05); a(F,A.beep(),C[12]-.15,.06)
    t=C[13]+.2
    while t<C[-1]-1.3: a(F,A.noise(.12,150,1600,26),t,.15); t+=1/3.4
