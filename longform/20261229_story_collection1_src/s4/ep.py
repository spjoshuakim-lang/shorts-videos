"""눈밭에 엎어 둔 빨간 대야 네 개 (2026-12-28)"""
import sys,os,math,wave,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lines import *
from draw import *
_d=os.path.dirname(os.path.abspath(__file__))
def _wav(k):
    w=wave.open(f'{_d}/voice/{k}.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768,w.getframerate()
# (컷별 대사, 앞 여백, 뒤 여백, 대사 사이)
PLAN=[(['n1'],.35,.5,.3),(['n2'],.35,.5,.3),(['w1','d1'],.35,.5,.4),(['n3','d1b','n4'],.35,.55,.35),(['n5'],.45,.6,.3),(['n6'],.35,1.0,.3),(['n7'],.45,1.0,.3),(['d2'],.4,.6,.3),(['k1','n8'],.45,.8,.45),(['d3'],.5,1.0,.3),(['n9'],.5,.9,.3),(['n10'],.5,1.2,.3),(['n11','g1'],.5,.9,.5),(['n12'],.7,3.1,.3)]
TXT={'n1':['경비 아저씨가 눈밭에','<b>빨간 대야 네 개</b>를<br>엎어 놓았습니다','그리고 아무도<br>못 건드리게 했죠'],
'n2':['다른 길은<br>새벽부터 말끔히 쓸면서','1층 할아버지 댁 앞만<br><b>그대로</b> 뒀습니다'],
'w1':['“아저씨!<br>여긴 왜 안 치워요?”','“누가 넘어지면<br>어쩌려고요!”'],
'd1':['“죄송합니다…”','“<b>내일은</b>, 꼭 치울게요.”'],
'n3':['다음 날도, 그다음 날도','대답은 똑같았습니다'],'d1b':['“<b>내일은</b>, 꼭 치울게요.”'],
'n4':['사람들은 수군거렸죠','치우기 싫으니까<br>덮어 놓은 거라고'],
'n5':['1층 할아버지는<br>온종일 창가에 서서','그 대야만<br>내려다보셨습니다'],
'n6':['닷새째 아침','참다못한<br>3층 아주머니가','대야를 번쩍<br>들었습니다'],
'n7':['조그만 <b>발자국</b>이','하나 있었습니다'],
'd2':['“1층 어르신<br>손녀 발자국이에요.”','“지난 일요일에, 먼 나라로<br>이사를 갔거든요.”'],
'k1':['“할아버지!<br>나랑 같이 걸어요!”'],
'n8':['떠나던 날, 무릎이 아픈<br>할아버지는','창가에서<br>손만 흔들었습니다'],
'd3':['“어르신이 날마다”','“<b>하루만 더</b> 보고<br>싶다고 하셔서요.”','“그래서 자꾸,<br><b>내일</b>이 됐네요.”'],
'n9':['그날 밤, 큰 눈이<br>온다고 했습니다','대야는 <b>네 개</b>','발자국은,<br><b>열한 개</b>'],
'n10':['다음 날 아침','대야는','<b>열한 개</b>가<br>되어 있었습니다'],
'n11':['할아버지가, 지팡이를<br>짚고 나오셨습니다'],
'g1':['“그래, 지우야.”','“할아버지랑,<br>같이 걷자.”'],
'n12':['눈밭엔','둘이 나란히 걸어간 길이<br>남았습니다']}
SPLIT={'n1':[1.28,4.56],'w1':[2.2],'d3':[1.28,4.0],'n10':[1.52,2.98],'g1':[2.48],'n12':[1.28]}  # 자막이 바뀌는 시각(초)
CUTS=[0]; V={}; CAPS=[]; SP={}; LEN={}
if all(os.path.exists(f'{_d}/voice/{k}.wav') for k in LINES):
    for ks,a,b,m in PLAN:
        t=CUTS[-1]+a
        for i,k in enumerate(ks):
            x,sr=_wav(k); n=int(.02*sr); D=len(x)/sr; LEN[k]=D; q=[np.sqrt((x[j:j+n]**2).mean())<.012 for j in range(0,len(x)-n,n)]
            V[k]=round(t,2); gaps=[];st=None
            for j,z in enumerate(q):
                if z and st is None: st=j
                if not z and st is not None:
                    if st*.02>.25 and (j-st)*.02>=.08 and j*.02<D-.3: gaps.append((j-st,j*.02))
                    st=None
            c=TXT[k]; sp=list(SPLIT[k]) if k in SPLIT else sorted(g[1] for g in sorted(gaps,reverse=True)[:len(c)-1]); sp=[0]+sp
            if len(sp)!=len(c): w=[len(re.sub('<.*?>','',h)) for h in c]; sp=[D*sum(w[:j])/sum(w) for j in range(len(c))]; print('쉼 부족→비례',k)
            SP[k]=[round(V[k]+s,2) for s in sp]; sp.append(D+(m-.08 if i<len(ks)-1 else min(b-.05,.5)))
            for j,h in enumerate(c): CAPS.append((V[k]+sp[j],V[k]+sp[j+1]-(.05 if j<len(c)-1 else 0),h,'say' if LINES[k][0]!='narr' else 'n'))
            t+=D+(m if i<len(ks)-1 else b)
        CUTS.append(round(t,2))
FADES=(9,11,12,14)
L={}
def faces(p,f,x,y,s,st):
    for n,k in st.items(): L[f'{p}_{n}']=T(x,y,s,f(uid=f'{p}{n}',**k))
gpfar=gramp(eo=.45,look=(0,8),uid='gf')
# 1 눈밭에 대야를 엎는 경비 아저씨
L['1_bg']=closeyard(DAY)
faces('1',guard,540,470,1.12,dict(o=dict(eo=.42,look=(0,9)),c=dict(eo=.1),f=dict(eo=.85,look=(0,1)),g=dict(eo=.1)))
L['1_h']=T(540,1130,.92,GH()); L['1_u']=T(540,900,.92,GH(up=1)); L['1_fs']=frontsnow(DAY); L['1_s']=T(540,1130,2.5,'<ellipse cx="0" cy="10" rx="126" ry="30" fill="#7d94b6" opacity=".75" filter="url(#b4)"/>')
# 2 앞마당
L['2_bg']=yard(DAY,RED,gp=gpfar); L['2_g']=T(172,1270,.76,guardfull(eo=.5,look=(6,8),uid='g2'))
# 3 항의
L['3_bg']=yblur(DAY,RED,-620,-560,1.5)
faces('3a',lady,292,640,1.0,dict(o=dict(eo=.95,brow=10,look=(9,-1),turn=9),c=dict(eo=.1,brow=10,turn=9),t=dict(eo=.95,brow=10,look=(9,-1),turn=9,mouth='talk')))
broom=T(-52,0,1,ln('M262,300 L236,1500','#6b4a2a',30)+ln('M262,300 L236,1500','#a67a48',20)+'<path d="M140,640 Q180,560 230,560 L262,640 Q220,690 160,700Z" fill="#e9e6df"/>'+''.join(fingers([(286,566+i*36),(246,560+i*36),(212,568+i*36)],38,'#e9e6df','#aaa698') for i in range(4)))
faces('3b',lambda **k:guard(**k)+broom,770,600,1.02,dict(o=dict(eo=.5,look=(-6,8),turn=-7),c=dict(eo=.1,turn=-7),t=dict(eo=.5,look=(-6,8),turn=-7,mouth='talk')))
# 4 날마다
for n,P,lt in(('d',DAY,()),('s',SUN,('s','2')),('n',NIG,('s','1','3','2')),('e',DAY,())):
    if n!='e': L[f'4_{n}']=T(-640,-560,1.5,yard(P,RED,gp=gpfar,lit=lt))
L['4_p']=back(-180,1080,1.0,'#3a2c2a','#6e5a68',1)+back(1250,1110,1.08,'#2a2830','#4d6472')
for n,m in(('o','flat'),('t','talk')): L[f'4_g{n}']=T(176,1452,1.12,guardfull(eo=.5,look=(6,8),mouth=m,uid='g4'+n))
L['4_q']=back(80,1150,.94,'#5b4a40','#7a6a4a',1)+back(1010,1170,.9,'#4a3a34','#8a5f54')
# 5 창가의 할아버지 / 10 따뜻한 창가
L['5_bg']=windowbg(DAY,0); L['5_fg']=windowfg(DAY,0)
WC=lambda f:(lambda **k:f(**k))
def inwin(p):
    for n in list(L):
        if n.startswith(p+'_') and n[len(p)+1:] in('o','c'): L[n]='<clipPath id="iw"><rect x="132" y="190" width="816" height="1046"/></clipPath><g clip-path="url(#iw)">'+L[n]+'</g>'
HD=lambda:'<clipPath id="ih"><rect x="132" y="190" width="816" height="1040"/></clipPath><g clip-path="url(#ih)">'+T(800,1000,1.0,glasshand())+'</g>'
faces('5',gramp,556,640,1.22,dict(o=dict(eo=.42,look=(-3,9)),c=dict(eo=.1)))
L['10_bg']=windowbg(MOR,1); L['10_fg']=windowfg(MOR,1)
faces('10',gramp,556,640,1.22,dict(o=dict(eo=.58,look=(-3,7),mouth='smile',wet=1),c=dict(eo=.1,mouth='smile')))
for p in('5','10'): inwin(p); L[p+'_fg']=HD()+L[p+'_fg']
# 6 대야를 드는 아주머니
L['6_bg']=yblur(DAY,{},-560,-560,1.45,fp=0)+snowfloor(DAY,900)
faces('6',lady,540,470,1.12,dict(o=dict(eo=.8,brow=11,look=(0,7)),c=dict(eo=.1,brow=11),w=dict(eo=1.2,brow=-9,look=(0,9),mouth='talk')))
L['6_h']=T(540,1130,.92,LH()); L['6_u']=T(540,905,.92,LH(up=1)); L['6_fs']=frontsnow(DAY,1)
# 7 발자국
L['7_bg']=printscene(DAY); L['7_h']=T(800,1080,1.12,reachhand())
# 8 다시 덮는 경비 아저씨
L['8_bg']=closeyard(MOR)
faces('8',guard,540,470,1.12,dict(o=dict(eo=.55,look=(-4,5),mouth='smile'),c=dict(eo=.1,mouth='smile'),t=dict(eo=.55,look=(-4,5),mouth='talk')))
L['8_h']=T(540,1130,.92,GH()); L['8_fs']=frontsnow(MOR,1); L['8_s']=T(540,1130,2.5,'<ellipse cx="0" cy="10" rx="126" ry="30" fill="#7a8dbd" opacity=".7" filter="url(#b4)"/>')
# 9 떠나던 날
L['9_out']=outside(); L['9_in']=roomframe()
for p in(0,1): L[f'9_g{p}']=T(752,1040,.74,girl(p,uid=f'gi{p}'))
L['9_b']=T(262,1960,1.85,grampback()); L['9_w']=T(560,1120,1.0,wavehand())
# 11 큰 눈 오는 밤
L['11_bg']=yard(NIG,RED,gp=gramp(eo=.5,look=(0,8),uid='gn'),lit=('1','3','e'))+'<ellipse cx="772" cy="1090" rx="430" ry="190" fill="#ffdca0" opacity=".26" filter="url(#b60)"/>'
L['11_g']=T(196,1300,.92,recolor(man_back(),GC).replace('#0e162c',GD).replace('#5a6fa3',GL).replace('#0b1226',GD).replace('#2a3a64','#3a4d41').replace('#5d626c','#3a4350')+'<path d="M-136,-438 Q0,-456 136,-438 L138,-408 Q0,-424 -139,-408Z" fill="#e3ea6d"/><path d="M-74,-640 C-84,-792 84,-792 74,-640 Q0,-612 -74,-640Z" fill="#3b4652"/><path d="M-80,-676 Q0,-648 80,-676 L78,-618 Q0,-590 -78,-618Z" fill="#a3978a"/>')
# 12 열한 개의 대야
ppl=T(362,1000,.52,guardfull(eo=.6,mouth='smile',uid='g3'))+T(252,1016,.54,ladyfull(None,eo=.8,mouth='smile',uid='l3'))
nb=T(1172,1046,.52,manfull('#5d7fa0','#33506d',eo=.8,mouth='smile',uid='m1'))
_y12=lambda u:yard(MOR,ALL,cap=1,fp=0,gp=gramp(eo=.72,mouth='smile',look=(0,7),wet=1,uid=u),lit=('2',),mid=ppl)+nb
T12={'12_z':(2.6,540-2.6*772,960-2.6*740),'12_y':(1.7,540-1.7*735,960-1.7*830),'12_bg':(1.0,0,0)}
for n,(z_,x_,y_) in T12.items(): L[n]=T(x_,y_,z_,_y12('g'+n[-1]))
# 13 할아버지
L['13_bg']=entrance(MOR)
for p in(0,1): L[f'13_f{p}']=T(330,1180,.98,grampfull(p,eo=.5,look=(6,8),mouth='smile',uid=f'gw{p}'))
L['13_cb']=yblur(MOR,{},-420,-620,1.5,f='b22',cap=1,fp=0,lit=('2',))
hand13=ln('M300,820 Q316,690 236,584','#5b4e3c',112)+ln('M300,820 Q316,690 236,584','#8b7a62',100)+ln('M200,640 Q236,604 288,602','#5b4e3c',7,.7)+ln('M250,420 L262,1500','#5e3c20',34)+ln('M250,420 L262,1500','#7a5230',22)+''.join(fingers([(286,452+i*37),(242,440+i*37),(206,452+i*37)],40) for i in range(4))+ln('M206,432 Q250,392 300,428','#5e3c20',36)+fingers([(280,440),(240,416),(204,430)],38)
faces('13c',lambda **k:grampout(**k)+hand13,500,600,1.2,dict(o=dict(eo=.6,look=(3,9),mouth='smile',wet=1),c=dict(eo=.1,mouth='smile'),t=dict(eo=.6,look=(3,9),mouth='talk',wet=1)))
# 14 나란히 걸어간 길
L['14_bg']=topsnow()
for i in range(9): L[f'14_s{i}']=bigstep(i)
LAYERS=L
BGMODE={k:'keep' for k in L}
_v14=lambda t,l,u:(lambda k:(-20+560*k,770,1.42-.50*k))(min(max(l/6.4,0),1)**2*(3-2*min(max(l/6.4,0),1)))
VIEW={1:(540,755,.84),2:(640,930,.90),3:(540,770,.92),4:(540,800,.88),5:(540,735,.88),6:(540,790,.86),7:(560,745,.95),8:(540,755,.84),9:(560,770,.86),10:(540,735,.88),11:(640,930,.90),12:(540,960,1.0),13:lambda t,l,u:(620,900,.9) if t<V['g1']-.35 else (560,790,.9),14:_v14}
def scene(E,c,t,l,u):
    import cv2
    im=E.new(); P=E.put; M=E.M; br=math.sin(t*1.9)*2.2; ez=E.ease; out=E.out
    def face(p,k,m,bl=()): P(im,f'{p}_'+('c' if E.blink(l,bl) else 't' if k and E.talking(k,t) else 'o'),m)
    view=lambda z,vx,vy:M(z,vx,vy,540-vx,960-vy)
    if c==1:
        d=out((l-.55)/.8); z=1.05-.05*ez((l-1.9)/2.0); fr=t>SP['n1'][2]-.15; b=-7*math.sin(min(max(l-1.35,0),.26)/.26*math.pi); k=1 if d>.42 else 0
        P(im,'1_bg',M(z,540,960)); P(im,'1_'+('g' if fr and E.blink(l,(6.2,)) else 'f' if fr else 'c' if E.blink(l,(3.1,)) else 'o'),M(z,540,960,0,br+20*d*(not fr)))
        P(im,'1_fs',M(z,540,960)); P(im,'1_s',M(z*(.7+.3*d),540,1130),.25+.75*d)
        if k<1: P(im,'1_u',M(z,540,960,0,230*d+br*(1-d)),1-k if k>0 else 1)
        if k>0: P(im,'1_h',M(z,540,960,0,-230*(1-d)+b),k)
        g='cold'
    elif c==2:
        z=1.0+.17*ez(u); P(im,'2_bg',M(z,690,1010)); P(im,'2_g',M(z,690,1010,0,0,1.6*math.sin(l*4.2))); g='cold'
    elif c==3:
        k=ez((t-V['d1']+.35)/.5); z=1.03; dx=14-30*k
        P(im,'3_bg',M(1.03,540,900,dx*.4)); face('3b','d1',M(z,540,900,dx,br),(1.2,4.6,6.4)); face('3a','w1',M(z,540,900,dx-20*k,-br+(3*math.sin(t*16) if E.talking('w1',t) else 0)),(2.0,4.9)); g='cold'
    elif c==4:
        a,b=V['d1b']-1.4,V['n4']-.3; P(im,'4_d',M(1+.05*u,540,960)); k=ez((l-.9)/.5); 
        if k>0: P(im,'4_s',M(1+.05*u,540,960),k)
        k=ez((l-2.2)/.5); 
        if k>0: P(im,'4_n',M(1+.05*u,540,960),k)
        k=ez((l-3.6)/.6)
        if k>0: P(im,'4_d',M(1+.05*u,540,960),k)
        k=out((t-a-.95)/.5)
        if k>0 and t<b+1.2: P(im,'4_gt' if E.talking('d1b',t) else '4_go',M(1+.04*u,540,960,-430*(1-k),8*ez((t-V['d1b']+.1)/.35),4*ez((t-V['d1b']+.1)/.35)*(1-ez((t-V['d1b']-1.7)/.3))))
        k=out((t-b)/.6)
        if k>0: P(im,'4_p',M(1+.03*u,540,1100,0,(1-k)*520+br)); 
        k2=out((t-b-.35)/.6)
        if k2>0: P(im,'4_q',M(1+.03*u,540,1100,0,(1-k2)*520-br))
        g='cold'
    elif c==5: P(im,'5_bg',M(1.0+.05*u,540,800)); face('5',None,M(1.0+.07*u,540,800,0,br),(1.3,3.4)); P(im,'5_fg',M(1.0+.05*u,540,800)); g='cold'
    elif c==6:
        s0=SP['n6'][2]; h=out((t-s0+.02)/.36); w=t>s0+.95; z=1.0+.05*u; k=1 if h>.5 else 0
        P(im,'6_bg',M(1.0+.03*u,540,960)); P(im,'6_'+('w' if w else 'c' if E.blink(l,(1.5,3.2)) else 'o'),M(z,540,960,0,br*(not w)+18*(1-h)-8*h)); P(im,'6_fs',M(z,540,960))
        if k<1: P(im,'6_h',M(z,540,960,0,-225*h),1-k if k>0 else 1)
        if k>0: P(im,'6_u',M(z,540,960,0,225*(1-h)+(0 if w else br),-2*h),k)
        g='cold'
    elif c==7:
        z=1.0+.13*ez(u); P(im,'7_bg',M(z,530,740)); k=ez((l-1.6)/1.4); P(im,'7_h',M(z,530,740,560*(1-k)+4*math.sin(t*5)*k,190*(1-k)+3*math.sin(t*7)*k)); E.dust(im,t); g='neutral'
    elif c==8:
        d=ez((l-.6)/4.6); z=1.0+.04*u; P(im,'8_bg',M(z,540,960)); face('8','d2',M(z,540,960,0,br+14*d),(1.4,3.2,5.6)); P(im,'8_fs',M(z,540,960)); P(im,'8_s',M(z*(.9+.1*d),540,1130),.45+.55*d); P(im,'8_h',M(z,540,960,0,-56*(1-d))); E.dust(im,t); g='warm'
    elif c==9:
        P(im,'9_out',M(1.0+.05*u,700,900)); E.flakes(im,t,0,0,False); f=int(l*3.2)%2; b=abs(math.sin(l*3.2*math.pi)); P(im,f'9_g{f}',M(1.0+.05*u,700,900,0,-14*b)); E.flakes(im,t,0,0,True)
        im=cv2.addWeighted(im,.86,np.full_like(im,(224,240,255)),.14,0); P(im,'9_in',M(1.0+.03*u,600,900)); k=out((t-SP['n8'][1]+.75)/.55)
        if k>0: P(im,'9_w',M(1.0+.04*u,560,1120,-150*(1-k),420*(1-k),11*math.sin(l*5.2)*k-30*(1-k)))
        P(im,'9_b',M(1.0+.04*u,540,1200,0,br)); g='warm'
    elif c==10: P(im,'10_bg',M(1.10+.05*u,560,760)); face('10',None,M(1.10+.08*u,560,760,0,br),(1.6,4.3,6.6)); P(im,'10_fg',M(1.10+.05*u,560,760)); E.dust(im,t); g='warm'
    elif c==11:
        z=1.0+.10*ez(u); m=M(z,760,1080); P(im,'11_bg',m); ov=np.zeros((540,960,3),np.uint8)
        for i in range(11):
            a=(t-SP['n9'][1]-.02*i)/.35 if i in RED else 9
            b=(t-SP['n9'][2]-.1-.11*i)/.3; k=0
            if i in RED: k=max(0,math.sin(min(max(a,0),2.4)/2.4*math.pi))*.8 if a<2.4 else 0
            if b>0: k=max(k,out(b)*.95)
            if k>0: 
                x,y,s,_=fps(i); X,Y=E.pt(m,x,y-(26 if i in RED else 0)); cv2.ellipse(ov,(int(X/2),int(Y/2)),(int(46*z*s/.5*.55),int(26*z*s/.5*.55)),0,0,360,(int(70*k),int(165*k),int(235*k)),-1,cv2.LINE_AA)
        im[:]=cv2.add(im,cv2.resize(cv2.GaussianBlur(ov,(0,0),9),(1920,1080))); P(im,'11_g',M(z,760,1080,0,br*.4)); E.flakes(im,t,0,0,False); E.flakes(im,t*1.15,0,0,True); g='neutral'
    elif c==12:
        q=SP['n10'][2]-.35; k=ez((t-q)/1.7); z0=2.75+.10*min(l/(q-CUTS[11]),1); z=z0+(1.16-z0)*k; vx,vy=772-92*k,762+203*k
        n='12_z' if k<=0 else '12_y' if z>1.45 else '12_bg'; s0,tx,ty=T12[n]; r=z/s0; P(im,n,M(r,0,0,540-z*vx-r*tx,960-z*vy-r*ty))
        E.dust(im,t); g='warm'
    elif c==13:
        q=V['g1']-.35
        if t<q:
            v=ez((l-.2)/3.4); f=int(l*2.6)%2; on=.2<l<3.5; P(im,'13_bg',M(1.0+.05*u,540,1000)); P(im,f'13_f{f if on else 0}',M(1.0+.10*v,330,1180,120*v,34*v-(7*abs(math.sin(l*2.6*math.pi)) if on else 0),(1.2*math.sin(l*2.6*math.pi) if on else 0)))
        else:
            v=(t-q)/(CUTS[13]-q); P(im,'13_cb',M(1.03+.03*v,540,900)); face('13c','g1',M(1.0+.06*v,520,900,0,br),())
        E.dust(im,t); g='warm'
    else:
        m=M(1.0); P(im,'14_bg',m)
        for i in range(9):
            k=out((l-.35-i*.62)/.22)
            if k>0: P(im,f'14_s{i}',m,k)
        E.dust(im,t); g='neutral'
    return E.grade(im,g,False,t)
def sound(A):
    a,p=A.add,A.piano; C=CUTS; SR=A.SR; B_,F=A.bgm,A.fx; rng=np.random.default_rng(11); f=lambda m:440*2**((m-69)/12)
    def part(m,d,ps):
        x=np.arange(int(d*SR))/SR; return sum(g*np.sin(2*np.pi*f(m)*r*x)*np.exp(-x*q) for r,g,q in ps)*np.minimum(x/.004,1)*np.minimum((d-x)/.08,1)
    box=lambda m,v=.3:part(m,2.6,((1,1,2.0),(2.005,.32,3.4),(3.01,.10,5),(5.42,.10,10)))*v          # 오르골
    piz=lambda m,v=.3:part(m,.9,tuple((k,1/k**1.25,4.5+2.4*k) for k in range(1,7)))*v                  # 뜯는 현
    # 1) 궁금한 앞부분: 3박자, 뜯는 현 + 드문 피아노
    s=C[6]; B=.6
    cold=[(47,(59,62,66)),(47,(59,62,66)),(43,(59,62,67)),(43,(59,62,67)),(40,(59,64,67)),(40,(59,64,67)),(42,(58,61,66)),(42,(58,61,64))]
    mel=[[(0,78),(1,74)],[(0,71)],[(0,79),(1,74)],[(0,71)],[(0,76),(1,79)],[(0,78),(2,76)],[(0,73)],[(1,70),(2,73)],[(0,74),(1,78)],[(0,83)],[(0,81),(1,79)],[(0,74)],[(0,76),(1,74)],[(0,71),(2,67)],[(0,66),(1,70)],[(0,73)]]
    t=.25; i=0
    while t<s-1.3:
        soft=C[4]-.4<t<C[5]; b,ch=cold[i%8]; a(B_,piz(b,.42 if not soft else .2),t); a(B_,p(b,2.4,.16),t)
        for k in(1,2):
            for m in ch: a(B_,piz(m,.13 if not soft else .05),t+k*B)
        for o,m in mel[i%16]: a(B_,p(m,2.6,.3 if not soft else .24),t+o*B)
        t+=3*B; i+=1
    a(B_,A.pad((59,62,66),C[5]-C[4]+1.2,.03),C[4]-.4)
    # 2) 발자국 뒤: 오르골 왈츠 → 피아노·현
    warm=[(38,(57,64,66)),(38,(59,62,67)),(35,(57,62,66)),(43,(59,62,66)),(40,(55,59,62)),(45,(55,62,64)),(42,(57,62,66)),(45,(57,61,64))]
    wm=[[(0,74),(1,78),(2,81)],[(0,83),(2,81)],[(0,78),(2,74)],[(0,76),(1,78),(2,76)],[(0,71),(2,74)],[(0,76),(2,79)],[(0,78)],[(1,73),(2,76)],[(0,81),(1,78),(2,74)],[(0,79),(2,83)],[(0,81),(2,78)],[(0,74),(1,76),(2,78)],[(0,79),(2,76)],[(0,73),(1,76),(2,79)],[(0,78),(2,81)],[(0,86)]]
    def theme(t0,t1,j0,full,B):
        t=t0; j=j0
        while t<t1-.3:
            b,ch=warm[j%8]
            if full>0:
                a(B_,p(b,3.4,.24+.10*full),t); a(B_,p(ch[0],2.8,.17+.05*full),t+B); a(B_,p(ch[1],2.8,.15+.05*full),t+1.5*B); a(B_,p(ch[2],2.8,.17+.05*full),t+2*B)
                a(B_,A.pad((b+12,)+ch,3*B+1.5,.009+.010*full),t)
            for o,m in wm[j%16]: a(B_,box(m,.20),t+o*B); (a(B_,p(m-12 if full<1 else m,3.2,.26*full+.06),t+o*B) if full>0 else None)
            t+=3*B; j+=1
        return j
    n1=C[7]+.1; B1=(n1-s-.1)/6
    theme(s+.1,n1,0,0,B1); g=(C[10]-n1)/12; B2=g/3; theme(n1,C[10]-.05,2,.45,B2)
    # 3) 밤: 낮고 성기게
    nt=C[10]; q=SP['n10'][2]-.3; B3=(q-nt)/18
    for i,(b,ch,m) in enumerate(((47,(59,62,66),78),(43,(59,62,67),74),(40,(59,64,67),76),(45,(57,61,64),73),(47,(59,62,66),74),(45,(57,62,64),None))):
        t=nt+i*3*B3; a(B_,p(b,4,.26),t); a(B_,p(ch[1],3,.14),t+1.5*B3); a(B_,A.pad(ch,3*B3+1.6,.016),t); m and a(B_,p(m,3,.2),t+B3)
    for i,m in enumerate((62,64,66,69,71,74,76,78,81,83,86)): a(F,box(m,.055),SP['n9'][2]+.1+.11*i)
    # 4) 열한 개의 대야: 활짝
    for i,m in enumerate((50,57,62,66,69,74,78,81,86)): a(B_,p(m,3.6,.3),q-.02+i*.055); a(B_,box(m+12,.05),q+.2+i*.06)
    e=C[-1]-3.0; nb=9; B4=(e-q-.6)/(3*nb); theme(q+.6,e,0,1.0,B4)
    for i,m in enumerate((38,50,57,62,66,69,74)): a(B_,p(m,4.5,.34),e+i*.07)
    a(B_,box(86,.16),e+.55); a(B_,box(81,.12),e+1.2); a(B_,A.pad((50,57,62,66),3.0,.03),e)
    A.bgm_env=([0,s-1.6,s-.6,s-.58,s-.02,s],[.9,.9,0,0,0,1]); A.silence=[(s-.5,s)]
    # 효과음
    def crunch(t0,g,d=.26):
        n=int(d*SR); x=A.noise(d,500,3800,5); gr=np.repeat(rng.uniform(.1,1,n//360+1),360)[:n]; a(F,x*gr,t0,g)
    def thud(t0,g):
        n=int(.32*SR); x=np.arange(n)/SR; a(F,(np.sin(2*np.pi*(150*np.exp(-x*9)+62)*x)*np.exp(-x*15)+.35*np.sin(2*np.pi*318*x)*np.exp(-x*26)+.2*np.sin(2*np.pi*545*x)*np.exp(-x*34))*np.minimum(x/.003,1),t0,g); crunch(t0,g*.8,.2)
    def sweep(t0,g,d=.42):
        n=int(d*SR); x=np.arange(n)/n; a(F,A.noise(d,1300,6500,.5)*np.sin(np.pi*x)**1.5,t0,g)
    for c,g in((1,.13),(2,.12),(3,.10),(4,.10),(6,.12),(11,.26)): a(F,A.wind(C[c]-C[c-1]-(.6 if c==6 else 0)),C[c-1],g)
    thud(1.33,.34)
    t=C[1]+.15
    while t<C[2]-.4: sweep(t,.085); t+=.75
    for x in(.9,2.2,3.6): a(F,A.noise(.05,1800,6000,70),C[3]+x,.10)
    t0=V['n4']+.1; d=C[4]-t0; n=int(d*SR); x=np.arange(n)/SR; mur=np.zeros(n)   # 웅성거림
    for k,(lo,hi) in enumerate(((220,620),(300,900),(420,1300))):
        z=A.noise(d,lo,hi,.01); m=np.interp(x,np.arange(0,d+.2,.13),np.convolve(rng.uniform(0,1,len(np.arange(0,d+.2,.13))),(.25,.5,.25),'same')); mur+=z*m**1.6
    a(F,mur*np.minimum(x/.5,1)*np.minimum((d-x)/.4,1),t0,.17)
    t=C[4]+.5
    while t<C[5]-.3: a(F,A.noise(.03,1800,6000,90),t,.10); t+=1
    u=SP['n6'][2]; n=int(.16*SR); x=np.arange(n)/SR; a(F,np.sin(2*np.pi*(260+900*x/.16)*x)*np.exp(-x*20)*np.minimum(x/.004,1),u-.02,.16); sweep(u,.12,.34)
    a(F,A.chime(),C[6]+.05,.025)
    thud(C[7]+5.15,.13)
    t=C[8]+.05
    while t<C[9]-.3: crunch(t,.07,.16); t+=1/3.2
    a(F,A.chime(),q+.15,.045)
    t=C[12]+.25
    while t<C[12]+3.4: crunch(t,.16); a(F,A.noise(.05,300,1800,60),t+.12,.10); t+=1/2.6*1.0
    for i in range(9): crunch(C[13]+.37+i*.62,.17); (a(F,A.noise(.05,300,1800,60),C[13]+.50+i*.62,.08) if i%2==0 else None)
