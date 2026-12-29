"""매일 저녁 7시 잘못 걸려 온 전화 (2026-12-27)"""
import sys,os,math,wave; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lines import *
from draw import *
_d=os.path.dirname(os.path.abspath(__file__))
def _wav(k):
    w=wave.open(f'{_d}/voice/{k}.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768,w.getframerate()
LEN=lambda k:(lambda x:len(x[0])/x[1])(_wav(k))
PLAN=[(['n1','g1'],.5,.7),(['n2'],.4,.6),(['n3','m1'],.4,.6),(['n4'],.5,.8),(['g2'],.6,.8),(['n5','m2'],.4,.7),(['n6'],.6,1.1),(['n7'],.7,.7),(['m3'],.5,1.3),(['g3'],.6,.9),(['g4'],.6,1.1),(['g5'],.5,1.4),(['n8','m4'],.7,1.2),(['g6'],.8,3.2)]
TXT={'n1':['매일 저녁 <b>7시</b>면','모르는 할머니가<br>전화를 걸어 왔습니다'],'g1':['“아들,<br>밥은 먹었어?”'],'n2':['민수가 휴대폰 번호를<br>바꾼 날부터였습니다'],
'n3':['첫날, 배달이 급했던 민수는','그냥 대답해 버렸죠'],'m1':['“아, 네. 먹었어요.”','“식사는, 하셨어요?”'],'n4':['그 뒤로 매일 <b>7시</b>','아니라고 말할 때를<br>놓치고 말았습니다'],
'g2':['“오늘 많이 춥다.”','“장갑 꼭 끼고 다녀.”'],'n5':['한 달째 되던 날','배달이 밀린 민수는<br>그만 짜증을 냈습니다'],'m2':['“저 지금 바빠요!<br>끊을게요!”'],
'n6':['다음 날 7시, 전화가<br><b>오지 않았습니다</b>','그다음 날도','사흘째에도'],'n7':['나흘째 저녁','이번엔 민수가<br>먼저 걸었습니다'],'m3':['“할머니…”','“저, 아들 아닌 거<br>아시죠?”'],
'g3':['“알지.”','“<b>첫날부터</b> 알았어.”'],'g4':['“그 번호, 우리 아들이<br>쓰던 거야.”','“3년 전에,<br>먼저 갔어.”'],'g5':['“받을 사람도 없는데<br>그날은 누가 받더라고.”','“그러더니 묻잖아.”','“<b>식사는 하셨냐고.</b>”'],
'n8':['다음 날, 저녁 7시','할머니의 전화가<br>울렸습니다'],'m4':['“엄마.”','“밥은, 드셨어요?”'],'g6':['“그럼, 먹었지.”','“<b>아들은?</b>”']}
SPLIT={'m4':[1.16],'g5':[3.48,4.96],'n6':[3.62,4.72]}
CUTS=[0]; V={}; CAPS=[]; SP={}
import re
if all(os.path.exists(f'{_d}/voice/{k}.wav') for k in LINES):
    for ks,a,b in PLAN:
        t=CUTS[-1]+a
        for i,k in enumerate(ks):
            x,sr=_wav(k); n=int(.02*sr); D=len(x)/sr; q=[np.sqrt((x[j:j+n]**2).mean())<.012 for j in range(0,len(x)-n,n)]
            V[k]=round(t,2); gaps=[];st=None
            for j,z in enumerate(q):
                if z and st is None: st=j
                if not z and st is not None:
                    if st*.02>.25 and (j-st)*.02>=.08 and j*.02<D-.3: gaps.append((j-st,j*.02))
                    st=None
            c=TXT[k]; sp=list(SPLIT[k]) if k in SPLIT else sorted(g[1] for g in sorted(gaps,reverse=True)[:len(c)-1]); sp=[0]+sp
            if len(sp)!=len(c): w=[len(re.sub('<.*?>','',h)) for h in c]; sp=[D*sum(w[:j])/sum(w) for j in range(len(c))]; print('쉼 부족→비례',k)
            SP[k]=[V[k]+s for s in sp]; sp.append(D+(.3 if i<len(ks)-1 or b<.6 else .5))
            for j,h in enumerate(c): CAPS.append((V[k]+sp[j],V[k]+sp[j+1]-(.05 if j<len(c)-1 else 0),h,'say' if LINES[k][0]!='narr' else 'n'))
            t+=D+(.4 if i<len(ks)-1 else b)
        CUTS.append(round(t,2))
FADES=(5,8,11,13,14)
def eyes(p,f,x,y,s,**k):
    for n,e in(('o',{}),('c',dict(eo=.1)),('t',dict(mouth='talk'))): L[f'{p}_{n}']=T(x,y,s,f(**{**k,**e}))
arm=callarm(JK,'#6d2f18'); garm=callarm('#efe3cf','#cbb795',True)
M1=lambda **k:minsu(**k)+arm
MG=lambda **k:minsu(**k)+glove(arm)
GR=lambda **k:gran(**k)+garm
L={}
L['1_bg']=G(alley(0)); L['1_ph']=palm()+callscreen()+holdfing()
L['2_bg']=G(alley(0)+lamp(900)); eyes('2',minsu,540,680,1.25,eo=.95,brow=5,look=(-3,8),uid='m2')
L['3_bg']=corridor(); eyes('3',M1,480,610,1.12,eo=.85,look=(-7,3),turn=-5,uid='m3'); L['3_bag']=T(250,1130,.85,bagfront())
L['4_bg']=tabletop(); L['4_ph']=logscreen()
for i in range(5): L[f'4_r{i}']=logrow(i)
L['5_bg']=room(0); eyes('5',GR,470,700,1.2,eo=.6,mouth='smile',look=(-5,2),uid='g5')
L['6_bg']=G(alley(0)); eyes('6',M1,540,690,1.25,eo=.7,brow=11,look=(-8,2),turn=-7,uid='m6')
L['7_bg']=tabletop()
for i in range(3): L[f'7_{i}']=lockscreen(21+i)
L['8_bg']=alley(0)+lamp(860); L['8_s']=T(300,1370,1.0,scooter()); L['8_m']=T(690,1390,.98,standing())
L['9_bg']=G(alley(0)+lamp(1000)); eyes('9',M1,520,680,1.32,eo=.62,brow=-7,look=(-4,7),uid='m9')
L['10_bg']=room(1); eyes('10',GR,500,680,1.3,eo=.62,mouth='smile',look=(0,3),uid='g10')
L['11_bg']=photoscene()
L['12_bg']=G(room(1,False)); eyes('12',GR,520,690,1.55,eo=.6,mouth='smile',look=(-4,5),wet=1,uid='g12')
L['13_bg']=G(alley(1)+lamp(940)); eyes('13',MG,500,690,1.28,eo=.85,mouth='smile',look=(-3,3),uid='m13')
L['14_bg']=room(1); eyes('14',GR,540,560,1.05,eo=.6,mouth='smile',look=(-2,4),wet=1,uid='g14'); L['14_tb']=table()
LAYERS=L
BGMODE={k:'wide' for k in L if '_bg' in k and k!='3_bg'}
VIEW={1:(540,745,.90),8:(600,890,.84),11:(560,760,.92),14:(540,800,.92)}
def scene(E,c,t,l,u):
    im=E.new(); P=E.put; M=E.M; br=math.sin(t*1.9)*2.2; ez=E.ease
    def face(p,k,z,cx,cy,bl=()): P(im,f'{p}_'+('c' if E.blink(l,bl) else 't' if k and E.talking(k,t) else 'o'),M(z,cx,cy,0,br))
    def snow(): E.flakes(im,t,0,0,False); E.flakes(im,t,0,0,True)
    if c==1:
        r=(l%1.6<.9)*(t<V['g1']); s=4*math.sin(t*75)*r; P(im,'1_bg',M(1.05+.05*u)); snow(); P(im,'1_ph',M(1.0+.06*ez(u),540,800,s,0,s*.14)); g='neutral'
    elif c==2: P(im,'2_bg',M(1.03+.04*u)); snow(); face('2',None,1.02+.05*u,540,800,(.8,2.4)); g='cold'
    elif c==3: P(im,'3_bg',M(1.02+.03*u)); face('3','m1',1.01+.05*u,480,800,(1.2,3.6,5.6)); P(im,'3_bag',M(1.01+.05*u,480,800,0,br*1.6)); g='cold'
    elif c==4:
        z=1.0+.06*u; P(im,'4_bg',M(z)); P(im,'4_ph',M(z,540,760)); D=(CUTS[4]-CUTS[3])
        for i in range(5):
            k=E.out((l-.3-i*.5)/.35)
            if k>0: P(im,f'4_r{i}',M(z,540,760,0,-40*(1-k)),k)
        g='cold'
    elif c==5: P(im,'5_bg',M(1.02+.03*u)); face('5','g2',1.02+.05*u,470,800,(1.0,2.9)); g='cold'
    elif c==6:
        k=1 if t>V['m2']-.15 else 0; P(im,'6_bg',M(1.05+.03*u)); snow(); face('6','m2',1.02+.04*u+.09*k,560,760,(1.4,3.0)); g='cold'
    elif c==7:
        s=SP['n6']; i=0 if t<s[1]-.1 else 1 if t<s[2]-.1 else 2; z=1.0+.08*u; P(im,'7_bg',M(z)); P(im,f'7_{i}',M(z,540,760)); g='cold'
    elif c==8:
        z=1.0+.12*ez(u); P(im,'8_bg',M(z,640,1000)); P(im,'8_s',M(z,640,1000)); P(im,'8_m',M(z,640,1000,0,br*.4)); snow(); g='cold'
    elif c==9: P(im,'9_bg',M(1.03+.03*u)); snow(); face('9','m3',1.0+.08*ez(u),520,760,(1.1,3.2)); g='cold'
    elif c==10: P(im,'10_bg',M(1.02+.03*u)); E.dust(im,t); face('10','g3',1.0+.05*u,500,800,(.9,2.6)); g='warm'
    elif c==11: P(im,'11_bg',M(1.0+.12*ez(u),400,720)); E.dust(im,t); g='warm'
    elif c==12: P(im,'12_bg',M(1.03+.03*u)); E.dust(im,t); face('12','g5',.98+.07*u,520,800,(1.5,4.0,6.4,8.2)); g='warm'
    elif c==13: P(im,'13_bg',M(1.03+.04*u)); snow(); face('13','m4',1.0+.05*u,500,800,(1.3,3.9,5.6)); g='warm'
    else:
        z=1.1-.1*ez(u); P(im,'14_bg',M(z,540,900)); face('14','g6',z,540,900,(1.2,3.4,5.0)); P(im,'14_tb',M(z,540,900)); 
        E.steam(im,t,290,1090); E.steam(im,t+1.3,790,1090); E.dust(im,t); g='warm'
    return E.grade(im,g,False,t)
def sound(A):
    a,p=A.add,A.piano; C=CUTS; s=C[9]
    cold=[(45,57,60,64),(41,57,60,65),(48,55,60,64),(43,55,59,62)]
    A.bars(.3,s-.9,cold,.36,[[(2,76)],[],[(1,72),(3,74)],[(2,71)],[(0,69),(2,72)],[(2,77)],[(0,76)],[(2,74)],[(1,72)],[(0,69),(3,71)],[(2,72)],[(0,74)],[(2,76)]],B=.88)
    warm=[(41,57,60,65),(43,59,62,67),(40,55,59,64),(45,57,60,64),(41,57,60,65),(43,59,62,67),(48,60,64,67),(48,60,64,67)]
    mel=[[(0,81),(2,79)],[(0,79),(3,77)],[(0,76)],[(0,72),(2,76)],[(0,77),(2,81)],[(0,83),(2,79)],[(0,84)],[(2,79)]]
    A.bars(s+.1,C[-1]-2.2,warm,.46,mel*3,B=.88)
    t=s; i=0
    while t<C[-1]-3.5: a(A.bgm,A.pad(tuple(warm[i%8][1:])+(warm[i%8][0]+12,),5.2,.011+.0009*i),t); t+=3.52; i+=1
    a(A.bgm,A.pad((48,60,64,67),3.4,.022),C[-1]-3.4)
    A.bgm_env=([0,s-1.6,s-.6,s-.58,s-.02,s],[1,1,0,0,0,1]); A.silence=[(s-.5,s)]
    F=A.fx; SR=A.SR
    def bell(t0,g,d=.8,old=False):
        n=int(d*SR); x=np.arange(n)/SR; f1,f2=((880,1108) if not old else (1250,1010)); w=np.where((x*(9 if not old else 22)).astype(int)%2==0,np.sin(2*np.pi*f1*x),np.sin(2*np.pi*f2*x)); a(F,w*np.minimum(x/.01,1)*np.minimum((d-x)/.05,1),t0,g)
    bell(0,.05); bell(1.6,.028); a(F,A.beep(),V['g1']-.25,.05)
    for c in(1,2,6,8,9): a(F,A.wind(C[c]-C[c-1]),C[c-1],.15 if c!=8 else .22)
    a(F,A.noise(.3,300,2500,9),C[2]+.1,.12); a(F,A.beep(),V['m1']-.2,.03)
    for i in range(5): a(F,A.beep(),C[3]+.3+i*.5,.028)
    def tick(t0,t1,g):
        while t0<t1: a(F,A.noise(.03,1800,6000,90),t0,g); t0+=1
    tick(C[4]+.3,C[5],.12); tick(C[6]+.1,C[7],.32); tick(C[9]+.3,C[10],.05)
    a(F,A.beep(),V['m2']+LEN('m2')+.12,.06)
    for i in range(2): a(F,np.sin(2*np.pi*440*np.arange(int(.9*SR))/SR)*.5,C[8]-.62-0+i*1.6 if i==0 else C[8]+.0,.0)
    n=int(.8*SR); x=np.arange(n)/SR; tone=(np.sin(2*np.pi*440*x)+np.sin(2*np.pi*480*x))*np.minimum(x/.02,1)*np.minimum((.8-x)/.03,1); a(F,tone,V['n7']+LEN('n7'),.018)
    bell(V['m4']-1.0,.035,.8,True); a(F,A.chime(),C[13]+.2,.03)
    a(F,A.noise(.2,1500,6000,14),C[13]+.6,.05)
