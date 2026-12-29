"""편의점 1,800원 (가로판, 2026-12-29)"""
import sys,os,math,wave,re; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from lines import *
from draw import *
_d=os.path.dirname(os.path.abspath(__file__))
def _wav(k):
    w=wave.open(f'{_d}/voice/{k}.wav'); return np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768,w.getframerate()
PLAN=[(['n1'],1.3,1.0),(['a2'],.6,.5),(['m3'],.4,.7),(['n4'],.8,.8),(['n5'],.75,2.1),(['n6'],.5,1.0),(['n7'],.4,.9),(['n8','a8'],.4,.7),(['n9'],1.1,3.3)]
TXT={'n1':['금요일 밤마다','꼭 <b>500원, 1,000원</b>이 모자란 손님이 있었습니다'],'a2':['“손님, 오늘도 돈이 모자라요.”'],'m3':['“미안해요. 다음 주엔, 꼭 맞춰 올게요.”'],
'n4':['알바생도 지쳐 갔죠','그런데 그날','그가 <b>영수증 한 장</b>을 두고 갔습니다'],'n5':['뒷면엔 매주 똑같은 숫자','<b>1,800원</b>'],'n6':['항암 치료 중인 손자의','<b>따뜻한 우유값</b>이었습니다'],
'n7':['자기 저녁값을 줄여','매주 그 돈을 남겨 온 겁니다'],'n8':['그리고, 다음 금요일'],'a8':['“도시락이랑 우유, 오늘 <b>1+1</b>이에요.”'],'n9':['그런 행사는, 없었습니다']}
SPLIT={'n1':[1.42],'n4':[1.86,3.06],'n5':[2.3],'n6':[1.96],'n7':[1.78]}
CUTS=[0]; V={}; CAPS=[]; LEN={}
for ks,a,b in PLAN:
    t=CUTS[-1]+a
    for i,k in enumerate(ks):
        x,sr=_wav(k); D=LEN[k]=len(x)/sr; V[k]=round(t,2); sp=[0]+SPLIT.get(k,[])+[D+(.3 if i<len(ks)-1 or b<.6 else 1.6 if k=='n5' else .5)]; c=TXT[k]
        for j,h in enumerate(c): CAPS.append((V[k]+sp[j],V[k]+sp[j+1]-(.05 if j<len(c)-1 else 0),h,'say' if LINES[k][0]!='narr' else 'big' if '1,800' in h else 'n'))
        t+=D+(.4 if i<len(ks)-1 else b)
    CUTS.append(round(t,2))
FADES=(6,7,9)
GAIN={'n9':.11,'m3':.115}
LAYERS=S
BGMODE={k:'wide' for k in ('1_bg','1_store','2_ct','3_bg','4_bg','4_ct','5_bg','6_bg','7_bg','8_ct','9_bg')}
VIEW={1:(540,960,.86),2:(500,800,.9),3:(540,740,.92),4:(540,820,.86),5:(540,770,.86),6:(560,790,.9),7:(560,800,.9),8:(540,800,.9),9:(540,800,.9)}
def scene(E,c,t,l,u):
    import cv2
    put,M,flakes,dust,steam,wipe,blink,talking,ease,out=E.put,E.M,E.flakes,E.dust,E.steam,E.wipe,E.blink,E.talking,E.ease,E.out
    im=E.new(); br=math.sin(t*1.9)*2.2
    if c==1:
        z=1+.10*ease(u); put(im,'1_bg',M(1+.04*u,540,900)); put(im,'1_store',M(z,540,1000)); wk=ease(l/4.6); bob=abs(math.sin(l*3.93))*7*(1-ease((l-4.2)/.6)) if l<4.9 else 0
        flakes(im,t,0,0,False); put(im,'1_man',M(z*(1.30-.30*wk),620,1370,0,-bob+150*(1-wk),math.sin(l*3.93)*.8*(1-ease((l-4.2)/.6)))); flakes(im,t,0,0,True); g='neutral'
    elif c==2:
        z=1.02+.05*u; put(im,'2_bg',M(1+.02*u)); n='c' if blink(l,(1.35,3.1)) else 't' if talking('a2',t) else 'o'
        put(im,'2_al_'+n,M(z,540,1100,0,br)); put(im,'2_ct',M(z,540,1100)); put(im,'2_fg',M(z*1.02,900,1300,130+14*math.sin(t*.8)+18*u,br)); g='cold'
    elif c==3:
        z=1.03+.05*u; put(im,'3_bg',M(z)); k=out((l-.1)/.95); put(im,'3_hand',M(z,540,960,(1-k)*60,(1-k)*760+math.sin(t*9)*1.3,(1-k)*5)); g='cold'
    elif c==4:
        put(im,'4_bg',M(1.02+.05*u,540,700)); w=ease((l-.8)/5.0); st=math.sin(l*5)*(1-ease((l-5.2)/.6))
        put(im,'4_man',M(1.28-.52*w,540,1190,st*4,-30*w-abs(st)*6)); f=ease((l-2.8)/2.2); put(im,'4_ct',M(1.02+.12*f,500,1240,0,-120)); put(im,'4_rc',M(1.02+.22*f,500,1240,0,-130-20*f,math.sin(t*2.1)*.7)); g='cold'
    elif c==5:
        z=1.0+.07*ease(u); r=1.6*(1-out(l/.8)); m=M(z,540,800,0,60*(1-out(l/.6))+20,r); put(im,'5_bg',M(z)); put(im,'5_pp',m)
        for i in range(5):
            k=(l-.8-i*.38)/.34
            if k>0: wipe(im,f'5_r{i}',m,min(k,1))
        if l>3.9: wipe(im,'5_milk',m,min((l-3.9)/.4,1))
        if l>4.35: wipe(im,'5_circ',m,min((l-4.35)/.5,1))
        g='neutral'; im=cv2.convertScaleAbs(im,alpha=.15+.85*ease(l/.6))
    elif c==6:
        z=1.0+.07*ease(u); m=lambda p,dy=0:M(1+(z-1)*p,480,1000,(1-p)*-14*u,dy)
        put(im,'6_bg',m(.6)); dust(im,t); put(im,'6_bed',m(.9)); put(im,'6_man_c' if blink(l,(2.0,4.1)) else '6_man',m(.9,br)); put(im,'6_boy_c' if blink(l,(1.0,3.2,4.6)) else '6_boy',m(1,br*.7)); put(im,'6_bl',m(1,br*.4)); put(im,'6_cup',m(1,br*.7)); steam(im,t,424*z-480*(z-1),1095); g='warm'
    elif c==7:
        z=1.02+.07*ease(u); put(im,'7_bg',M(1+.02*u,540,900,-20*u)); dust(im,t); n='c' if blink(l,(1.3,3.1)) or 3.8<l<4.2 else 'o'
        put(im,'7_man_'+n,M(z,500,800,0,br*1.2)); put(im,'7_hand',M(z,500,800,0,br*.5-60+14*ease((l-1.5)/2))); g='warm'
    elif c==8:
        z=1.0+.05*u; put(im,'8_bg',M(1+.02*u)); dust(im,t); n='c' if blink(l,(1.3,6.1)) else 't' if talking('a8',t) else 'o'
        k=out((l-1.6)/.9); put(im,'8_al_'+n,M(z,540,1100,0,br+6*k)); put(im,'8_ct',M(z,540,1100)); put(im,'8_gift',M(z*(.93+.13*k),540,1200,0,30*k-40)); g='warm'
    else:
        z=1.16-.14*ease(u); put(im,'9_bg',M(1.10-.07*ease(u),540,900)); dust(im,t); flakes(im,t,0,0,False)
        n='c' if blink(l,(1.6,)) or 3.1<l<3.55 else 'o'; put(im,'9_man_'+n,M(z,540,800,0,br))
        if l>3.5: put(im,'9_tear',M(z,540,800,0,br-30+30*out((l-3.5)/1.6)),min((l-3.5)/.5,1)*.9)
        put(im,'9_bag',M(z,540,800,0,br*.6-40)); flakes(im,t,0,0,True); g='warm'
    return E.grade(im,g,c in(2,4),t)
def sound(A):
    add,piano,pad,bars,chime,beep,coin,noise,wind,bgm,fx,SR=A.add,A.piano,A.pad,A.bars,A.chime,A.beep,A.coin,A.noise,A.wind,A.bgm,A.fx,A.SR; C=CUTS
    cold=[(38,57,62,65),(34,53,58,62),(41,57,60,65),(36,55,60,64)]
    bars(.5,C[4]-1.0,cold,.42,[[],[(2,74)],[(1,72)],[(2,67)],[(0,69),(2,74)],[(2,77)],[(0,76),(2,72)]])
    add(bgm,piano(38,5,.35),C[4]+4.0)
    warm=[(41,60,65,69),(36,60,64,67),(38,57,62,65),(34,58,62,65)]; mel=[[(0,81),(2,79)],[(0,76),(3,79)],[(0,77),(2,74)],[(0,70),(2,72)],[(0,81),(2,84)],[(0,79),(3,76)],[(0,77),(2,81)],[(0,79)]]
    bars(C[5]+.1,C[9]-1.5,warm,.5,mel); i=0
    while C[5]+.1+i*3<C[9]-2: add(bgm,pad(warm[i%4][1:]+(warm[i%4][0]+12,),4.4,.012+.0018*i),C[5]+.1+i*3); i+=1
    add(bgm,pad((41,60,65,69),3,.02),C[9]-2.6)
    add(fx,wind(C[1]),0,.35)
    for t in(1.3,2.1,2.9,3.7,4.5): add(fx,noise(.28,300,2600,16),t,.16)
    add(fx,chime(),C[1]-.45,.10); add(fx,beep(),C[1]+.25,.09)
    d=C[4]-C[1]; h=np.arange(int(d*SR))/SR; h=(np.sin(2*np.pi*120*h)+.4*np.sin(2*np.pi*360*h))*np.minimum(h/.3,1)*np.minimum((d-h)/.5,1); add(fx,h,C[1],.006)
    for t,g in((.35,.07),(.42,.05),(.5,.06),(.64,.04),(.76,.03)): add(fx,coin(),C[2]+t,g)
    add(fx,noise(.8,600,5000,4),C[2]+.1,.05); add(fx,chime(),C[3]+1.9,.07); add(fx,noise(.9,150,900,3),C[3]+2.1,.25)
    add(fx,noise(.35,1500,9000,9),C[4]-.35,.09); add(fx,noise(.25,1500,9000,12),C[4]-.18,.07)
    for i in range(5):
        for j in range(3): add(fx,noise(.12,2500,9000,22),C[4]+.8+i*.38+j*.1,.05)
    for j in range(4): add(fx,noise(.2,1800,7000,12),C[4]+3.9+j*.16,.05)
    add(fx,chime(),C[7]+.05,.09); add(fx,beep(),V['a8']-.35,.07); add(fx,noise(.5,200,1500,8),C[7]+1.7,.15); add(fx,wind(C[9]-C[8]),C[8],.28)
    s=C[4]; A.bgm_env=([0,s-.9,s,s+.05,s+3.8,s+4.0],[1,1,0,0,0,1]); A.silence=[(s+.15,s+.65)]
