import sys,random,math,re; sys.path.insert(0,'/home/claude/shorts-videos/tools/story')
from art import *
KR='font-family="Noto Sans CJK KR" font-weight="900"'; KB='font-family="Noto Sans CJK KR" font-weight="700"'; PEN='font-family="Gaegu" font-weight="700"'
BG='<rect x="-700" y="-240" width="2500" height="2500" fill="%s"/>'
G=lambda s,f='b10':f'<g filter="url(#{f})">{s}</g>'
def ln(d,c,w,o=1): return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/>'
def lg(i,st,v=1): return f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">'+''.join(f'<stop offset="{a}" stop-color="{c}"/>' for a,c in st)+'</linearGradient>'
def rg(i,st,cx=.5,cy=.5,r=.5): return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">'+''.join(f'<stop offset="{a}" stop-color="{c}" stop-opacity="{o}"/>' for a,c,o in st)+'</radialGradient>'
def rc(x,y,w,h,c,r=0,x2=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" {x2}/>'
def el(x,y,a,b,c,x2=''): return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{c}" {x2}/>'
def pa(d,c,x2=''): return f'<path d="{d}" fill="{c}" {x2}/>'
def tx(x,y,s,c,t,f=KR,a='middle',x2=''): return f'<text x="{x}" y="{y}" {f} font-size="{s}" fill="{c}" text-anchor="{a}" {x2}>{t}</text>'
def mix(a,b,k): A=[int(a[i:i+2],16) for i in(1,3,5)]; B=[int(b[i:i+2],16) for i in(1,3,5)]; return '#'+''.join(f'{round(p+(q-p)*k):02x}' for p,q in zip(A,B))
def body2(main,dk,hi,h=1500,w=290,i='bd'):
    p=f'M-86,190 C-156,214 -{w-62},236 -{w-22},328 C-{w},420 -{w+8},620 -{w+10},{h} H{w+10} C{w+8},620 {w},420 {w-22},328 C{w-62},236 156,214 86,190 Q0,262 -86,190Z'
    return p,lg('c'+i,((0,dk),(.3,main),(.8,hi),(1,main)),0)+f'<path d="{p}" fill="url(#c{i})"/><clipPath id="{i}"><path d="{p}"/></clipPath>',f'<path d="M-{w+20},220 H-{w-88} Q-{w-46},520 -{w-70},{h} H-{w+20}Z" fill="#000" opacity=".22" filter="url(#b10)"/>'
def ball(x,y,r=17,c='#ff8fb1',d='#d9567f'): return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{d}"/><circle cx="{x-r*.10:.1f}" cy="{y-r*.12:.1f}" r="{r*.86:.1f}" fill="{c}"/><circle cx="{x-r*.34:.1f}" cy="{y-r*.38:.1f}" r="{r*.26:.1f}" fill="#fff" opacity=".9"/>'
# ---------- 아빠 (마흔 안팎, 가르마 탄 검은 머리·밤색 정장·하늘색 셔츠·느슨한 자주 넥타이·가로 멘 가죽 가방·손목에 분홍 방울 머리끈) ----------
DC,DD,DH='#7d6353','#49382f','#a58a77'; HK='#2a2224'
def dadhead(brow=0,wet=0,tear=0,**k): # brow 0 보통 1 걱정 2 웃음
    t=k.get('turn',0); u=k.get('uid','d'); s=man_head(wet=wet,**k).split('<path d="M-138,-8 C-152,-120')[0]
    for a,b in(('url(#skM)','url(#skD)'),('stroke="#9b6a50" stroke-width="3.5"','stroke="none" stroke-width="0"'),('stroke="#9a664b" stroke-width="3" stroke-linecap="round" opacity=".7"','stroke="#b98468" stroke-width="2.5" stroke-linecap="round" opacity=".35"'),('fill="#a97354"','fill="#bd8763"'),('opacity=".24" filter="url(#b10)"/>','opacity=".20" filter="url(#b10)"/>')): s=s.replace(a,b)
    i,j=s.index('<g fill="none" stroke-linecap="round"><path d="M'),0; j=s.index('</g>',i)+4
    P={0:('M-90,-22 Q-62,-44 -26,-34','M28,-34 Q64,-44 92,-22'),1:('M-90,-16 Q-64,-36 -28,-46','M30,-46 Q66,-36 92,-16'),2:('M-90,-26 Q-62,-52 -28,-40','M30,-40 Q64,-52 92,-26')}[brow]
    s=s[:i]+f'<g transform="translate({t},0)">'+''.join(ln(d,HK,14) for d in P)+'</g>'+s[j:]
    s=lg('skD',((0,'#c99571'),(.45,'#e6b593'),(1,'#f0c8aa')),0)+s
    o=f'<path d="M-134,-4 C-160,-104 -142,-200 -52,-224 C34,-246 128,-214 146,-122 C152,-78 146,-38 136,-2 C134,-34 128,-58 116,-82 C100,-74 78,-86 60,-116 C40,-90 -8,-70 -56,-70 C-84,-70 -104,-66 -114,-80 C-126,-56 -130,-30 -134,-4Z" fill="{HK}"/>'
    o+=''.join(ln(d,'#5b4d4e',4.5,.65) for d in('M58,-122 Q0,-88 -84,-84','M60,-146 Q-6,-112 -108,-104','M58,-170 Q-20,-146 -124,-124','M66,-130 Q92,-102 118,-92','M72,-156 Q112,-130 132,-88','M48,-198 Q-30,-190 -112,-156'))+ln('M-60,-196 Q16,-226 92,-186','#8a7b7c',11,.28)
    o+=ln('M30,-222 q10,-28 34,-32 M8,-226 q-4,-22 10,-36',HK,9)
    if wet: o+=''.join(ln(f'M{q*56+t-22},24 Q{q*56+t},33 {q*56+t+22},24','#e8f7ff',5,.85) for q in(-1,1))
    if tear: X=-54+t; Y=58+46*tear; o+=ln(f'M{X:.0f},34 L{X-4:.0f},{Y:.0f}','#f4fbff',6,.6)+f'<path d="M{X-4:.0f},{Y-6:.0f} q-9,13 -9,20 a9,9 0 0 0 18,0 q0,-7 -9,-20Z" fill="#eef9ff" opacity=".92" stroke="#a9cfe0" stroke-width="1.5"/>'
    return s+o
def suit(h=1500,i='ds',w=292,bag=1):
    p,o,sh=body2(DC,DD,DH,h,w,i); o+=f'<g clip-path="url(#{i})">{sh}'
    o+=pa('M-92,184 L0,470 L92,184 Q0,250 -92,184Z','#b9d3e6')+ln('M0,262 V460','#8fb0c9',5,.6)
    o+='<g transform="rotate(3 0 250)">'+pa('M-25,250 L25,250 L16,302 L-16,302Z','#8d3550')+pa('M-15,300 L15,300 L34,492 L2,540 L-30,492Z','#a2405e')+''.join(ln(f'M{-24+j},{336+j*34} l46,26','#d08aa0',6,.55) for j in range(5))+'</g>'
    o+=ln(f'M-{w-74},366 q-16,300 -8,{h} M{w-74},366 q16,300 8,{h}',DD,9,.7)
    o+=pa(f'M-94,186 L-176,250 L-150,340 L-190,372 L0,566 L-10,{h} H-{w+20} V300Z',DC,'opacity="0"')
    o+=pa('M-96,186 L-182,262 L-150,338 L-188,362 L-6,590 L-44,392 Q-82,290 -96,186Z',DH,f'stroke="{DD}" stroke-width="6" stroke-linejoin="round"')+pa('M96,186 L182,262 L150,338 L188,362 L6,590 L44,392 Q82,290 96,186Z',DH,f'stroke="{DD}" stroke-width="6" stroke-linejoin="round"')
    o+=ln(f'M2,586 Q10,760 4,{h}',DD,8,.8)+f'<circle cx="30" cy="640" r="15" fill="{DD}"/><circle cx="26" cy="636" r="5" fill="{DH}"/><circle cx="30" cy="756" r="15" fill="{DD}"/><circle cx="26" cy="752" r="5" fill="{DH}"/>'
    o+=pa('M-196,470 L-112,458 L-110,476 L-194,488Z',DD,'opacity=".6"')+''.join(pa(f'M{q*70},790 H{q*206} V832 H{q*70}Z',DC,f'stroke="{DD}" stroke-width="5"') for q in(-1,1))+'</g>'
    o+=pa('M-88,168 L-10,258 L-58,304 L-112,206Z M88,168 L10,258 L58,304 L112,206Z','#d3e5f1','stroke="#8fb0c9" stroke-width="4" stroke-linejoin="round"')
    if bag: o+=ln(f'M-196,250 Q40,520 {w-40},900','#3c2517',44)+ln(f'M-196,250 Q40,520 {w-40},900','#8a5a34',34)+ln(f'M-192,246 Q44,512 {w-36},892','#c08e5c',4,.6)
    return o
def dad(h=1500,bag=1,**k): return suit(h,'ds'+k.get('uid',''),bag=bag)+dadhead(**k)
# ---------- 신입 교통경찰 (스물다섯, 뒤로 묶은 머리·남색 모자·형광 조끼·흰 장갑·호루라기) ----------
NV,ND,NH='#2d3d5f','#18223a','#4c618c'; FL,FD,FH='#cfe33c','#93a61c','#eaf58e'
def cap(u=''):
    o=lg('cp'+u,((0,'#3d5180'),(.6,NV),(1,ND)))+f'<path d="M-142,-84 C-176,-150 -168,-214 -96,-240 C-40,-258 40,-258 96,-240 C168,-214 176,-150 142,-84 Q0,-136 -142,-84Z" fill="url(#cp{u})"/>'
    o+=pa('M-144,-84 C-152,-104 -152,-118 -148,-130 Q0,-182 148,-130 C152,-118 152,-104 144,-84 Q0,-136 -144,-84Z','#e9eef2')+ln('M-148,-130 Q0,-182 148,-130 M-144,-86 Q0,-138 144,-86','#9fb0bd',4,.9)
    o+=pa('M-132,-88 Q0,-138 132,-88 Q128,-44 84,-50 Q0,-76 -84,-50 Q-128,-44 -132,-88Z','#10141f')+ln('M-108,-84 Q0,-122 96,-88','#6d7c9c',7,.55)
    o+='<path d="M0,-202 L9,-182 L31,-180 L14,-165 L20,-143 L0,-155 L-20,-143 L-14,-165 L-31,-180 L-9,-182Z" fill="#f0c64e" stroke="#a87f1e" stroke-width="3" stroke-linejoin="round"/>'+ln('M-110,-206 Q-60,-232 0,-236','#8ba0cc',9,.4)
    return o
def cophead(wet=0,tear=0,**k):
    t=k.get('turn',0); u=k.get('uid','c'); s=alba_head(hair='man',**k).split('<path d="M-122,4 C-142,-120')[0]
    o=el(0,112,92,62,'#2b2022')+pa('M-120,20 C-156,-60 -150,-150 0,-156 C150,-150 156,-60 120,20 C118,74 104,112 84,130 H-84 C-104,112 -118,74 -120,20Z','#2b2022')+s
    o+=pa('M-124,26 C-150,-60 -140,-110 -118,-122 Q-104,-70 -100,-40 Q-108,-6 -124,26Z M124,26 C150,-60 140,-110 118,-122 Q104,-70 100,-40 Q108,-6 124,26Z','#33272a')+ln('M-112,-30 Q-122,0 -122,22 M112,-30 Q122,0 122,22','#6b5a5c',3.5,.5)
    if wet: o+=''.join(ln(f'M{q*51+t-20},21 Q{q*51+t},29 {q*51+t+20},21','#e8f7ff',5,.9) for q in(-1,1))
    if tear: X=54+t; Y=52+40*tear; o+=ln(f'M{X:.0f},32 L{X+3:.0f},{Y:.0f}','#f4fbff',5,.6)+f'<path d="M{X+3:.0f},{Y-6:.0f} q-8,12 -8,18 a8,8 0 0 0 16,0 q0,-6 -8,-18Z" fill="#eef9ff" opacity=".92" stroke="#a9cfe0" stroke-width="1.5"/>'
    return o+cap(u)
def copbody(h=1500,i='cb',w=262,arms=1):
    p,o,sh=body2(NV,ND,NH,h,w,i); o+=f'<g clip-path="url(#{i})">{sh}'+''.join(ln(f'M{q*(w-24)},{y} q{-q*26},12 {-q*50},4',ND,5,.5) for q in(-1,1) for y in range(430,h,96))
    v=f'M-96,190 Q-178,224 -196,300 Q-214,420 -200,{h} H200 Q214,420 196,300 Q178,224 96,190 Q0,290 -96,190Z'
    o+=lg('v'+i,((0,FD),(.28,FL),(.8,FH),(1,FL)),0)+pa(v,f'url(#v{i})')+f'<clipPath id="q{i}"><path d="{v}"/></clipPath><g clip-path="url(#q{i})">'
    for y in(520,660): o+=rc(-300,y,600,58,'#dfe7ea')+rc(-300,y,600,9,'#9fb0b8',0,'opacity=".8"')+rc(-300,y+49,600,9,'#9fb0b8',0,'opacity=".8"')+''.join(ln(f'M{x},{y+12} l16,34','#fff',5,.7) for x in range(-280,300,46))
    o+=''.join(pa(f'M{q*112},180 H{q*168} L{q*176},520 H{q*118}Z','#dfe7ea')+ln(f'M{q*112},180 L{q*118},520 M{q*168},180 L{q*176},520','#9fb0b8',6,.8) for q in(-1,1))
    o+=ln(f'M0,262 V{h}',FD,9,.9)+rc(-13,300,26,40,'#8d9aa0',5)+'</g>'+ln(f'M-96,190 Q-178,224 -196,300 Q-214,420 -200,{h} M96,190 Q178,224 196,300 Q214,420 200,{h}','#6f7f12',6,.55)+'</g>'
    o+=pa('M-86,170 L-8,262 L-60,310 L-118,206Z M86,170 L8,262 L60,310 L118,206Z',NH,f'stroke="{ND}" stroke-width="4" stroke-linejoin="round"')+pa('M-22,238 L22,238 L14,276 L-14,276Z',ND)
    o+=ln('M-84,214 Q-70,380 -40,430 M84,214 Q70,380 -18,432','#f4f6f8',7)+T(-34,446,1,rc(-26,-14,44,32,'#d5dce2',9)+rc(12,-10,26,14,'#d5dce2',4)+'<circle cx="-8" cy="2" r="8" fill="#5a6570"/>')
    return o
def cop(h=1500,**k): return copbody(h,'cb'+k.get('uid',''))+cophead(**k)
# ---------- 딸 (여덟 살, 분홍 방울로 묶은 양 갈래·민트 점퍼·노란 가방) ----------
GH_,GD_='#45302a','#2d1e1a'; MC,MD,MH='#6fc3b4','#3d8a7e','#a6e0d5'; GK,GKS='#f7d2b8','#d6a084'
def girlhead(eo=.95,look=(0,0),mouth='flat',turn=0,brow=0,uid='g',fly=0):
    t=turn; o=''
    for q in(-1,1): # 양 갈래
        y=-20*fly; o+=f'<g transform="translate({q*128},{-26}) rotate({-q*26*fly})">'+pa(f'M{-q*6},-20 C{q*70},-50 {q*104},20 {q*84},98 C{q*76},150 {q*52},190 {q*36},206 C{q*30},150 {q*0},110 {-q*6},40Z',GD_)+ln(f'M{q*18},-10 Q{q*70},40 {q*48},170 M{q*10},10 Q{q*44},60 {q*38},140','#7a5a50',5,.55)+'</g>'
    o+=pa('M-136,40 C-166,-60 -140,-178 0,-184 C140,-178 166,-60 136,40 C126,70 -126,70 -136,40Z',GD_)
    o+=pa('M-38,96 h76 v104 q-38,38 -76,0Z','#dba486')+'<path d="M-38,130 q38,44 76,0 v24 q-38,40 -76,0Z" fill="#9b6048" opacity=".42" filter="url(#b4)"/>'
    face='M-126,-10 C-134,66 -110,112 -64,136 C-26,156 26,156 64,136 C110,112 134,66 126,-10 C126,-150 -126,-150 -126,-10Z'
    o+=el(-126,36,18,27,'#e2ab8c')+el(126,36,18,27,'#f5ceb3')+lg('sk'+uid,((0,'#e6b394'),(.5,'#f7d3b9'),(1,'#fbdec9')),0)+f'<path d="{face}" fill="url(#sk{uid})"/><clipPath id="f{uid}"><path d="{face}"/></clipPath><g clip-path="url(#f{uid})"><path d="M-140,-150 H140 V-24 Q0,-52 -140,-24Z" fill="#8c5540" opacity=".22" filter="url(#b10)"/>{el(-76+t,80,33,20,"#f0857a",chr(111)+"pacity=\".55\" filter=\"url(#b10)\"")}{el(78+t,80,33,20,"#f0857a",chr(111)+"pacity=\".55\" filter=\"url(#b10)\"")}</g>'
    o+=ln(f'M{-82+t},-14 q22,-12 44,{-3+brow} M{38+t},{-17+brow} q22,-9 44,3','#4a342c',7.5)
    for s in(-1,1):
        cx=s*56+t; o+=eye(cx,38,66,eo,look,lid='#241819',iris='#3a2219',lash=7,uid=uid)
        if eo>.3: o+=ln(f'M{cx+s*33},30 l{s*11},-8','#241819',5)
    o+=f'<path d="M{-7+t*1.3},82 q7,7 15,-1" fill="none" stroke="#c8846c" stroke-width="5" stroke-linecap="round"/>'
    if mouth=='smile': o+=ln(f'M{-26+t},104 Q{t},128 {28+t},103','#b04c50',7)
    elif mouth=='grin': o+=pa(f'M{-36+t},98 Q{t},108 {38+t},97 Q{28+t},140 {t},141 Q{-26+t},140 {-36+t},98Z','#93383c')+pa(f'M{-28+t},102 Q{t},110 {30+t},101 L{25+t},113 Q{t},119 {-23+t},113Z','#fff')+pa(f'M{-16+t},130 Q{t},118 {18+t},130 Q{t},142 {-16+t},130Z','#e8787c')
    elif mouth=='talk': o+=pa(f'M{-20+t},104 Q{t},96 {22+t},104 Q{t},134 {-20+t},104Z','#93383c')
    elif mouth=='firm': o+=ln(f'M{-18+t},112 Q{t},104 {20+t},112','#b04c50',7.5)
    else: o+=ln(f'M{-16+t},110 Q{t},107 {18+t},110','#b04c50',7)
    # 앞머리와 가르마
    o+=pa('M-134,40 C-162,-70 -130,-172 0,-180 C130,-172 162,-70 134,40 C128,6 122,-16 112,-34 C92,-28 56,-40 34,-66 C10,-36 -40,-20 -74,-26 C-94,-28 -108,-32 -114,-38 C-124,-14 -130,10 -134,40Z',GH_)
    o+=''.join(ln(d,'#8a6a5e',4.5,.55) for d in('M4,-170 Q-60,-140 -96,-52','M8,-168 Q-24,-110 -52,-40','M12,-168 Q20,-110 2,-46','M16,-168 Q64,-120 76,-46','M20,-166 Q100,-128 116,-50'))+ln('M-84,-120 Q-20,-164 64,-142','#b0958a',11,.35)+ln('M10,-178 L16,-120','#f0d2bf',5,.7)
    for q in(-1,1): o+=f'<g transform="translate({q*128},{-26})">'+ball(q*2,-16,19)+ball(q*14,14,19)+'</g>'
    return o
def girlbody(h=1500,i='gb',w=204,strap=1):
    p=f'M-64,164 C-120,184 -{w-50},200 -{w-18},284 C-{w},360 -{w+6},560 -{w+8},{h} H{w+8} C{w+6},560 {w},360 {w-18},284 C{w-50},200 120,184 64,164 Q0,220 -64,164Z'
    o=lg('t'+i,((0,MD),(.3,MC),(.8,MH),(1,MC)),0)+pa(p,f'url(#t{i})')+f'<clipPath id="{i}"><path d="{p}"/></clipPath><g clip-path="url(#{i})"><path d="M-{w+20},200 H-{w-66} Q-{w-30},480 -{w-52},{h} H-{w+20}Z" fill="#164a44" opacity=".28" filter="url(#b10)"/>'
    o+=ln(f'M0,236 V{h}','#fff',13,.95)+ln(f'M0,236 V{h}',MD,5,.8)+ln(f'M-{w-54},330 q-12,260 -4,{h} M{w-54},330 q12,260 4,{h}',MD,7,.6)+ln(f'M-{w+10},430 Q0,470 {w+10},430',MD,5,.4)+'</g>'
    o+=pa('M-78,156 Q-104,206 -66,240 Q0,276 66,240 Q104,206 78,156 Q44,200 0,202 Q-44,200 -78,156Z',MH,f'stroke="{MD}" stroke-width="5"')+ln('M-24,250 q-6,40 -12,66 M24,250 q6,40 12,66','#fff',7)
    if strap: o+=''.join(pa(f'M{q*92},196 Q{q*142},244 {q*146},470 H{q*104} Q{q*104},280 {q*62},226Z','#f4bd2e','stroke="#b9821c" stroke-width="4"') for q in(-1,1))
    return o
def girl(h=1500,strap=1,**k): return girlbody(h,'gb'+k.get('uid',''),strap=strap)+girlhead(**k)
# ---------- 택시 기사 (쉰 중반, 반백의 짧은 머리·이마에 올린 색안경·연노랑 셔츠·남색 조끼) ----------
def taxihead(angry=0,grin=0,**k):
    t=k.get('turn',0); u=k.get('uid','t'); s=man_head(**k)
    for a,b in(('url(#hairB)','#6d6a6c'),('stroke="#c9c7cb" stroke-width="2.6"','stroke="#d9d6d4" stroke-width="3.2"')): s=s.replace(a,b)
    i=s.index('<g fill="none" stroke-linecap="round"><path d="M'); j=s.index('</g>',i)+4
    P=('M-94,-44 Q-62,-46 -22,-16','M24,-16 Q64,-46 96,-44') if angry else ('M-92,-28 Q-62,-54 -26,-40','M28,-40 Q64,-54 94,-28')
    s=s[:i]+f'<g transform="translate({t},0)">'+''.join(ln(d,'#3a3436',18)+ln(d,'#8d888a',5,.5) for d in P)+'</g>'+s[j:]
    if angry: s+=ln(f'M{-8+t},-30 l-4,-20 M{10+t},-30 l4,-20','#94614a',4.5,.8)
    if angry==2: s+=pa(f'M{-40+t},118 Q{t},104 {42+t},118 Q{48+t},172 {t},176 Q{-46+t},172 {-40+t},118Z','#5e221f')+pa(f'M{-32+t},120 Q{t},109 {34+t},120 L{30+t},133 Q{t},125 {-28+t},133Z','#fff')+pa(f'M{-22+t},164 Q{t},146 {24+t},164 Q{t},176 {-22+t},164Z','#c8605c')
    if grin: s+=pa(f'M{-48+t},112 Q{t},126 {50+t},111 Q{42+t},168 {t},170 Q{-40+t},168 {-48+t},112Z','#6e2c2b')+pa(f'M{-39+t},116 Q{t},129 {41+t},115 L{35+t},131 Q{t},139 {-33+t},131Z','#fff')
    # 이마에 올린 색안경
    s+=ln('M-136,-96 Q0,-150 136,-96','#1a1c22',10)+''.join(f'<path d="M{q*12},-146 Q{q*60},-162 {q*108},-138 Q{q*116},-92 {q*72},-80 Q{q*24},-82 {q*12},-146Z" fill="#22252e" stroke="#0e1016" stroke-width="6"/>'+ln(f'M{q*34-12},-132 l14,-10','#9fb6cc',7,.7) for q in(-1,1))
    return s
def taxibody(h=1500,i='tb'):
    p,o,sh=body2('#e9dcae','#a8975c','#fbf3d2',h,304,i); o+=f'<g clip-path="url(#{i})">{sh}'+ln(f'M-230,366 q-14,300 -6,{h} M230,366 q14,300 6,{h}','#a8975c',9,.6)
    v=f'M-100,196 Q-196,226 -214,310 Q-206,480 -214,{h} H-20 V470 Q-74,330 -100,196Z M100,196 Q196,226 214,310 Q206,480 214,{h} H20 V470 Q74,330 100,196Z'
    o+=pa(v,'#39466a')+ln(f'M-100,196 Q-74,330 -20,470 V{h} M100,196 Q74,330 20,470 V{h}','#1d2742',7,.8)+'</g>'+pa('M-90,172 L-8,262 L-62,312 L-122,204Z M90,172 L8,262 L62,312 L122,204Z','#f6ebc4','stroke="#a8975c" stroke-width="4"')
    return o
def taximan(h=1500,**k): return taxibody(h,'tb'+k.get('uid',''))+taxihead(**k)
# ---------- 전신 (정면). 머리 가운데 (0,0), 어른 발끝 y=1190 ----------
def limb(pts,c,d,w): q='M'+'L'.join(f'{x:.0f},{y:.0f}' for x,y in pts); return ln(q,d,w+10)+ln(q,c,w)
def legs(ph,c,dk,shoe,sd,top=700,foot=1172,x0=78,w=64,run=0,sw=50): # ph>0 이면 화면 왼쪽 다리가 앞으로
    o=''; L_=[(-1,ph),(1,-ph)]
    for q,f in sorted(L_,key=lambda a:a[1]):
        x=q*x0; back=run and f<0; fy=foot+24*f-(118*abs(f) if back else 0); W=w*(1+.06*f); cc=mix(c,dk,.55) if f<-.1 else c
        o+=pa(f'M{q*(x0-4)-W*1.08:.0f},{top} L{x-W*.80:.0f},{fy-34:.0f} H{x+W*.80:.0f} L{q*(x0-4)+W*1.08:.0f},{top}Z',cc)+ln(f'M{x:.0f},{top+120} L{x:.0f},{fy-50:.0f}',dk,7,.35)
        k=1+.10*f
        if back: o+=pa(f'M{x-sw*.8:.0f},{fy-44:.0f} H{x+sw*.8:.0f} L{x+sw*.7:.0f},{fy+26:.0f} Q{x:.0f},{fy+44:.0f} {x-sw*.7:.0f},{fy+26:.0f}Z',sd)
        else: o+=pa(f'M{x-sw*.86*k:.0f},{fy-42:.0f} Q{x-sw*1.14*k:.0f},{fy+14*k:.0f} {x-sw*.6*k:.0f},{fy+22*k:.0f} H{x+sw*.6*k:.0f} Q{x+sw*1.14*k:.0f},{fy+14*k:.0f} {x+sw*.86*k:.0f},{fy-42:.0f} Q{x:.0f},{fy-64:.0f} {x-sw*.86*k:.0f},{fy-42:.0f}Z',shoe)+ln(f'M{x-sw*.5:.0f},{fy-6:.0f} q{sw*.5:.0f},-14 {sw:.0f},0','#ffffff',4,.28)
    return o
def watchS(s=1): # 작은 초시계
    return T(0,0,s,'<path d="M-20,-52 q20,-16 40,0" stroke="#22252c" stroke-width="8" fill="none"/>'+rc(-9,-56,18,16,'#c9d0d6',4)+'<circle r="44" fill="#1d2027"/><circle r="38" fill="#f2b632"/>'+rc(-27,-15,54,28,'#dff0d4',5,'stroke="#22252c" stroke-width="4"')+ln('M-15,-1 h9 M-2,-1 h9 M11,-1 h6','#22302a',6))
def tie2(x,y,r=0,s=1): # 손목의 분홍 방울 머리끈
    return T(x,y,s,band(44,16,15)+ball(-9,12,15)+ball(15,13,15),r)
def band(h,q,w): # 손목을 감은 고무줄: 끝이 손목 가장자리에서 잘림
    d=f'M{-h},0 Q0,{2*q} {h},0'; B=lambda c,ww,o=1:f'<path d="{d}" stroke="{c}" stroke-width="{ww}" fill="none" stroke-linecap="butt" opacity="{o}"/>'
    return B('#b23a60',w)+B('#ff8fb1',w*.62)+f'<path d="M{-h},{-w*.12:.1f} Q0,{2*q-w*.12:.1f} {h},{-w*.12:.1f}" stroke="#ffd0de" stroke-width="{w*.14:.1f}" fill="none" opacity=".8"/>'
def shadow(w,y,o=.34): return el(0,y,w,30,'#0b1220',f'opacity="{o}" filter="url(#b10)"')
def hem(body,y,i,curve=22): return f'<clipPath id="hm{i}"><path d="M-460,-400 H460 V{y-curve} Q0,{y+curve} -460,{y-curve}Z"/></clipPath><g clip-path="url(#hm{i})">{body}</g>'
def dadfull(ph=0,run=0,bow=0,**k): # 오른손(화면 왼쪽)에 초시계와 머리끈
    u=k.get('uid','d'); o=shadow(250,1194)+legs(ph,'#6a564a','#3e3028','#2b211d','#171110',run=run)
    b=suit(1500,'df'+u,w=236,bag=1)
    def hnd(x,y,s=1): return T(x,y,s,f'<path d="M-36,-34 Q0,-50 36,-34 Q46,10 26,46 Q0,58 -26,46 Q-46,10 -36,-34Z" fill="#e6b593"/>'+''.join(ln(f'M{-18+j*13},16 v24','#b98468',4,.6) for j in range(4)))
    bagp=T(262,800,1,rc(-86,-66,172,150,'#5f3c21',20)+rc(-82,-64,164,138,'#8a5a34',18)+pa('M-82,-64 H82 V2 Q0,40 -82,2Z','#a06d42','stroke="#5f3c21" stroke-width="5"')+rc(-14,2,28,30,'#d9b46a',6))
    if run:
        f=ph; La=[(-206,330),(-318,500),(-236,360-90*f)]; Ra=[(206,330),(318,500),(236,360+90*f)]
        o+=hem(b,800,u)+bagp+limb(Ra,DC,DD,92)+hnd(Ra[2][0]-8,Ra[2][1]-50)+limb(La,DC,DD,92)+hnd(La[2][0]+8,La[2][1]-50)+T(La[2][0]+22,La[2][1]-96,.8,watchS())+tie2(La[2][0]+4,La[2][1]+2,-18,.9)
    else:
        La=[(-206,330),(-282,560),(-176,662)]; Ra=[(212,330),(274,560),(284,742-16*ph)]
        o+=hem(b,800,u)+bagp+limb(Ra,DC,DD,92)+ln(f'M{Ra[2][0]-40},{Ra[2][1]+44:.0f} h82','#d3e5f1',16)+hnd(Ra[2][0]+2,Ra[2][1]+82,.95)
        o+=limb(La,DC,DD,92)+ln(f'M{La[2][0]+8},{La[2][1]-40} l34,66','#d3e5f1',16)+hnd(La[2][0]+68,La[2][1]+18,.95)+T(La[2][0]+92,La[2][1]-22,1.0,watchS())+tie2(La[2][0]+38,La[2][1]+14,66,.86)
    return o+(T(0,34,1,dadhead(**k),0) if bow else dadhead(**k))
CRC,CRD='#9d86dc','#6a55a6'
def crutch(q,cr): # 팔뚝 목발. cr>0 앞으로 짚음
    tx_,ty=q*(284+14*cr),898+30*cr; hx,hy=q*(238+6*cr),506+10*cr; cx,cy=q*(226-2*cr),384
    return ln(f'M{cx},{cy} L{hx},{hy} L{tx_:.0f},{ty:.0f}','#3f3563',26)+ln(f'M{cx},{cy} L{hx},{hy} L{tx_:.0f},{ty:.0f}',CRC,17)+ln(f'M{hx+q*8},{hy+60} L{tx_-q*8:.0f},{ty-60:.0f}','#d3c6f6',5,.8)+rc(tx_-17,ty-14,34,30,'#3a3d48',9)
def girlfull(cr=0,lg_=0,crutches=1,pack=1,brace=1,run=0,armp=0,pants=('#5b76a6','#3a4d75'),**k): # 키 1090 (발끝 y=900)
    u=k.get('uid','g'); o=shadow(190,904,.32)
    if pack: o+=rc(-206,196,412,372,'#a8741a',64)+rc(-200,190,400,366,'#f4bd2e',62)
    if crutches: o+=''.join(crutch(q,cr) for q in(-1,1))
    o+=legs(lg_,*pants,'#f4f1ea','#d98aa4',top=530,foot=884,x0=62,w=52,run=run,sw=46)
    for q,f in((-1,lg_),(1,-lg_)): # 분홍 운동화 코
        if not(run and f<0): o+=pa(f'M{q*62-40:.0f},{884+24*f+4:.0f} Q{q*62:.0f},{884+24*f-18:.0f} {q*62+40:.0f},{884+24*f+4:.0f} L{q*62+34:.0f},{884+24*f+20:.0f} H{q*62-34:.0f}Z','#ff9db8')
    if brace: y=884-24*lg_; o+=rc(10,624,106,y-44-624,'#eef2f5',18,'stroke="#9fb0bd" stroke-width="5"')+''.join(rc(4,yy,118,20,'#6f86a5',8) for yy in(646,708,770))
    b=girlbody(1500,'gf'+u,w=176,strap=pack); o+=hem(b,572,'g'+u,16)
    def hnd(x,y): return f'<path d="M{x-30},{y-28} Q{x},{y-42} {x+30},{y-28} Q{x+38},{y+10} {x+20},{y+34} Q{x},{y+42} {x-20},{y+34} Q{x-38},{y+10} {x-30},{y-28}Z" fill="{GK}"/>'
    for q in(-1,1):
        if crutches: P=[(q*152,296),(q*224,420),(q*(238+6*cr),494+10*cr)]; o+=limb(P,MC,MD,74)+ln(f'M{q*(238+6*cr)-26},{518+10*cr:.0f} h52',MH,14)+hnd(q*(240+6*cr),548+10*cr)+ln(f'M{q*(240+6*cr)-30},{536+10*cr:.0f} h60',CRD,9,.0)
        elif run: f=lg_*q; P=[(q*152,296),(q*236,420),(q*176,340+70*f)]; o+=limb(P,MC,MD,74)+hnd(q*170,300+70*f)
        elif armp and q==armp: P=[(q*152,296),(q*224,430),(q*268,540)]; o+=limb(P,MC,MD,74)+hnd(q*278,594)
        else: P=[(q*152,296),(q*206,430),(q*212,556-12*lg_*q)]; o+=limb(P,MC,MD,74)+hnd(q*213,610-12*lg_*q)
    return o+girlhead(**k)
def glove(x,y,r=0,s=1,c='#f3f4f0',d='#a9afb3'): # 편 손바닥 (손끝 위). 손목 (0,0)
    o=f'<path d="M-44,20 Q-60,-50 -52,-96 Q0,-120 54,-96 Q60,-40 46,20Z" fill="{c}"/>'+fingers([(44,-30),(84,-66),(100,-112)],32,c,d)+''.join(fingers([(x_,-86),(x_*1.16,-140),(x_*1.3,-h)],30,c,d) for x_,h in((-38,182),(-13,204),(13,202),(38,176)))
    return T(x,y,s,o+f'<path d="M-40,20 Q-54,-50 -46,-90 Q0,-112 48,-90 Q54,-40 42,20Z" fill="{c}"/>'+ln('M-30,-60 q28,14 60,2',d,5,.5)+rc(-50,8,100,26,'#dfe2de',8,f'stroke="{d}" stroke-width="4"'),r)
def copfull(pose='stand',ph=0,**k):
    u=k.get('uid','c'); o=shadow(230,1194)+legs(ph,'#2b3854','#161e33','#14161d','#0c0d12',x0=80 if pose=='stand' else 104,w=62); b=copbody(1500,'cf'+u,w=216)
    o+=hem(b,770,'c'+u)
    if pose=='stand':
        o+=limb([(194,330),(256,560),(260,740)],NV,ND,86)+f'<circle cx="262" cy="800" r="44" fill="#f3f4f0"/>'+ln('M262,800 L300,560','#7a1f1c',40)+ln('M262,800 L300,560','#ef5146',30)+ln('M266,770 L296,580','#ffb3a6',8,.8)+f'<circle cx="262" cy="804" r="40" fill="#f3f4f0"/>'+limb([(-194,330),(-256,560),(-262,740)],NV,ND,86)+f'<circle cx="-264" cy="800" r="44" fill="#f3f4f0"/>'
    else:
        for q in(-1,1): o+=limb([(q*190,330),(q*372,372),(q*560,330)],NV,ND,88)+ln(f'M{q*250},356 L{q*300},364','#dfe7ea',90,.0)+f'<g transform="translate({q*590},322) scale({q},1) rotate(18)">{glove(0,0)}</g>'
    return o+cophead(**k)
def citizen(c,d,hi,hair='#2a2326',fem=0,ph=0,pants='#454b5a',bag='',**k): # 지나가는 사람
    u=k.get('uid','z'); h=(alba_head(**k) if fem else youngman_head(**k)).replace('#1d1a20',hair).replace('#1b191f',hair).replace('#17161b',hair)
    p,b,sh=body2(c,d,hi,1500,236,'cz'+u); b+=f'<g clip-path="url(#cz{u})">{sh}'+ln('M0,270 V1500',d,8,.8)+pa('M-84,190 L-20,360 L0,300 L20,360 L84,190 Q0,262 -84,190Z',mix(hi,'#ffffff',.45))+'</g>'
    o=shadow(230,1194)+legs(ph,pants,mix(pants,'#000000',.4),'#24262e','#15161b')+hem(b,880,'z'+u)
    o+=limb([(-206,330),(-268,560),(-262,740+18*ph)],c,d,88)+el(-262,798+18*ph,36,42,'#e9bd9f')+limb([(206,330),(268,560),(262,740-18*ph)],c,d,88)+el(262,798-18*ph,36,42,'#e9bd9f')
    if bag: o+=T(286,930-18*ph,1,rc(-62,-60,124,130,bag,14)+f'<path d="M-30,-60 Q0,-150 30,-60" stroke="{mix(bag,"#000000",.3)}" stroke-width="11" fill="none"/>')
    return o+h
def granhead(**k): # 회색 파마 할머니: 옅은 눈썹, 발그레한 볼, 진주 귀걸이
    t=k.get('turn',0); s=man_head(hair='perm',**k)
    for a,b in(('url(#skM)','url(#skG)'),('stroke="#2c2728" stroke-width="13"','stroke="#8f868a" stroke-width="8"'),('stroke="#a9a5a5"','stroke="#b9b2b5"'),('#7c4437','#c0565c'),('fill="#a97354"','fill="#c8946f"'),('stroke="#9b6a50" stroke-width="3.5"','stroke="#c39a80" stroke-width="2.5"'),('stroke="#94614a" stroke-width="4" stroke-linecap="round" opacity=".7"','stroke="#b98468" stroke-width="4" stroke-linecap="round" opacity=".6"')): s=s.replace(a,b)
    s=s.replace('#a9a4a8','#c3bdc2').replace('#b8b3b7','#d6d1d5')
    return lg('skG',((0,'#dba98a'),(.5,'#f0c8ac'),(1,'#f8d8c0')),0)+s+''.join(el(q*70+t,72,32,20,'#ef8d80','opacity=".42" filter="url(#b10)"')+f'<circle cx="{q*132}" cy="56" r="11" fill="#fff6e6" stroke="#d9c7a6" stroke-width="2"/>' for q in(-1,1))
def gran(ph=0,**k): # 지팡이 짚은 할머니. 발끝 y=1040
    u=k.get('uid','o'); o=shadow(210,1044,.3)+legs(ph*.6,'#8d8795','#5f5a68','#6b4a3c','#3f2a22',top=760,foot=1026,x0=60,w=42,sw=42)
    p,b,sh=body2('#8c6fae','#5c4579','#b79bd3',1500,222,'go'+u); b+=f'<g clip-path="url(#go{u})">{sh}'+pa('M-60,196 L0,360 L60,196 Q0,252 -60,196Z','#f3e6d2')+ln('M0,360 V1500','#5c4579',8,.8)+''.join(f'<circle cx="0" cy="{y}" r="12" fill="#f0d79a"/>' for y in range(420,800,110))+ln('M-190,620 Q0,660 190,620','#5c4579',5,.4)+'</g>'
    o+=pa('M-150,700 H150 L172,900 Q0,930 -172,900Z','#6d6a7c')+hem(b,780,'o'+u)
    o+=ln('M232,640 L252,1036','#4c2f1b',26)+ln('M232,640 L252,1036','#9a6840',17)+ln('M232,640 Q222,598 268,600','#9a6840',20)
    o+=limb([(190,330),(262,500),(232,596)],'#8c6fae','#5c4579',84)+el(236,636,36,32,'#eec3a6')+limb([(-190,330),(-246,540),(-196,700)],'#8c6fae','#5c4579',84)+el(-188,748,34,38,'#eec3a6')
    return o+granhead(**k)
# ---------- 횡단보도 (맞은편 보도에서 바라봄). p=건너온 거리 0(저쪽)~16(이쪽), 하얀 줄 16개, m=가로 위치(±1 이 횡단보도 끝) ----------
gz=lambda p:1.7-.7*p/16
gy=lambda p:-54+1384/gz(p)
gs=lambda p:.40/gz(p)
gx=lambda p,m:540+m*340/gz(p)
PC=dict(k='c',sky=('#8ea2b6','#d3dce2'),wall=['#8d9dab','#a3afb8','#7f8f9e','#96a4ac'],win=('#5f7488','#8ba0b2'),sign=['#5d7a8c','#8a6f73','#6c8375','#7b7590'],lit='#dfe9ef',road=('#8a959f','#5a646f'),str_='#eef2f4',side=('#b7c0c6','#8e99a2'),tac='#c9ad55',leaf=['#c7a948','#b99a3e','#d2b75c','#a98c3a'],trunk='#5d5a58',curb='#d5dbdf',lamp=.25,sun=0)
PW=dict(k='w',sky=('#f4bd82','#fdeccb'),wall=['#e8c59c','#f1d7b2','#d8ae88','#ecd0a8'],win=('#a98468','#ffe6b0'),sign=['#4f8f8a','#c9655a','#6f9a62','#8d74a8'],lit='#fff3cf',road=('#b7a79d','#7d7076'),str_='#fffdf4',side=('#e6cfae','#b79a80'),tac='#f4c23e',leaf=['#f6c63a','#eeb22c','#fbd766','#e09a22'],trunk='#7d5a42',curb='#fbeed6',lamp=.7,sun=1)
PS=dict(k='s',sky=('#8fcbea','#e9f6f2'),wall=['#f2dcc0','#f7e8d2','#e6cdb4','#f3e0c4'],win=('#8fb0c0','#fff2cf'),sign=['#4f9f95','#e07a6c','#7fb06a','#9c86c0'],lit='#fff8e0',road=('#b9b3b0','#86808a'),str_='#ffffff',side=('#ecdcc4','#c3ab92'),tac='#f8cc4a',leaf=['#f9c9d4','#fbdde4','#f4b0c2','#ffe9ee'],trunk='#80604e',curb='#fff6e6',lamp=.7,sun=1)
PN=dict(k='n',sky=('#131a33','#3b3f63'),wall=['#272f4a','#303957','#222a43','#2c3450'],win=('#161c30','#c9a468'),sign=['#34506a','#5b3f55','#39534d','#45406a'],lit='#ffd68a',road=('#474d66','#232840'),str_='#a9b2cc',side=('#4a5170','#30364f'),tac='#8a7a48',leaf=['#6f6338','#7c6e3e','#5d5330','#877746'],trunk='#232537',curb='#6a7292',lamp=1,sun=0)
def gleaf(x,y,s,c,r=0): return f'<path transform="translate({x:.0f},{y:.0f}) rotate({r:.0f}) scale({s:.2f})" d="M0,14 Q-3,4 -15,-6 Q-12,-17 -2,-15 L0,-10 L2,-15 Q12,-17 15,-6 Q3,4 0,14Z M-1,12 h2 v12 h-2Z" fill="{c}"/>'
def tree(x,y,s,P,seed=1,n=150):
    r=random.Random(seed); o=el(0,4,70,10,'#000','opacity=".25" filter="url(#b4)"')+pa('M-17,0 Q-12,-170 -16,-300 L16,-300 Q12,-170 19,0Z',P['trunk'])+ln('M0,-250 L-70,-360 M0,-280 L64,-380 M0,-300 L-10,-420',P['trunk'],15)
    L0=P['leaf']; pts=[(r.gauss(0,78),-430+r.gauss(0,84)) for _ in range(n)]
    for a,b,q in((-70,-400,88),(66,-420,92),(0,-490,104),(-10,-370,86),(-104,-470,60),(104,-480,60)): o+=f'<circle cx="{a}" cy="{b}" r="{q}" fill="{mix(L0[0],P["trunk"],.25)}"/>'
    for a,b,q in((-60,-420,78),(60,-440,80),(6,-506,86),(0,-390,70)): o+=f'<circle cx="{a}" cy="{b}" r="{q}" fill="{L0[0]}"/>'
    o+=''.join(gleaf(a,b,r.uniform(.9,1.6),r.choice(L0),r.uniform(0,360)) if P['k']!='s' else f'<circle cx="{a:.0f}" cy="{b:.0f}" r="{r.uniform(9,19):.0f}" fill="{r.choice(L0)}"/>' for a,b in pts)
    return T(x,y,s,o)
ICON=[lambda c:pa('M-34,10 Q-40,-22 0,-24 Q40,-22 34,10Z',c)+ln('M-14,-16 l6,14 M4,-18 l6,16','#ffffff',5,.7),lambda c:pa('M-24,-18 H18 V6 Q18,20 -3,20 Q-24,20 -24,6Z',c)+ln('M18,-10 q16,0 14,12 q-2,8 -14,6',c,6),lambda c:''.join(f'<circle cx="{math.cos(a*1.2566)*14:.0f}" cy="{math.sin(a*1.2566)*14-2:.0f}" r="11" fill="{c}"/>' for a in range(5))+'<circle cy="-2" r="8" fill="#fff"/>',lambda c:pa('M-30,14 L-22,-6 L20,-24 L30,-12 L-12,16Z',c)+pa('M-30,14 L-22,-6 L-12,16Z','#fff')]
def shop(x,w,j,P):
    wl,sg=P['wall'][j%4],P['sign'][j%4]; o=rc(x,-240,w,940,wl)+rc(x,-240,7,940,'#000',0,'opacity=".14"')
    for r_ in range(3): # 위층 창
        for c_ in range(2): X=x+34+c_*(w/2-10); o+=rc(X-6,-118+r_*150,w/2-46,104,mix(wl,'#ffffff',.35),4)+rc(X,-112+r_*150,w/2-58,92,P['win'][0] if (j+r_+c_)%3 else P['win'][1],3)+ln(f'M{X+10},{-112+r_*150+70} l34,-54','#fff',7,.25)
    o+=rc(x+8,344,w-16,64,sg,8)+T(x+w/2,376,.95,ICON[j%4]('#f7f2e6'))+rc(x+8,344,w-16,8,'#fff',4,'opacity=".3"')
    n=int((w-16)//36); aw=(w-16)/n; o+=''.join(f'<path d="M{x+8+i*aw:.1f},408 h{aw:.1f} l{(i-n/2)*3+3:.1f},44 q{-aw/2:.1f},20 {-aw-3:.1f},0Z" fill="{sg if i%2 else "#f4efe2"}"/>' for i in range(n))+rc(x+8,452,w-16,20,'#000',0,'opacity=".16" filter="url(#b4)"')
    o+=rc(x+22,470,w-120,214,P['lit'],4,f'stroke="{mix(wl,"#000000",.45)}" stroke-width="7"')+rc(x+w-86,462,62,232,mix(P['lit'],P['win'][0],.25),3,f'stroke="{mix(wl,"#000000",.45)}" stroke-width="7"')
    r=random.Random(j*7+2); o+=''.join(rc(x+34+k*26,684-h,20,h,r.choice(P['sign']+P['leaf']),4,'opacity=".75"') for k,h in ((k,r.randint(36,110)) for k in range(int((w-150)//26))))+ln(f'M{x+40},640 L{x+110},490 M{x+70},650 L{x+130},520','#fff',9,.35)
    return o
def sigman(c,walk): # 신호등 사람 그림
    if walk: return f'<circle cx="4" cy="-34" r="10" fill="{c}"/>'+ln('M2,-18 L-2,8 M-2,8 L-18,36 M-2,8 L14,20 L16,38 M2,-14 L-16,0 L-18,10 M2,-14 L18,-2 L26,4',c,10)
    return f'<circle cx="0" cy="-34" r="10" fill="{c}"/>'+pa('M-16,-20 H16 V12 H10 V40 H-10 V12 H-16Z',c)
SGX,SGR,SGG,SGT=930,166,298,444
def sigbox(): # 보행 신호등 (불 꺼진 상태) 과 남은 시간 표시기
    o=rc(SGX-9,480,18,282,'#525c68')+rc(SGX-5,480,5,282,'#8a95a1')+rc(SGX-30,744,60,20,'#3b434d',4)
    o+=rc(SGX-78,90,156,290,'#14171d',20)+rc(SGX-78,90,156,290,'none',20,'stroke="#39414c" stroke-width="6"')+pa(f'M{SGX-72},100 H{SGX+72} L{SGX+60},118 H{SGX-60}Z','#2b313a')
    for y in(SGR,SGG): o+=rc(SGX-56,y-56,112,112,'#23272f',12)
    o+=T(SGX,SGR,1.12,sigman('#3d2b2e',0))+T(SGX,SGG,1.12,sigman('#25382f',1))
    return o+rc(SGX-78,390,156,108,'#14171d',14,'stroke="#39414c" stroke-width="6"')
def sigon(red): # 켜진 불 (겹쳐 그림)
    y,c,hi=(SGR,'#ff4b3e','#ffd2c8') if red else (SGG,'#2fe08a','#d8ffe9')
    return rg('so',((0,c,.75),(.5,c,.22),(1,c,0)))+f'<circle cx="{SGX}" cy="{y}" r="210" fill="url(#so)"/>'+rc(SGX-56,y-56,112,112,mix(c,'#000000',.55),12)+T(SGX,y,1.12,sigman(hi,0 if red else 1)+sigman(c,0 if red else 1).replace(f'fill="{c}"',f'fill="{c}" opacity=".35"'))
def road(P,marks=1,lv=1,near=1):
    o=lg('rd',((0,P['road'][0]),(1,P['road'][1])))+rc(-700,752,2500,1500,'url(#rd)')
    r=random.Random(3); o+=''.join(el(r.randint(-680,1780),r.randint(770,1330),r.randint(6,26),r.randint(2,4),'#000' if r.random()<.5 else '#fff','opacity=".07"') for _ in range(150))
    for a,b in((-700,gx(8,-1.22)),(gx(8,1.22),1800)): o+=rc(a,gy(8)-10,b-a,7,'#e2b53f')+rc(a,gy(8)+4,b-a,7,'#e2b53f')
    for p in(4,12):
        for x in range(-700,1800,210):
            if not(gx(p,-1.5)-110<x<gx(p,1.5)): o+=rc(x,gy(p)-4,110,8,P['str_'],0,'opacity=".7"')
    poly=lambda p0,p1,m0,m1:f'M{gx(p0,m0):.1f},{gy(p0):.1f} L{gx(p0,m1):.1f},{gy(p0):.1f} L{gx(p1,m1):.1f},{gy(p1):.1f} L{gx(p1,m0):.1f},{gy(p1):.1f}Z'
    o+=pa(poly(.4,7.6,1.24,1.33),P['str_'],'opacity=".9"')+pa(poly(8.4,15.6,-1.33,-1.24),P['str_'],'opacity=".9"')
    for i in range(16): o+=pa(poly(i+.22,i+.78,-1,1),P['str_'])+pa(poly(i+.70,i+.78,-1,1),'#000','opacity=".08"')
    if near:
        y=gy(16); o+=lg('ns',((0,P['side'][0]),(1,P['side'][1])))+rc(-700,y,2500,900,'url(#ns)')+rc(-700,y,2500,26,P['curb'])+rc(-700,y+26,2500,14,'#000',0,'opacity=".18"')
        o+=''.join(ln(f'M{540+k*96},{y+40} L{540+k*150},2300','#000',3,.10) for k in range(-12,13))+''.join(ln(f'M-700,{yy:.0f} H1800','#000',3,.10) for yy in(y+110,y+200,y+310,y+440,y+600))
        o+=pa(f'M170,{y+46} H910 L930,{y+150} H150Z',P['tac'])+''.join(el(200+k*58+(j-1)*-4,y+66+j*32,10+j,5+j*.6,mix(P['tac'],'#ffffff',.45)) for j in range(3) for k in range(12))
    return o
def leavesG(P,n=46,seed=4): # 길에 떨어진 잎
    r=random.Random(seed); o=''
    for _ in range(n): y=r.randint(764,1560); o+=f'<g transform="translate({r.randint(-640,1740)},{y}) scale({.5+(y-760)/900:.2f},{.28+(y-760)/1600:.2f})">{gleaf(0,0,1,r.choice(P["leaf"]),r.randint(0,360))}</g>'
    return o
def street(P,lv=46,sig=1):
    o=lg('sky',((0,P['sky'][0]),(1,P['sky'][1])))+BG%'url(#sky)'
    xs=[-700,-420,-130,170,460,750,1040,1330,1560]; o+=''.join(shop(xs[j],xs[j+1]-xs[j] if j<8 else 260,j,P) for j in range(9))
    if P['sun']: o+=rg('sn',((0,'#fff6d4',.85),(.4,'#ffe2a0',.35),(1,'#ffd98a',0)))+'<circle cx="170" cy="-40" r="820" fill="url(#sn)"/>'
    o+=lg('fs',((0,P['side'][1]),(1,P['side'][0])))+rc(-700,690,2500,66,'url(#fs)')+rc(-700,690,2500,10,'#000',0,'opacity=".15"')
    o+=''.join(tree(x,742,s,P,sd) for x,s,sd in((-360,1.0,3),(66,1.02,5),(1200,1.06,7),(1560,1.0,9)))+rc(-700,752,2500,12,P['curb'])+road(P)+leavesG(P,lv)
    return o+(sigbox() if sig else '')
# ---------- 차 (옆모습). 앞범퍼 x=0 이 왼쪽, 바퀴 바닥 y=0, 길이 1080 ----------
def driverS(c='#3a4054'): return f'<circle cx="520" cy="-286" r="34" fill="{c}"/><path d="M466,-236 Q470,-262 520,-260 Q572,-262 578,-236Z" fill="{c}"/>'
def car(c,d,h,gl='#9fb7c6',taxi=0,lit=0,dr=1,u=''):
    o=el(540,2,560,26,'#05080f','opacity=".45" filter="url(#b10)"')+lg('cr'+u,((0,h),(.45,c),(1,d)))
    o+=f'<path d="M4,-150 C2,-186 30,-202 110,-214 L306,-238 L436,-346 Q476,-366 570,-368 H770 Q850,-366 912,-330 L1016,-242 Q1074,-226 1080,-170 V-74 Q1080,-50 1050,-50 H30 Q2,-50 2,-82Z" fill="url(#cr{u})" stroke="{d}" stroke-width="5"/>'
    o+=pa('M338,-240 L452,-334 Q500,-346 604,-346 V-240Z',gl)+pa('M626,-346 H768 Q830,-344 880,-306 L948,-240 H626Z',gl)+(driverS() if dr else '')+ln('M470,-254 L556,-334 M700,-254 L770,-334','#fff',16,.28)
    o+=ln('M330,-236 Q320,-140 338,-60 M616,-236 V-60 M900,-236 Q870,-180 872,-140',d,5,.75)+rc(520,-206,58,13,d,6)+rc(800,-206,58,13,d,6)+ln('M20,-112 H1066',d,6,.5)+ln('M120,-204 Q500,-232 1020,-226','#fff',8,.35)
    o+=pa('M10,-176 Q20,-194 84,-202 L96,-166 Q50,-150 10,-152Z','#fff8dc' if lit else '#e7eef2',f'stroke="{d}" stroke-width="4"')+rc(-4,-112,70,40,'#2b3038',12)+pa('M1040,-206 Q1078,-196 1078,-160 H1044Z','#d9433a')+pa('M318,-250 q-34,-6 -40,16 q10,16 44,10Z',c,f'stroke="{d}" stroke-width="5"')
    for x in(214,868): o+=pa(f'M{x-104},-50 A104,104 0 0 1 {x+104},-50Z','#14171d')+f'<circle cx="{x}" cy="-66" r="78" fill="#1a1d24"/><circle cx="{x}" cy="-66" r="46" fill="#a9b4bd"/><circle cx="{x}" cy="-66" r="46" fill="none" stroke="#6d7883" stroke-width="6"/><circle cx="{x}" cy="-66" r="13" fill="#59636e"/>'+''.join(ln(f'M{x},-66 l{math.cos(a*1.2566)*38:.0f},{math.sin(a*1.2566)*38:.0f}','#7d8993',8) for a in range(5))
    if taxi: o+=pa('M560,-368 L572,-424 Q650,-436 728,-424 L740,-368Z','#ffd65a','stroke="#a87f1e" stroke-width="5"')+tx(650,-382,40,'#3a2c12','택시',KR)
    if lit: o+=rg('hl'+u,((0,'#fff3c4',.9),(1,'#ffe9a0',0)))+f'<ellipse cx="-20" cy="-170" rx="230" ry="130" fill="url(#hl{u})"/>'
    return o
TXC=('#e8903f','#9c5418','#f8c084'); CAR2=('#c9d2da','#7f8b97','#f4f7f9'); CAR3=('#6f8fae','#3d5770','#a9c2d6')
def place(p,m,s,body): return T(round(gx(p,m),1),round(gy(p),1),round(gs(p)*s,4),body)
def carR(p,m,body,k=2.62): return T(round(gx(p,m),1),round(gy(p)+10,1),round(gs(p)*k,4),body)      # 오른쪽에서 왼쪽으로 (저쪽 차로)
def carL(p,m,body,k=2.62): s=round(gs(p)*k,4); return f'<g transform="translate({gx(p,m):.1f},{gy(p)+10:.1f}) scale({-s},{s})">{body}</g>'  # 왼쪽에서 오른쪽으로 (이쪽 차로)
# ---------- 2컷: 거수경례 (경찰 얼굴 좌표) ----------
def salute():
    o=limb([(-206,356),(-404,300),(-236,-6)],NV,ND,96)+ln('M-330,226 Q-318,262 -350,292',ND,6,.6)
    o+=f'<g transform="translate(-222,-34) rotate(38)">'+rc(-50,0,100,34,'#dfe2de',8,'stroke="#a9afb3" stroke-width="4"')+'<path d="M-46,10 Q-58,-60 -44,-120 L-30,-196 Q-22,-214 -6,-212 L28,-206 Q44,-200 44,-182 L46,-90 Q52,-30 44,10Z" fill="#f3f4f0" stroke="#a9afb3" stroke-width="4"/>'+ln('M-12,-206 L-6,-112 M14,-204 L14,-110','#a9afb3',4,.8)+ln('M-44,-60 Q-70,-96 -58,-130','#a9afb3',30)+ln('M-44,-60 Q-70,-96 -58,-130','#f3f4f0',22)+'</g>'
    return o
# ---------- 4·12컷: 택시 창문 ----------
def cabin(P,warm=0): # 차 안쪽
    a,b=('#4a3a34','#8d6a4a') if warm else ('#2b3440','#5b6a78')
    return rc(-700,-240,2500,2500,a)+G(rc(300,240,700,520,b)+rc(700,420,260,700,mix(a,'#000000',.3),60)+rc(180,300,160,500,'#ffe2a0' if warm else '#b9c9d6'),'b22')
def taxidoor(P,warm=0): # 지붕·창틀·문. 창 구멍 x 120~960, y 250~880
    c,d,h=TXC if not warm else ('#f0963f','#a85a18','#ffd093')
    o=lg('td',((0,h),(.18,c),(1,d)))+f'<path d="M-700,-240 H1800 V2300 H-700Z M196,262 Q236,232 300,230 H900 Q958,232 960,286 V880 H84Z" fill="url(#td)" fill-rule="evenodd"/>'
    o+=ln('M196,262 Q236,232 300,230 H900 Q958,232 960,286 V880 H84Z','#1a1d24',26)+ln('M196,262 Q236,232 300,230 H900 Q958,232 960,286 V880 H84Z','#4a515c',6,.8)
    o+=f'<clipPath id="rf"><path d="M-700,-240 H1800 V130 Q1000,96 540,98 Q190,100 -50,216 L-700,500Z"/></clipPath><g clip-path="url(#rf)">'+rc(-700,-240,2500,900,P['sky'][1])+G(f'<g transform="translate(0,-330)">{"".join(shop(x,290,j,P) for j,x in enumerate((-710,-420,-130,160,450,740,1030)))}</g>','b22')+'</g>'
    o+=pa('M1800,150 Q1000,112 540,114 Q190,116 -40,232 L-700,520 V640 L40,300 Q260,196 540,194 H1800Z',h)+ln('M1800,118 Q1000,84 540,86 Q180,88 -60,206 L-700,480',d,12)+ln('M1800,142 Q1000,106 540,108 Q190,110 -40,226','#fff',9,.45)
    o+=rc(-700,880,2500,30,'#1a1d24')+rc(-700,910,2500,12,h,0,'opacity=".8"')+ln('M960,900 V2200',d,8,.9)+ln('M60,900 Q40,1400 90,2200',d,8,.7)+rc(700,1010,190,48,d,24)+rc(706,1014,178,34,mix(h,'#ffffff',.3),17)+ln('M-700,1180 H1800',d,9,.6)+ln('M-700,1190 H1800','#fff',5,.25)
    # 뒷거울
    o+=pa('M-40,760 Q60,700 170,742 Q206,800 176,880 Q60,916 -40,880Z',c,f'stroke="{d}" stroke-width="8"')+pa('M-20,780 Q70,734 148,766 Q172,808 152,856 Q60,884 -20,858Z','#8fa5b4' if not warm else '#ffe9bd')+ln('M10,840 L80,770 M40,850 L104,786','#fff',8,.5)
    return o
def taxilamp(on=0): return (rg('tl',((0,'#fff0b0',.9),(1,'#ffdf80',0)))+'<ellipse cx="560" cy="24" rx="300" ry="170" fill="url(#tl)"/>' if on else '')+pa('M420,100 L452,-20 Q560,-44 668,-20 L700,100Z','#ffd65a' if not on else '#ffe58a','stroke="#a87f1e" stroke-width="8"')+tx(560,62,78,'#3a2c12','택시',KR)
def sillarm(wave=0): # 창턱에 얹은 팔 / 흔드는 팔 (화면 좌표)
    c,d='#efe2b6','#a8975c'
    if wave: return limb([(770,900),(880,780),(846,560)],c,d,118)+T(842,500,1.0,glove(0,0,0,1,'#dba07c','#a86f4f'))
    return limb([(930,960),(700,850),(480,872)],c,d,118)+f'<path d="M500,826 Q430,806 372,836 Q352,876 384,910 Q440,930 500,920Z" fill="#dba07c"/>'+''.join(fingers([(430,844+i*20),(372,850+i*19),(346,862+i*17)],26,'#dba07c','#a86f4f') for i in range(4))
# ---------- 5컷: 수첩에 적는 손 ----------
def lines_(x,y,w,n,gap,c='#a9bfd4'): return ''.join(ln(f'M{x},{y+i*gap} h{w}',c,3,.8) for i in range(n))
def hnum(t,x,y,s=118,c='#2c3a5c',seed=1): r=random.Random(seed); return ''.join(f'<text transform="translate({x+i*s*.50+r.uniform(-3,3):.0f},{y+r.uniform(-5,5):.0f}) rotate({r.uniform(-6,6):.0f})" {PEN} font-size="{s}" fill="{c}">{ch}</text>' for i,ch in enumerate(t))
NUM=('48초','47초','45초','43초','41초','39초','38초','36초','34초','33초','32초','32초','31초','31초','31초')
def smallnote(): # 원점 = 수첩 가운데 (620x760)
    o=rc(-322,-392,656,800,'#05070c',18,'opacity=".42" filter="url(#b22)"')+rc(-320,-384,640,776,'#c98a1f',16)+rc(-312,-384,624,764,'#fdf8ea',12)+lines_(-286,-170,572,5,112)+rc(-312,-384,624,64,'#eadfc4',12)
    o+=''.join(f'<circle cx="{x}" cy="-352" r="11" fill="#6b5f4c"/>'+ln(f'M{x},-352 q-14,-50 4,-62','#8d949d',8) for x in range(-270,300,60))
    return o+hnum(NUM[0],-276,-196,112,seed=3)+hnum(NUM[1],-76,-194,112,seed=5)
def holdnote(): # 수첩을 받친 왼손 (왼쪽 아래에서)
    c,s='#e6b593','#b98468'; return ln('M-60,1330 L170,1010',DD,232)+ln('M-60,1330 L170,1010',DC,218)+ln('M118,1086 L196,976','#d3e5f1',206)+f'<path d="M104,1000 Q96,850 190,800 L300,830 L330,1010 Q260,1100 170,1096Z" fill="{c}"/>'
def holdthumb(): c,s='#e6b593','#b98468'; return fingers([(196,960),(268,886),(330,862)],66,c,s)+pa('M318,838 q28,-4 34,20 q-12,20 -36,14Z','#f8dcc6')
def penhand(): # 펜 쥔 오른손, 손목에 분홍 방울 머리끈. 펜촉 (0,0)
    c,s='#e6b593','#b98468'
    o='<g transform="rotate(-56)">'+pa('M0,0 L34,-13 H270 V13 H34Z','#2f4f7a')+pa('M34,-13 H270 V-4 H34Z','#6d93c4')+pa('M0,0 L34,-13 V13Z','#c9d0d6')+rc(262,-15,40,30,'#1d3557',8)+'</g>'
    o+=ln('M300,420 L700,960',DD,236)+ln('M300,420 L700,960',DC,222)+ln('M268,372 L330,460','#d3e5f1',212)
    o+=f'<path d="M330,300 Q270,120 150,70 L70,130 Q80,270 190,390 L240,430Z" fill="{c}"/>'+fingers([(190,300),(120,262),(74,214)],56,c,s)+fingers([(178,236),(98,204),(56,150)],56,c,s)
    o+=fingers([(196,164),(126,80),(58,-34)],56,c,s)+fingers([(262,160),(196,64),(98,-60)],58,c,s)+f'<path d="M312,250 Q250,118 168,96 L112,150 Q130,250 206,350Z" fill="{c}"/>'
    return o+T(258,350,1,band(84,13,32)+ball(-20,18,33)+ball(34,18,33),-38)
def lcd(t,x,y,s,c='#22302a'): # 7칸 숫자. (x,y)=왼쪽 아래
    S={'0':'abcdef','1':'bc','2':'abged','3':'abgcd','4':'fgbc','5':'afgcd','6':'afgedc','7':'abc','8':'abcdefg','9':'abcdfg'}; o=''; X=x; a=s*.5
    for ch in t:
        if ch=='.': o+=f'<circle cx="{X-s*.10:.1f}" cy="{y}" r="{s*.075:.1f}" fill="{c}"/>'; X+=s*.10; continue
        p={'a':f'M{X},{y-s} h{a}','b':f'M{X+a},{y-s} v{s/2}','c':f'M{X+a},{y-s/2} v{s/2}','d':f'M{X},{y} h{a}','e':f'M{X},{y-s/2} v{s/2}','f':f'M{X},{y-s} v{s/2}','g':f'M{X},{y-s/2} h{a}'}
        o+=ln(''.join(p[k] for k in S[ch]),c,s*.13); X+=s*.80
    return o
def bigwatch(t='45.2'): # 초시계. 원점 = 가운데, 반지름 190
    o=el(10,20,206,206,'#05070c','opacity=".4" filter="url(#b22)"')+rc(-34,-252,68,60,'#aeb7bf',10)+rc(-40,-268,80,34,'#d9dfe4',10)+T(-150,-150,1,rc(-26,-22,52,44,'#aeb7bf',10),-45)+T(150,-150,1,rc(-26,-22,52,44,'#e2574a',10),45)
    o+='<circle r="196" fill="#1b1e25"/><circle r="178" fill="#f2b632"/><path d="M-150,-90 A178,178 0 0 1 90,-152" stroke="#ffe08a" stroke-width="16" fill="none" stroke-linecap="round" opacity=".8"/>'+rc(-138,-74,276,148,'#1b1e25',20)+rc(-126,-62,252,124,'#dcebd0',12)+rc(-126,-62,252,22,'#b9cfae',10,'opacity=".6"')
    w=sum(8 if c=='.' else 64 for c in t)-24; return o+lcd(t,-w/2-4,38,80)+ln('M-60,118 h120','#8a6414',8,.6)+ln('M-34,140 h68','#8a6414',8,.4)
# ---------- 6컷: 하얀 줄 네 개 (발치에서 본 눈높이) ----------
def fourlines(P,hot=0):
    o=lg('fl',((0,P['road'][0]),(1,P['road'][1])))+BG%'url(#fl)'; r=random.Random(8)
    o+=''.join(el(r.randint(-680,1780),r.randint(60,1900),r.randint(10,40),r.randint(3,7),'#000' if r.random()<.5 else '#fff','opacity=".07"') for _ in range(130))
    o+=''.join(pa(f'M{540-a},{y0} H{540+a} L{540+b},{y1} H{540-b}Z',P['str_'],'opacity=".8"') for a,y0,b,y1 in((560,80,575,118),(600,190,620,236),(650,316,676,372),(706,462,738,530)))
    return o
def stripe4(i): # 앞에 남은 네 줄. i=0..3 (멀리→가까이)
    a,y0,b,y1=((770,664,812,742),(848,812,896,906),(938,990,996,1104),(1046,1204,1116,1338))[i]; return a,y0,b,y1
def stripeG(i,c='#eef2f4'): a,y0,b,y1=stripe4(i); return pa(f'M{540-a},{y0} H{540+a} L{540+b},{y1} H{540-b}Z',c)+rc(-700,y1-5,2500,8,'#000',0,'opacity=".10"')
def dadlegs(): # 허리 아래 큰 다리. 발끝 y=640
    o=el(540,636,300,34,'#05080f','opacity=".45" filter="url(#b10)"')
    for q in(-1,1):
        x=540+q*118; o+=lg(f'dl{q+1}',((0,'#54433a'),(.5,'#75604f'),(1,'#5d4a3f')),0)+pa(f'M{x-108},-240 L{x-92},560 Q{x},586 {x+92},560 L{x+112},-240Z',f'url(#dl{q+1})')+ln(f'M{x},-240 V520','#3e3028',9,.5)+ln(f'M{x-80},470 q60,24 140,-6 M{x-84},520 q70,18 160,-4','#3e3028',7,.45)
        o+=pa(f'M{x-76},540 Q{x-112},610 {x-96},642 Q{x},672 {x+96},642 Q{x+112},610 {x+76},540 Q{x},574 {x-76},540Z','#33251e')+pa(f'M{x-98},640 Q{x},672 {x+98},640 L{x+96},656 Q{x},688 {x-96},656Z','#15100d')+ln(f'M{x-44},592 q44,-20 88,0 M{x-36},612 q36,-14 72,0','#7a5c4c',5,.8)+ln(f'M{x-62},624 q62,16 124,0','#8d6d5b',5,.45)
    return o
# ---------- 7컷: 떨어진 수첩 / 숫자 쪽 ----------
def cover(): # 아이 공책 표지. 원점 = 가운데 (460x600)
    o=rc(-226,-288,470,610,'#05070c',16,'opacity=".45" filter="url(#b10)"')+rc(-230,-300,460,600,'#f5c945',16)+rc(-230,-300,460,50,'#e0a92c',16)+rc(-145,-214,290,84,'#fffaf0',10)+ln('M-112,-160 H112','#c9b78f',4)
    o+='<circle cx="24" cy="60" r="104" fill="#fff3c0"/><circle cx="-14" cy="40" r="11" fill="#3a2c28"/><circle cx="62" cy="40" r="11" fill="#3a2c28"/>'+pa('M4,62 L24,86 L46,62 Q24,50 4,62Z','#ee8a3c')+el(-40,72,17,11,'#f7a79a')+el(90,72,17,11,'#f7a79a')+ln('M14,-44 q-4,-26 14,-34 M28,-44 q6,-20 24,-20','#e0a92c',8)+ln('M-10,164 v22 M58,164 v22','#ee8a3c',9)+ln('M-82,70 q-34,14 -26,48 M130,70 q34,14 26,48','#f0d98a',20)
    o=o.replace('cx="24" cy="60" r="104"','cx="24" cy="60" r="104"')+''.join(f'<circle cx="{x}" cy="-274" r="9" fill="#7a5a1c"/>'+ln(f'M{x},-274 q-12,-40 4,-50','#9aa3aa',7) for x in range(-190,200,48))
    return o+''.join(f'<circle cx="{x}" cy="{y}" r="7" fill="#fffaf0" opacity=".8"/>' for x,y in((-120,-90),(160,-60),(-130,230),(170,220),(-60,258),(110,262)))
def dropbg(P,lv=40): # 길바닥 (위에서)
    o=lg('db',((0,P['road'][0]),(1,mix(P['road'][0],P['road'][1],.7))))+BG%'url(#db)'; r=random.Random(5)
    o+=''.join(el(r.randint(-680,1780),r.randint(-200,1980),r.randint(4,16),r.randint(3,9),'#000' if r.random()<.5 else '#fff','opacity=".08"') for _ in range(260))
    o+='<g transform="rotate(-9 540 800)">'+rc(-700,-60,2500,210,P['str_'],0,'opacity=".92"')+rc(-700,1130,2500,210,P['str_'],0,'opacity=".92"')+''.join(pa(f'M{r.randint(-600,1700)},{y} l{r.randint(20,60)},-6 l{r.randint(10,40)},14 l-40,8Z',P['road'][0],'opacity=".5"') for y in(0,60,1190,1260,1300) for _ in range(5))+'</g>'
    return o+''.join(T(r.randint(-600,1700),r.randint(-150,1900),r.uniform(1.8,3.0),gleaf(0,0,1,r.choice(P['leaf'])),r.randint(0,360)) for _ in range(lv))
def pickB(c='#f3f4f0',d='#a9afb3'): # 수첩 뒤로 들어간 손가락 / 팔 (오른쪽 아래에서). 잡은 곳 (0,0)
    return ln('M150,170 L620,760',ND,232)+ln('M150,170 L620,760',NV,218)+ln('M330,330 Q300,420 340,500 M470,520 Q440,600 480,680',ND,8,.6)+ln('M118,128 L196,226','#dfe2de',200)+ln('M196,166 L128,246',d,6,.8)
def pickF(c='#f3f4f0',d='#a9afb3'):
    return f'<path d="M150,210 Q40,190 6,110 Q-6,40 40,-10 Q110,-40 170,20 Q230,90 210,170Z" fill="{c}"/>'+fingers([(120,60),(40,10),(-46,-16)],60,c,d)+fingers([(96,120),(20,74),(-66,58)],58,c,d)+ln('M60,120 q40,30 90,20 M120,20 q30,10 46,40',d,6,.6)
CELL=[(118+(i%3)*300,392+(i//3)*166) for i in range(15)]
def notepage(): # 펼친 쪽 (원점 화면 좌표). 글자 밑줄 y=392+166k
    o=rc(20,40,1060,1500,'#05070c',20,'opacity=".5" filter="url(#b22)"')+rc(24,26,1040,1540,'#fdf8ea',18)+rc(24,26,1040,1540,'none',18,'stroke="#d9c9a0" stroke-width="5"')+lines_(64,246,960,8,166)+ln('M92,40 V1560','#e59a92',3.5,.7)
    o+=rc(24,26,1040,56,'#eadfc4',18)+''.join(f'<circle cx="{x}" cy="58" r="13" fill="#6b5f4c"/>'+ln(f'M{x},58 q-18,-62 6,-78','#8d949d',10) for x in range(80,1040,92))
    o+=hnum('초록불 23초',300,214,104,'#2f8f63',seed=9)+ln('M292,238 Q480,226 800,242','#2f8f63',7,.8)
    for i,t in enumerate(NUM): x,y=CELL[i]; o+=hnum(t,x,y-10,124,seed=i+3)
    # 아이 낙서: 손잡은 큰 사람과 작은 사람
    o+='<g transform="translate(560,1168) scale(.86)" fill="none" stroke-linecap="round" stroke-linejoin="round" stroke-width="8"><g stroke="#7d6353"><circle cx="-60" cy="-96" r="32"/><path d="M-60,-64 V20 M-60,20 L-86,84 M-60,20 L-34,84 M-60,-34 L-104,0 M-60,-34 L-8,-6"/></g><g stroke="#ff7ba3"><circle cx="58" cy="-44" r="28"/><path d="M58,-16 V40 M58,40 L40,84 M58,40 L78,84 M58,6 L-8,-6 M58,6 L96,24 M30,-58 q-26,-4 -30,24 M86,-58 q26,-4 30,24"/></g></g>'
    return o
def thumbG(q=1): # 쪽 아래를 잡은 흰 장갑 엄지
    return f'<g transform="translate({540+q*470},1330) scale({q},1)">'+ln('M70,60 L330,420',ND,190)+ln('M70,60 L330,420',NV,178)+'<path d="M-36,-40 Q20,-110 96,-60 Q150,0 130,110 L30,140 Q-40,60 -36,-40Z" fill="#f3f4f0"/>'+fingers([(60,30),(-10,-50),(-64,-120)],66,'#f3f4f0','#a9afb3')+'</g>'
def ring(i): # 읽는 숫자에 두른 빨간 동그라미
    x,y=CELL[i]; return ln(f'M{x-26},{y-46} C{x-30},{y-128} {x+214},{y-142} {x+220},{y-58} C{x+222},{y+24} {x-10},{y+34} {x-28},{y-40} q4,-40 40,-58','#e2483c',9,.9)
# ---------- 8컷: 손목의 머리끈 ----------
def wristL(): # 왼쪽 아래에서 뻗은 손목. 머리끈 (520,690)
    c,s='#ecc09f','#bd8767'; o=ln('M-160,1260 L300,870',DD,300)+ln('M-160,1260 L300,870',DC,284)+ln('M40,980 Q90,1060 60,1150 M150,900 Q210,980 190,1070',DD,9,.6)+ln('M250,770 L398,958','#d3e5f1',96)+ln('M268,760 L414,946','#9fbdd2',6,.8)
    o+=pa('M310,760 Q430,640 560,590 Q700,520 800,560 Q852,610 800,690 Q720,770 620,790 Q520,830 430,930Z',c)
    o+=''.join(fingers([(700+i*6,590+i*44),(850-i*6,560+i*52),(936-i*26,604+i*56)],74-i*5,c,s) for i in range(4))+fingers([(600,600),(700,486),(806,470)],74,c,s)+pa('M330,780 Q440,660 570,606 Q690,560 760,590 Q800,660 720,710 Q620,770 540,790 Q470,830 420,900Z',c)+ln('M690,640 q40,20 70,10 M650,720 q40,10 66,-10',s,5,.5)
    return o
def bigtie(): # 분홍 방울 두 알. 손목 축에 수직으로 감김
    return T(462,764,1,band(114,20,38)+ball(-34,24,52)+ball(44,26,52),66)
def touchhand(): # 오른쪽 위에서 내려와 방울을 만지는 손. 손끝 (0,0)
    c,s='#ecc09f','#bd8767'; o=ln('M260,-190 L760,-560',DD,250)+ln('M260,-190 L760,-560',DC,236)+ln('M214,-256 L330,-98','#d3e5f1',80)
    return o+f'<path d="M110,-170 Q210,-280 320,-210 Q350,-110 270,-50 Q190,10 110,-20Z" fill="{c}"/>'+fingers([(220,-50),(130,10),(70,60)],62,c,s)+fingers([(190,-150),(80,-90),(4,-8)],64,c,s)+pa('M-14,-14 q12,-24 36,-12 q2,22 -20,34 q-18,-4 -16,-22Z','#fbe3d3','opacity=".9"')+fingers([(250,-60),(190,40),(140,96)],60,c,s)
# ---------- 9컷: 저녁 병원 복도 ----------
def corridor():
    vx,vy=540,470; o=lg('cw',((0,'#f4dcb4'),(1,'#e2b98a')))+BG%'url(#cw)'
    o+=pa('M-700,-240 H1800 L690,330 H390Z','#fbeccd')+pa('M-700,2260 H1800 L690,700 H390Z','#d9b48c')+lg('cf',((0,'#f2cf9c'),(1,'#a8764d')))+pa('M-700,2260 H1800 L690,700 H390Z','url(#cf)')
    o+=pa('M-700,-240 L390,330 V700 L-700,2260Z','#eccba0')+pa('M1800,-240 L690,330 V700 L1800,2260Z','#f3d8b0')
    for k in(0,1,2): a=(.20,.42,.70)[k]; x0=540+(a*1.0)*260; q=(330-470)*(1+a*3.4)+470; o+=pa(f'M{540-90*(1+a*3)},{q:.0f} H{540+90*(1+a*3)} L{540+120*(1+a*4)},{q-60*(1+a*3):.0f} H{540-120*(1+a*4)}Z','#fffdf0','opacity=".95"')
    # 끝의 창: 노을
    o+=rc(430,372,220,232,'#8a5f3f',6)+lg('cs',((0,'#f08a5c'),(.6,'#ffc27a'),(1,'#ffe3a0')))+rc(442,384,196,208,'url(#cs)')+'<circle cx="560" cy="530" r="30" fill="#fff2c0"/>'+pa('M442,592 V560 L480,548 L520,566 L566,552 L610,568 L638,556 V592Z','#9c5a50')+rc(536,384,8,208,'#8a5f3f')+rc(442,484,196,7,'#8a5f3f')
    o+=rg('cg',((0,'#ffe6a8',.85),(1,'#ffcf7a',0)))+'<ellipse cx="540" cy="520" rx="520" ry="520" fill="url(#cg)"/>'+pa('M442,604 H638 L760,1200 H320Z','#fff0c0','opacity=".30" filter="url(#b22)"')
    # 문과 손잡이 난간
    for q in(-1,1):
        X=lambda t:540+q*(150+t*560); Yt=lambda t:330-t*300; Yb=lambda t:700+t*800; at=lambda t,f:Yt(t)+(Yb(t)-Yt(t))*f
        for t0,t1 in((.18,.36),(.62,.95)): o+=pa(f'M{X(t0):.0f},{at(t0,.22):.0f} L{X(t1):.0f},{at(t1,.22):.0f} L{X(t1):.0f},{at(t1,.985):.0f} L{X(t0):.0f},{at(t0,.985):.0f}Z','#b9825a','stroke="#8a5a3a" stroke-width="6"')+pa(f'M{X(t0+.05):.0f},{at(t0+.05,.30):.0f} L{X(t1-.05):.0f},{at(t1-.05,.30):.0f} L{X(t1-.05):.0f},{at(t1-.05,.48):.0f} L{X(t0+.05):.0f},{at(t0+.05,.48):.0f}Z','#ffeec4')+f'<circle cx="{X(t1-.04):.0f}" cy="{at(t1-.04,.64):.0f}" r="{6+t1*6:.0f}" fill="#f0d79a"/>'
        o+=ln(f'M{X(0):.0f},{at(0,.63):.0f} L{X(1.9):.0f},{at(1.9,.63):.0f}','#8a5a3a',0)+pa(f'M{X(0):.0f},{at(0,.60):.0f} L{X(1.9):.0f},{at(1.9,.60):.0f} L{X(1.9):.0f},{at(1.9,.645):.0f} L{X(0):.0f},{at(0,.645):.0f}Z','#8fb8a6')+pa(f'M{X(0):.0f},{at(0,.60):.0f} L{X(1.9):.0f},{at(1.9,.60):.0f} L{X(1.9):.0f},{at(1.9,.612):.0f} L{X(0):.0f},{at(0,.612):.0f}Z','#c4e2d4')+pa(f'M{X(0):.0f},{at(0,.955):.0f} L{X(1.9):.0f},{at(1.9,.955):.0f} L{X(1.9):.0f},{at(1.9,1):.0f} L{X(0):.0f},{at(0,1):.0f}Z','#a8764d','opacity=".7"')
    # 바닥 걸음 표시 테이프
    yy=lambda t:700+t*t*900+t*240
    for k in range(9): t=k/8; a=60+t*t*260+t*70; o+=rc(540-a,yy(t),2*a,4+t*13,'#5fae9a',3,'opacity=".85"')
    return o
def girlgown(**k): # 환자복
    s=girlfull(pack=0,pants=('#a9c6dc','#6f95b5'),**k)
    for a,b in((MC,'#a9cbe3'),(MD,'#6f95b5'),(MH,'#d3e6f3')): s=s.replace(a,b)
    return s
# ---------- 9컷 뒤: 위아래로 나란한 발걸음 (오른쪽으로 걸음) ----------
def floorH(): # 병원 바닥 옆모습. 바닥선 y=560
    o=lg('fh',((0,'#f7e3bd'),(1,'#edcd9c')))+rc(-700,-240,2600,900,'url(#fh)')+rc(-700,96,2600,40,'#8fb8a6')+rc(-700,96,2600,10,'#c4e2d4')+''.join(rc(x,136,16,40,'#8a8f86') for x in range(-680,1900,300))+rc(-700,372,2600,54,'#b98a5c')+lg('fi',((0,'#e7bd86'),(1,'#c8935e')))+rc(-700,420,2600,260,'url(#fi)')+rc(-700,420,2600,6,'#fff',0,'opacity=".4"')
    return o
def tapeH(): return ''.join(pa(f'M{x},430 h30 l-44,240 h-44Z','#5fae9a') for x in range(-500,1900,300))
def roadH(): # 횡단보도 옆모습. 바닥선 y=1130
    o=lg('rh',((0,'#9aa0a6'),(1,'#6b7079')))+rc(-700,640,2600,1500,'url(#rh)')+rc(-700,640,2600,210,'#cdb89a')+rc(-700,842,2600,26,'#f3e6cc')+rc(-700,868,2600,10,'#000',0,'opacity=".2"')+''.join(el(x*97%2500-650,900+x*53%900,8+x%16,3+x%4,'#000','opacity=".08"') for x in range(1,90))
    return o
def stripeH(): return ''.join(pa(f'M{x+150},900 h150 l-130,600 h-210Z','#fbf7ea') for x in range(-800,2000,300))
def sideleg(kind,far=0,brace=0): # 발뒤꿈치 쪽 바닥 (0,0), 오른쪽을 봄
    dk=(lambda c:mix(c,'#1c1410',.30)) if far else (lambda c:c)
    if kind=='dad':
        o=pa('M-76,-900 L-54,-62 Q0,-38 66,-66 L112,-900Z',dk('#75604f'))+ln('M24,-900 L12,-80',dk('#3e3028'),8,.45)+ln('M-44,-110 q50,26 96,-4',dk('#3e3028'),7,.5)
        o+=pa('M-64,-84 Q-84,-30 -78,0 H150 Q176,-6 168,-34 Q150,-62 92,-72 L66,-96 Q0,-60 -64,-84Z',dk('#3b2a20'))+pa('M-82,-8 H170 V8 H-82Z',dk('#17100c'))+ln('M34,-70 l26,22 M58,-76 l24,20',dk('#8d6d5b'),5,.8)+ln('M104,-54 q40,8 54,24',dk('#8d6d5b'),5,.5)
    else:
        o=pa('M-64,-900 L-44,-52 Q0,-32 54,-54 L94,-900Z',dk('#a9c6dc'))+ln('M20,-900 L8,-70',dk('#6f95b5'),7,.45)
        if brace: o+=rc(-60,-400,134,330,dk('#eef2f5'),20,f'stroke="{dk("#9fb0bd")}" stroke-width="5"')+''.join(rc(-66,y,146,24,dk('#6f86a5'),8) for y in(-370,-270,-166))
        o+=pa('M-52,-74 Q-70,-26 -64,0 H124 Q146,-6 138,-30 Q122,-54 76,-60 L54,-84 Q0,-54 -52,-74Z',dk('#ff9db8'))+pa('M-68,-12 H140 V6 H-68Z',dk('#ffffff'))+ln('M26,-60 l22,18 M48,-64 l20,18',dk('#ffffff'),6)+pa('M104,-34 Q142,-26 138,-10 H96Z',dk('#ffd3df'))
    return o
def sidecrutch(far=0): c=mix(CRC,'#1c1410',.3) if far else CRC; return ln('M-110,-900 L0,-10','#3f3563',30)+ln('M-110,-900 L0,-10',c,20)+ln('M-100,-860 L-6,-60','#d3c6f6',5,.6)+rc(-22,-24,44,34,'#3a3d48',10)
# ---------- 13컷 뒤: 누르지 않은 초시계 ----------
def handdown(): # 위에서 내려온 팔. 늘어뜨린 줄을 쥔 손 (560,520)
    c,s='#ecc09f','#bd8767'; o=ln('M690,-280 L610,140',DD,268)+ln('M690,-280 L610,140',DC,252)+ln('M540,-60 Q600,-30 640,-50 M736,-130 Q690,-90 660,-100',DD,9,.5)+ln('M500,176 L716,214','#d3e5f1',82)+ln('M496,210 L708,246','#9fbdd2',6,.7)
    o+=pa('M520,236 Q506,330 474,420 Q462,520 500,580 L640,600 Q700,520 690,420 Q684,330 692,256Z',c)
    o+=''.join(fingers([(646-i*6,440+i*36),(560-i*4,452+i*40),(520+i*4,490+i*36)],58-i*3,c,s) for i in range(4))+fingers([(520,400),(484,470),(520,548)],62,c,s)+pa('M500,536 q16,-20 38,-4 q4,26 -18,34 q-20,-8 -20,-30Z','#fbe3d3','opacity=".9"')
    return o
def cord(): return ln('M548,600 Q520,690 524,720 M566,604 Q566,690 556,720','#1d2027',13)+ln('M548,600 Q520,690 524,720 M566,604 Q566,690 556,720','#e2574a',7)
def tie3(x,y): return T(x,y,1,band(90,18,38)+ball(-36,26,50)+ball(38,26,50),2)
# ---------- 날짜 쪽지 ----------
def calpage(d): return rc(-96,-110,200,236,'#05070c',12,'opacity=".35" filter="url(#b10)"')+rc(-100,-116,200,236,'#fbfaf5',12)+pa('M-100,-62 V-104 Q-100,-116 -88,-116 H88 Q100,-116 100,-104 V-62Z','#c9574d')+tx(0,-74,40,'#fff','10월',KB)+tx(0,76,120,'#2b3240',str(d),KR)+''.join(f'<circle cx="{x}" cy="-116" r="9" fill="#2b3038"/>' for x in(-54,54))
def bignum(n): return G('<circle cx="540" cy="212" r="150" fill="#5a3416" opacity=".30"/>','b22')+tx(540,330,330,'#fff7dc',str(n),KR,x2='stroke="#7a4a1c" stroke-width="26" paint-order="stroke" stroke-linejoin="round"')
def petals(n=26,seed=3): r=random.Random(seed); return ''.join(f'<path transform="translate({r.randint(-60,1140)},{r.randint(-120,1900)}) rotate({r.randint(0,360)}) scale({r.uniform(.7,1.5):.2f})" d="M0,-14 Q16,-6 8,12 Q0,18 -8,12 Q-16,-6 0,-14Z" fill="#fbd3de" opacity="{r.uniform(.6,.95):.2f}"/>' for _ in range(n))
