import sys,random,math; sys.path.insert(0,'/home/claude/shorts-videos/tools/story')
from art import *
KR='font-family="Noto Sans CJK KR" font-weight="900"'; KB='font-family="Noto Sans CJK KR" font-weight="700"'; KM='font-family="Noto Sans CJK KR" font-weight="500"'
BG='<rect x="-700" y="-240" width="2500" height="2500" fill="%s"/>'
G=lambda s,f='b10':f'<g filter="url(#{f})">{s}</g>'
def ln(d,c,w,o=1): return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/>'
def lg(i,st,v=1): return f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">'+''.join(f'<stop offset="{a}" stop-color="{c}"/>' for a,c in st)+'</linearGradient>'
def rg(i,st,cx=.5,cy=.5,r=.5): return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">'+''.join(f'<stop offset="{a}" stop-color="{c}" stop-opacity="{o}"/>' for a,c,o in st)+'</radialGradient>'
def rc(x,y,w,h,c,r=0,x2=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" {x2}/>'
def el(x,y,a,b,c,x2=''): return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{c}" {x2}/>'
def tx(x,y,s,c,t,f=KR,a='middle',x2=''): return f'<text x="{x}" y="{y}" {f} font-size="{s}" fill="{c}" text-anchor="{a}" {x2}>{t}</text>'
def mix(a,b,k): A=[int(a[i:i+2],16) for i in(1,3,5)]; B=[int(b[i:i+2],16) for i in(1,3,5)]; return '#'+''.join(f'{round(p+(q-p)*k):02x}' for p,q in zip(A,B))
# ---------- 남편 (예순여덟, 옆으로 넘긴 희끗한 머리·굵은 검은 뿔테 안경·남색 모직 점퍼·크림색 목폴라) ----------
HC,HD_,HH_='#34435f','#1c2539','#5a6d90'
def specs(t=0,fog=0,rim='#23252b'): # 안경. 렌즈 가운데 ±57, 8
    o=''
    for s in(-1,1):
        x=s*57+t; o+=f'<rect x="{x-47}" y="-28" width="94" height="74" rx="22" fill="#eaf4ff" fill-opacity="{.13+.0*fog}" stroke="{rim}" stroke-width="10"/><path d="M{x-28},-10 L{x-12},-20 M{x-34},8 L{x+2},-20" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity=".5"/>'
    return o+f'<path d="M{-11+t},0 q11,-10 22,0" stroke="{rim}" stroke-width="10" fill="none"/><path d="M{-103+t},-6 L-130,-10 M{103+t},-6 L130,-10" stroke="{rim}" stroke-width="10" fill="none"/>'
def lensfog(t=0,side=0,uid='q'): # 렌즈에 서린 김 (얼굴 층과 같은 자리)
    o=''
    for s in(-1,1):
        if side and s!=side: continue
        x=s*57+t; o+=rg(f'fg{uid}{s+1}',((0,'#ffffff',.97),(.7,'#eef4f8',.95),(1,'#dbe6ee',.90)))+f'<rect x="{x-43}" y="-24" width="86" height="66" rx="18" fill="url(#fg{uid}{s+1})"/>'+ln(f'M{x-18},26 v9 M{x+14},18 v15 M{x-2},30 v6','#c4d3de',4,.8)+f'<path d="M{x-28},-10 L{x-14},-18" stroke="#fff" stroke-width="6" stroke-linecap="round"/>'
    return o
def hushead(age=1,gl=1,**k):
    t=k.get('turn',0); s=man_head(**k); f=lambda a,b:mix(a,b,age)
    for a,b in(('url(#hairB)',f('#29262b','#8f8a87')),('stroke="#c9c7cb" stroke-width="2.6"',f'stroke="{f("#4d474e","#efece7")}" stroke-width="3.4"'),('stroke="#bdbabd"',f'stroke="{f("#3c373e","#e6e2dd")}"'),('stroke="#2c2728" stroke-width="13"',f'stroke="{f("#262225","#6a6461")}" stroke-width="15"'),('stroke="#a9a5a5"',f'stroke="{f("#3a3538","#cfcac4")}"')): s=s.replace(a,b)
    if age<.5: s=s.replace('stroke="#9b6a50" stroke-width="3.5"','stroke="#c08c6c" stroke-width="2"').replace('fill="#6d5146" opacity=".24"','fill="#6d5146" opacity=".10"')
    else: s+=ln(f'M{-100+t},46 q-8,16 0,34 M{102+t},46 q8,16 0,34','#9a664b',3.5,.6)
    return s+(specs(t) if gl else ln(f'M{-24+t},4 q-6,10 -2,20 M{26+t},4 q6,10 2,20','#b9785c',5,.55))
def body2(main,dk,hi,h=1500,w=290,i='bd'):
    p=f'M-86,190 C-156,214 -{w-62},236 -{w-22},328 C-{w},420 -{w+8},620 -{w+10},{h} H{w+10} C{w+8},620 {w},420 {w-22},328 C{w-62},236 156,214 86,190 Q0,262 -86,190Z'
    return p,lg('c'+i,((0,dk),(.3,main),(.8,hi),(1,main)),0)+f'<path d="{p}" fill="url(#c{i})"/><clipPath id="{i}"><path d="{p}"/></clipPath>',f'<path d="M-{w+20},220 H-{w-88} Q-{w-46},520 -{w-70},{h} H-{w+20}Z" fill="#000" opacity=".24" filter="url(#b10)"/>'
def husbody(h=1500,apron=0,i='hb'):
    w=296; p,o,sh=body2(HC,HD_,HH_,h,w,i); o+=f'<g clip-path="url(#{i})">{sh}'+ln(f'M-{w-74},366 q-14,300 -6,{h} M{w-74},366 q14,300 6,{h}',HD_,9,.7)
    o+=ln(f'M0,300 V{h}',HD_,9,.8)+''.join(f'<circle cx="24" cy="{y}" r="14" fill="#11172a"/><circle cx="20" cy="{y-4}" r="5" fill="#8d9cbb"/>' for y in range(430,h,150))
    o+=''.join(ln(f'M{x},{y} q14,6 26,-2',HH_,4,.35) for x,y in((-190,480),(-120,620),(110,520),(170,700),(-210,760),(90,840)))
    o+=f'<path d="M-104,196 L-160,250 L-150,330 L-30,430 L0,330 L30,430 L150,330 L160,250 L104,196 Q0,280 -104,196Z" fill="{HH_}" stroke="{HD_}" stroke-width="6"/></g>'
    o+='<path d="M-74,150 Q-90,214 -80,262 Q0,306 80,262 Q90,214 74,150 Q40,206 0,208 Q-40,206 -74,150Z" fill="#efe6d2"/>'+''.join(ln(f'M{x},{208-abs(x)*.42:.0f} q{x*.05:.0f},34 {x*.08:.0f},{66-abs(x)*.1:.0f}','#cbbd9f',4,.75) for x in range(-66,70,15))+ln('M-84,216 Q0,262 84,216','#fffaf0',6,.5)
    if apron: o+=apr(i,w)
    return o
def apr(i,w): # 흰 방수 앞치마
    return lg('ap'+i,((0,'#cfd8dc'),(.4,'#eef2f2'),(1,'#d6dedf')),0)+f'<path d="M-118,372 Q0,404 118,372 L128,470 Q210,520 226,640 L240,2100 H-240 L-226,640 Q-210,520 -128,470Z" fill="url(#ap{i})" stroke="#aab7bd" stroke-width="4"/>'+ln('M-116,376 Q-122,300 -92,214 M116,376 Q122,300 92,214','#dfe6e8',16)+ln('M-116,376 Q-122,300 -92,214 M116,376 Q122,300 92,214','#a9b6bc',3,.7)+ln('M-150,700 q40,300 20,700 M130,680 q-20,300 6,700','#b9c5ca',7,.6)
def hus(h=1500,apron=0,age=1,gl=1,**k): return husbody(h,apron,'hb'+k.get('uid',''))+hushead(age,gl,**k)
# ---------- 아내 (예순다섯, 귀 뒤로 넘긴 짧은 웨이브 머리·작은 금귀걸이·분홍 꽃무늬 누빔 조끼·겨자색 목수건) ----------
WC,WD,WH='#c96f7b','#8d4351','#e39aa0'
def wifehead(age=1,wet=0,tear=0,**k):
    t=k.get('turn',0); u=k.get('uid','a'); f=lambda a,b:mix(a,b,age); c0,c1,c2=f('#2b2327','#8a807c'),f('#1c171a','#625957'),f('#5d5057','#d9d3cd')
    s=alba_head(hair='man',**k).split('<path d="M-122,4 C-142,-120')[0].replace('stroke="#2a2022" stroke-width="8"',f'stroke="{f("#3a2c2a","#6b5a52")}" stroke-width="8"').replace('#b5545a','#b84a58')
    b=f'<path d="M-118,96 C-168,60 -176,-60 -146,-134 C-112,-214 -30,-232 30,-226 C118,-218 164,-150 160,-60 C160,10 150,64 118,96 C96,112 -96,112 -118,96Z" fill="{c1}"/>'
    b+=''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c1}"/>' for x,y,r in((-134,64,34),(-146,10,34),(134,64,34),(146,8,34)))
    o=b+s
    if age>.4: a_=(age-.4)/.6; o+=ln(f'M{-32+t},84 Q{-50+t},102 {-48+t},124 M{34+t},84 Q{52+t},102 {50+t},124 M{-84+t},20 l-13,-6 M{-84+t},28 l-13,4 M{88+t},20 l13,-6 M{88+t},28 l13,4 M{-70+t},36 q18,10 34,4 M{36+t},40 q18,6 34,-4','#c08a70',3.6,.75*a_)+ln(f'M{-40+t},-74 q40,-10 84,0','#c08a70',3,.5*a_)
    # 앞머리: 오른쪽 가르마에서 왼쪽으로 부드럽게
    o+=f'<path d="M-122,30 C-160,-24 -160,-150 -76,-200 C-10,-236 92,-226 130,-160 C158,-112 150,-20 122,30 C120,0 116,-30 104,-56 C86,-78 70,-92 58,-112 C36,-84 -14,-62 -68,-56 C-96,-50 -110,-30 -114,-6 C-116,8 -118,20 -122,30Z" fill="{c0}"/>'
    o+=''.join(ln(d,c2,5,.55) for d in('M58,-120 Q-10,-86 -92,-70','M62,-146 Q-20,-120 -118,-84','M64,-172 Q-30,-160 -128,-104','M54,-196 Q-40,-196 -120,-136','M66,-130 Q96,-100 114,-56','M72,-158 Q118,-126 130,-60','M78,-184 Q136,-146 140,-74'))
    o+=''.join(f'<path d="M{x},{y} q{q*-20},16 {q*-6},40 q{q*16},22 {q*2},44" fill="none" stroke="{c0}" stroke-width="26" stroke-linecap="round"/>' for x,y,q in((-128,-6,1),(130,-6,-1)))+''.join(ln(f'M{x},{y} q{q*-16},16 {q*-4},38 q{q*14},20 {q*2},40',c2,4,.5) for x,y,q in((-134,-4,1),(136,-4,-1)))
    o+=ln('M-50,-190 Q20,-222 92,-178','#ffffff',12,.20)
    o+=''.join(f'<circle cx="{q*113}" cy="66" r="9" fill="#efc458"/><circle cx="{q*113-3}" cy="63" r="3.6" fill="#fff6d0"/>' for q in(-1,1))
    if wet: o+=''.join(ln(f'M{q*51+t-20},20 Q{q*51+t},28 {q*51+t+20},20','#e8f7ff',5,.85) for q in(-1,1))
    if tear:
        for q in(-1,1): X=q*54+t+q*3; Y=60+30*tear; o+=ln(f'M{X:.0f},32 L{X+q*2:.0f},{Y:.0f}','#f4fbff',6,.6)+f'<path d="M{X+q*2:.0f},{Y-6:.0f} q-8,12 -8,18 a8,8 0 0 0 16,0 q0,-6 -8,-18Z" fill="#eef9ff" opacity=".92" stroke="#a9cfe0" stroke-width="1.5"/>'
    return o
def flower(x,y,s,c='#fbe3df',d='#e8b64e'): return ''.join(f'<circle cx="{x+math.cos(a*1.2566)*s*.62:.1f}" cy="{y+math.sin(a*1.2566)*s*.62:.1f}" r="{s*.46:.1f}" fill="{c}"/>' for a in range(5))+f'<circle cx="{x}" cy="{y}" r="{s*.34:.1f}" fill="{d}"/>'
def wifebody(h=1500,apron=0,i='wb'):
    w=262; sw=('#b9b0c9','#847a99','#d5cde2'); p,o,sh=body2(*sw,h=h,w=w,i=i); o+=f'<g clip-path="url(#{i})">{sh}'+''.join(ln(f'M{q*(w-20)},{y} q{-q*30},10 {-q*58},2',sw[1],5,.45) for q in(-1,1) for y in range(420,h,86))
    v=f'M-94,190 Q-176,226 -186,330 Q-206,420 -194,{h} H194 Q206,420 186,330 Q176,226 94,190 Q0,280 -94,190Z'
    o+=lg('v'+i,((0,WD),(.3,WC),(.8,'#d68590'),(1,WC)),0)+f'<path d="{v}" fill="url(#v{i})"/><clipPath id="q{i}"><path d="{v}"/></clipPath><g clip-path="url(#q{i})">'
    o+=''.join(ln(f'M{x},180 l{760},{760} M{x+760},180 l-760,760',WD,4,.36)+ln(f'M{x},940 l{760},{760} M{x+760},940 l-760,760',WD,4,.36) for x in range(-1160,700,108))
    r=random.Random(3); o+=''.join(flower(-150+(j%4)*100+(50 if (j//4)%2 else 0),300+(j//4)*96,17,r.choice(('#fbe3df','#fff1e4','#f6cfd2'))) for j in range(0,48))
    o+=ln(f'M0,250 V{h}',WD,9,.8)+''.join(f'<circle cx="0" cy="{y}" r="11" fill="#f6e7d4" stroke="{WD}" stroke-width="3"/>' for y in range(400,h,130))+'</g>'+ln(f'M-94,190 Q-176,226 -186,330 Q-206,420 -194,{h} M94,190 Q176,226 186,330 Q206,420 194,{h}','#f0b8bb',9,.8)+'</g>'
    if apron: o+=apr(i,w)
    # 겨자색 목수건
    o+='<path d="M-92,148 Q-112,214 -80,252 Q0,300 80,252 Q112,214 92,148 Q48,206 0,208 Q-48,206 -92,148Z" fill="#dca43c"/>'+ln('M-90,176 Q-46,230 0,232 Q46,230 90,176 M-88,214 Q0,268 88,214','#a87620',5,.55)+'<path d="M-6,236 Q-52,270 -84,344 L-34,356 Q-10,300 10,262Z" fill="#dca43c"/><path d="M4,236 Q34,276 40,360 L88,346 Q70,278 26,244Z" fill="#c98f2c"/>'+el(2,246,24,19,'#e8b654')+ln('M-60,330 L-24,290 M62,336 L36,284','#a87620',4,.5)
    return o
def wife(h=1500,apron=0,age=1,**k): return wifebody(h,apron,'wb'+k.get('uid',''))+wifehead(age,**k)
# ---------- 손자 (여섯 살, 바가지 머리·노란 줄무늬 티) ----------
KS=('#f0b93a','#b9821c','#ffd97a')
def tothead(eo=.95,look=(0,0),mouth='flat',turn=0,brow=0,uid='k'):
    t=turn; o='<path d="M-136,40 C-168,-60 -140,-176 0,-182 C140,-176 168,-60 136,40 C126,66 -126,66 -136,40Z" fill="#1f1a1e"/>'
    o+='<path d="M-40,96 h80 v104 q-40,38 -80,0Z" fill="#d9a180"/><path d="M-40,130 q40,44 80,0 v24 q-40,40 -80,0Z" fill="#9b6048" opacity=".45" filter="url(#b4)"/>'
    face='M-126,-10 C-134,66 -112,112 -66,136 C-26,154 26,154 66,136 C112,112 134,66 126,-10 C126,-150 -126,-150 -126,-10Z'
    o+=f'<ellipse cx="-126" cy="36" rx="19" ry="27" fill="#dfa787"/><ellipse cx="126" cy="36" rx="19" ry="27" fill="#f3c8ab"/>'+lg('sk'+uid,((0,'#e2ad8d'),(.5,'#f5cdb1'),(1,'#fad9c1')),0)+f'<path d="{face}" fill="url(#sk{uid})"/><clipPath id="f{uid}"><path d="{face}"/></clipPath><g clip-path="url(#f{uid})"><path d="M-140,-150 H140 V-20 Q0,-46 -140,-20Z" fill="#8c5540" opacity=".25" filter="url(#b10)"/><ellipse cx="{-76+t}" cy="78" rx="32" ry="20" fill="#ef8877" opacity=".55" filter="url(#b10)"/><ellipse cx="{78+t}" cy="78" rx="32" ry="20" fill="#ef8877" opacity=".55" filter="url(#b10)"/></g>'
    o+=ln(f'M{-82+t},-14 q22,-12 44,{-3+brow} M{38+t},{-17+brow} q22,-9 44,3','#3a2c2a',8)
    for s in(-1,1):
        cx=s*56+t; o+=eye(cx,38,64,eo,look,lid='#241819',iris='#33201a',lash=7,uid=uid)
    o+=f'<path d="M{-7+t*1.3},82 q7,7 15,-1" fill="none" stroke="#c07e66" stroke-width="5" stroke-linecap="round"/>'
    if mouth=='smile': o+=ln(f'M{-26+t},104 Q{t},128 {28+t},103','#a8484a',7)
    elif mouth=='grin': o+=f'<path d="M{-32+t},100 Q{t},108 {34+t},99 Q{26+t},136 {t},137 Q{-24+t},136 {-32+t},100Z" fill="#8c3336"/><path d="M{-24+t},103 Q{t},110 {26+t},102 L{22+t},112 Q{t},117 {-20+t},112Z" fill="#fff"/>'
    elif mouth=='talk': o+=f'<path d="M{-18+t},106 Q{t},98 {20+t},106 Q{t},132 {-18+t},106Z" fill="#8c3336"/>'
    else: o+=ln(f'M{-16+t},112 Q{t},108 {18+t},112','#a8484a',7)
    o+='<path d="M-134,36 C-160,-70 -128,-170 0,-176 C128,-170 160,-70 134,36 C130,10 128,-6 122,-22 C60,-40 -60,-40 -122,-22 C-128,-6 -130,10 -134,36Z" fill="#2a2328"/>'+''.join(ln(d,'#584a52',5,.6) for d in('M-10,-164 Q-70,-120 -84,-36','M2,-166 Q-24,-110 -30,-36','M12,-164 Q40,-110 26,-38','M20,-162 Q80,-120 80,-36','M-24,-160 Q-106,-110 -120,-30','M32,-158 Q110,-110 120,-30'))+ln('M-72,-132 Q0,-168 76,-130','#a493a0',12,.3)
    return o
def totbody(h=1500,i='kb'):
    w=206; p=f'M-64,164 C-120,184 -{w-50},200 -{w-18},284 C-{w},360 -{w+6},560 -{w+8},{h} H{w+8} C{w+6},560 {w},360 {w-18},284 C{w-50},200 120,184 64,164 Q0,220 -64,164Z'
    o=lg('t'+i,((0,KS[1]),(.3,KS[0]),(.8,KS[2]),(1,KS[0])),0)+f'<path d="{p}" fill="url(#t{i})"/><clipPath id="{i}"><path d="{p}"/></clipPath><g clip-path="url(#{i})">'+''.join(ln(f'M-{w+20},{y} Q0,{y+26} {w+20},{y}','#ffffff',26,.85) for y in range(300,h,96))+f'<path d="M-{w+20},200 H-{w-66} Q-{w-30},480 -{w-52},{h} H-{w+20}Z" fill="#5f3c08" opacity=".25" filter="url(#b10)"/>'+ln(f'M-{w-56},320 q-10,260 -4,{h} M{w-56},320 q10,260 4,{h}',KS[1],7,.6)+'</g>'
    return o+'<path d="M-66,160 Q-60,196 0,210 Q60,196 66,160 L78,178 Q60,226 0,236 Q-60,226 -78,178Z" fill="#c98f22"/>'
def tot(h=1500,**k): return totbody(h,'kb'+k.get('uid',''))+tothead(**k)
# ---------- 사진사 (쉰 중반, 납작한 밤색 모자·콧수염·카키 조끼·목에 건 카메라) ----------
def cambody(h=1500,i='cb'):
    p,o,sh=body2('#3f7f7d','#245250','#68a5a0',h,304,i); o+=f'<g clip-path="url(#{i})">{sh}'+ln(f'M-230,366 q-14,300 -6,{h} M230,366 q14,300 6,{h}','#245250',9,.6)
    v=f'M-104,196 Q-206,228 -220,300 Q-200,470 -210,{h} H-16 V420 Q-70,320 -104,196Z M104,196 Q206,228 220,300 Q200,470 210,{h} H16 V420 Q70,320 104,196Z'
    o+=lg('v'+i,((0,'#7c6a45'),(.3,'#b39c6b'),(.8,'#c9b483'),(1,'#a99261')),0)+f'<path d="{v}" fill="url(#v{i})"/>'+ln(f'M-104,196 Q-70,320 -16,420 V{h} M104,196 Q70,320 16,420 V{h}','#6d5b37',7,.8)
    for q in(-1,1): o+=f'<path d="M{q*56},640 H{q*184} V760 H{q*56}Z" fill="#b39c6b" stroke="#6d5b37" stroke-width="6"/><path d="M{q*50},630 H{q*190} V668 Q{q*120},680 {q*50},668Z" fill="#d6c397" stroke="#6d5b37" stroke-width="5"/>'
    o+='</g><path d="M-90,172 L-8,262 L-62,312 L-122,204Z M90,172 L8,262 L62,312 L122,204Z" fill="#5b9a95" stroke="#245250" stroke-width="4"/>'
    return o
def camera(s=1,back=0): # 원점 = 가운데
    o=rc(-128,-70,256,150,'#0b0d12',22,'opacity=".35" filter="url(#b10)" transform="translate(6,14)"')+rc(-126,-68,252,146,'#24272e',20)+rc(-126,-68,252,46,'#8f969d',20)+rc(-126,-42,252,20,'#24272e')+f'<path d="M-44,-66 L-32,-98 H32 L44,-66Z" fill="#3a3f48"/>'+rc(-112,-82,40,16,'#c9ced2',5)+rc(76,-80,30,14,'#c9ced2',4)+rc(66,-30,44,24,'#3f4650',5)
    if not back: o+='<circle cy="12" r="62" fill="#14161b"/><circle cy="12" r="52" fill="#30353e"/><circle cy="12" r="40" fill="#0d1016"/><circle cy="12" r="30" fill="#2f4a63"/><path d="M-20,2 A24,24 0 0 1 4,-10" stroke="#bfe0f5" stroke-width="7" fill="none" stroke-linecap="round"/><circle cx="12" cy="22" r="6" fill="#7fb0cf" opacity=".8"/>'
    return T(0,0,s,o)
def camhead(**k):
    t=k.get('turn',0); g=k.pop('grin',0); s=man_head(**k)
    s=s.replace('stroke="#c9c7cb" stroke-width="2.6"','stroke="#5d565c" stroke-width="3"').replace('stroke="#bdbabd"','stroke="#8d888c"')
    if g: s+=f'<path d="M{-46+t},118 Q{t},130 {48+t},117 Q{40+t},166 {t},168 Q{-38+t},166 {-46+t},118Z" fill="#6e2c2b"/><path d="M{-38+t},121 Q{t},133 {40+t},120 L{34+t},136 Q{t},143 {-32+t},136Z" fill="#fff"/>'
    s+=f'<path d="M{-58+t},118 Q{-44+t},90 {-8+t},96 Q{t},100 {8+t},96 Q{46+t},90 {62+t},117 Q{36+t},122 {10+t},112 Q{2+t},115 {-6+t},112 Q{-32+t},123 {-58+t},118Z" fill="#2f2a2d"/>'+''.join(ln(f'M{x+t},{99+abs(x)*.1:.0f} q{x*.12:.0f},8 {x*.2:.0f},12','#6a6266',2.6,.7) for x in range(-44,50,11))
    # 모자
    s+=lg('hat'+k.get('uid','m'),((0,'#8d5a3a'),(.5,'#7a4a2e'),(1,'#563220')))+f'<path d="M-150,-62 C-176,-150 -128,-236 -10,-240 C118,-240 176,-160 152,-66 Q0,-118 -150,-62Z" fill="url(#hat{k.get("uid","m")})"/><path d="M-158,-54 Q-120,-126 0,-128 Q124,-126 160,-58 Q130,-84 0,-88 Q-130,-84 -158,-54Z" fill="#4a2b1b"/>'+ln('M-12,-236 Q-70,-190 -96,-116 M10,-238 Q70,-196 96,-120','#4a2b1b',5,.6)+f'<circle cx="0" cy="-240" r="11" fill="#4a2b1b"/>'+ln('M-96,-190 Q-30,-226 40,-218','#c08a62',11,.35)
    return s
def camman(h=1500,cam=1,**k): return cambody(h,'cb'+k.get('uid',''))+(ln('M-108,220 Q-90,420 -112,520 M108,220 Q90,420 112,520','#1b1d22',15)+T(0,560,1.05,camera()) if cam else ln('M-108,220 Q-94,330 -106,400 M108,220 Q94,330 106,400','#1b1d22',15))+camhead(**k)
def wavehand(c=SK,s=SKS): # 번쩍 든 손. 손목 (0,0)
    o=f'<path d="M-44,40 Q-62,-60 -54,-120 Q0,-146 56,-120 Q62,-50 48,40Z" fill="{c}"/>'
    o+=fingers([(-46,-20),(-84,-62),(-104,-104)],32,c,s)+''.join(fingers([(x,-108),(x*1.18,-168),(x*1.34,-y)],31,c,s) for x,y in((-38,216),(-12,236),(16,232),(42,204)))+f'<path d="M-40,40 Q-56,-60 -48,-112 Q0,-136 50,-112 Q56,-50 44,40Z" fill="{c}"/>'+ln('M-30,-70 q30,16 64,4 M-26,-30 q26,-14 56,-34',s,5,.6)
    return o
def wavearm(x,y,ex,ey): # 손목(x,y)에서 팔꿈치(ex,ey)까지 소매와 손
    return T(x,y,1.12,wavehand())+ln(f'M{ex},{ey} L{x},{y+62}','#245250',146)+ln(f'M{ex},{ey} L{x},{y+62}','#4a8b88',134)+ln(f'M{x-60},{y+30} Q{x},{y+46} {x+62},{y+30}','#245250',34)+ln(f'M{ex-52},{ey-70} q40,20 84,8 M{ex-46},{ey-150} q30,14 66,6','#245250',8,.5)
def upperarm(sx,sy,ex,ey): return ln(f'M{sx},{sy} L{ex},{ey}','#245250',160)+ln(f'M{sx},{sy} L{ex},{ey}','#3f7f7d',148)
# ---------- 사진 속 풍경: 가운데 (0,0), 1200x840 ----------
SEG={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg'}
def seg(t,x,y,s,c='#ff8b2e'): # 옛날 필름 사진 날짜 숫자
    o=''; X=x; a=s*.5; p=lambda k:{'a':f'M{X},{y-s} h{a}','b':f'M{X+a},{y-s} v{s/2}','c':f'M{X+a},{y-s/2} v{s/2}','d':f'M{X},{y} h{a}','e':f'M{X},{y-s/2} v{s/2}','f':f'M{X},{y-s} v{s/2}','g':f'M{X},{y-s/2} h{a}'}[k]
    for ch in t:
        if ch==' ': X+=s*.42; continue
        if ch=="'": o+=f'M{X+a*.3},{y-s} l{-a*.2},{s*.28}'; X+=s*.34; continue
        o+=''.join(p(k) for k in SEG[ch]); X+=s*.80
    return ln(o,c,s*.30,.28).replace('/>',' filter="url(#b4)"/>')+ln(o,c,s*.125)
SKY=[('#7f8fc0','#f3b48a','#ffe2a6'),('#8fa9d6','#f7c6a0','#fff0c4'),('#9a86b8','#f39a86','#ffd08a'),('#6f86ad','#e9b99a','#ffe9bd'),('#a7b7d3','#f6cfa8','#fff3cf'),('#8a7fb4','#f7ab7e','#ffdc92')]
def pic(y,side,uid,both=0,smile=0,st=1): # y=연도, side -1 이면 아내가 왼쪽
    a=min(max((y-1996)/28,0),1); v=(y*7+3)%6; r=random.Random(y); S=SKY[v]; hs=-side; sx=hs*(470+r.randint(-26,20)); hz=36+r.randint(-22,14); i='p'+uid
    o=lg('sy'+i,((0,S[0]),(.62,S[1]),(1,S[2])))+rc(-640,-460,1280,hz+462,f'url(#sy{i})')
    o+=G(''.join(el(r.randint(-560,560),r.randint(-400,-120),r.randint(90,210),r.randint(9,22),'#fff1dc',f'opacity="{r.uniform(.25,.6):.2f}"') for _ in range(7)),'b10')
    o+=rg('su'+i,((0,'#fff7d6',1),(.25,'#ffe39a',.85),(1,'#ffb765',0)))+f'<circle cx="{sx}" cy="{hz-34}" r="330" fill="url(#su{i})"/><clipPath id="sc{i}"><rect x="-640" y="-460" width="1280" height="{hz+460}"/></clipPath><circle cx="{sx}" cy="{hz-30}" r="66" fill="#fff6cf" clip-path="url(#sc{i})"/>'
    if v in(0,3,5): o+=f'<path d="M{-hs*600},{hz} Q{-hs*520},{hz-70} {-hs*430},{hz-52} Q{-hs*370},{hz-46} {-hs*330},{hz}Z" fill="#6d6787" opacity=".75"/>'
    if v in(1,4) and y not in(2011,2026): X=-hs*70; o+=f'<path d="M{X-11},{hz} L{X-8},{hz-92} H{X+8} L{X+11},{hz}Z" fill="#f6efe4"/><rect x="{X-10}" y="{hz-108}" width="20" height="18" fill="#c8584c"/><path d="M{X-34},{hz} h68 v-10 h-68Z" fill="#6d6787"/>'
    o+=lg('se'+i,((0,mix(S[2],'#e08a62',.35)),(.35,'#b98a86'),(1,'#5f7f9e')))+rc(-640,hz,1280,300,f'url(#se{i})')
    o+=''.join(ln(f'M{sx-r.randint(10,90)-k*3},{hz+8+k*9} h{r.randint(40,150)+k*5}','#fff3c4',4,round(.95-k*.032,2)) for k in range(22))+''.join(ln(f'M{r.randint(-620,520)},{hz+r.randint(16,210)} h{r.randint(40,110)}','#ffffff',3,.22) for _ in range(22))
    o+=lg('sa'+i,((0,'#dcb68c'),(1,'#a98560')))+f'<path d="M-640,{hz+232} Q-200,{hz+212} 200,{hz+236} T640,{hz+226} V460 H-640Z" fill="url(#sa{i})"/>'+ln(f'M-640,{hz+230} Q-200,{hz+210} 200,{hz+234} T640,{hz+224}','#fff',8,.7)
    for k in range(r.randint(2,4)): X,Y=r.randint(-420,420),r.randint(-350,-200); o+=ln(f'M{X-20},{Y-4} q12,-12 20,4 q10,-14 24,-5','#56506a',4,.7)
    W=dict(eo=.8,mouth='smile'); H=dict(eo=.6,look=(side*11,1),turn=side*9,mouth='smile' if smile else 'flat')
    if both: W=dict(eo=.72,look=(hs*9,0),turn=hs*9,mouth='smile'); H=dict(eo=.5,look=(side*11,1),turn=side*10,mouth='smile')
    o+=T(hs*222,-26,.88,hus(520,age=a**1.3,uid='h'+uid,**H))+T(side*222,-10,.88,wife(520,age=a**1.3,uid='w'+uid,**W))
    # 해 쪽에서 드는 빛, 오래된 사진 색
    o+=lg('rl'+i,((0,'#ffd48a' if hs<0 else '#ffd48a00'),(.55,'#ffd48a00'),(1,'#ffd48a00' if hs<0 else '#ffd48a')),0).replace('#ffd48a00"','#ffd48a" stop-opacity="0"')+rc(-640,-460,1280,920,f'url(#rl{i})',0,'opacity=".34"')
    o+=rc(-640,-460,1280,920,'#efcf9c',0,f'opacity="{.05+.17*(1-a):.2f}"')
    return o+(seg(f"'{y%100:02d} 1 1",296 if side<0 else -440,388,40) if st else '')
def prt(y,side,uid,w=1200,h=840,z=1,cx=0,cy=0,b=34,sh=1,**k): # 흰 테두리 사진 한 장(원점 = 가운데)
    return (rc(-w/2-b+8,-h/2-b+16,w+2*b,h+2*b,'#05070c',6,'opacity=".42" filter="url(#b22)"') if sh else '')+rc(-w/2-b,-h/2-b,w+2*b,h+2*b,'#fbf8ef',6)+rc(-w/2-b,-h/2-b,w+2*b,h+2*b,'none',6,'stroke="#d8d0bd" stroke-width="2"')+f'<clipPath id="pw{uid}"><rect x="{-w/2}" y="{-h/2}" width="{w}" height="{h}"/></clipPath><g clip-path="url(#pw{uid})"><g transform="scale({z}) translate({-cx},{-cy})">{pic(y,side,uid,**k)}</g><path d="M{-w/2},{-h/2} H{-w/2+w*.42} L{-w/2+w*.12},{h/2} H{-w/2}Z" fill="#fff" opacity=".07"/></g>'
def pback(r=0): return rc(-634,-454,1268,908,'#05070c',6,'opacity=".35" filter="url(#b22)"')+rc(-634,-454,1268,908,'#f1ecdf',6,'stroke="#d3cab6" stroke-width="4"')+''.join(tx(x,y,40,'#d9d2c0','◇ ◇ ◇',KM) for x,y in((-360,-200),(200,-60),(-160,140),(330,260)))
YS=list(range(1996,2026)); SD={y:(-1 if random.Random(y*13+5).random()<.5 else 1) for y in YS}; SD.update({2025:-1,1998:-1,2003:1,2007:-1,2011:1,2016:-1,2020:1,1996:1})
# ---------- 두부 가게 ----------
PC=dict(k='c',wall=('#93a4b0','#66767f'),tile='#aebcc5',tl='#85969f',wood=('#76675b','#4a3f38','#9c8c7d'),sky=('#141f38','#33486b'),lamp=.45,br=('#6f655f','#4d4541','#887c74'),top='#b9c6cd',soy='#e9eef0')
PW=dict(k='w',wall=('#f0d7a8','#c89a63'),tile='#f6e9cf',tl='#dcc193',wood=('#b67c48','#7b4b28','#e0ab70'),sky=('#2b3765','#8b6f8c'),lamp=1,br=('#b3674a','#834430','#d08a68'),top='#f1ddb6',soy='#fffaf0')
def tofu(w=300,d=80,h=92,n=4,m=2,P=PC): # 판두부. 윗면 가운데 (0,0)
    q=d*.55; o=el(0,h+d*.4,w*.62,20,'#000','opacity=".28" filter="url(#b10)"')
    o+=f'<path d="M{-w/2},{d/2} L{-w/2+q},{-d/2} H{w/2+q*.2} L{w/2},{d/2}Z" fill="#fffef8"/><path d="M{-w/2},{d/2} H{w/2} V{d/2+h} H{-w/2}Z" fill="{"#dfe6e8" if P["k"]=="c" else "#f3e6cc"}"/><path d="M{w/2},{d/2} L{w/2+q*.2},{-d/2} V{-d/2+h} L{w/2},{d/2+h}Z" fill="{"#c3ced3" if P["k"]=="c" else "#e2cda6"}"/>'
    for k in range(1,n): X=-w/2+w*k/n; o+=ln(f'M{X},{d/2} V{d/2+h} M{X},{d/2} L{X+q*(1-k/n*.8):.0f},{-d/2}','#b8c4c8' if P['k']=='c' else '#d8bf94',4,.8)
    for k in range(1,m): Y=d/2-d*k/m; o+=ln(f'M{-w/2+q*k/m:.0f},{Y} H{w/2+q*.2*k/m:.0f}','#b8c4c8' if P['k']=='c' else '#d8bf94',4,.8)
    return o
def mold(x,y,s,P): w,d,l=P['wood']; return T(x,y,s,rc(-110,-54,220,54,w,4)+rc(-110,-54,220,12,l,3)+''.join(f'<circle cx="{k}" cy="-20" r="6" fill="{d}"/>' for k in range(-84,90,28))+rc(-110,-54,14,54,d,3)+rc(96,-54,14,54,d,3))
def shopbg(P):
    w,d,l=P['wood']; o=lg('sw',((0,P['wall'][0]),(1,P['wall'][1])))+BG%'url(#sw)'
    o+=rc(-700,470,2500,800,P['tile'])+''.join(ln(f'M{x},470 V1300',P['tl'],4,.75) for x in range(-680,1800,86))+''.join(ln(f'M-700,{y} H1800',P['tl'],4,.75) for y in range(470,1300,86))+rc(-700,452,2500,26,d)
    for x0 in(70,-540): # 새벽 창
        o+=rc(x0-22,38,356,366,d,6)+lg(f'nw{x0+600}',((0,P['sky'][0]),(1,P['sky'][1])))+rc(x0,60,312,322,f'url(#nw{x0+600})')+f'<circle cx="{x0+220}" cy="140" r="30" fill="#f7efcf"/><circle cx="{x0+208}" cy="132" r="28" fill="{mix(P["sky"][0],P["sky"][1],.25)}"/>'+''.join(f'<circle cx="{x0+a}" cy="{b}" r="{c}" fill="#fff" opacity=".8"/>' for a,b,c in((40,110,3),(96,180,2.4),(150,96,2.6),(60,240,2.2),(266,236,2.6),(120,290,2)))
        o+=f'<path d="M{x0},382 V330 L{x0+70},300 L{x0+140},334 V382Z M{x0+150},382 V312 H{x0+312} V382Z" fill="#0c1424" opacity=".75"/>'+rc(x0+196,334,22,24,'#ffd890',2,'opacity=".9"')+rc(x0+150,60,12,322,d)+rc(x0,216,312,10,d)+rc(x0-36,400,384,20,l,4)
    for x0 in(690,1240): # 선반: 두부틀·바가지
        o+=rc(x0,350,460,20,d,4)+rc(x0,350,460,7,l,3)+mold(x0+120,350,.9,P)+mold(x0+130,300,.9,P)+mold(x0+116,250,.9,P)+T(x0+330,350,1,'<path d="M-66,-70 H66 L50,0 H-50Z" fill="#c9d2d6"/><path d="M-72,-80 H72 V-66 H-72Z" fill="#e6ecee"/>' if P['k']=='c' else '<path d="M-66,-70 H66 L50,0 H-50Z" fill="#e8d3ab"/><path d="M-72,-80 H72 V-66 H-72Z" fill="#fff0d2"/>')
    for x in(566,1700,-130): # 갓등
        o+=ln(f'M{x},-240 V86','#22252b',7)+rg(f'lp{x+200}',((0,'#fff0c4',.95*P['lamp']),(1,'#ffe3a0',0)))+f'<circle cx="{x}" cy="150" r="520" fill="url(#lp{x+200})"/><path d="M{x-74},146 Q{x-62},76 {x},72 Q{x+62},76 {x+74},146Z" fill="{mix("#3a4a52","#6c7f63",P["lamp"])}"/>'+el(x,147,72,14,'#fff6d8')
    return o
def stove(P,y=1120): # 부뚜막에 앉힌 큰 가마솥(오른쪽)과 조리대. 솥 가운데 x=800
    a,b,c=P['br']; o=lg('st',((0,a),(1,b)))+rc(-700,y,2500,1300,'url(#st)')
    r=random.Random(2)
    for j in range(12):
        x=-700-(j%2)*70
        while x<1800: o+=rc(x+4,y+44+j*66,132,58,mix(a,c,r.random()*.6),5,'opacity=".75"'); x+=140
    o+=rc(-700,y-10,2500,50,P['top'])+rc(-700,y-10,2500,10,'#fff',0,'opacity=".6"')+rc(-700,y+36,2500,14,'#000',0,'opacity=".25" filter="url(#b4)"')
    o+=el(800,y+6,330,64,'#000','opacity=".35" filter="url(#b10)"')+el(800,y-8,322,66,'#191b20')+el(800,y-16,312,60,'#3a3e46')+el(800,y-14,280,48,P['soy'])+''.join(el(800+x,y-14+z,s,s*.24,'#fff','opacity=".8"') for x,z,s in((-160,8,36),(-60,-14,28),(40,14,44),(150,-6,30),(210,10,18)))+ln(f'M{800-300},{y-20} A312,60 0 0 1 {800+180},{y-66}','#8d949d',6,.7)
    return o
def paddle(): return ln('M0,0 L-70,-420','#5d4026',34)+ln('M0,0 L-70,-420','#a9763f',26)+ln('M4,-40 L-58,-410','#d9a868',6,.6)
def grip(c=SK,s=SKS,sl=HC,sd=HD_): # 막대를 쥔 주먹. 가운데 (0,0), 팔은 오른쪽 아래로
    return ln('M40,24 L226,176 L356,40',sd,122)+ln('M40,24 L226,176 L356,40',sl,111)+ln('M196,120 Q214,150 206,196',sd,7,.6)+ln('M52,60 L86,14',sd,18)+f'<path d="M-52,-34 Q0,-64 46,-32 Q70,10 44,48 Q0,70 -44,46 Q-70,10 -52,-34Z" fill="{c}"/>'+''.join(fingers([(30,-28+i*24),(-20,-32+i*24),(-46,-24+i*24)],25,c,s) for i in range(4))
def holdtofu(P,c='#f0c5a7',s='#c98f70'): # 두 손에 얹은 두부 한 모
    o=''.join(ln(f'M{q*204},26 L{q*122},74','#847a99',80)+ln(f'M{q*204},26 L{q*122},74',cc,72)+ln(f'M{q*214},4 Q{q*196},20 {q*188},44','#847a99',5,.6) for q,cc in((-1,'#a79dba'),(1,'#c6bdd6')))
    o+=f'<path d="M-150,20 Q-96,-6 -60,40 L-70,96 Q-120,110 -160,72Z M150,20 Q96,-6 60,40 L70,96 Q120,110 160,72Z" fill="{c}"/>'+T(0,0,1,tofu(210,56,92,1,1,P))
    return o+''.join(fingers([(q*138,46+i*20),(q*112,42+i*22),(q*76,52+i*20)],25,c,s) for q in(-1,1) for i in range(3))+''.join(fingers([(q*140,24),(q*112,-4),(q*84,-6)],26,c,s) for q in(-1,1))
def clothhand(c=SK,s=SKS): # 안경 닦는 손과 수건. 닦는 곳 (0,0), 팔은 오른쪽 아래
    o=ln('M120,150 L640,1160',HD_,150)+ln('M120,150 L640,1160',HC,138)+ln('M196,220 Q170,290 200,360 M300,470 Q276,540 310,600',HD_,8,.5)+f'<path d="M66,140 L170,84 L196,138 L96,200Z" fill="{HD_}"/>'
    o+=f'<path d="M14,20 Q60,-40 120,0 Q176,60 150,128 L88,164 Q30,120 14,20Z" fill="{c}"/>'+''.join(fingers([(110,30+i*26),(56,14+i*24),(16,6+i*22)],30,c,s) for i in range(4))
    return o+'<path d="M-46,-32 Q-10,-54 40,-36 Q74,-8 60,40 Q84,96 40,132 Q6,112 -18,128 Q-44,96 -34,52 Q-62,10 -46,-32Z" fill="#f4f1e6"/>'+ln('M-30,-10 Q10,-30 48,-8 M-20,60 Q10,44 52,56 M-6,104 Q14,92 40,104','#c9c2ae',5,.7)+fingers([(104,18),(62,-10),(34,-6)],28,c,s)
# ---------- 바닷가 ----------
BC=dict(sky=('#7f93b8','#c9b7b8','#f3dcb8'),sea=('#c9b9b2','#5d7790'),sand=('#c2ad95','#7c6d62'),sun='#fff3d2',glow=.7,rock='#59637c',foam='#eef3f5')
BW=dict(sky=('#7e8fd0','#f7a97c','#ffe08f'),sea=('#ffc57c','#4f7ea6'),sand=('#ecc38d','#a9764a'),sun='#fffbe0',glow=1,rock='#75608a',foam='#fff6e2')
def man_small(x,y,s,coat,hair,k=0,arm=0,h=1): # 바다를 보고 선 사람 뒷모습. 발 (0,0)
    o=el(0,4,92,12,'#000','opacity=".25" filter="url(#b4)"')+f'<path d="M-50,-190 L-46,-4 H-6 L0,-180 L6,-4 H46 L50,-190Z" fill="#3a3d4c"/><path d="M-42,-410 C-100,-400 -112,-366 -116,-310 L-122,-170 Q0,-146 122,-170 L116,-310 C112,-366 100,-400 42,-410Z" fill="{coat}"/>'+ln('M-94,-330 Q-90,-240 -96,-186 M94,-330 Q90,-240 96,-186','#000',7,.25)
    if arm: o+=ln('M88,-360 Q140,-420 120,-500',coat,50)+f'<circle cx="118" cy="-522" r="20" fill="#e3b08d"/>'+rc(94,-590,50,78,'#1b1e26',8)
    o+=rc(-22,-440,44,44,'#b9835f')+f'<path d="M-70,-462 C-80,-580 80,-580 70,-462 C64,-420 36,-404 0,-404 C-36,-404 -64,-420 -70,-462Z" fill="{hair}"/>'
    if k: o+=f'<path d="M-76,-474 C-84,-590 84,-590 76,-474 Q0,-450 -76,-474Z" fill="{k}"/><circle cx="0" cy="-566" r="16" fill="{k}"/>'+ln('M-74,-480 Q0,-458 74,-480','#fff',9,.5)
    return T(x,y,s*h,o)
def sea(P,sx=790,hz=600,crowd=1,gull=1):
    a,b,c=P['sky']; o=lg('bs',((0,a),(.66,b),(1,c)))+rc(-700,-240,2500,hz+242,'url(#bs)')
    r=random.Random(12); o+=G(''.join(el(r.randint(-650,1750),r.randint(-60,hz-150),r.randint(150,340),r.randint(12,30),'#fff3e0',f'opacity="{r.uniform(.25,.6):.2f}"') for _ in range(15)),'b10')
    o+=rg('bg',((0,'#fff8dc',P['glow']),(.22,'#ffe6a6',.8*P['glow']),(1,'#ffc070',0)))+f'<circle cx="{sx}" cy="{hz-60}" r="640" fill="url(#bg)"/><clipPath id="hz"><rect x="-700" y="-240" width="2500" height="{hz+240}"/></clipPath><circle cx="{sx}" cy="{hz-52}" r="94" fill="{P["sun"]}" clip-path="url(#hz)"/>'
    o+=G(f'<path d="M-700,{hz} V{hz-90} Q-420,{hz-170} -200,{hz-84} Q-60,{hz-128} 60,{hz-46} Q120,{hz-30} 190,{hz}Z" fill="{P["rock"]}" opacity=".8"/><path d="M1240,{hz} Q1400,{hz-110} 1800,{hz-130} V{hz}Z" fill="{P["rock"]}" opacity=".7"/>','b4')
    o+=lg('be',((0,P['sea'][0]),(.4,mix(P['sea'][0],P['sea'][1],.55)),(1,P['sea'][1])))+rc(-700,hz,2500,340,'url(#be)')
    o+=''.join(ln(f'M{sx-r.randint(20,120)-k*4},{hz+10+k*13} h{r.randint(60,190)+k*8}','#fff6cf',6,round((.95-k*.034)*P['glow'],2)) for k in range(22))+''.join(ln(f'M{r.randint(-680,1700)},{hz+r.randint(20,250)} h{r.randint(60,170)}','#ffffff',4,.22) for _ in range(40))
    y=hz+276; o+=lg('bd',((0,P['sand'][0]),(1,P['sand'][1])))+f'<path d="M-700,{y} Q-200,{y-26} 300,{y+4} T1200,{y-6} T1800,{y} V2300 H-700Z" fill="url(#bd)"/>'+ln(f'M-700,{y-4} Q-200,{y-30} 300,{y} T1200,{y-10} T1800,{y-4}',P['foam'],20,.9)+ln(f'M-700,{y+22} Q-160,{y-2} 330,{y+26} T1240,{y+14} T1800,{y+20}',P['foam'],7,.5)
    o+=''.join(el(r.randint(-680,1750),r.randint(y+60,y+900),r.randint(16,34),r.randint(5,9),'#5b4433','opacity=".20"') for _ in range(70))
    if gull: o+=''.join(ln(f'M{x-26*s:.0f},{yy-6*s:.0f} q{16*s:.0f},{-16*s:.0f} {26*s:.0f},{5*s:.0f} q{12*s:.0f},{-18*s:.0f} {30*s:.0f},{-6*s:.0f}','#4c4a62',5,.7) for x,yy,s in((210,190,1),(330,130,.7),(900,120,.8),(120,300,.6),(1300,200,1),(-300,160,1)))
    if crowd:
        C=['#5c6d8c','#8a5663','#5f7a6a','#a5854f','#6c5f86','#47586b','#9a6a52','#7d8792','#b0676b']; K=['#c9574d',0,'#e0c26a',0,0,'#8fa7c4',0,'#e8e0cf',0]
        xs=list(range(-640,1760,118)); o+=''.join(man_small(x+r.randint(-26,26),hz+r.randint(292,322),r.uniform(.40,.48),C[j%9],r.choice(['#2a2426','#4a3a34','#8d8783','#3a2f35']),K[j%9],j%4==1,(.68 if j%5==3 else 1)) for j,x in enumerate(xs))
    return o
def camback(): # 앞에 선 사진사 뒷모습. 머리 가운데 (0,0)
    o='<path d="M-60,120 C-190,150 -300,190 -330,330 L-372,1300 H372 L330,330 C300,190 190,150 60,120Z" fill="#33625f"/><path d="M-96,130 Q-196,176 -214,300 L-226,1300 H226 L214,300 Q196,176 96,130 Q0,190 -96,130Z" fill="#9d875a"/>'+ln('M-214,300 L-226,1300 M214,300 L226,1300 M-60,150 Q0,190 60,150','#5f4f30',9,.7)
    o+='<path d="M-310,300 Q-400,250 -384,120 Q-350,20 -190,-10 L-150,60 Q-250,110 -262,170 Q-256,250 -220,330Z" fill="#33625f"/><path d="M310,300 Q400,250 384,120 Q350,20 190,-10 L150,60 Q250,110 262,170 Q256,250 220,330Z" fill="#3f7774"/><path d="M-196,-14 Q-150,-50 -118,-26 L-120,40 L-154,58Z M196,-14 Q150,-50 118,-26 L120,40 L154,58Z" fill="#c98f6b"/>'
    o+='<path d="M-58,60 h116 v90 q-58,40 -116,0Z" fill="#a97354"/><ellipse cx="-128" cy="16" rx="18" ry="34" fill="#b9835f"/><ellipse cx="128" cy="16" rx="18" ry="34" fill="#c98f6b"/><path d="M-126,-20 C-128,70 -80,110 0,112 C80,110 128,70 126,-20Z" fill="#3a3337"/>'+''.join(ln(f'M{x},{40+abs(x)*-.05:.0f} v{46-abs(x)*.2:.0f}','#6d656a',4,.6) for x in range(-104,110,16))
    return o+'<path d="M-148,-30 C-172,-190 -110,-236 0,-238 C110,-236 172,-190 148,-30 Q0,16 -148,-30Z" fill="#6d4028"/><path d="M-148,-30 Q0,16 148,-30 L146,-2 Q0,42 -146,-2Z" fill="#4a2b1b"/>'+ln('M0,-236 V-4 M-60,-226 Q-104,-130 -98,-20 M60,-226 Q104,-130 98,-20','#4a2b1b',6,.6)+'<circle cy="-238" r="12" fill="#4a2b1b"/>'
def village(P,w=0): # 사진사 뒤 바닷가 마을
    o=lg('vs',((0,mix(P['sky'][0],'#cfe0ee',.5)),(1,mix(P['sky'][2],'#fff4e0',.4))))+BG%'url(#vs)'+f'<path d="M-700,520 Q-300,300 60,430 Q420,250 760,410 Q1180,280 1800,450 V900 H-700Z" fill="{"#8fa58c" if w else "#7f8f92"}"/><path d="M-700,640 Q-200,520 300,610 Q800,520 1800,630 V1000 H-700Z" fill="{"#a9b184" if w else "#8e9a93"}"/>'
    r=random.Random(6)
    for x in range(-660,1760,230):
        h=r.randint(150,220); y=860; c=r.choice(['#f1e3cb','#e7d3c0','#dfe3e2','#f0d9b5']); d=r.choice(['#b9604a','#5d7a94','#6f8a6a','#a9764a']); o+=rc(x,y-h,190,h+60,c)+f'<path d="M{x-20},{y-h+6} L{x+40},{y-h-64} H{x+150} L{x+210},{y-h+6}Z" fill="{d}"/>'+rc(x+30,y-h+50,48,56,'#ffe7ac' if w else '#8fa4b4',4)+rc(x+116,y-h+50,44,h,'#7a5a44',3)
    return o+lg('vd',((0,P['sand'][0]),(1,P['sand'][1])))+rc(-700,900,2500,1500,'url(#vd)')+rc(-700,884,2500,26,'#8d8f96')
# ---------- 거실 ----------
RC=dict(k='c',w=('#5a6880','#343f54'),pt='#6d7c95',fl=('#4c4a50','#2c2b33'),wood=('#5d4f49','#382e2c','#7d6c63'),pap='#cfd9e2',lamp=0)
RW=dict(k='w',w=('#f1d8ab','#d4a56b'),pt='#e3bd84',fl=('#c58a52','#87552d'),wood=('#a56a3d','#6d4021','#d09560'),pap='#fff9ec',lamp=1)
def calen(P,x,y,s=1): # 12월 달력, 31일에 동그라미
    o=rc(-150,-190,312,400,'#000',6,'opacity=".28" filter="url(#b10)"')+rc(-156,-200,312,400,P['pap'],6)+rc(-156,-200,312,92,'#b9483c' if P['k']=='w' else '#8a4a4c',6)+tx(0,-132,62,'#fff','12월')+f'<circle cx="0" cy="-206" r="10" fill="#22252b"/>'
    for i,ch in enumerate('일월화수목금토'): o+=tx(-126+i*42,-76,22,'#c0392b' if i==0 else '#5a6272',ch,KB)
    d=1; col=2 # 2025년 12월 1일은 월요일 → 일요일 시작 달력에서 두 번째 칸
    c=1; row=0
    while d<=31: o+=tx(-126+c*42,-38+row*46,26,'#c0392b' if c==0 else '#333a48',str(d),KB); (o,)=(o,); D=(c,row); d+=1; c+=1; (c,row)=(0,row+1) if c==7 else (c,row)
    X,Y=-126+D[0]*42,-47+D[1]*46
    return T(x,y,s,o+f'<ellipse cx="{X}" cy="{Y}" rx="25" ry="22" fill="none" stroke="#d23a2c" stroke-width="6" transform="rotate(-8 {X} {Y})"/>')
def livroom(P,cal=1,win=1):
    w,d,l=P['wood']; o=lg('lw',((0,P['w'][0]),(1,P['w'][1])))+BG%'url(#lw)'
    for x in range(-680,1800,120):
        for y in range(-120,900,130): o+=f'<path d="M{x+(y//130%2)*60},{y} q14,-20 28,0 q-14,20 -28,0Z" fill="{P["pt"]}" opacity=".5"/>'
    if win:
        for x0 in(40,-560):
            o+=rc(x0-20,70,300,392,d,6)+lg(f'lq{x0+600}',((0,'#0f1830'),(1,'#33456a')))+rc(x0,90,260,352,f'url(#lq{x0+600})')+''.join(f'<circle cx="{x0+a}" cy="{b}" r="{c}" fill="#fff" opacity=".85"/>' for a,b,c in((40,140,4),(90,210,3),(150,130,3.4),(210,190,4),(60,280,3),(180,270,3.6),(228,330,3),(110,340,4)))+f'<path d="M{x0},442 V392 L{x0+60},360 L{x0+130},396 V442Z M{x0+140},442 V372 H{x0+260} V442Z" fill="#0b1222"/>'+rc(x0+180,394,20,24,'#ffd890',2)+rc(x0+125,90,10,352,d)+rc(x0-34,460,328,20,l,4)
    if cal: o+=calen(P,560,280,.94)
    # 자개 서랍장
    for x0 in(770,1380,):
        o+=rc(x0,300,420,620,d,10)+rc(x0+10,310,400,600,w,8)+rc(x0-14,288,448,24,l,5)
        for j in range(4): o+=rc(x0+26,336+j*142,368,122,mix(w,d,.25),6,f'stroke="{l}" stroke-width="4"')+f'<circle cx="{x0+120}" cy="{398+j*142}" r="13" fill="#e0c06a"/><circle cx="{x0+300}" cy="{398+j*142}" r="13" fill="#e0c06a"/>'+''.join(f'<path d="M{x0+210+a},{398+j*142+b} q8,-12 16,0 q-8,12 -16,0Z" fill="#e9f3f0" opacity=".8"/>' for a,b in((-34,0),(-8,-14),(-8,14),(18,0)))
    o+=lg('lf',((0,P['fl'][0]),(1,P['fl'][1])))+rc(-700,900,2500,1400,'url(#lf)')+rc(-700,888,2500,20,d)+''.join(ln(f'M-700,{y} H1800','#000',4,.12) for y in(980,1080,1200,1340,1500,1680))
    if P['lamp']: o+=rg('ll',((0,'#fff0c4',.62),(1,'#ffe9b0',0)))+'<circle cx="540" cy="180" r="900" fill="url(#ll)"/>'
    return o
def tvglow(): return rg('tg',((0,'#bfdcff',.42),(.6,'#9cc4ff',.16),(1,'#9cc4ff',0)))+'<ellipse cx="540" cy="1160" rx="980" ry="900" fill="url(#tg)"/>'
def tang(x,y,r=44): return el(x+4,y+r*.92,r,r*.24,'#000','opacity=".3" filter="url(#b4)"')+f'<circle cx="{x}" cy="{y}" r="{r}" fill="#f08a2c"/><path d="M{x-r*.8:.0f},{y+r*.4:.0f} A{r},{r} 0 0 0 {x+r*.8:.0f},{y+r*.45:.0f} A{r*1.1:.0f},{r*1.1:.0f} 0 0 1 {x-r*.8:.0f},{y+r*.4:.0f}Z" fill="#c9641a" opacity=".7"/><ellipse cx="{x-r*.35:.0f}" cy="{y-r*.4:.0f}" rx="{r*.3:.0f}" ry="{r*.2:.0f}" fill="#ffd2a0" opacity=".8"/><path d="M{x-6},{y-r*.86:.0f} q6,-8 12,0 q8,4 0,8 q-6,6 -12,0 q-8,-4 0,-8Z" fill="#5f7a3d"/>'
def lowtable(P,y=1120,fruit=1):
    w,d,l=P['wood']; o=lg('tb',((0,l),(.2,w),(1,d)))+f'<path d="M-120,{y} H1200 L1300,{y+150} H-220Z" fill="url(#tb)"/><path d="M-220,{y+150} H1300 V{y+196} H-220Z" fill="{d}"/><path d="M-120,{y} H1200 L1206,{y+10} H-126Z" fill="#fff" opacity=".35"/>'+lg('tu',((0,mix(P['fl'][1],'#000000',.45)),(1,mix(P['fl'][1],'#000000',.15))))+rc(-700,y+196,2500,1100,'url(#tu)')
    if fruit: o+=el(540,y+96,200,30,'#000','opacity=".28" filter="url(#b10)"')+tang(470,y+22)+tang(556,y+14)+tang(640,y+26)+f'<path d="M350,{y+34} Q540,{y+80} 730,{y+34} Q700,{y+112} 540,{y+114} Q380,{y+112} 350,{y+34}Z" fill="{"#d9e2e6" if P["k"]=="c" else "#fbf4e2"}"/>'+ln(f'M362,{y+52} Q540,{y+94} 718,{y+52}','#5f86a8',6,.7)
    return o
def wipe2(P=RC,c=SK,s=SKS): # 가슴께에서 안경을 닦는 두 손. 원점 = 안경 가운데
    o=ln('M-330,250 L-128,70',HD_,132)+ln('M-330,250 L-128,70',HC,121)+ln('M330,250 L128,70',HD_,132)+ln('M330,250 L128,70',HH_,121)+f'<path d="M-176,54 L-106,20 L-74,92 L-140,136Z M176,54 L106,20 L74,92 L140,136Z" fill="{HD_}"/>'
    o+=f'<path d="M-134,52 Q-120,-22 -66,-22 L-34,40 L-70,96 Q-112,104 -134,52Z M134,52 Q120,-22 66,-22 L34,40 L70,96 Q112,104 134,52Z" fill="{c}"/>'
    g=''.join(f'<rect x="{q*52-44}" y="-46" width="88" height="70" rx="21" fill="#dcebf5" fill-opacity=".55" stroke="#23252b" stroke-width="10"/>'+ln(f'M{q*52-22},-26 L{q*52-4},-38','#fff',7,.8) for q in(-1,1))+'<path d="M-8,-20 q8,-9 16,0" stroke="#23252b" stroke-width="10" fill="none"/><path d="M-96,-22 Q-128,-64 -96,-104 M96,-22 Q128,-64 96,-104" stroke="#23252b" stroke-width="9" fill="none" stroke-linecap="round"/>'
    return o+g
def wipe2f(c=SK,s=SKS): # 앞쪽 수건과 엄지·손가락
    return '<path d="M-6,-58 Q44,-78 100,-50 Q120,-10 98,40 Q112,96 60,118 Q24,98 -4,112 Q-26,70 -14,24 Q-34,-20 -6,-58Z" fill="#f4f1e6"/>'+ln('M6,-34 Q50,-52 90,-26 M2,34 Q40,16 90,32 M8,84 Q36,72 72,88','#c9c2ae',5,.7)+fingers([(130,34),(98,0),(62,-6)],32,c,s)+fingers([(126,64),(94,40),(58,34)],30,c,s)+fingers([(-128,30),(-104,-2),(-84,-24)],32,c,s)+fingers([(-116,74),(-90,40),(-66,34)],30,c,s)
# ---------- 전신 (바닷가). 머리 가운데 (0,0), 발끝 y=1190 ----------
def full(body,head,hem=800,pants='#4a4453',shoe='#2b2529',i='fu',w=300):
    o=el(0,1196,w*.95,34,'#000','opacity=".30" filter="url(#b10)"')
    o+=f'<path d="M-150,{hem-60} L-132,1150 H-26 L-8,{hem-20} L8,{hem-20} L26,1150 H132 L150,{hem-60}Z" fill="{pants}"/>'+ln(f'M-80,{hem} V1140 M80,{hem} V1140','#000',7,.22)
    o+=f'<path d="M-146,1146 Q-150,1190 -120,1194 H-22 Q-8,1160 -30,1140Z M146,1146 Q150,1190 120,1194 H22 Q8,1160 30,1140Z" fill="{shoe}"/>'
    return o+f'<clipPath id="hm{i}"><path d="M-460,-400 H460 V{hem-26} Q0,{hem+26} -460,{hem-26}Z"/></clipPath><g clip-path="url(#hm{i})">{body}</g>'+head
def wifefull(age=1,**k): u=k.get('uid','a'); return full(wifebody(1500,0,'wb'+u),wifehead(age,**k),i='w'+u,pants='#5a4f66',w=270)
def husfull(age=1,**k): u=k.get('uid','m'); return full(husbody(1500,0,'hb'+u),hushead(age,**k),i='h'+u,pants='#4b4642')
# ---------- 상판·서랍 ----------
TC_=dict(k='c',a='#55493f',b='#362c26',l='#7d6c5e'); TW_=dict(k='w',a='#a86b3f',b='#6f4021',l='#dba56c')
def woodtop(P):
    o=lg('wt',((0,P['a']),(1,P['b'])))+BG%'url(#wt)'; r=random.Random(4)
    for y in range(-200,2200,176): o+=rc(-700,y,2500,5,'#000',0,'opacity=".35"')+rc(-700,y+5,2500,3,P['l'],0,'opacity=".35"')
    for _ in range(80): y=r.randint(-200,2150); x=r.randint(-700,1600); o+=ln(f'M{x},{y} q{r.randint(60,160)},{r.randint(-10,10)} {r.randint(200,420)},{r.randint(-6,6)}',P['b'],r.randint(3,6),.35)
    return o+(rg('wl',((0,'#fff0c8',.50),(1,'#fff0c8',0)))+'<circle cx="420" cy="300" r="1000" fill="url(#wl)"/>' if P['k']=='w' else rg('wl',((0,'#cfe2ff',.20),(1,'#cfe2ff',0)))+'<circle cx="300" cy="260" r="900" fill="url(#wl)"/>')
def drawer(P): # 위에서 본 빼 놓은 서랍. 앞판 y=1130~1260
    w,d,l=P['wood']; o=rc(96,430,888,850,'#000',10,'opacity=".45" filter="url(#b22)"')+rc(110,300,860,850,d,6)+lg('dr',((0,'#191416'),(.5,'#4a3c35'),(1,'#5f4e44')))+rc(142,300,796,820,'url(#dr)')+f'<path d="M142,300 h26 v820 h-26Z M912,300 h26 v820 h-26Z" fill="{l}" opacity=".55"/>'
    r=random.Random(9)
    for j,(x,y,a) in enumerate(((390,900,-14),(700,860,11),(470,700,6),(660,980,-7),(350,1010,9),(560,840,-4))): o+=T(x,y,.36,pback(j),a)
    return o+lg('df',((0,l),(.15,w),(1,d)))+rc(84,1120,912,176,'url(#df)',12,f'stroke="{d}" stroke-width="5"')+rc(84,1120,912,14,'#fff',8,'opacity=".28"')+el(546,1216,36,30,'#000','opacity=".35" filter="url(#b4)"')+el(540,1208,34,30,'#e0c06a')+el(531,1199,12,9,'#fff6cf')+''.join(f'<path d="M{x},{1208} q14,-20 28,0 q-14,20 -28,0Z" fill="#e9f3f0" opacity=".75"/>' for x in(250,300,350,702,752,802))
def cabtop(P): # 서랍이 들어가는 장 윗판
    w,d,l=P['wood']; o=rc(-700,330,2500,120,'#000',0,'opacity=".5" filter="url(#b22)"')+lg('ctp',((0,w),(1,mix(w,d,.5))))+rc(-700,-240,2500,620,'url(#ctp)')+rc(-700,372,2500,40,l)+rc(-700,408,2500,14,d); r=random.Random(5)
    for _ in range(26): y=r.randint(-200,340); x=r.randint(-650,1500); o+=ln(f'M{x},{y} q{r.randint(80,160)},{r.randint(-8,8)} {r.randint(220,420)},0',d,4,.35)
    return o+el(800,120,150,34,'#000','opacity=".25" filter="url(#b10)"')+T(800,90,1,'<path d="M-60,-70 H60 L46,30 H-46Z" fill="#7d8f98"/><path d="M-68,-86 H68 V-62 H-68Z" fill="#a5b5bd"/>'+''.join(ln(f'M0,-80 Q{x*.5:.0f},-150 {x},{y}','#5d7a5a',8)+el(x,y,20,30,'#6f9068') for x,y in((-70,-170),(-20,-200),(40,-196),(84,-150))))
def droparm(): # 오른쪽 위에서 사진을 놓는 아내의 손. 손끝 (0,0)
    c,s='#f0c5a7','#c98f70'; o=ln('M150,-70 L640,-330','#847a99',150)+ln('M150,-70 L640,-330','#b9b0c9',139)+'<path d="M96,-104 L168,-146 L226,-40 L150,8Z" fill="#847a99"/>'
    return o+f'<path d="M20,-54 Q80,-122 150,-106 L190,-26 Q130,34 50,24Z" fill="{c}"/>'+''.join(fingers([(96,-70+i*24),(30,-56+i*20),(-26+i*8,-14+i*12)],32,c,s) for i in range(4))
# ---------- 손자의 손 (아래 오른쪽에서, 집게손가락 끝 (0,0)) ----------
TK,TS='#f6cfb3','#d39a7c'
def kidhand():
    o=ln('M170,330 L420,900',KS[1],150)+ln('M170,330 L420,900',KS[0],139)+''.join(ln(f'M{178+i*47-62},{395+i*107+26} L{178+i*47+66},{395+i*107-30}','#fffaf0',24,.9) for i in range(5))+ln('M118,330 L222,282',KS[1],40)
    o+=f'<path d="M44,150 Q58,92 112,92 Q176,108 196,190 Q212,262 196,296 L128,326 Q56,250 44,150Z" fill="{TK}"/>'
    o+=fingers([(150,250),(96,214),(90,170)],42,TK,TS)+fingers([(146,216),(94,176),(106,134)],42,TK,TS)+fingers([(140,176),(96,136),(124,104)],40,TK,TS)+fingers([(120,170),(62,84),(6,8)],42,TK,TS)+fingers([(100,276),(48,226),(56,176)],40,TK,TS)
    return o+'<path d="M-8,2 q8,-20 28,-14 q8,16 -6,28 q-18,4 -22,-14Z" fill="#ffe6d6" opacity=".95"/>'
def holdback(): # 사진(뒷면)을 든 손자의 두 손
    o=T(0,0,.30,pback(),-4)
    return o+''.join(fingers([(q*216,40+i*26),(q*186,20+i*26),(q*156,16+i*26)],30,TK,TS) for q in(-1,1) for i in range(3))+''.join(ln(f'M{q*214},60 Q{q*262},150 {q*206},250',KS[1],86)+ln(f'M{q*214},60 Q{q*262},150 {q*206},250',KS[0],77) for q in())
def bin_(P): # 사진을 버리려던 휴지통
    r=random.Random(2); o=el(6,196,128,22,'#000','opacity=".32" filter="url(#b10)"')+''.join(T(x,y,.17,pback(),a) for x,y,a in((-40,-34,-24),(46,-44,18),(4,-62,-4)))
    o+='<path d="M-128,-30 H128 L100,190 Q0,206 -100,190Z" fill="#7a93a0"/>'+''.join(ln(f'M{x},-22 L{x*.8:.0f},188','#566c78',6,.7) for x in range(-100,120,33))+'<path d="M-138,-46 H138 V-18 H-138Z" fill="#9db4bf"/>'
    return o
# ---------- 서른 장 ----------
def cell(i): c,r_=i%5,i//5; q=random.Random(i*7+1); return 132+c*204+q.randint(-6,6),158+r_*196+q.randint(-6,6),q.uniform(-4,4)
def grid(uid='g'): o=''; 
def gridrow(row,tag='g'):
    o=''
    for i in range(row*5,row*5+5): x,y,a=cell(i); Y=YS[i]; o+=T(x,y,.150,prt(Y,SD[Y],f'{tag}{i}'),round(a,1))
    return o
def gaze(side,hs=None,c='#ffd24d',w=16): # 남편 눈 → 아내 얼굴 (사진 좌표)
    h=-side*222; x0=h+side*96; x1=side*222-side*138
    return ln(f'M{x0},-26 L{x1},-22',c,w*2.4,.35)+ln(f'M{x0},-26 L{x1},-22',c,w)
# ---------- 안경 너머로 본 아내 ----------
LX=((262,640),(790,640)); LW,LH=226,206   # 렌즈 반너비·반높이
def bigspecs(hole=0):
    o=''
    for x,y in LX: o+=f'<rect x="{x-LW-14}" y="{y-LH-14}" width="{2*LW+28}" height="{2*LH+28}" rx="112" fill="none" stroke="#17181c" stroke-width="44"/><rect x="{x-LW-20}" y="{y-LH-20}" width="{2*LW+40}" height="{2*LH+40}" rx="118" fill="none" stroke="#565b66" stroke-width="7" opacity=".8"/>'
    o+='<path d="M498,600 Q526,556 554,600" stroke="#17181c" stroke-width="44" fill="none" stroke-linecap="round"/>'+ln('M500,584 Q526,544 552,584','#565b66',7,.8)+ln('M24,560 L-120,520 M1036,560 L1200,520','#17181c',46)
    return o
def lensmask(): return ''.join(f'<rect x="{x-LW}" y="{y-LH}" width="{2*LW}" height="{2*LH}" rx="98" fill="#fff"/>' for x,y in LX)
def lensglare(): return ''.join(ln(f'M{x-LW+70},{y-40} L{x-60},{y-LH+40} M{x-LW+80},{y+30} L{x},{y-LH+50}','#fff',14,.30) for x,y in LX)
def specgrip(c=SK,s=SKS): # 오른쪽 아래에서 안경테를 든 손
    o=ln('M1010,1060 L1240,1700',HD_,220)+ln('M1010,1060 L1240,1700',HC,204)+f'<path d="M906,1010 L1088,940 L1130,1050 L950,1120Z" fill="{HD_}"/>'
    return o+f'<path d="M884,900 Q930,800 1040,830 Q1110,880 1084,980 L950,1050 Q890,990 884,900Z" fill="{c}"/>'+''.join(fingers([(1030,850+i*44),(950,836+i*40),(892,872+i*34)],52,c,s) for i in range(4))
# ---------- 찰칵: 뷰파인더 ----------
VF=(46,170,1034,1130)
def finder():
    x0,y0,x1,y1=VF; o=f'<path d="M-700,-240 H1800 V2300 H-700Z M{x0+34},{y0} H{x1-34} Q{x1},{y0} {x1},{y0+34} V{y1-34} Q{x1},{y1} {x1-34},{y1} H{x0+34} Q{x0},{y1} {x0},{y1-34} V{y0+34} Q{x0},{y0} {x0+34},{y0}Z" fill="#0c0d11" fill-rule="evenodd"/>'
    o+=''.join(ln(f'M{x},{y+sy*56} V{y} H{x+sx*56}','#ffffff',6,.9) for x,y,sx,sy in((x0+44,y0+44,1,1),(x1-44,y0+44,-1,1),(x0+44,y1-44,1,-1),(x1-44,y1-44,-1,-1)))
    return o+ln('M520,650 H560 M540,630 V670','#fff',4,.8)+f'<circle cx="540" cy="650" r="62" fill="none" stroke="#fff" stroke-width="3" opacity=".55"/>'
# ---------- 빨랫줄에 걸린 사진 (두부 가게 벽) ----------
def clip(x,y,r=0): return T(x,y,1,rc(-7,-22,14,46,'#d9a868',4,'stroke="#8a5a2c" stroke-width="2"')+ln('M-7,-2 h14','#8d949d',4),r)
def wallrows():
    o=''
    W=[(114+ (k%5)*213+(8 if (k//5)%2 else -8), -40+(k//5)*0) for k in range(5)]
    return W
WP=[(x,y) for y in(84,240) for x in(120,330,540,750,960)]+[(x,y) for y in(410,566,722,878) for x in(98,982)]+[(x,y) for y in(1026,1180) for x in(98,275,452,629,806,983)]
def wallprints():
    o=''.join(ln(f'M-700,{y-76} Q540,{y-52} 1800,{y-76}','#efe3cc',5,.9) for y in(84,240,410,566,722,878,1026,1180))
    for i,(x,y) in enumerate(WP): q=random.Random(i*5+3); Y=YS[i]; o+=T(x,y,.150,prt(Y,SD[Y],f'v{i}'),round(q.uniform(-4,4),1))+clip(x+q.randint(-8,8),y-70)
    return o
