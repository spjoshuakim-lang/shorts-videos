"""시험에 떨어진 날 아버지가 보낸 문자 '합격 추카한다' (2026-12-29)"""
import sys,os,math,wave,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lines import *
from draw import *
_d=os.path.dirname(os.path.abspath(__file__))
def _wav(k):
    w=wave.open(f'{_d}/voice/{k}.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768,w.getframerate()
# (컷별 대사, 앞 여백, 뒤 여백, 대사 사이)
PLAN=[(['d0','n1'],.3,.5,.3),(['n2'],.3,.45,.3),(['n3'],.8,.85,.3),(['w1','d1','n4','n5'],.35,.55,.32),(['m1','d2','n6'],.3,1.0,.3),(['n7a'],.45,.5,.3),(['n7b'],.35,1.15,.3),(['n8','n9a'],.35,.55,.42),(['n9b'],.35,.7,.3),(['n10','d3'],.4,.6,.75),(['n11','n11b'],.35,.8,.55),(['d4','d5'],.4,.75,.5),(['n12','d6','m2'],.4,1.0,.6),(['n13','d7','n14'],.45,3.0,.5)]
TXT={'d0':[''],'n1':['시험에 <b>세 번째</b><br>떨어진 날','아버지가 보낸<br>문자였습니다'],
'n2':['맞춤법도 틀린 게','꼭 <b>놀리는 것</b> 같았죠'],
'n3':['4년 동안, 제 문자엔','<b>답장 한 번</b> 없던<br>분이거든요'],
'w1':['“뭐 드릴까요?”'],'d1':['“난, 너랑 <b>같은 걸로</b>.”'],
'n4':['식당에서도 늘','<b>메뉴판</b>은<br>보지도 않으셨죠'],'n5':['저한테도, 통 관심이<br>없으신 줄 알았습니다'],
'm1':['“아버지!<br>저 떨어졌어요!”','“알고 보내신 거예요?”'],'d2':['“어… 아니,<br>그게 아니고…”'],
'n6':['또 얼버무리시길래','전화를<br>끊어 버렸습니다'],
'n7a':['며칠 뒤, 사과하러<br>고향집에 내려갔습니다'],
'n7b':['그런데 벽에','못 보던 <b>액자</b>가 하나<br>걸려 있었습니다'],
'n8':['합격한 사람은','<b>아버지</b>였습니다'],
'n9a':['일흔한 살에 본','<b>초등학교 졸업</b><br>검정고시'],
'n9b':['글을 모르셨다는 걸','저는 그날<br>처음 알았습니다'],
'n10':['낡은 공책엔 온통','<b>제가 보낸 문자</b>뿐이었습니다'],
'd3':['“아버지, 저, 잘<br>도착했어요.”'],
'n11':['제 문자를 베껴 쓰며','<b>한글</b>을 배우신 겁니다'],
'n11b':['답장을 <b>안</b> 하신 게 아니라','<b>못</b> 하신 거였습니다'],
'd4':['“나 붙었다고, <b>축하해<br>달라고</b> 쓴 건데…”','“잘못 썼지 뭐냐.”'],
'd5':['“준호야.”','“나도 <b>세 번</b> 떨어졌다.”','“<b>네 번째</b>에,<br>붙은 거야.”'],
'n12':['그날 저녁','아버지가 <b>처음으로</b><br>메뉴판을 펴셨습니다'],
'd6':['“<b>된장… 찌개</b>.”','“난, 이거.”'],
'm2':['“저도요.”','“아버지랑,<br><b>같은 걸로요</b>.”'],
'n13':['이듬해 발표 날','또 문자가 왔습니다'],'d7':[''],
'n14':['이번엔','<b>한 글자도</b><br>안 틀리셨습니다']}
SPLIT={'n1':[2.06],'n2':[1.58],'n3':[1.35],'n4':[1.8],'m1':[2.02],'n6':[1.76],'n7b':[1.38],'n8':[1.86],'n9a':[1.48],'n9b':[1.84],'n10':[1.9],'n11':[1.9],'n11b':[2.38],'d4':[2.68],'d5':[1.28,3.2],'n12':[1.08],'d6':[2.74],'m2':[.96],'n13':[1.68],'n14':[.82]}  # 자막이 바뀌는 시각(초)
CUTS=[0]; V={}; CAPS=[]; SP={}; LEN={}
if all(os.path.exists(f'{_d}/voice/{k}.wav') for k in LINES):
    for ks,a,b,m in PLAN:
        t=CUTS[-1]+a
        for i,k in enumerate(ks):
            x,sr=_wav(k); D=len(x)/sr; LEN[k]=D; V[k]=round(t,2); c=TXT[k]; sp=[0]+list(SPLIT.get(k,[])); assert len(sp)==len(c),k
            SP[k]=[round(V[k]+s,2) for s in sp]; sp.append(D+(m-.08 if i<len(ks)-1 else min(b-.05,.5)))
            for j,h in enumerate(c):
                if h: CAPS.append((V[k]+sp[j],V[k]+sp[j+1]-(.05 if j<len(c)-1 else 0),h,'say' if LINES[k][0]!='narr' else 'n'))
            t+=D+(m if i<len(ks)-1 else b)
        CUTS.append(round(t,2))
FADES=(6,9,11,14)
L={}
def faces(p,f,x,y,s,st):
    for n,k in st.items(): L[f'{p}_{n}']=T(x,y,s,f(uid=f'{p}{n}',**k))
TC2="url(#sv)"
# 1·14 책상 + 전화기 (Z=크게 그린 판, 가운데가 말풍선)
FX,FY=543,853; ZS={'z':(2.05,840),'y':(1.5,600)}   # 크기, 말풍선이 놓이는 층 안의 y
def Z(q,b): s_,ly=ZS[q]; return f'<g transform="translate({540-s_*FX},{ly-s_*FY}) scale({s_})">{b}</g>'
ph=lambda b:T(PX,PY,PS,b,PR)
for n,ok,m,tm in((1,0,'합격 추카한다','오전 10:02'),(14,1,'합격 축하한다','오전 10:01')):
    L[f'{n}_bg']=deskscene(ok)
    for z in('','y','z'):
        w=(lambda b,z=z:Z(z,b)) if z else (lambda b:b)
        L[f'{n}{z}_a']=w(ph(holdL()+phone1(m,old='내일 발표예요'))); L[f'{n}{z}_m']=w(ph(phonemsg(m,tm=tm))); L[f'{n}{z}_f']=w(ph(phone1b()+holdF()))
# 2 고시원 방의 준호
L['2_bg']=G(studyroom(),'b10'); L['2_gl']=glowup()
faces('2',son,520,690,1.24,dict(o=dict(eo=.72,brow=-7,look=(0,8),mouth='sad'),c=dict(eo=.1,brow=-7,mouth='sad'),f=dict(eo=.85,brow=3,look=(0,3),mouth='sad')))
# 3 답장 없는 대화창
L['3_ms']=msgs(); L['3_fr']=bigframe(); L['3_rp']=pill(540,0,'오늘')+bubble(206,46,430,106,'#ffffff','합격 추카한다',58,f=KR)
# 4 식당 (차가운 톤)
L['4_bg']=resto(RC)
for n,k in dict(o=dict(mouth='smile',eo=.8),t=dict(mouth='talk',eo=.85)).items(): L['4l_'+n]=T(545,600,.6,lady(uid='l4'+n,**k)+T(120,560,1.2,pad()))
faces('4a',dad,272,640,.86,dict(o=dict(ear=0,turn=8,look=(8,3),eo=.5,mouth='flat'),c=dict(ear=0,turn=8,eo=.1),t=dict(ear=0,turn=8,look=(8,3),eo=.5,mouth='talk'),d=dict(ear=0,turn=2,look=(0,10),eo=.36,mouth='sad')))
faces('4b',son,812,640,.86,dict(o=dict(turn=-8,look=(-8,2)),c=dict(turn=-8,eo=.1),d=dict(turn=-5,look=(-3,9),eo=.6,brow=-8,mouth='sad')))
L['4_fg']=tabletop(RC)+cupw(900,1140,RC)+spoonbox(1010,1130,RC); L['4_m']=T(545,1150,1.0,menuclosed(RC)); L['4_h']=T(398,1130,.98,handdown(TC2,'#a97c6a',pt=chk('sv')))
# 5 나뉜 전화 화면
L['5_l']=half(0,studyroom(0)); L['5_r']=half(1,oldroom_dim()); L['5_ln']='<path d="M576,-240 H592 L504,2200 H488Z" fill="#eef3f7"/>'
L['5_dl']=half(0,rc(-200,-240,1000,2500,'#070b12')); L['5_dr']=half(1,rc(400,-240,1000,2500,'#070b12'))
SA='<g transform="scale(-1,1)">'+callarm(TC,TD)+'</g>'; DA=chk('sv')+callarm('url(#sv)','#8d5a48',SK,SKS)
for n,k in dict(o=dict(eo=1.0,brow=12,mouth='sad'),t=dict(eo=1.08,brow=14,mouth='shout'),c=dict(eo=.1,brow=12,mouth='sad')).items(): L['5a_'+n]=half(0,T(248,650,1.0,son(uid='s5'+n,turn=6,look=(5,0),**k)+SA))
for n,k in dict(o=dict(eo=.72,look=(-4,3),mouth='flat'),t=dict(eo=.8,look=(-4,3),mouth='talk'),c=dict(eo=.1,mouth='flat'),d=dict(eo=.34,look=(-3,10),mouth='sad')).items(): L['5b_'+n]=half(1,T(815,660,1.0,dad(uid='d5'+n,ear=-1,turn=-5,**k)+DA))
# 6 고향집 마당
L['6_bg']=farmyard()
for p in(0,1): L[f'6_s{p}']=T(400,1250,.86,sonwalk(p))
# 7 방, 못 보던 액자
L['7_bg']=homeroom(); L['7_gl']=glare(); L['7_b']=T(215,1130,1.15,sonback())
# 8 합격증서
L['8_bg']=certificate(); L['8_gl']=certglare(); L['8_gw']='<clipPath id="gw8"><rect x="116" y="220" width="848" height="910"/></clipPath><g clip-path="url(#gw8)">'+G('<path d="M-60,500 L1160,430 V930 L-60,1010Z" fill="#fffdf3"/>','b22')+G('<path d="M150,560 L980,500 V850 L150,920Z" fill="#fffef8"/>','b22')+'<path d="M60,1130 L560,420 H700 L200,1130Z" fill="#fff" opacity=".55" filter="url(#b10)"/></g>'
# 9 준호
L['9_bg']=G(otherwall(),'b10')
faces('9',son,520,690,1.24,dict(o=dict(eo=.98,brow=-9,wet=1,look=(2,-3),mouth='flat'),c=dict(eo=.1,brow=-9,mouth='sad'),p=dict(eo=.9,brow=-10,wet=1,look=(2,-1),mouth='sad'),t=dict(eo=.85,brow=-11,wet=1,look=(2,1),mouth='sad',tear=.55),u=dict(eo=.8,brow=-11,wet=1,look=(2,2),mouth='sad',tear=1.0)))
# 10 공책 / 밤, 첫 장
L['10_bg']=woodtop()+notebook()+stub(300,1262,8,1.1)+eraser(470,1266,-10); L['10_h']=T(640,1010,1.0,pointhand())
L['10n_bg']=nightpage()
WD=[('아버지',121,716,3),('저',593,716,4),('잘',829,716,5),('도착했어요',121,866,6)]
for i,(w_,x_,y_,s_) in enumerate(WD): L[f'10n_w{i}']=pword(w_,x_,y_,s_)
L['10n_h']=T(-20,300,.9,writehand())
# 11 등불 아래 아버지 / 쓰다 지운 답장
L['11_bg']=nightroom()
faces('11',dad,540,600,1.12,dict(o=dict(ear=0,spec=1,eo=.42,look=(0,10)),t=dict(ear=0,spec=1,eo=.42,look=(0,10),mouth='talk'),c=dict(ear=0,spec=1,eo=.1)))
L['11_tb']=lowtable()+desklamp()+writebook()
for n in(2,5,8,10): L[f'11_s{n}']=bookstack(n)
L['11_ar']=forearms(); L['11_f']=T(470,1170,1.1,penfist()); L['11_lt']=nightlight()
RP=lambda b:T(540,740,1.12,b,3)
L['11p_bg']=woodtop('#6e4a2a','#3a2413','#1f1108')+'<radialGradient id="rv" gradientUnits="userSpaceOnUse" cx="520" cy="640" r="1250"><stop offset="0" stop-color="#0a0603" stop-opacity="0"/><stop offset=".4" stop-color="#0a0603" stop-opacity=".2"/><stop offset="1" stop-color="#0a0603" stop-opacity=".9"/></radialGradient><rect x="-700" y="-240" width="2500" height="2500" fill="url(#rv)"/>'
L['11p_a']=RP(holdL(SK,SKS,1)+replyphone()); L['11p_f']=RP(holdF(SK,SKS))
TY=['ㅂ','바','밥','밥 머','밥 머것']
for i,q in enumerate(TY): L[f'11p_t{i}']=RP(typed(q))
L['11p_k']=RP(rc(-3,36,5,54,'#3f7f82',2))
# 12 문가의 아버지
L['12_bg']=doorway(); L['12_ar']=T(500,610,1.12,shyarm()); L['12_s']=G(T(60,1420,1.5,sonback()),'b10')
faces('12',dad,500,610,1.12,dict(o=dict(eo=.42,mouth='smile',tw=1,look=(-4,5)),c=dict(eo=.1,mouth='smile',tw=1),t=dict(eo=.42,mouth='talk',tw=1,look=(-4,5)),a=dict(eo=.55,mouth='smile',tw=1,look=(-6,3)),b=dict(eo=.55,mouth='talk',tw=1,look=(-6,3))))
L['12_n3']=T(835,800,1.05,count(3)); L['12_n4']=T(835,800,1.05,count(4))
# 13 식당 (따뜻한 톤) / 메뉴판
L['13_bg']=resto(RW)
for n,k in dict(o=dict(mouth='smile',eo=.75),c=dict(mouth='smile',eo=.1)).items(): L['13l_'+n]=T(545,600,.6,lady(uid='l5'+n,**k)+T(120,560,1.2,pad()))
faces('13a',dad,272,640,.86,dict(o=dict(spec=1,eo=.45,look=(1,10),mouth='flat'),c=dict(spec=1,eo=.1,mouth='smile'),t=dict(spec=1,eo=.45,look=(1,10),mouth='talk'),u=dict(spec=1,eo=.62,turn=8,look=(9,-2),mouth='smile'),v=dict(spec=1,eo=.62,turn=8,look=(9,-2),mouth='talk')))
faces('13b',son,812,640,.86,dict(o=dict(turn=-8,look=(-8,3),mouth='smile',eo=.75,wet=1,brow=-6),c=dict(turn=-8,mouth='smile',eo=.1,brow=-6),t=dict(turn=-8,look=(-8,2),mouth='talk',eo=.8,wet=1,brow=-6),g=dict(turn=-8,look=(-8,2),mouth='grin',eo=.42,wet=1,brow=-6)))
L['13_fg']=tabletop(RW)+cupw(515,1150,RW)+cupw(900,1140,RW)+spoonbox(1010,1130,RW); L['13_m']=T(272,1010,.98,heldarms()+menuheld())
L['13p_bg']=menupage(); L['13p_f']=T(200,520,.9,tracefinger())
LAYERS=L
def hl(E,im,m,x0,y0,x1,y1,w,k,col=(.36,.84,1.0)):
    import cv2
    pt=getattr(E,'pt',None) or (lambda m,x,y:m[:,:2]@np.array([x+80,y+140])+m[:,2]); a=pt(m,x0,y0); b=pt(m,x0+(x1-x0)*k,y0+(y1-y0)*k); q=np.zeros(im.shape[:2],np.uint8); sc=np.hypot(m[0,0],m[0,1])
    cv2.line(q,(int(a[0]),int(a[1])),(int(b[0]),int(b[1])),255,int(w*sc),cv2.LINE_AA); x,y,ww,hh=cv2.boundingRect(q); s=np.s_[y:y+hh,x:x+ww]; al=q[s][...,None]/255.; im[s]=(im[s]*(1-al*(1-np.array(col)))).astype(np.uint8)
RN=np.random.default_rng(8).uniform(size=(70,4))
def rain(im,t,x0,y0,x1,y1,g=.5):
    import cv2
    x0,y0,x1,y1=[int(max(0,v)) for v in(x0,y0,x1,y1)]; w,h=x1-x0,y1-y0; ov=np.zeros((h//2,w//2),np.uint8)
    for x,y,s,p in RN:
        Y=(y*1.4+t*(1.5+s))%1.4-.2; X=x+.02*Y; q=.05+.07*s; cv2.line(ov,(int(X*w/2),int(Y*h/2)),(int((X-.012)*w/2),int((Y+q)*h/2)),int(90+120*s),1 if s<.6 else 2,cv2.LINE_AA)
    ov=cv2.resize(cv2.GaussianBlur(ov,(0,0),1.1),(w,h)); a=im[y0:y1,x0:x1]; a[:]=cv2.add(a,cv2.cvtColor(cv2.convertScaleAbs(ov,alpha=g),cv2.COLOR_GRAY2BGR))
def scene(E,c,t,l,u):
    import cv2
    im=E.new(); P=E.put; M=E.M; br=math.sin(t*1.9)*2.2; ez=E.ease; out=E.out
    def face(p,k,m,bl=(),o='o',tk='t'): P(im,f'{p}_'+('c' if E.blink(l,bl) else tk if k and E.talking(k,t) else o),m)
    def phone(n,z,ax,ay,pop,dy=0): # 말풍선 중심(FX,FY)이 화면 (ax,ay) 에 오도록
        q='z' if z>1.95 else 'y' if z>1.2 else ''; s_,ly=ZS.get(q,(1,0)); m=(lambda k=1:M(z/s_*k,540,ly,ax-540,ay-ly+dy)) if q else (lambda k=1:M(z*k,FX,FY,ax-FX,ay-FY+dy))
        P(im,f'{n}{q}_a',m())
        if pop>0: P(im,f'{n}{q}_m',m(.72+.28*(1+1.7*(pop-1)**3+.7*(pop-1)**2) if pop<1 else 1),min(1,pop*3))
        P(im,f'{n}{q}_f',m())
    if c==1:
        k=ez((l-1.95)/1.05); z=2.05+.05*min(l/1.9,1)-(1.10)*k; ax=540; ay=760+(FY-760)*k; pop=min(1,.35+l/.28)
        z=max(z,1.0); P(im,'1_bg',M(z,FX,FY,ax-FX,ay-FY)); 
        if k<1: im[:]=cv2.GaussianBlur(im,(0,0),.6+7*(1-k))
        phone(1,z+.0,ax,ay,pop,br*.8); g='cold'
    elif c==2:
        z=1.0+.05*u; P(im,'2_bg',M(1.0+.02*u,540,800)); rain(im,t,634,54,1030,640,.42); face('2',None,M(z,520,760,0,br),(.5,2.1),'f' if t>SP['n2'][1]+.15 else 'o'); P(im,'2_gl',M(1.0),.75+.05*math.sin(t*9)); g='cold'
    elif c==3:
        z=1.0+.035*u; k=ez((l-1.15)/2.45); m=M(z,540,700); im[:]=(240,234,227); P(im,'3_ms',M(z,540,700,0,-856*k*z))
        q=(l-4.0)/.25
        if q>0: P(im,'3_rp',M(z*(.8+.2*out(q)),540,700,0,z*1012),min(1,q*2))
        P(im,'3_fr',m); g='cold'
    elif c==4:
        k=ez((t-V['n4']+.2)/1.6); w=ez((t-V['n5']+.25)/1.0); z=1.0+.16*k-.10*w; vx,vy=500+150*w,900-80*w; m=M(z,vx,vy); d=ez((t-V['d1']-.35)/1.1); sh=78*d
        P(im,'4_bg',M(1.0+.10*k-.06*w,vx,vy)); P(im,'4l_t' if E.talking('w1',t) else '4l_o',M(z,vx,vy,0,-br*.5)); face('4a','d1',M(z,vx,vy,0,br),(4.4,7.7,10.3)); face('4b',None,M(z,vx,vy,0,-br),(2.3,6.1,9.3),'d' if t>V['n5']-.1 else 'o')
        P(im,'4_fg',m); P(im,'4_m',M(z,vx,vy,z*sh)); P(im,'4_h',M(z,vx,vy,z*sh,br*.3)); g='cold'
    elif c==5:
        h=SP['n6'][1]+.32; k=ez((t-V['d2']+.2)/.35); e=ez((t-h)/.3); j=3.2*math.sin(t*47) if E.talking('m1',t) else 0; z=1.0+.03*u
        P(im,'5_l',M(z,270,800)); P(im,'5_r',M(z,810,800)); face('5a','m1',M(z,270,800,j,-br+(2 if j else 0)),(1.5,4.6,6.9)); face('5b','d2',M(z,810,800,0,br),(2.2,5.0,8.2),'d' if t>V['n6']+.2 else 'o')
        P(im,'5_dr',M(z,540,800),max(.42*(1-k),.0) if k<1 else 0) if k<1 else None
        if k>0: P(im,'5_dl',M(z,540,800),.40*k+.46*e)
        P(im,'5_ln',M(z,540,800)); g='cold'
    elif c==6:
        z=1.0+.06*ez(u); P(im,'6_bg',M(z,560,800)); q=min(l/(CUTS[6]-CUTS[5]-.3),1); f=int(l*3.0)%2; P(im,f'6_s{f}',M(z*(1.0-.13*q),400,1250,78*q,-96*q-7*abs(math.sin(l*3.0*math.pi)))); E.dust(im,t); g='neutral'
    elif c==7:
        q=ez((l-.5)/(CUTS[7]-CUTS[6]-.7)); z=1.0+.55*q; vx,vy=555,421; dx,dy=(540-vx)*q,(640-vy)*q; P(im,'7_bg',M(z,vx,vy,dx,dy)); P(im,'7_gl',M(z,vx,vy,dx,dy),.86+.14*math.sin(t*2.1)); P(im,'7_b',M(1.0+.30*q,215,1130,-150*q,210*q+br)); E.dust(im,t); g='neutral'
    elif c==8:
        o=ez((t-SP['n8'][1]+.12)/.55); z=1.22-.22*o+.05*ez((t-SP['n8'][1])/5); m=M(z,540,560,0,90*(1-o)); P(im,'8_bg',m)
        if o<1: P(im,'8_gw',M(z,540,560,0,90*(1-o)),1-o)
        k=ez((t-SP['n8'][1]-.42)/.5)
        if k>0: hl(E,im,m,500,744,852,744,74,k)
        k=ez((t-SP['n9a'][1]-.05)/.8)
        if k>0: hl(E,im,m,312,514,770,514,46,k)
        q=l/1.15
        if q<1: P(im,'8_gl',M(z,540,560,-260+1150*q,90*(1-o)),1-q*.4)
        E.dust(im,t); g='warm'
    elif c==9:
        if t<SP['n9b'][1]-.12:
            w=l/1.9; z=1.42+.10*w; m=lambda dy=0,dx=0:M(z,350,860,190+dx,-120+dy); P(im,'4_bg',m()); P(im,'4l_o',m()); face('4a',None,m(br),(),'d' if l>.55 else 'o'); face('4b',None,m(-br),(),'o'); P(im,'4_fg',m()); P(im,'4_m',m(0,z*78)); P(im,'4_h',m()); im[:]=cv2.addWeighted(cv2.GaussianBlur(im,(0,0),1.2),.80,np.full_like(im,(196,232,255)),.20,0); E.dust(im,t); return E.grade(im,'warm',False,t)
        z=1.0+.075*ez(u); P(im,'9_bg',M(1.0+.03*u,540,800)); s1=SP['n9b'][1]; o='o' if t<s1-.1 else 'p' if t<s1+.75 else 't' if t<s1+1.35 else 'u'; face('9',None,M(z,520,760,0,br),(1.1,s1-CUTS[8]-.12),o); E.dust(im,t); g='warm'
    elif c==10:
        q=V['d3']-.42
        if t<q+.4:
            k=out((l-.15)/.8); e=ez((t-SP['n10'][1])/1.3); z=1.0+.06*u; P(im,'10_bg',M(z,540,760)); P(im,'10_h',M(z,540,760,520*(1-k)-70*e+3*math.sin(t*3),430*(1-k)-330*e+3*math.sin(t*2.3)))
        if t>=q:
            a=ez((t-q)/.4); b=E.new(); z=1.02+.05*ez((t-q)/6); m=M(z,540,760); P(b,'10n_bg',m); s=V['d3']; TM=((.05,1.0),(1.98,.42),(3.02,.55),(4.02,1.0)); px,py=60,690
            for i,((w_,x_,y_,_),(s_,d_)) in enumerate(zip(WD,TM)):
                k=min(max((t-s-s_)/d_,0),1)
                if k>0: E.wipe(b,f'10n_w{i}',m,k); n=len(w_); X=x_-52+(n*118-14)*k; px,py=X,y_-34-22*math.sin(k*n*math.pi*2)+(6*math.sin(t*31) if k<1 else 0)
                nx=TM[i+1][0] if i<3 else 9
                if k>=1 and i<3: # 다음 낱말로 옮겨 감
                    h=ez((t-s-s_-d_)/max(nx-s_-d_,.01)); X2,Y2=WD[i+1][1]-52,WD[i+1][2]-34; px,py=px+(X2-px)*h,py+(Y2-py)*h-26*math.sin(h*math.pi)
            r=math.radians(-1.5); dx,dy=px-540,py-800; rx,ry=540+dx*math.cos(r)-dy*math.sin(r),800+dx*math.sin(r)+dy*math.cos(r)
            sx,sy=540+(rx-540)*z,760+(ry-760)*z; P(b,'10n_h',M(z,-20,300,sx+20,sy-300)); im[:]=b if a>=1 else cv2.addWeighted(im,1-a,b,a,0)
        g='warm'
    elif c==11:
        q=V['n11b']-.3
        if t<q:
            z=1.0+.06*ez(l/4.2); m=M(z,540,820); P(im,'11_bg',M(1.0+.03*u,540,820)); f='c' if E.blink(l,(1.7,3.1)) else 't' if (int(l*3.4)%4==1) else 'o'; P(im,'11_'+f,M(z,540,820,0,br*.8)); P(im,'11_tb',m)
            st=(2,5,8,10); s0=(-1,1.0,1.9,2.8)
            for n,a in zip(st,s0):
                k=ez((l-a)/.25)
                if k>0: P(im,f'11_s{n}',m,k)
            P(im,'11_ar',m); w=(l*1.15)%1; P(im,'11_f',M(z,540,820,z*(26*w+2.2*math.sin(l*30)),z*(1.6*math.sin(l*37)-3*(w>.93)))); P(im,'11_lt',M(1.0),.96+.04*math.sin(t*7)); E.dust(im,t)
        else:
            w=t-q; z=1.0+.05*ez(w/4); m=M(z,540,760,0,br*.7); P(im,'11p_bg',M(1.0)); P(im,'11p_a',m)
            i=-1 if w<.35 else min(int((w-.35)/.2),4) if w<1.95 else 4-int((w-1.95)/.13)-1
            if i>=0: P(im,f'11p_t{i}',m)
            X=(0,52,52,52,118,170)[i+1] if i>=-1 else 0
            if int(w*2.4)%2==0 or (0<=i and w<2.7): P(im,'11p_k',M(z,540,760,z*1.12*(-186+X),br*.7+z*1.12*3+X*.06))
            P(im,'11p_f',m); E.dust(im,t)
        g='warm'
    elif c==12:
        a=V['d5']-.2; z=1.0+.045*u; m=M(z,500,760,0,br); P(im,'12_bg',M(1.0+.02*u,540,800))
        if t<a: P(im,'12_ar',M(z,500,760,3*math.sin(l*7)*(l<3.4),br+3*math.sin(l*9)*(l<3.4))); face('12','d4',m,(1.4,3.5))
        else:
            face('12','d5',m,(6.1,8.4),'a','b'); s3,s4=SP['d5'][1]-.05,SP['d5'][2]-.02; k=out((t-s3)/.42)
            if k>0: P(im,'12_n4' if t>s4+.08 else '12_n3',M(z,500,760,0,br+z*560*(1-k)-10*math.sin(min(max(t-s4-.08,0),.25)/.25*math.pi)))
        P(im,'12_s',M(1.0+.05*u,300,1300,0,-br)); E.dust(im,t); g='warm'
    elif c==13:
        s=V['d6']; pa,pb=s-.45,SP['d6'][1]-.22
        if pa<=t<pb:
            w=t-pa; z=1.0+.05*w/3; m=M(z,480,640); P(im,'13p_bg',m); k=ez((t-s-.05)/.6)*.5+ez((t-s-1.25)/.45)*.5
            if k>0: hl(E,im,m,190,442,560,442,104,k)
            e=out(w/.4); P(im,'13p_f',M(z,480,640,40+330*k,300*(1-e)+3*math.sin(t*6))); E.dust(im,t)
        else:
            z=1.0+.05*u; vx,vy=540,860; m=M(z,vx,vy); up=t>=pb; k=out((l-1.25)/.6); P(im,'13_bg',M(1.0+.03*u,vx,vy)); P(im,'13l_c' if E.blink(l,(1.3,4.9,8.6)) else '13l_o',M(z,vx,vy,0,-br*.5))
            face('13a','d6' if up else None,M(z,vx,vy,0,br),(.9,2.9,9.4),'u' if up else 'o','v' if up else 't')
            face('13b','m2',M(z,vx,vy,0,-br+(5*math.sin(min(max(t-V['m2']-.0,0),.5)/.5*math.pi))),(2.1,7.4),'g' if t>V['m2']+LEN['m2']-.1 else 'o'); P(im,'13_m',M(z,vx,vy,0,br+z*330*(1-k))); P(im,'13_fg',m)
            E.steam(im,t,515,1110); E.steam(im,t+1.7,900,1100); E.dust(im,t)
        g='warm'
    else:
        a=SP['n13'][1]-.25; pop=(t-V['d7']+.42)/.3; k=ez((t-V['n14']-.1)/2.6); e=out((t-a)/.7); z=1.10-.10*ez(l/2.0)+.78*k; ax=540; ay=FY+(735-FY)*k; P(im,'14_bg',M(z,FX,FY,ax-FX,ay-FY))
        if k>0: im[:]=cv2.GaussianBlur(im,(0,0),.5+6.5*k)
        if e>0: phone(14,z,ax,ay,max(0,min(1,pop)),900*(1-e)+br*.8)
        E.dust(im,t); g='warm'
    return E.grade(im,g,False,t)
def sound(A):
    from scipy.signal import lfilter
    a,p=A.add,A.piano; C=CUTS; SR=A.SR; B_,F=A.bgm,A.fx; rng=np.random.default_rng(29); f=lambda m:440*2**((m-69)/12); memo={}
    def lp(x,k): return lfilter([1-k],[1,-k],x)
    def gtr(m,d=3.0,v=.3,soft=.55): # 뜯는 기타 (카플러스-스트롱)
        key=(m,d,soft)
        if key not in memo:
            N=max(2,int(round(SR/f(m)-.5))); n=int(d*SR*1.03)+N; x=np.zeros(n); e=lp(rng.uniform(-1,1,N),soft); q=int(N*.18); e=e-.55*np.roll(e,q); x[:N]=e-e.mean(); g=.9965 if m<52 else .9945 if m<64 else .992
            den=np.zeros(N+2); den[0]=1; den[N]=-g*.5; den[N+1]=-g*.5; y=lfilter([1.0],den,x); r=f(m)*(N+.5)/SR; t=np.arange(int(d*SR))*r; y=np.interp(t,np.arange(len(y)),y); y=y/ (np.abs(y).max()+1e-9); y+=.35*lp(y,.9); tt=np.arange(len(y))/SR; memo[key]=y*np.minimum(tt/.002,1)*np.minimum((d-tt)/.25,1)*.42
        return memo[key]*v
    def part(m,d,ps): x=np.arange(int(d*SR))/SR; return sum(g*np.sin(2*np.pi*f(m)*r*x)*np.exp(-x*q) for r,g,q in ps)*np.minimum(x/.004,1)*np.minimum((d-x)/.08,1)
    kal=lambda m,v=.2:part(m,1.8,((1,1,3.0),(2.76,.16,9),(5.4,.05,18),(.5,.18,3)))*v            # 칼림바
    H=lambda s=.012:rng.uniform(-s,s)
    def bow(ms,d,g): # 느린 현
        t=np.arange(int(d*SR))/SR; o=0
        for m in ms:
            for dt in(-.05,.04): 
                vib=.0035*np.sin(2*np.pi*4.8*t+rng.random()*6)*np.minimum(t/1.2,1); ph=2*np.pi*f(m+dt)*np.cumsum(1+vib)/SR
                for k in(1,2,3,4,5): o=o+np.sin(k*ph+rng.random()*6)/k**1.9
        return o*g*np.minimum(t/.9,1)*np.minimum((d-t)/1.0,1)
    def arp(t0,t1,chs,n,vel,pat=(0,1,2,3,2,1,2,3),bass=1,rest=()): # n 마디를 t0~t1 에 맞춤, 8분음표
        L_=(t1-t0)/n; e=L_/len(pat)
        for i in range(n):
            b,ch=chs[i%len(chs)]; t=t0+i*L_
            if bass: a(B_,gtr(b,min(L_*1.3,4.2),vel*1.05,.72),max(t+H(.006),0))
            for j,k in enumerate(pat):
                if j in rest: continue
                a(B_,gtr(ch[k%len(ch)]+12*(k//len(ch)),2.6,vel*(.80 if j%2 else .95)*(1.05 if j==0 else rng.uniform(.82,1)),.55),max(t+j*e+H(),0))
        return L_
    # 1) 차가운 앞부분: 라단조, 성긴 기타와 낮은 피아노
    ca=[(38,(57,60,65,69)),(34,(57,62,65,69)),(43,(58,62,65,70)),(45,(57,62,64,69))]
    t0=2.2; e1=C[3]; n=4; Lb=arp(t0,e1,ca,n,.30,(0,2,1,3,2,1),1,(3,))
    for i,(m,o) in enumerate(((76,.0),(77,.5),(74,1.0),(72,1.6),(74,2.0),(69,2.5),(73,3.0),(69,3.55))): a(B_,p(m,3.4,.26),t0+o*Lb)
    a(B_,bow((50,57,62),e1-t0+.8,.010),t0)
    cr=[(34,(58,62,65,69)),(41,(57,60,65,72)),(43,(58,62,67,70)),(45,(57,61,64,67))]; n=4; s0=C[3]+.05; e2=C[4]-.1; Lb=arp(s0,e2,cr,n,.25,(0,1,2,3,2,1),1)
    for m,o in((77,.0),(74,.62),(72,1.0),(69,1.6),(70,2.0),(74,2.55),(73,3.0),(76,3.5)): a(B_,p(m,3.2,.22),s0+o*Lb)
    h=SP['n6'][1]+.32; s0=C[4]; n=int(round((h-s0)/.62)); st=(h-s0)/n                                    # 전화: 두근거리는 낮은 음
    for i in range(n):
        g=.36 if i%2==0 else .22; a(B_,p(33 if i<8 else 34,1.2,g),s0+i*st); (a(B_,p(45,1.0,g*.6),s0+i*st+.02) if i%2==0 else None)
    a(B_,bow((57,58,64),h-s0+.3,.010),s0); a(B_,p(81,3.5,.24),h+.15); a(B_,p(74,3.5,.18),h+.6)
    # 2) 고향집: 바장조 기타 한 대. 액자 앞에서 잦아들고 0.5초 무음
    wa=[(41,(57,60,65,69)),(40,(55,60,64,72)),(38,(57,62,65,69)),(46,(58,62,65,70))]; s=C[7]; arp(C[5]+.05,s-.3,wa,4,.34,(0,1,2,3,2,1,2,1)); 
    for m,o in((72,.0),(77,.5),(76,1.0),(79,1.55),(77,2.0),(74,2.6)): a(B_,p(m,3.0,.22),C[5]+.05+o*(s-.35-C[5])/4)
    # 3) 합격증서: 피아노 한 음 → 현
    q=SP['n8'][1]-.05
    for i,m in enumerate((53,60,65)): a(B_,p(m,3.6,.30),s+.08+i*.05)
    for i,m in enumerate((46,53,58,62,65,69,74)): a(B_,p(m,4.2,.34),q+i*.045)
    a(B_,bow((58,62,65,70),C[8]-q+.6,.016),q-.2)
    ws=[(46,(58,62,65,69)),(41,(57,60,65,69)),(43,(58,62,65,70)),(48,(58,60,64,67))]
    arp(q+1.8,C[8],[(43,(58,62,65,70)),(48,(58,60,64,67))],2,.26,(0,1,2,3,2,1))
    arp(C[8],C[9],[(38,(57,60,65,69)),(43,(58,62,65,70))],2,.28,(0,1,2,3,2,1)); a(B_,bow((57,62,65,69),C[9]-C[8]+.6,.012),C[8])
    for m,o in((77,.1),(76,.9),(74,1.7),(72,2.6),(74,3.5)): a(B_,p(m,3.2,.28),C[8]+o)
    # 4) 공책: 칼림바가 글씨처럼 한 음씩
    e3=C[11]; nb=8; Lb=arp(C[9]+.05,e3,wa+ws,nb,.24,(0,1,2,3,2,1,2,3))
    kl=[[(0,77),(1,81),(2,84)],[(0,79),(1.5,76)],[(0,77),(1,74),(2,81)],[(0,82),(2,81),(3,77)],[(0,74),(1,77),(2,82)],[(0,81),(1.5,84)],[(0,82),(1,79),(2,77),(3,74)],[(0,76),(1,79),(2,84)]]
    for i,b in enumerate(kl):
        for o,m in b: a(B_,kal(m,.22),C[9]+.05+i*Lb+o*Lb/4); (a(B_,p(m-12,2.8,.15),C[9]+.05+i*Lb+o*Lb/4) if i>3 else None)
    t=C[9]+.05
    for i,ch in enumerate(wa+ws): a(B_,bow(ch[1][:3],Lb+1.0,.006+.0011*i),t+i*Lb)
    # 5) 문가 · 식당: 웃음기 있는 기타 + 피아노 선율
    s5=C[11]; e5=C[13]; nb=10; md=[(41,(57,60,65,69)),(46,(58,62,65,70)),(43,(58,62,67,70)),(48,(58,60,64,70)),(45,(57,60,64,69)),(38,(57,60,65,69)),(46,(58,62,65,70)),(48,(58,60,64,67)),(41,(57,60,65,72)),(48,(55,60,64,70))]
    Lb=arp(s5,e5,md,nb,.34,(0,2,1,3,2,3,1,2)); ml=[[(0,72),(1,77),(2,81)],[(0,82),(1.5,81),(2,77)],[(0,79),(2,74)],[(0,76),(1,79),(2.5,77)],[(0,81),(1,84)],[(0,81),(1,77),(2,74)],[(0,77),(1,82),(2.5,81)],[(0,79),(1.5,76)],[(0,77),(1,81),(2,84)],[(0,82),(1,79),(2.5,76)]]
    for i,b in enumerate(ml):
        for o,m in b: a(B_,p(m,3.0,.30),s5+i*Lb+o*Lb/4)
        a(B_,bow(md[i][1][:3],Lb+1.0,.011 if i<4 else .014),s5+i*Lb)
        if 4<=i: a(F,A.noise(.05,5000,11000,60),s5+(i+.25)*Lb,.022); a(F,A.noise(.05,5000,11000,60),s5+(i+.75)*Lb,.022)
    # 6) 이듬해: 처음 음악이 환하게
    s6=C[13]+.05; q6=V['n14']+LEN['n14']+.12; n6=4; md=[(41,(57,60,65,69)),(45,(57,60,64,69)),(46,(58,62,65,70)),(48,(58,60,64,67))]; Lb=arp(s6,q6,md,n6,.38,(0,1,2,3,4,3,2,1))
    for i,b in enumerate([[(0,81),(1,84),(2,89)],[(0,88),(1.5,84)],[(0,86),(1,82),(2,81),(3,77)],[(0,79),(1,82),(2,84),(3,88)]]):
        for o,m in b: a(B_,p(m,3.4,.30+.03*i),s6+i*Lb+o*Lb/4); a(B_,kal(m,.09),s6+i*Lb+o*Lb/4)
        a(B_,bow(md[i][1]+(md[i][0]+12,),Lb+1.0,.012+.002*i),s6+i*Lb)
    for i,m in enumerate((41,53,60,65,69,72,77)): a(B_,gtr(m,3.4,.27,.6),q6+i*.075); a(B_,p(m,4.2,.20),q6+i*.075)
    a(B_,kal(89,.14),q6+.75); a(B_,kal(84,.10),q6+1.3); a(B_,kal(93,.10),q6+1.95); a(B_,bow((53,60,65,69),2.9,.016),q6)
    A.bgm_env=([0,C[4],C[4]+.4,s-1.6,s-.62,s-.6,s-.02,s,C[9]-.5,C[9]+.5,C[11],C[13]-.3,C[13]+.6,C[-1]],[1.75,1.75,1.6,1.35,0,0,0,1.3,1.3,1.0,1.1,1.1,1.0,1.0]); A.silence=[(s-.5,s)]
    # ---- 효과음 ----
    def ding(t0,g): 
        for k,(m,dl) in enumerate(((88,0),(93,.11))): x=np.arange(int(.9*SR))/SR; a(F,(np.sin(2*np.pi*f(m)*x)+.25*np.sin(4*np.pi*f(m)*x)*np.exp(-x*8))*np.exp(-x*6)*np.minimum(x/.004,1),t0+dl,g)
    def tap(t0,g=.10): a(F,A.noise(.035,1200,5000,90),t0,g); x=np.arange(int(.05*SR))/SR; a(F,np.sin(2*np.pi*420*x)*np.exp(-x*90),t0,g*.5)
    def rainy(t0,t1,g):
        d=t1-t0; n=int(d*SR); x=np.arange(n)/SR; w=np.minimum(x/.5,1)*np.minimum((d-x)/.35,1); a(F,A.noise(d,900,6500,.0001)*w,t0,g); a(F,A.noise(d,200,700,.0001)*w,t0,g*.7)
        for _ in range(int(d*13)): a(F,A.noise(.02,2200,8000,150),t0+rng.uniform(.1,max(d-.2,.15)),g*rng.uniform(.8,3.2))
    def scr(t0,d,g): # 연필 소리
        n=int(d*SR); k=int(.012*SR); e=np.repeat(rng.uniform(.25,1,n//k+1),k)[:n]; x=np.arange(n)/SR; a(F,A.noise(d,2600,8200,.01)*lp(e,.995)*np.minimum(x/.02,1)*np.minimum((d-x)/.03,1),t0,g)
    def paper(t0,g,d=.35): n=int(d*SR); x=np.arange(n)/n; e=np.repeat(rng.uniform(.1,1,n//500+1),500)[:n]; a(F,A.noise(d,1500,8500,1.0)*np.sin(np.pi*x)**.8*lp(e,.99),t0,g)
    def crowd(t0,t1,g):
        d=t1-t0; n=int(d*SR); x=np.arange(n)/SR; o=np.zeros(n)
        for lo,hi in((200,560),(300,850),(420,1250)): z=A.noise(d,lo,hi,.0001); k=np.arange(0,d+.3,.14); m=np.interp(x,k,np.convolve(rng.uniform(0,1,len(k)),(.25,.5,.25),'same')); o+=z*m**1.7
        a(F,o*np.minimum(x/.4,1)*np.minimum((d-x)/.4,1),t0,g)
    def clink(t0,g): x=np.arange(int(.5*SR))/SR; q=rng.uniform(.9,1.15); a(F,sum(np.sin(2*np.pi*w*q*x)*np.exp(-x*b)*k for w,b,k in((2350,13,1),(3870,18,.6),(5600,26,.35))),t0,g)
    def bird(t0,g):
        for j in range(rng.integers(2,5)): d=.09; x=np.arange(int(d*SR))/SR; w=rng.uniform(3000,4200); a(F,np.sin(2*np.pi*(w*x+rng.uniform(4000,9000)*x*x*(1 if j%2 else -1)))*np.sin(np.pi*x/d)**2,t0+j*.13,g)
    def cricket(t0,t1,g):
        t=t0
        while t<t1-.4:
            for j in range(4): d=.035; x=np.arange(int(d*SR))/SR; a(F,np.sin(2*np.pi*4350*x)*np.sin(np.pi*x/d)**2,t+j*.055,g)
            t+=rng.uniform(.62,.95)
    def step(t0,g): a(F,A.noise(.12,180,2400,26),t0,g); a(F,A.noise(.05,2000,6000,60),t0+.03,g*.35)
    ding(.06,.075); rainy(0,C[3],.013); a(F,A.noise(.5,300,2600,3)*np.sin(np.pi*np.arange(int(.5*SR))/int(.5*SR)),1.95,.05)
    t=C[2]+1.2
    while t<C[2]+3.5: tap(t,.028); t+=.17
    ding(C[2]+4.0,.028)
    crowd(C[3],C[4],.10); [clink(C[3]+x,.018) for x in(1.1,3.9,6.6,9.4)]; paper(V['d1']+.35,.07,1.1)
    rainy(C[4],h,.012); tap(h,.20); 
    for k in range(3): x=np.arange(int(.34*SR))/SR; t=h+.22+k*.52; (a(F,(np.sin(2*np.pi*480*x)+np.sin(2*np.pi*620*x))*np.minimum(x/.01,1)*np.minimum((.34-x)/.01,1),t,.022) if t+.34<C[5] else None)
    t=C[5]+.1
    while t<C[6]-.35: step(t,.17); t+=1/3.0
    [bird(C[5]+x,.022) for x in(.4,1.9,3.1)]; a(F,A.wind(C[6]-C[5]),C[5],.07)
    t=C[6]+.35
    while t<s-.9: a(F,A.noise(.03,1800,6000,90),t,.075); t+=.8
    [bird(C[6]+x,.010) for x in(1.2,3.0)]
    scr(SP['n8'][1]+.42,.5,.05); scr(SP['n9a'][1]+.05,.75,.05)
    crowd(C[8],C[8]+1.75,.05); paper(C[9]+.1,.10,.5); paper(SP['n10'][1],.07,.6)
    cricket(V['d3']-.3,C[11]-.1,.016)
    for o,d in((.05,1.0),(1.98,.42),(3.02,.55),(4.02,1.0)): scr(V['d3']+o,d,.095)
    t=C[10]+.1
    while t<V['n11b']-.5: scr(t,.62,.042); t+=.87
    w=V['n11b']-.3
    for k in range(5): tap(w+.35+k*.2,.10)
    for k in range(5): tap(w+1.95+k*.13,.07)
    a(F,A.noise(.4,180,1500,6),C[11]+.05,.12); [bird(C[11]+x,.020) for x in(.7,4.6,8.2)]
    paper(SP['d5'][1]-.05,.05,.25); tap(SP['d5'][2]+.05,.05)
    crowd(C[12],C[13],.085); [clink(C[12]+x,.018) for x in(.8,2.1,5.6,8.8,10.9)]; paper(C[12]+1.35,.11,.5); scr(V['d6']+.05,.6,.05); scr(V['d6']+1.25,.45,.05)
    t=C[12]+.3
    while t<C[13]-.4: x=np.arange(int(.09*SR))/SR; w=rng.uniform(170,330); a(F,np.sin(2*np.pi*(w*x+1400*x*x))*np.sin(np.pi*x/.09)**2,t,.022); t+=rng.uniform(.07,.22)
    a(F,A.noise(.45,300,2600,3)*np.sin(np.pi*np.arange(int(.45*SR))/int(.45*SR)),SP['n13'][1]-.25,.05); ding(V['d7']-.40,.075); [bird(C[13]+x,.012) for x in(.5,2.6)]
