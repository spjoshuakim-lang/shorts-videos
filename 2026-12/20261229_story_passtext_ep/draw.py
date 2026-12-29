import sys,random,math; sys.path.insert(0,'/home/claude/shorts-videos/tools/story')
from art import *
KR='font-family="Noto Sans CJK KR" font-weight="900"'; KB='font-family="Noto Sans CJK KR" font-weight="700"'; KM='font-family="Noto Sans CJK KR" font-weight="500"'; PEN='font-family="Gaegu" font-weight="700"'
BG='<rect x="-700" y="-240" width="2500" height="2500" fill="%s"/>'
G=lambda s,f='b10':f'<g filter="url(#{f})">{s}</g>'
def ln(d,c,w,o=1): return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/>'
def lg(i,st,v=1): return f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">'+''.join(f'<stop offset="{a}" stop-color="{c}"/>' for a,c in st)+'</linearGradient>'
def rg(i,st,cx=.5,cy=.5,r=.5): return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">'+''.join(f'<stop offset="{a}" stop-color="{c}" stop-opacity="{o}"/>' for a,c,o in st)+'</radialGradient>'
def rc(x,y,w,h,c,r=0,x2=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" {x2}/>'
def el(x,y,a,b,c,x2=''): return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{c}" {x2}/>'
def tx(x,y,s,c,t,f=KR,a='middle',x2=''): return f'<text x="{x}" y="{y}" {f} font-size="{s}" fill="{c}" text-anchor="{a}" {x2}>{t}</text>'
def hand(t,x,y,s,c='#3a3f4a',seed=1,j=1.0,gap=.86,sp=.42,o=1): # 서툰 연필 글씨: 글자마다 흔들림. j=서툰 정도
    r=random.Random(seed); out=''; X=x
    for ch in t:
        if ch==' ': X+=s*sp; continue
        out+=f'<text x="0" y="0" transform="translate({X+s*.4:.1f},{y+r.uniform(-.07,.07)*s*j:.1f}) rotate({r.uniform(-8,8)*j:.1f}) scale({1+r.uniform(-.10,.12)*j:.2f},{1+r.uniform(-.10,.12)*j:.2f})" {PEN} font-size="{s}" fill="{c}" text-anchor="middle" opacity="{o}">{ch}</text>'; X+=s*gap
    return out
# ---------- 준호 (서른 안팎, 앞머리·둥근 안경·청록 후드) ----------
TC,TD,TL='#3f7f82','#235055','#86bdbb'
S_SK,S_SS='#efc4a5','#c68f70'
def sonhair_back(): return '<path d="M-126,34 C-152,-60 -150,-168 -84,-214 C-30,-248 56,-244 100,-206 C150,-160 152,-60 126,34 C120,46 -120,46 -126,34Z" fill="#231d22"/>'
def sonhair():
    o='<path d="M-128,22 C-150,-108 -112,-206 2,-212 C112,-212 152,-112 128,22 C124,-10 118,-36 108,-58 C98,-50 88,-46 76,-44 C84,-58 86,-70 86,-82 C66,-60 40,-48 14,-46 C26,-60 32,-74 32,-90 C8,-64 -24,-50 -58,-46 C-46,-60 -42,-72 -42,-86 C-64,-66 -86,-54 -106,-52 C-116,-34 -124,-8 -128,22Z" fill="#2b2429"/>'
    o+=''.join(ln(d,'#544752',5,.75) for d in('M-6,-206 Q-70,-170 -90,-86','M8,-206 Q-26,-150 -40,-104','M18,-206 Q40,-150 30,-104','M36,-202 Q88,-160 86,-98','M60,-194 Q122,-140 116,-60','M-30,-200 Q-110,-160 -118,-60'))
    o+='<path d="M-74,-160 Q0,-202 78,-158" fill="none" stroke="#8a7b88" stroke-width="12" opacity=".38" filter="url(#b4)"/>'
    return o+ln('M-14,-208 Q-22,-238 -44,-246 M6,-210 Q14,-236 34,-240','#2b2429',8)
def sonhead(eo=.9,look=(0,0),mouth='flat',turn=0,brow=0,uid='s',wet=0,tear=0,glow=0,gl='#eaf4ff'):
    t=turn; o=sonhair_back()
    o+='<path d="M-48,118 h96 v124 q-48,42 -96,0Z" fill="#d49d7d"/><path d="M-48,160 q48,54 96,0 v28 q-48,46 -96,0Z" fill="#a4694f" opacity=".5" filter="url(#b4)"/>'
    face='M-114,-50 C-121,42 -110,102 -70,148 C-42,176 -20,187 0,187 C20,187 42,176 70,148 C110,102 121,42 114,-50 C114,-184 -114,-184 -114,-50Z'
    o+=f'<ellipse cx="-115" cy="12" rx="17" ry="30" fill="#d59d7e"/><ellipse cx="115" cy="12" rx="17" ry="30" fill="#efc2a3"/><path d="M-119,-4 q-8,16 2,32 M119,-4 q8,16 -2,32" stroke="#b77d60" stroke-width="4" fill="none"/>'
    o+=lg('sk'+uid,((0,'#dba786'),(.5,'#efc3a4'),(1,'#f5d0b4')),0)+f'<path d="{face}" fill="url(#sk{uid})"/><clipPath id="f{uid}"><path d="{face}"/></clipPath><g clip-path="url(#f{uid})"><path d="M-130,-180 H-62 C-86,-40 -72,80 -32,196 H-130Z" fill="#a9694e" opacity=".24" filter="url(#b10)"/><path d="M-124,-140 H124 V-34 Q0,-62 -124,-34Z" fill="#8c5540" opacity=".28" filter="url(#b10)"/><path d="M-70,120 Q0,216 74,116 V200 H-70Z" fill="#7b5a50" opacity=".16" filter="url(#b10)"/><ellipse cx="{-60+t}" cy="70" rx="28" ry="17" fill="#e88b76" opacity=".32" filter="url(#b10)"/><ellipse cx="{62+t}" cy="70" rx="28" ry="17" fill="#e88b76" opacity=".32" filter="url(#b10)"/></g>'
    b=brow
    o+=f'<g fill="none" stroke="#2b2326" stroke-width="12" stroke-linecap="round"><path d="M{-80+t},{-34-b*.3:.1f} Q{-56+t},{-48} {-27+t},{-39+b}"/><path d="M{27+t},{-39+b} Q{56+t},{-48} {80+t},{-34-b*.3:.1f}"/></g>'
    if b>6: o+=ln(f'M{-9+t},-34 l3,16 M{10+t},-34 l-3,16','#b0755a',4,.8)
    if b<-6: o+=ln(f'M{-22+t},-74 Q{t},-82 {24+t},-74','#b0755a',4,.6)
    for s in(-1,1):
        cx=s*52+t; o+=eye(cx,10,50,eo,look,lid='#20171a',iris='#2f1d18',lash=6,uid=uid,wet=wet)
        if eo>.3: o+=f'<path d="M{cx-24},{-8-8*eo} Q{cx},{-19-9*eo} {cx+25},{-7-8*eo}" fill="none" stroke="#b47a60" stroke-width="3"/>'
        o+=ln(f'M{cx-18},34 Q{cx},42 {cx+20},33','#b47a60',3,.55)
    o+=f'<path d="M{-10+t*1.3},76 Q{t*1.3},87 {13+t*1.3},75" fill="none" stroke="#b77860" stroke-width="5" stroke-linecap="round"/><path d="M{2+t*1.4},22 V60" stroke="#fff0e2" stroke-width="8" stroke-linecap="round" opacity=".45"/>'
    m='#9a5348'
    if mouth=='smile': o+=ln(f'M{-32+t},114 Q{t},138 {34+t},113',m,7)+ln(f'M{-40+t},108 q4,8 9,8 M{42+t},107 q-4,8 -9,8','#b77860',4,.8)
    elif mouth=='grin': o+=f'<path d="M{-36+t},108 Q{t},118 {38+t},107 Q{30+t},148 {t},149 Q{-28+t},148 {-36+t},108Z" fill="#7c2f30"/><path d="M{-28+t},112 Q{t},121 {30+t},111 Q{t},130 {-28+t},112Z" fill="#fff"/>'
    elif mouth=='talk': o+=f'<path d="M{-22+t},116 Q{t},108 {24+t},116 Q{t},142 {-22+t},116Z" fill="#6e2c2b"/>'
    elif mouth=='shout': o+=f'<path d="M{-32+t},106 Q{t},94 {34+t},106 Q{32+t},156 {t},158 Q{-30+t},156 {-32+t},106Z" fill="#5f2425"/><path d="M{-25+t},108 Q{t},99 {27+t},108 L{24+t},117 Q{t},110 {-22+t},117Z" fill="#fff"/><path d="M{-18+t},148 Q{t},132 {20+t},148 Q{t},158 {-18+t},148Z" fill="#c4605a"/>'
    elif mouth=='sad': o+=ln(f'M{-25+t},128 Q{t},112 {27+t},128',m,7)+ln(f'M{-12+t},142 q12,5 24,0','#b77860',3.5,.6)
    else: o+=ln(f'M{-23+t},121 Q{t},116 {25+t},122',m,7)
    if tear:
        for q in(-1,1): X=q*56+t+q*4; Y=62+34*tear; o+=ln(f'M{X:.0f},34 Q{X+q*5:.0f},{(34+Y)/2:.0f} {X+q*2:.0f},{Y:.0f}','#f4fbff',6,.62)+f'<path d="M{X+q*2:.0f},{Y-6:.0f} q-8,12 -8,18 a8,8 0 0 0 16,0 q0,-6 -8,-18Z" fill="#eef9ff" opacity=".92" stroke="#a9cfe0" stroke-width="1.5"/>'
    # 안경
    o+=''.join(f'<rect x="{s*52+t-45}" y="-32" width="90" height="82" rx="38" fill="{gl}" fill-opacity="{.10+.25*glow:.2f}" stroke="#2e3038" stroke-width="6"/><path d="M{s*52+t-26},-14 L{s*52+t-10},-26 M{s*52+t-32},2 L{s*52+t+2},-26" stroke="#fff" stroke-width="6" stroke-linecap="round" opacity="{.35+.35*glow:.2f}"/>' for s in(-1,1))
    o+=f'<path d="M{-8+t},0 q8,-9 16,0 M{-97+t},-2 L-118,-6 M{97+t},-2 L118,-6" stroke="#2e3038" stroke-width="6" fill="none"/>'
    return o+sonhair()
def hoodie(h=1500,w=286,i='hd'): # 청록 후드 (몸)
    p=f'M-84,190 C-150,214 -{w-66},236 -{w-26},326 C-{w},420 -{w+8},620 -{w+10},{h} H{w+10} C{w+8},620 {w},420 {w-26},326 C{w-66},236 150,214 84,190 Q0,270 -84,190Z'
    o=lg('g'+i,((0,TD),(.32,TC),(.8,'#4b8f90'),(1,TC)),0)+f'<path d="{p}" fill="url(#g{i})"/><clipPath id="{i}"><path d="{p}"/></clipPath><g clip-path="url(#{i})"><path d="M-{w+20},220 H-{w-100} Q-{w-56},520 -{w-84},{h} H-{w+20}Z" fill="#0b2a30" opacity=".35" filter="url(#b10)"/>'
    o+=ln(f'M-{w-72},360 q-14,300 -6,{h} M{w-72},360 q14,300 6,{h}',TD,8,.65)+f'<path d="M-150,700 Q0,672 150,700 L196,1010 H-196Z" fill="{TD}" opacity=".35"/>'+ln('M-150,700 Q0,672 150,700 M-150,700 L-196,1010 M150,700 L196,1010',TD,7,.7)+ln('M-60,470 q30,16 90,4 M-160,560 q40,20 80,12 M90,590 q50,8 80,-10',TD,6,.4)+'</g>'
    o+=f'<path d="M-132,158 C-172,192 -166,262 -120,292 Q-54,330 0,332 Q54,330 120,292 C166,262 172,192 132,158 C120,214 58,254 0,262 C-58,254 -120,214 -132,158Z" fill="{TC}"/><path d="M-132,160 C-120,214 -58,254 0,262 C58,254 120,214 132,160" fill="none" stroke="{TD}" stroke-width="8" opacity=".75"/><path d="M-148,232 Q-70,310 0,312 Q70,310 148,232" fill="none" stroke="{TL}" stroke-width="6" opacity=".5"/>'
    o+='<path d="M-62,196 Q0,250 62,196 L52,226 Q0,268 -52,226Z" fill="#f4f1ea"/>'
    return o+ln('M-46,268 Q-54,340 -48,412','#f1eee6',9)+ln('M46,268 Q56,330 50,392','#f1eee6',9)+'<circle cx="-48" cy="418" r="8" fill="#c9c4b8"/><circle cx="50" cy="398" r="8" fill="#c9c4b8"/>'
def son(h=1500,i='hd',**k): return hoodie(h,i=i+k.get('uid',''))+sonhead(**k)
# ---------- 아버지 (일흔한 살, 희끗한 짧은 머리·볕에 탄 얼굴·붉은 체크 셔츠·카키 조끼) ----------
VC,VD,VL='#8a8050','#575030','#c3b983'
def chk(i='chk',a='#efe4cd',b='#b9503d',s=1): return f'<pattern id="{i}" width="{46*s}" height="{46*s}" patternUnits="userSpaceOnUse"><rect width="{46*s}" height="{46*s}" fill="{a}"/><rect width="{15*s}" height="{46*s}" fill="{b}" opacity=".62"/><rect width="{46*s}" height="{15*s}" fill="{b}" opacity=".62"/><rect x="{28*s}" width="{4*s}" height="{46*s}" fill="#5b6b7d" opacity=".55"/><rect y="{28*s}" width="{46*s}" height="{4*s}" fill="#5b6b7d" opacity=".55"/></pattern>'
def pencil(x,y,r,s=1): return T(x,y,s,'<path d="M-70,-9 H52 L78,0 L52,9 H-70Z" fill="#e8b23a"/><path d="M-70,-9 H52 V-3 H-70Z" fill="#f7d473"/><path d="M52,-9 L78,0 L52,9Z" fill="#ecd3ae"/><path d="M69,-3 L78,0 L69,3Z" fill="#2d2a2c"/><rect x="-82" y="-9" width="14" height="18" fill="#b9bfc6"/><rect x="-98" y="-9" width="18" height="18" rx="5" fill="#e07d72"/>',r)
def dadhead(ear=1,spec=0,**k): # ear=귀에 꽂은 몽당연필, spec=돋보기
    t=k.get('turn',0); s=man_head(**k)
    for a,b in(('url(#hairB)','#8c8884'),('stroke="#c9c7cb" stroke-width="2.6"','stroke="#f0ede8" stroke-width="3.4"'),('stroke="#bdbabd"','stroke="#e6e2dd"'),('stroke="#2c2728" stroke-width="13"','stroke="#6d6763" stroke-width="13"'),('stroke="#a9a5a5"','stroke="#d8d3cd"')): s=s.replace(a,b)
    s+=ln(f'M{-96+t},44 q-8,16 0,34 M{98+t},44 q8,16 0,34','#9a664b',3.5,.6)+ln(f'M{-30+t},100 M{-48+t},-106 q48,-10 98,0','#9b6a50',3.5,.55)
    if ear: e_=1 if ear>0 else -1; s=T(e_*150,-66,1,pencil(0,0,-90+16*e_,1.05))+s+f'<path d="M{e_*121},-22 Q{e_*140},-32 {e_*149},-4" stroke="#a9765a" stroke-width="8" fill="none" stroke-linecap="round"/>'
    if spec: s+=''.join(f'<rect x="{q*56+t-42}" y="8" width="84" height="56" rx="24" fill="#fff" fill-opacity=".16" stroke="#5a4636" stroke-width="6"/>'+ln(f'M{q*56+t-22},30 L{q*56+t-6},17','#fff',6,.6) for q in(-1,1))+ln(f'M{-15+t},30 q15,-10 30,0 M{-98+t},28 L-128,6 M{98+t},28 L128,6','#5a4636',6)
    return s
def vest(h=1500,w=300,i='vs',tw=0):
    p=f'M-90,190 C-160,216 -{w-62},238 -{w-22},330 C-{w},420 -{w+10},620 -{w+12},{h} H{w+12} C{w+10},620 {w},420 {w-22},330 C{w-62},238 160,216 90,190 Q0,262 -90,190Z'
    o=chk('ck'+i)+f'<path d="{p}" fill="url(#ck{i})"/><clipPath id="{i}"><path d="{p}"/></clipPath><g clip-path="url(#{i})"><path d="M-{w+20},220 H-{w-80} Q-{w-40},520 -{w-60},{h} H-{w+20}Z" fill="#43241c" opacity=".28" filter="url(#b10)"/>'
    v=f'M-104,196 Q-206,228 -216,300 Q-196,470 -206,{h} H-14 V420 Q-70,320 -104,196Z M104,196 Q206,228 216,300 Q196,470 206,{h} H14 V420 Q70,320 104,196Z'
    o+=lg('v'+i,((0,VD),(.3,VC),(.75,'#9a9060'),(1,VC)),0)+f'<path d="{v}" fill="url(#v{i})"/>'+ln(f'M-216,300 Q-196,470 -206,{h} M216,300 Q196,470 206,{h}',VD,8,.8)+ln('M-104,196 Q-70,320 -14,420 V1500 M104,196 Q70,320 14,420 V1500',VD,7,.8)+ln('M-116,210 Q-84,330 -30,428 V1500 M116,210 Q84,330 30,428 V1500',VL,3,.6)
    for q in(-1,1): o+=f'<path d="M{q*52},520 H{q*178} V650 Q{q*115},664 {q*52},650Z" fill="{VC}" stroke="{VD}" stroke-width="6"/><path d="M{q*46},512 H{q*184} V552 Q{q*115},566 {q*46},552Z" fill="{VL}" opacity=".5" stroke="{VD}" stroke-width="5"/><circle cx="{q*115}" cy="546" r="7" fill="{VD}"/>'
    o+=''.join(f'<circle cx="0" cy="{y}" r="8" fill="#f7f3e8" stroke="#9c8f78" stroke-width="3"/>' for y in(330,450,570,690))+'</g>'
    o+='<path d="M-96,170 L-10,268 L-62,318 L-122,206Z M96,170 L10,268 L62,318 L122,206Z" fill="url(#ck'+i+')" stroke="#8d4a3a" stroke-width="4"/>'
    if tw: o+='<path d="M-118,176 Q-150,300 -132,470 L-60,474 Q-66,330 -34,250Z M118,176 Q152,300 136,440 L62,446 Q66,330 34,250Z" fill="#eef1ee"/><path d="M-118,176 Q-60,262 0,268 Q60,262 118,176 L132,214 Q60,306 0,308 Q-60,306 -132,214Z" fill="#fbfcfa"/>'+ln('M-134,428 L-60,432 M137,398 L64,404','#6f9ec4',9)+ln('M-134,446 L-60,450 M136,416 L63,422','#6f9ec4',4)
    return o
def dad(h=1500,i='vs',tw=0,**k): return vest(h,i=i+k.get('uid',''),tw=tw)+dadhead(**k)

# ---------- 소품 ----------
def callarm(sleeve,dark,c=S_SK,s=S_SS): # 화면 오른쪽 귀에 전화기 (귀 130,12)
    o=f'<path d="M214,664 Q334,640 330,430 L262,150 Q206,128 160,170 L186,420 Q190,520 160,590 Q160,654 214,664Z" fill="{sleeve}"/><path d="M186,420 Q190,520 160,590 Q160,654 214,664 M330,430 Q300,400 262,396 M320,330 Q280,306 236,318" stroke="{dark}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M262,150 Q206,128 160,170 L166,206 Q212,168 270,188Z" fill="{dark}"/>'
    o+=f'<path d="M168,160 L160,80 Q196,40 236,70 L256,148 Q210,132 168,160Z" fill="{c}"/><rect x="112" y="-70" width="42" height="196" rx="14" fill="#191c23" stroke="#3a404c" stroke-width="4" transform="rotate(-7 133 28)"/>'
    for i in range(4): o+=fingers([(214,-6+i*31),(176,-14+i*31),(136,-6+i*31)],31,c,s)
    return o
def bubble(x,y,w,h,c,t,s,tc='#1c2430',mine=0,sub='',f=KB): # x=왼쪽 위
    tail=f'M{x+w-26},{y+4} Q{x+w+10},{y+2} {x+w+22},{y-6} Q{x+w+16},{y+26} {x+w-6},{y+40}Z' if mine else f'M{x+26},{y+4} Q{x-10},{y+2} {x-22},{y-6} Q{x-16},{y+26} {x+6},{y+40}Z'
    o=f'<rect x="{x}" y="{y+5}" width="{w}" height="{h}" rx="30" fill="#0b1420" opacity=".14"/><path d="{tail}" fill="{c}"/>'+rc(x,y,w,h,c,30)+tx(x+w/2,y+h/2+s*.36,s,tc,t,f)
    if sub: o+=tx(x-16,y+h-8,24,'#8492a0',sub,KM,'end') if mine else tx(x+w+16,y+h-8,24,'#8492a0',sub,KM,'start')
    return o
MB='#9fd8cf'   # 내 말풍선
def chathead(w,y0,h=104): return rc(-w/2,y0,w,h,'#f7f9fb')+f'<path d="M{-w/2},{y0+h} h{w}" stroke="#cfd8df" stroke-width="3"/>'+ln(f'M{-w/2+46},{y0+h/2-16} l-16,16 l16,16','#41505e',6)+tx(0,y0+h/2+16,44,'#1f2933','아버지',KR)
def pill(x,y,t): w=max(156,44+len(t)*16+(40 if len(t)>6 else 0)); return rc(x-w/2,y-27,w,44,'#9fb0be',22,'opacity=".85"')+tx(x,y+5,26,'#fff',t,KB)
def phone1(msg,s=60,old='내일 발표예요',w=418): # 원점 = 전화기 가운데, 500x900
    o='<rect x="-250" y="-450" width="500" height="900" rx="62" fill="#02050b" opacity=".5" filter="url(#b22)" transform="translate(14,26)"/><rect x="-250" y="-450" width="500" height="900" rx="62" fill="#10131a" stroke="#4b5362" stroke-width="6"/>'
    o+='<clipPath id="ps"><rect x="-232" y="-432" width="464" height="864" rx="46"/></clipPath><g clip-path="url(#ps)">'+rc(-232,-432,464,864,'#e6ecf1')+chathead(464,-432,126)
    o+=pill(0,-262,'어제')+bubble(-46,-216,256,70,MB,old,34,mine=1,sub='읽음')+pill(0,-92,'오늘')
    return o+'</g>'
def phonemsg(msg,s=60,w=418,tm='오전 10:02'): return bubble(-206,-44,w,122,'#ffffff',msg,s,f=KR)+tx(-190,116,26,'#7f8c99',tm,KM,'start')
def phone1b(): return '<clipPath id="pt"><rect x="-232" y="-432" width="464" height="864" rx="46"/></clipPath><g clip-path="url(#pt)">'+rc(-232,336,464,100,'#f7f9fb')+rc(-206,352,330,56,'#e3e9ee',28)+tx(-176,390,27,'#9aa7b3','메시지',KM,'start')+'<circle cx="176" cy="380" r="28" fill="#3f7f82"/><path d="M164,380 h22 m-10,-10 l10,10 l-10,10" stroke="#fff" stroke-width="5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g><circle cx="0" cy="-410" r="8" fill="#05070b"/><path d="M-150,-432 L-232,-120 V-432Z" fill="#fff" opacity=".10"/>'
def holdL(c=S_SK,s=S_SS,dad=0): # 왼손: 전화기 뒤 손바닥 + 소매 (원점 = 전화기 가운데)
    o=f'<path d="M-250,380 Q-318,330 -290,240 L240,180 Q310,300 262,410 Q226,470 190,520 L170,760 H-190 L-196,560 Q-236,420 -250,330Z" fill="{c}"/><path d="M-196,560 Q-120,520 -60,456 M150,600 Q176,520 210,470" stroke="{s}" stroke-width="7" fill="none" opacity=".6" stroke-linecap="round"/><path d="M-250,330 Q-200,480 -196,560 L-190,760 H-120 Q-150,560 -200,400Z" fill="{s}" opacity=".45" filter="url(#b10)"/>'
    if dad: return o+chk('ckp')+'<path d="M-232,690 Q0,640 216,690 L330,1500 H-330Z" fill="url(#ckp)"/><path d="M-232,690 L-330,1500 H-180 Q-150,900 -160,676Z" fill="#43241c" opacity=".3" filter="url(#b10)"/><path d="M-232,690 Q0,640 216,690 L224,770 Q0,716 -240,770Z" fill="#c9604c"/>'
    o+=lg('sl',((0,TD),(.35,TC),(1,'#4b8f90')),0)+'<path d="M-232,690 Q0,640 216,690 L330,1500 H-330Z" fill="url(#sl)"/>'+f'<path d="M-232,690 Q0,640 216,690 L224,770 Q0,716 -240,770Z" fill="{TD}"/>'+''.join(ln(f'M{x},{676-(1-abs(x)/220)*24:.0f} l3,72',TC,6,.7) for x in range(-200,210,26))+ln('M-120,900 Q-40,960 60,930 M-200,1040 Q-60,1110 120,1060',TD,8,.5)
    return o
def holdF(c=S_SK,s=S_SS): # 왼손: 앞으로 나온 손가락과 엄지
    o=''
    for i,(y,L_) in enumerate(((128,64),(206,74),(284,70),(356,54))): o+=fingers([(286,y+10),(270,y),(262-L_,y-6)],62,c,s)+f'<path d="M{262-L_-22},{y-18} q-14,12 0,26 q10,2 14,-12 q-2,-14 -14,-14Z" fill="#fbe3d3" opacity=".9"/>'
    return o+f'<g transform="translate(4,116)"><path d="M-300,330 Q-326,190 -262,110 Q-226,50 -196,20 Q-150,-14 -132,28 Q-128,70 -170,130 Q-196,190 -188,290 Q-240,360 -300,330Z" fill="{s}"/><path d="M-296,326 Q-320,192 -258,114 Q-222,56 -192,26 Q-152,-4 -138,30 Q-136,68 -176,128 Q-202,188 -194,286 Q-240,350 -296,326Z" fill="{c}"/><path d="M-186,34 Q-158,8 -146,34 Q-146,58 -172,84 Q-196,74 -186,34Z" fill="#fbe3d3" opacity=".9"/>'+ln('M-232,150 q14,10 32,8',s,4,.7)+'</g>'
def book(x,y,w,h,c,d,t=''): return rc(x,y,w,h,c,6)+rc(x,y+h-10,w,10,d,4,'opacity=".6"')+rc(x+18,y+8,12,h-16,'#fff',0,'opacity=".35"')+rc(x+w-60,y+8,34,h-16,'#fff',0,'opacity=".25"')+(tx(x+w/2,y+h/2+12,34,'#fff',t,KR,x2='opacity=".85"') if t else '')
def note(x,y,w,h,c,lines,r=0,s=50,tc='#3a3f4a',seed=2,j=.5):
    return f'<g transform="translate({x},{y}) rotate({r})"><rect x="6" y="10" width="{w}" height="{h}" fill="#050a12" opacity=".35" filter="url(#b4)"/><path d="M0,0 H{w} V{h-26} Q{w-8},{h-6} {w-34},{h} H0Z" fill="{c}"/><path d="M{w},{h-26} Q{w-8},{h-6} {w-34},{h} L{w-30},{h-24}Z" fill="#000" opacity=".16"/>'+''.join(hand(t,16,56+i*s*1.12,s,tc,seed+i,j) for i,t in enumerate(lines))+'</g>'
# ---------- 1·14컷: 책상 위 모니터 ----------
def deskscene(ok):
    w=ok; wall=('#e7c79a','#c99b6a') if w else ('#3b4c60','#22303f'); dk=('#b77b47','#8a5630') if w else ('#4a5663','#2a333e')
    o=lg('dw',((0,wall[0]),(1,wall[1])))+BG%'url(#dw)'
    if w: o+='<path d="M-620,-140 L520,-140 L1000,900 L-620,900Z" fill="#fff0c8" opacity=".35" filter="url(#b22)"/>'
    o+=G(rc(-560,120,420,46,'#7a5b40' if w else '#2b3846',4)+''.join(rc(-540+i*50,120-h,42,h,c,4) for i,(h,c) in enumerate(((170,'#6d86a0'),(190,'#8b5c56'),(160,'#a8894e'),(186,'#567566'),(176,'#6f6486'),(150,'#93695a'),(182,'#51707c'))))+rc(1240,100,400,46,'#7a5b40' if w else '#2b3846',4)+''.join(rc(1260+i*50,100-h,42,h,c,4) for i,(h,c) in enumerate(((180,'#8b5c56'),(160,'#6d86a0'),(190,'#567566'),(170,'#a8894e'),(150,'#6f6486')))),'b4')
    # 모니터
    o+='<rect x="6" y="36" width="1068" height="700" rx="30" fill="#04080e" opacity=".5" filter="url(#b22)" transform="translate(6,20)"/>'+rc(6,36,1068,700,'#171b22',28)+rc(470,730,140,120,'#20262e')+el(540,860,210,26,'#2a313a')
    o+='<clipPath id="mn"><rect x="34" y="64" width="1012" height="640" rx="10"/></clipPath><g clip-path="url(#mn)">'+lg('mp',((0,'#fdfefe'),(1,'#eef4ee' if w else '#dbe5ee')))+rc(34,64,1012,640,'url(#mp)')+rc(34,64,1012,54,'#5c86a8' if not w else '#5f9a86')+''.join(f'<circle cx="{66+i*30}" cy="91" r="9" fill="#fff" opacity=".7"/>' for i in range(3))
    o+=tx(540,160,33,'#55626f','수험번호 0417 · 박준호',KB)
    o+=(tx(540,342,176,'#2c7a58','합격',KR,x2='letter-spacing="24"') if ok else tx(540,340,172,'#b5393b','불합격',KR,x2='letter-spacing="6"'))
    for x,q in((70,190),(820,190)):
        for i in range(6): o+=rc(x,420+i*40,q-(i%3)*34,14,'#b9c6d1',7,'opacity=".8"')
    if ok: 
        r=random.Random(4)
        for i in range(34): x,y=r.choice((r.randint(60,300),r.randint(780,1020))),r.randint(140,400); o+=f'<rect x="{x}" y="{y}" width="{r.randint(12,20)}" height="{r.randint(7,11)}" rx="3" fill="{r.choice(["#f2b84b","#ef7f6b","#6bb7a6","#7aa6d8"])}" transform="rotate({r.randint(0,180)} {x} {y})" opacity=".85"/>'
    o+='<path d="M34,704 L420,64 H640 L250,704Z" fill="#fff" opacity=".16"/></g>'
    # 책상
    o+=lg('dt',((0,dk[0]),(1,dk[1])))+'<path d="M-700,872 H1800 V2300 H-700Z" fill="url(#dt)"/>'+f'<path d="M-700,872 H1800 V884 H-700Z" fill="#fff" opacity="{.35 if w else .16}"/>'+''.join(ln(f'M-700,{y} Q540,{y+16} 1800,{y-6}','#000',4,.10) for y in range(960,2060,120))
    o+=el(120,1010,210,22,'#000','opacity=".35" filter="url(#b10)"')
    if not ok: o+=book(-90,936,330,64,'#4d6f86','#23384a')+book(-70,868,300,66,'#8a5a50','#4c2e29')+book(-96,806,316,60,'#8b7a48','#4a4022')+book(-60,744,280,60,'#56705f','#2b3b31')
    else: o+=T(110,1000,1.0,'<path d="M-62,-110 H62 L48,0 H-48Z" fill="#d98b5f"/><path d="M-70,-128 H70 V-104 H-70Z" fill="#eaa57b"/>'+''.join(ln(f'M0,-124 Q{x*.4:.0f},{-180} {x},{y}','#5f8a55',9) for x,y in((-86,-210),(-40,-260),(10,-286),(58,-250),(96,-200)))+''.join(f'<path d="M{x},{y} q-34,-10 -30,-50 q36,4 30,50Z M{x},{y} q34,-10 30,-50 q-36,4 -30,50Z" fill="#7fb06c"/>' for x,y in((-86,-200),(-40,-250),(10,-276),(58,-240),(96,-190))))
    o+=T(962,980,1.0,el(0,8,110,18,'#000','opacity=".35" filter="url(#b10)"')+'<path d="M58,-96 q58,-6 54,44 q-4,40 -58,36" fill="none" stroke="'+('#f4efe4' if w else '#b9c6d2')+'" stroke-width="18"/>'+rc(-70,-132,136,136,'#f4efe4' if w else '#b9c6d2',16)+el(-2,-130,68,16,'#dfe6ea' if w else '#93a2b0')+el(-2,-128,56,11,'#6b4630'))
    if ok: o+=note(860,560,236,214,'#ffe48a',['네 번째에','붙은 거야'],5,50,'#4a4038',5,1.3)
    else: o+=note(846,566,206,176,'#f3df86',['이번엔','꼭!'],5,56,'#3c4658',5,.5)
    return o
PX,PY,PR,PS=540,836,-4,.98   # 전화기 놓는 자리
def T2(x,y,s,b,r=0): return T(x,y,s,b,r)

# ---------- 2·5컷: 고시원 방 ----------
def studyroom(win=1): # 비 오는 아침, 좁은 방. 창문 x640-1010 y60-620
    o=lg('sw',((0,'#4a5c70'),(1,'#2c3a4b')))+BG%'url(#sw)'
    o+=rc(-620,250,1100,30,'#6a5a52',4)+rc(-620,610,1100,30,'#6a5a52',4)+rc(-620,250,1100,8,'#8d7a6e')+rc(-620,610,1100,8,'#8d7a6e')
    r=random.Random(7)
    for y0 in(250,610):
        x=-610
        while x<440:
            w,h=r.randint(38,62),r.randint(180,250); o+=rc(x,y0-h,w-5,h,r.choice(['#5f7f95','#8a5b52','#9a8650','#58735f','#6c6180','#7d8b97','#a3705a','#456273']),4)+rc(x+6,y0-h+26,w-17,18,'#fff',0,'opacity=".3"')+rc(x+6,y0-h+h-50,w-17,10,'#fff',0,'opacity=".22"'); x+=w
    for x,y,c,a in((60,700,'#d9cb84',-4),(196,690,'#cdd7df',3),(330,712,'#d3a79a',-3),(110,850,'#b9cfc6',4),(262,846,'#d9cb84',-2)): o+=f'<g transform="translate({x},{y}) rotate({a})">{rc(0,0,108,110,c)}'+''.join(rc(12,24+i*22,84-(i%2)*24,7,'#56616d',3,'opacity=".6"') for i in range(4))+'</g>'
    if win:
        o+=rc(604,24,452,640,'#1e2834')+rc(626,46,408,596,'#8fa6ba')+lg('sg',((0,'#93a9bc'),(1,'#667c92')))+rc(626,46,408,596,'url(#sg)')
        o+=G(rc(640,330,120,320,'#4e6277')+rc(780,240,100,410,'#566b81')+rc(900,370,140,280,'#4a5d72')+''.join(rc(x,y,16,22,'#c9b98a',0,'opacity=".7"') for x,y in((670,380),(712,440),(806,300),(806,400),(846,350),(930,430),(980,490))),'b4')
        o+=rc(820,46,18,596,'#1e2834')+rc(626,320,408,14,'#1e2834')+rc(590,660,480,30,'#3b4a5a')
    return o
def glowup(y=1500,c='#cfe4ff',o1=.5): return rg('gu',((0,c,o1),(1,c,0)))+f'<ellipse cx="540" cy="{y}" rx="760" ry="760" fill="url(#gu)"/>'
# ---------- 3컷: 답장 없는 대화창 ----------
MSG=[('2021년 3월 2일','아버지, 저 잘 도착했어요'),('2021년 5월 8일','식사는 하셨어요?'),('2022년 9월 20일','생신 축하드려요'),('2022년 12월 4일','추워요. 보일러 꼭 트세요'),('2023년 3월 11일','저 이번엔 붙을 것 같아요'),('2024년 7월 2일','더운데 밭일 쉬엄쉬엄 하세요'),('어제','내일 발표예요')]
def msgs(): 
    o=rc(150,-140,780,2200,'#e3eaf0'); y=330
    for d_,m in MSG:
        w=len(m)*41-m.count(' ')*22+56; o+=pill(540,y,d_)+bubble(880-w,y+50,w,96,MB,m,44,mine=1,sub='읽음'); y+=222
    return o
def bigframe(): # 가운데가 뚫린 큰 전화기 (화면 x170-910, y110-1250)
    hole='M218,110 H862 Q910,110 910,158 V1202 Q910,1250 862,1250 H218 Q170,1250 170,1202 V158 Q170,110 218,110Z'
    o=lg('bd',((0,'#3a4a5c'),(1,'#1f2a37')))+f'<path d="M-700,-240 H1800 V2300 H-700Z {hole}" fill="url(#bd)" fill-rule="evenodd"/>'+''.join(ln(f'M-700,{y} H1800','#0d141c',4,.18) for y in(1330,1470,1610,1750,1890))
    o+=f'<path d="M206,82 H874 Q938,82 938,146 V1214 Q938,1278 874,1278 H206 Q142,1278 142,1214 V146 Q142,82 206,82Z {hole}" fill="#10131a" fill-rule="evenodd" stroke="#4b5362" stroke-width="5"/>'
    return o+'<clipPath id="bh"><path d="'+hole+'"/></clipPath><g clip-path="url(#bh)">'+rc(170,110,740,142,'#f7f9fb')+ln('M170,252 H910','#cfd8df',3)+ln('M236,170 l-20,20 l20,20','#41505e',7)+tx(540,208,52,'#1f2933','아버지')+'<path d="M170,110 H640 L250,1250 H170Z" fill="#fff" opacity=".07"/></g><circle cx="540" cy="134" r="9" fill="#05070b"/>'
# ---------- 4·13컷: 고향 식당 ----------
RC=dict(w=('#9aa6ad','#75828b'),pn=('#6a6058','#4b443f'),line='#3c3835',board='#3f4f49',tb=('#8b7a69','#5b4e44'),hi='#c9c2b6',win=('#6f8396','#a5b5c2'),lamp=.0,cup='#cfd8dd')
RW=dict(w=('#f3d6a2','#d7a468'),pn=('#a96b3c','#79451f'),line='#5f3517',board='#3d5a48',tb=('#d59a5b','#9c6230'),hi='#ffe2ac',win=('#4a4a78','#e59a6a'),lamp=1,cup='#f6f1e4')
MENU=[('된장찌개','8,000'),('김치찌개','8,000'),('제육볶음','9,000'),('잔치국수','6,000')]
def resto(P):
    o=lg('rw',((0,P['w'][0]),(1,P['w'][1])))+BG%'url(#rw)'
    o+=lg('rp',((0,P['pn'][0]),(1,P['pn'][1])))+'<path d="M-700,700 H1800 V1300 H-700Z" fill="url(#rp)"/>'+''.join(ln(f'M{x},712 V1300',P['line'],5,.5) for x in range(-660,1800,74))+rc(-700,690,2500,22,P['line'],0,'opacity=".75"')
    for x0 in(-560,40,): # 왼쪽 창
        if x0==40: o+=rc(x0-24,150,262,420,P['line'])+lg('rq',((0,P['win'][0]),(1,P['win'][1])))+rc(x0-6,168,226,384,'url(#rq)')+G(f'<path d="M{x0-6},552 V430 Q{x0+60},380 {x0+120},420 T{x0+220},400 V552Z" fill="#3b4152" opacity=".55"/>','b4')+rc(x0+100,168,12,384,P['line'])+rc(x0-6,350,226,10,P['line'])
        else: o+=rc(x0,160,300,300,P['line'],6)+rc(x0+16,176,268,268,P['hi'],0,'opacity=".7"')
    # 차림표
    o+='<g transform="translate(540,0)">'+rc(-232,56,476,372,'#000',10,'opacity=".28" filter="url(#b10)"')+rc(-236,44,472,372,P['line'],10)+rc(-220,60,440,340,P['board'],4)+hand('차림표',-74,120,54,'#f3ead2',3,.25)+''.join(hand(a,-196,186+i*60,46,'#f3ead2',9+i,.25)+hand(b,64,186+i*60,42,'#f0d48c',19+i,.2,gap=.5) for i,(a,b) in enumerate(MENU))+'</g>'
    # 오른쪽: 달력과 선반
    o+=rc(866,170,176,250,'#f3efe6',4)+rc(866,170,176,62,'#b8543f' if P['lamp'] else '#7d5f5c',4)+''.join(rc(884+i%5*30,252+i//5*32,18,14,'#8b8f94',2,'opacity=".7"') for i in range(24))
    o+=rc(840,520,420,20,P['line'])+''.join(T(x,520,.62,'<path d="M-52,-60 H52 Q48,0 20,0 H-20 Q-48,0 -52,-60Z" fill="'+c+'"/><path d="M-50,-44 H50" stroke="#fff" stroke-width="6" opacity=".6"/>') for x,c in((890,'#dfe6ea'),(960,'#c8d6dd'),(1030,'#e8dcc8'),(1100,'#dfe6ea')))
    for x in(-330,300,790,1420):
        o+=ln(f'M{x},-240 V-20','#2b2320',7)+f'<path d="M{x-74},40 Q{x-66},-34 {x},-38 Q{x+66},-34 {x+74},40Z" fill="{"#c8553d" if P["lamp"] else "#5d5350"}"/>'+el(x,42,72,13,'#fff2c6' if P['lamp'] else '#aab4ba')
        if P['lamp']: o+=rg(f'lp{x+999}',((0,'#ffe6a8',.75),(1,'#ffe6a8',0)))+f'<circle cx="{x}" cy="70" r="330" fill="url(#lp{x+999})"/>'
    return o
def cupw(x,y,P,s=1): return T(x,y,s,el(4,44,44,10,'#000','opacity=".3" filter="url(#b4)"')+f'<path d="M-38,-46 L-30,44 Q0,54 30,44 L38,-46Z" fill="{P["cup"]}"/><path d="M10,-46 L16,48 Q26,47 30,44 L38,-46Z" fill="#000" opacity=".12"/>'+el(0,-46,38,10,'#fff','opacity=".85"')+el(0,-44,31,7,'#a9c3cf'))
def tabletop(P,y=1086):
    o=lg('tb',((0,P['tb'][0]),(1,P['tb'][1])))+f'<path d="M-700,{y} H1800 V2300 H-700Z" fill="url(#tb)"/><path d="M-700,{y} H1800 V{y+10} H-700Z" fill="{P["hi"]}" opacity=".8"/>'+''.join(ln(f'M-700,{yy} Q540,{yy+10} 1800,{yy-4}',P['line'],4,.22) for yy in range(y+50,y+190,46))
    return o+f'<path d="M-700,{y+210} H1800 V{y+232} H-700Z" fill="#000" opacity=".28"/><path d="M-700,{y+232} H1800 V2300 H-700Z" fill="{P["pn"][1]}"/>'+''.join(ln(f'M{x},{y+236} V2300',P['line'],5,.35) for x in range(-640,1800,120))
def spoonbox(x,y,P): return T(x,y,1,el(6,56,74,13,'#000','opacity=".3" filter="url(#b4)"')+''.join(ln(f'M{-30+i*15},-40 L{-40+i*20},{-118-(i%2)*14}','#c5ccd2',7) for i in range(5))+''.join(el(-40+i*20,-126-(i%2)*14,9,15,'#d8dee2') for i in(0,2,4))+rc(-52,-46,104,98,P['pn'][0],8)+rc(-52,-46,104,12,P['hi'],6,'opacity=".5"'))
def menuclosed(P): # 탁자 위에 덮인 메뉴판. 원점 = 가운데
    c,d=('#93423a','#5d2621') if P['lamp'] else ('#7a4a48','#4b2c2c')
    return el(10,34,190,24,'#000','opacity=".32" filter="url(#b10)"')+f'<path d="M-176,28 L-142,-56 H150 L178,28 Q0,40 -176,28Z" fill="{d}" transform="translate(0,9)"/><path d="M-176,28 L-142,-56 H150 L178,28 Q0,40 -176,28Z" fill="{c}"/><path d="M-152,18 L-126,-46 H134 L156,18 Q0,28 -152,18Z" fill="none" stroke="#e0bf83" stroke-width="4" opacity=".7"/>'+f'<g transform="translate(4,4) scale(1,.52)">{tx(0,0,66,"#f1d7a0","메뉴판")}</g>'
def handdown(sl,sd,c=SK,s=SKS,pt=''): # 탁자 위로 뻗어 메뉴판을 누르는 손 (손끝 0,0, 팔은 왼쪽 위에서)
    o=pt+ln('M-318,-232 Q-352,-34 -262,-22 L-118,-24',sd,114)+ln('M-318,-232 Q-352,-34 -262,-22 L-118,-24',sl,108)+ln('M-296,-96 Q-280,-70 -244,-66 M-330,-60 Q-300,-30 -262,-28',sd,5,.5)+f'<path d="M-132,-76 L-84,-66 L-88,26 L-140,20Z" fill="{sd}"/>'
    o+=f'<path d="M-104,-62 Q-40,-72 -8,-44 L4,14 Q-40,34 -102,24Z" fill="{c}"/>'
    for i,(y,l) in enumerate(((-42,64),(-22,82),(0,80),(20,60))): o+=fingers([(-34,y),(l*.45,y+4),(l,y+10)],27,c,s)
    return o+ln('M-60,-50 q14,10 12,22 M-58,-20 q12,8 12,20',s,4,.6)
LAC='#5b3d33'
def lady(ap='#c9645a',**k): # 식당 아주머니: 갈색 파마·분홍 앞치마
    s=alba_head(hair='man',**k)
    s=s.split('<path d="M-122,4 C-142,-120')[0]
    for a,b in(('stroke="#2a2022" stroke-width="8"','stroke="#4a352e" stroke-width="8"'),): s=s.replace(a,b)
    t=k.get('turn',0); s+=ln(f'M{-34+t},86 Q{-50+t},104 {-46+t},124 M{36+t},86 Q{52+t},104 {48+t},124 M{-84+t},20 l-13,-5 M{-84+t},28 l-12,4 M{88+t},20 l13,-5 M{88+t},28 l12,4','#c08a70',3.5,.7)
    bd='M-80,196 C-150,220 -226,238 -250,326 C-272,420 -280,600 -282,1200 H282 C280,600 272,420 250,326 C226,238 150,220 80,196 Q0,262 -80,196Z'
    o=f'<path d="{bd}" fill="#e9ddc6"/><path d="M-270,330 Q-230,520 -250,1200 H-282 Q-280,600 -270,330Z" fill="#000" opacity=".14"/>'+f'<path d="M-104,212 L-78,206 L-86,430 H86 L78,206 L104,212 L122,440 Q168,560 172,1200 H-172 Q-168,560 -122,440Z" fill="{ap}"/><path d="M-86,430 H86" stroke="#8c3d38" stroke-width="6"/>'+rc(-70,560,140,110,'#000',10,'opacity=".12"')
    return o+T(0,0,.94,perm_hair(LAC))+s+T(0,2,.93,perm_front('#6d4b3f').replace('#8d888d','#8f6a5a'))
def pad(): return T(0,0,1,rc(-46,-62,92,124,'#f7f4ea',6)+rc(-46,-62,92,18,'#8a5b3d',4)+''.join(rc(-32,-28+i*20,64-(i%2)*18,6,'#8b97a5',3) for i in range(4)))
# ---------- 5컷: 나뉜 화면 ----------
def half(p,body): # 왼쪽 0 / 오른쪽 1
    d=('M-140,-240 H584 L496,2200 H-140Z','M584,-240 H1300 V2200 H496Z')[p]
    return f'<clipPath id="hf{p}"><path d="{d}"/></clipPath><g clip-path="url(#hf{p})">{body}</g>'
def oldroom_dim(): # 아버지 방 (차가운 톤)
    o=lg('od',((0,'#8d8f8c'),(1,'#5c6268')))+BG%'url(#od)'
    for x in range(-60,1300,110):
        for y in range(-100,1400,130): o+=f'<path d="M{x},{y} q12,-18 24,0 q-12,18 -24,0Z" fill="#b9bdb9" opacity=".22"/>'
    o+=rc(600,90,300,400,'#6b5a4b')+rc(618,108,264,364,'#c3c7c2')+''.join(rc(618+i*52,108,8,364,'#6b5a4b') for i in range(1,5))+''.join(rc(618,108+i*60,264,8,'#6b5a4b') for i in range(1,6))
    o+=rc(980,150,190,240,'#e8e4d8',4)+rc(980,150,190,56,'#7f5f58',4)+''.join(rc(996+i%5*32,226+i//5*30,20,13,'#8b8f94',2,'opacity=".7"') for i in range(24))
    return G(o,'b4')

# ---------- 6컷: 고향집 마당 (초가을 오후) ----------
def tileroof(x0,x1,y,h,c=('#6b7480','#3f4753'),edge='#2c323b'): # 기와지붕 (정면)
    i=f'rf{int(x0)+999}'; o=lg(i,((0,c[0]),(1,c[1])))+f'<path d="M{x0+70},{y-h} Q{(x0+x1)/2},{y-h+16} {x1-70},{y-h} Q{x1-30},{y-40} {x1+26},{y-6} Q{(x0+x1)/2},{y+24} {x0-26},{y-6} Q{x0+30},{y-40} {x0+70},{y-h}Z" fill="url(#{i})"/>'
    n=int((x1-x0)/34)
    for k in range(1,n): a=k/n; X=x0-20+(x1-x0+40)*a; X2=x0+70+(x1-x0-140)*a; o+=ln(f'M{X2:.0f},{y-h+6} Q{(X+X2)/2:.0f},{y-h*.5:.0f} {X:.0f},{y+6}',edge,5,.5)+f'<circle cx="{X:.0f}" cy="{y+4}" r="9" fill="#8a939e" stroke="{edge}" stroke-width="3"/>'
    return o+f'<path d="M{x0+60},{y-h-8} Q{(x0+x1)/2},{y-h+8} {x1-60},{y-h-8} V{y-h+14} Q{(x0+x1)/2},{y-h+30} {x0+60},{y-h+14}Z" fill="{edge}"/><path d="M{x0-20},{y+12} Q{(x0+x1)/2},{y+42} {x1+20},{y+12} V{y+34} Q{(x0+x1)/2},{y+62} {x0-20},{y+34}Z" fill="#000" opacity=".22" filter="url(#b4)"/>'
def onggi(x,y,s,c='#7a4a30',d='#4c2b1a'): return T(x,y,s,el(8,2,72,13,'#3b2a1c','opacity=".35" filter="url(#b4)"')+f'<path d="M-44,-120 Q-84,-70 -60,-14 Q-50,2 0,2 Q50,2 60,-14 Q84,-70 44,-120Z" fill="{c}"/><path d="M-44,-120 Q-84,-70 -60,-14 L-34,-4 Q-60,-70 -28,-120Z" fill="{d}" opacity=".6"/><path d="M-54,-128 Q0,-142 54,-128 L50,-114 Q0,-104 -50,-114Z" fill="{d}"/><path d="M-50,-132 Q0,-164 50,-132 Q0,-120 -50,-132Z" fill="{c}"/>'+ln('M24,-100 Q46,-66 36,-30','#d9a57c',8,.45))
def kaki(x,y,s,n=26,seed=3): # 감나무
    r=random.Random(seed); o=ln('M0,0 Q-14,-150 10,-300 M4,-200 Q-70,-300 -150,-340 M8,-250 Q90,-330 170,-350 M10,-300 Q-20,-400 -60,-470 M10,-300 Q60,-400 90,-480','#5e4434',26)+ln('M-8,0 Q-20,-150 2,-300','#8a6850',7,.6)
    for c in('#6f8f4a','#87a357','#a3ad55'):
        for _ in range(26): a=r.uniform(0,6.28); q=r.uniform(20,215); o+=f'<ellipse cx="{math.cos(a)*q*1.15:.0f}" cy="{-390+math.sin(a)*q*.8:.0f}" rx="{r.randint(30,52)}" ry="{r.randint(20,34)}" fill="{c}" transform="rotate({r.randint(-40,40)} {math.cos(a)*q*1.15:.0f} {-390+math.sin(a)*q*.8:.0f})" opacity=".92"/>'
    for _ in range(n): a=r.uniform(0,6.28); q=r.uniform(30,220); X=math.cos(a)*q*1.1; Y=-380+math.sin(a)*q*.8; o+=f'<circle cx="{X:.0f}" cy="{Y:.0f}" r="17" fill="#ee7d2f"/><circle cx="{X-5:.0f}" cy="{Y-6:.0f}" r="6" fill="#ffc18a"/><path d="M{X-9:.0f},{Y-13:.0f} l9,-6 l9,6 l-9,5Z" fill="#5f7a3d"/>'
    return T(x,y,s,o)
def paperdoor(x,y,w,h,lit='#fdf3da',fr='#7a4f30'):
    o=rc(x-10,y-10,w+20,h+20,fr)+rc(x,y,w,h,lit)+rc(x,y+h*.72,w,h*.28,'#9a6b45')
    o+=''.join(rc(x+w*k-3,y,6,h*.72,fr,0,'opacity=".8"') for k in(.2,.4,.6,.8))+''.join(rc(x,y+h*.72*k-3,w,6,fr,0,'opacity=".8"') for k in(.16,.32,.48,.64,.8))+rc(x+w/2-5,y,10,h,fr)
    return o+f'<circle cx="{x+w/2-18}" cy="{y+h*.45}" r="6" fill="none" stroke="#3d2718" stroke-width="4"/><circle cx="{x+w/2+18}" cy="{y+h*.45}" r="6" fill="none" stroke="#3d2718" stroke-width="4"/>'
def farmyard():
    o=lg('fs',((0,'#8fc0dc'),(.55,'#dcebe6'),(1,'#fbe9c6')))+BG%'url(#fs)'
    o+=G(''.join(el(x,y,a,b,'#fff','opacity=".85"') for x,y,a,b in((180,90,150,34),(270,66,100,36),(820,170,170,32),(910,146,90,32),(-300,120,180,36),(1400,90,200,36))),'b10')
    o+=G('<path d="M-700,470 Q-420,330 -180,420 Q60,270 330,400 Q560,300 820,410 Q1040,320 1300,420 Q1560,350 1800,440 V760 H-700Z" fill="#8fb0b5"/><path d="M-700,560 Q-360,440 -60,530 Q220,430 520,540 Q820,440 1100,540 Q1420,470 1800,560 V800 H-700Z" fill="#7a9a83"/>','b4')
    o+=lg('fr',((0,'#e9c45c'),(1,'#c99b3f')))+'<path d="M-700,612 Q200,590 1800,618 V800 H-700Z" fill="url(#fr)"/>'+''.join(ln(f'M-700,{y} Q540,{y-12} 1800,{y+4}','#a97f2f',5,.4) for y in(636,662,690))
    # 돌담
    r=random.Random(8); o+=rc(-700,716,2500,150,'#8c8273')
    for j in range(4):
        x=-700-r.randint(0,40)
        while x<1800: w=r.randint(56,104); o+=rc(x,718+j*36,w-5,32,r.choice(['#a89d8b','#b8ac98','#978b7a','#c2b7a3']),13); x+=w
    # 마당
    o+=lg('fy',((0,'#e2c594'),(1,'#a9844f')))+'<path d="M-700,858 H1800 V2300 H-700Z" fill="url(#fy)"/>'
    # 집
    o+=el(560,1010,640,26,'#3b2a1c','opacity=".32" filter="url(#b10)"')+rc(170,560,800,400,'#efe2c6')+rc(120,956,900,50,'#a9a193',4)+rc(120,956,900,12,'#d5cdbd',4)
    o+=rc(170,900,800,58,'#8a5a36')+rc(170,900,800,12,'#c08a58')+''.join(rc(x,560,24,344,'#7a4f30') for x in(160,430,700,960))
    o+=paperdoor(212,640,196,262)+paperdoor(740,640,196,262)+rc(470,620,214,284,'#5b4030')+rc(486,634,182,270,'#3f2c22')+f'<path d="M486,904 L540,634 H600 L560,904Z" fill="#ffdf9d" opacity=".25"/>'
    o+=tileroof(60,1070,560,190)
    o+=T(640,944,.8,'<path d="M-46,-8 Q-52,-26 -30,-28 Q-6,-28 -4,-8Z M4,-8 Q0,-28 26,-28 Q50,-26 46,-8Z" fill="#f5f7f8"/><path d="M-40,-14 Q-26,-22 -12,-13 M12,-13 Q26,-22 40,-14" stroke="#7f9db0" stroke-width="5" fill="none"/>')
    # 장독대, 고추 멍석, 감나무
    o+=onggi(-20,1016,1.0)+onggi(76,1040,.8,'#8a5636')+onggi(-120,1030,1.15)+onggi(14,1074,.62,'#6b402a')
    m='<path d="M-230,-34 H190 L230,46 H-240Z" fill="#cdb27a"/><path d="M-230,-34 H190 L230,46 H-240Z" fill="none" stroke="#9a7f4b" stroke-width="6"/>'; r=random.Random(5)
    for _ in range(90): x,y=r.randint(-206,190),r.randint(-22,34); a=r.randint(-50,50); m+=f'<path d="M{x-13},{y} q13,-11 28,2 q-14,8 -28,-2Z" fill="{r.choice(["#c8322b","#d8463a","#a92620"])}" transform="rotate({a} {x} {y})"/>'
    o+=T(800,1124,.92,m)
    o+=kaki(1060,1030,1.12)+kaki(-420,1020,1.2,20,6)+kaki(1560,1040,1.0,20,9)
    return o
def sonwalk(p=0): # 뒷모습, 발 가운데 (0,0), 키 약 720. 청록 후드 + 배낭
    q=1 if p else -1
    o=el(10,4,130,18,'#3b2a1c','opacity=".4" filter="url(#b10)"')
    o+=f'<path d="M-64,-300 L-58,{-10-(26 if p else 0)} H-10 L-2,-280 L8,{-10-(0 if p else 26)} H58 L66,-300Z" fill="#4a5163"/><path d="M-60,{-34-(26 if p else 0)} h52 v30 q-42,12 -60,0Z M6,{-34-(0 if p else 26)} h54 l8,30 q-32,12 -62,0Z" fill="#e9e6df"/><path d="M-62,{-12-(26 if p else 0)} h54 v10 q-42,10 -60,0Z M6,{-12-(0 if p else 26)} h56 l4,10 q-32,10 -60,0Z" fill="#8b929c"/>'
    for k in(-1,1): y=-330+k*q*10; o+=ln(f'M{k*112},-520 Q{k*158},-420 {k*142},{y}',TD,62)+ln(f'M{k*112},-520 Q{k*158},-420 {k*142},{y}',TC,52)+f'<circle cx="{k*142}" cy="{y+28}" r="23" fill="{S_SK}"/>'
    o+=f'<path d="M-46,-590 C-110,-580 -128,-540 -132,-470 L-138,-300 Q-60,-276 0,-276 Q60,-276 138,-300 L132,-470 C128,-540 110,-580 46,-590Z" fill="{TC}"/><path d="M-138,-316 Q0,-290 138,-316 L139,-288 Q0,-262 -139,-288Z" fill="{TD}"/>'
    o+='<path d="M-92,-540 Q-96,-588 0,-590 Q96,-588 92,-540 L100,-330 Q98,-306 70,-304 H-70 Q-98,-306 -100,-330Z" fill="#3b4657"/><path d="M-78,-430 H78 V-336 Q76,-322 60,-322 H-60 Q-76,-322 -78,-336Z" fill="#4a586c"/><path d="M-78,-430 H78" stroke="#c9d2dc" stroke-width="5" stroke-dasharray="9 6"/><path d="M-22,-590 Q0,-622 22,-590" stroke="#2a3340" stroke-width="9" fill="none"/>'+rc(28,-410,30,22,'#d8a24a',4)
    o+=f'<path d="M-84,-560 Q-96,-612 -40,-628 H40 Q96,-612 84,-560 Q0,-520 -84,-560Z" fill="{TC}"/><path d="M-70,-566 Q0,-538 70,-566" stroke="{TD}" stroke-width="7" fill="none"/>'
    o+=f'<path d="M-28,-650 h56 v40 h-56Z" fill="#d49d7d"/><ellipse cx="-57" cy="-676" rx="9" ry="16" fill="#e0ab8c"/><ellipse cx="57" cy="-676" rx="9" ry="16" fill="#e0ab8c"/><path d="M-60,-668 C-72,-792 72,-792 60,-668 C56,-636 34,-622 0,-622 C-34,-622 -56,-636 -60,-668Z" fill="#2b2429"/>'+''.join(ln(f'M{x*.3:.0f},-752 Q{x*.9:.0f},-720 {x},-650','#544752',4,.7) for x in range(-48,50,16))
    return o
# ---------- 7·9컷: 고향집 방 ----------
def homeroom(fr=1,desk=1): # 벽: x -620~1700. 액자 자리 (560,470)
    o=lg('hr',((0,'#ecd3a4'),(1,'#cfa873')))+BG%'url(#hr)'
    for x in range(-620,1760,120):
        for y in range(-120,1180,120): o+=f'<path d="M{x},{y} q9,-20 18,0 q20,9 0,18 q-9,20 -18,0 q-20,-9 0,-18Z" fill="#fff3d6" opacity=".34"/>'
    o+=rc(-700,-240,2500,150,'#8a5d3a')+rc(-700,-96,2500,14,'#5f3d25')+rc(-700,1096,2500,26,'#a87a4e')
    # 창으로 든 볕
    o+='<path d="M-300,-90 L210,-90 L820,1100 L180,1100Z" fill="#fff4cf" opacity=".42" filter="url(#b10)"/>'
    # 가족사진·달력
    o+=T(196,356,1,rc(-128,-104,268,220,'#000',6,'opacity=".25" filter="url(#b10)"')+rc(-134,-112,268,224,'#6b4630',6)+rc(-116,-94,232,188,'#e9e2d0')+'<g opacity=".95"><circle cx="-52" cy="-28" r="25" fill="#d9a481"/><path d="M-78,-34 Q-78,-66 -52,-66 Q-26,-66 -26,-34 Q-50,-48 -78,-34Z" fill="#2d2a30"/><path d="M-96,94 Q-96,4 -52,2 Q-8,4 -8,94Z" fill="#4d5d78"/><circle cx="52" cy="-22" r="24" fill="#f0c8aa"/><path d="M24,-14 Q20,-62 52,-62 Q84,-62 80,-14 Q76,-42 52,-44 Q30,-42 24,-14Z" fill="#33262a"/><path d="M8,94 Q10,8 52,6 Q94,8 96,94Z" fill="#c98292"/><circle cx="0" cy="34" r="22" fill="#f3cdb0"/><path d="M-23,30 Q-22,6 0,6 Q22,6 23,30 Q0,18 -23,30Z" fill="#2d2a30"/><path d="M-34,94 Q-32,58 0,56 Q32,58 34,94Z" fill="#e0b04a"/></g>')
    o+=T(930,410,1,rc(-86,-150,176,310,'#000',4,'opacity=".22" filter="url(#b10)"')+rc(-90,-156,180,310,'#fbf6ea',4)+rc(-90,-156,180,120,'#6f9a7c',4)+'<path d="M-90,-60 L-40,-104 L0,-70 L40,-116 L90,-66 V-36 H-90Z" fill="#456b52"/>'+''.join(rc(-74+i%6*26,-14+i//6*30,17,12,'#8b7f6c' if i%6 else '#c8553d',2,'opacity=".8"') for i in range(30)))
    if fr: o+=rc(408,308,318,250,'#000',8,'opacity=".32" filter="url(#b10)"')+rc(396,296,318,250,'#a9702f',8)+rc(404,304,302,234,'#d9a04e',6)+rc(420,320,270,202,'#fffbee')+rc(434,334,242,174,'none',0,'stroke="#c9a558" stroke-width="4"')
    if desk: 
        o+=lg('hf',((0,'#c99a5e'),(1,'#93663a')))+'<path d="M-700,1122 H1800 V2300 H-700Z" fill="url(#hf)"/>'
        o+=T(800,1160,1,el(0,150,360,26,'#3b2412','opacity=".4" filter="url(#b10)"')+rc(-300,0,30,150,'#6b4024')+rc(270,0,30,150,'#6b4024')+'<path d="M-340,-24 H340 L356,22 H-356Z" fill="#a8683a"/><path d="M-340,-24 H340 l3,9 H-343Z" fill="#dca671"/>'+rc(-356,22,712,16,'#6b4024')+''.join(rc(-190+(i%2)*7,-46-i*21,190,20,c,3)+rc(-190+(i%2)*7,-46-i*21,14,20,'#fff',3,'opacity=".45"') for i,c in enumerate(('#d98e8a','#8fb3c9','#e0bf6a','#93b58c','#c79bc0','#d98e8a','#8fb3c9')))+T(90,-32,.8,'<path d="M-46,-44 L-38,14 H38 L46,-44Z" fill="#7fa6b8"/>'+ln('M-20,-40 L-34,-112','#e8b23a',9)+ln('M4,-40 L6,-122','#d8594a',9)+ln('M24,-40 L40,-104','#5d8f6a',9)))
    return o
def glare(): return '<clipPath id="gc"><rect x="420" y="320" width="270" height="202"/></clipPath><g clip-path="url(#gc)"><path d="M396,560 L520,296 H640 L516,560Z" fill="#fff" opacity=".92"/><path d="M560,560 L684,296 H716 L592,560Z" fill="#fff" opacity=".8"/><rect x="420" y="320" width="270" height="202" fill="#fff7dc" opacity=".72"/></g>'
def sonback(): # 뒤에서 본 상반신, 머리 가운데 (0,0)
    o=f'<path d="M-84,170 C-190,200 -290,232 -312,330 C-340,470 -350,800 -352,1500 H352 C350,800 340,470 312,330 C290,232 190,200 84,170Z" fill="{TC}"/><path d="M-312,330 C-340,470 -350,800 -352,1500 H-250 Q-262,600 -230,360Z" fill="{TD}" opacity=".7"/>'
    o+='<path d="M-196,226 Q-206,420 -210,1500 H-120 Q-128,500 -112,214Z M196,226 Q206,420 210,1500 H120 Q128,500 112,214Z" fill="#3b4657"/>'+f'<path d="M-150,186 Q-176,300 -96,360 Q0,410 96,360 Q176,300 150,186 Q100,120 0,116 Q-100,120 -150,186Z" fill="#4b8f90"/><path d="M-128,220 Q-110,310 0,336 Q110,310 128,220" stroke="{TD}" stroke-width="9" fill="none" opacity=".8"/>'
    o+='<path d="M-52,90 h104 v70 q-52,40 -104,0Z" fill="#d49d7d"/><ellipse cx="-122" cy="16" rx="17" ry="32" fill="#e0ab8c"/><ellipse cx="122" cy="16" rx="17" ry="32" fill="#efc2a3"/><path d="M-126,20 C-150,-240 150,-240 126,20 C120,84 76,130 0,132 C-76,130 -120,84 -126,20Z" fill="#2b2429"/>'
    return o+''.join(ln(f'M{x*.25:.0f},-150 Q{x*.95:.0f},-80 {x},{70-abs(x)*.35:.0f}','#544752',6,.6) for x in range(-104,110,26))+'<path d="M-80,-110 Q0,-160 84,-104" fill="none" stroke="#a38f9c" stroke-width="14" opacity=".4" filter="url(#b4)"/>'
# ---------- 8컷: 합격증서 ----------
def certificate():
    o=lg('cw',((0,'#e6c795'),(1,'#c0925b')))+BG%'url(#cw)'+'<path d="M-620,-140 L330,-140 L1100,1400 L-200,1400Z" fill="#fff4cf" opacity=".5" filter="url(#b22)"/>'
    o+=rc(86,196,940,1010,'#3b2412',10,'opacity=".45" filter="url(#b22)"')+lg('cf',((0,'#b97a35'),(.5,'#e2ab58'),(1,'#8f5a26')),0)+rc(66,170,948,1010,'url(#cf)',12)+rc(66,170,948,1010,'none',12,'stroke="#6d431b" stroke-width="5"')+rc(108,212,864,926,'#6d431b',4)+lg('cp',((0,'#fffdf4'),(1,'#f6ecd2')))+rc(116,220,848,910,'url(#cp)')
    o+=rc(144,248,792,854,'none',0,'stroke="#b48a3d" stroke-width="8"')+rc(160,264,760,822,'none',0,'stroke="#d3b36c" stroke-width="3"')
    for x,y,a in((144,248,0),(936,248,90),(936,1102,180),(144,1102,270)): o+=f'<g transform="translate({x},{y}) rotate({a})"><path d="M0,0 H92 Q60,16 52,52 Q16,60 0,92Z" fill="#b48a3d"/><circle cx="30" cy="30" r="12" fill="#fff6dc"/></g>'
    o+=tx(540,424,120,'#2f2a26','합 격 증 서',KR)+f'<path d="M250,462 H830" stroke="#b48a3d" stroke-width="4"/>'+tx(540,528,45,'#4a4038','초등학교 졸업학력 검정고시',KB)
    o+=rc(208,590,226,286,'#fff')+rc(218,600,206,266,'#a9c6d8')+'<clipPath id="pp"><rect x="218" y="600" width="206" height="266"/></clipPath><g clip-path="url(#pp)">'+T(321,722,.56,dad(700,uid='pt',ear=0,eo=.62,mouth='smile'))+'</g>'+rc(208,590,226,286,'none',0,'stroke="#b9ad97" stroke-width="3"')
    o+=tx(486,680,38,'#7b6c5c','성 명',KB,'start')+tx(486,772,84,'#2f2a26','박 만 수',KR,'start')+f'<path d="M482,800 H858" stroke="#cbb98f" stroke-width="3"/>'+tx(486,854,34,'#7b6c5c','(만 71세)',KB,'start')
    o+=tx(540,958,36,'#4a4038','위 사람은 시험에 합격하였기에',KB)+tx(540,1010,36,'#4a4038','이 증서를 드립니다.',KB)
    return o+'<g transform="translate(836,1004) rotate(-8)" opacity=".86"><rect x="-46" y="-46" width="92" height="92" rx="8" fill="none" stroke="#c8322b" stroke-width="7"/><path d="M-26,-24 H26 M-26,0 H26 M-26,24 H26 M-26,-24 V24 M0,-24 V0 M26,0 V24" stroke="#c8322b" stroke-width="7" fill="none"/></g>'
def certglare(): return '<path d="M-420,1180 L60,170 H330 L-150,1180Z M-90,1180 L390,170 H450 L-30,1180Z" fill="#fff" opacity=".42"/>'

def otherwall(): # 9컷: 액자를 바라보는 준호 뒤쪽. 볕 드는 한지문
    o=lg('ow',((0,'#e9cd9c'),(1,'#c89d68')))+BG%'url(#ow)'
    for x in range(-620,1760,120):
        for y in range(-120,1180,120): o+=f'<path d="M{x},{y} q9,-20 18,0 q20,9 0,18 q-9,20 -18,0 q-20,-9 0,-18Z" fill="#fff3d6" opacity=".34"/>'
    o+=rc(-700,-240,2500,150,'#8a5d3a')+paperdoor(690,40,460,1060,'#fff4d2')+paperdoor(-560,40,420,1060,'#fff4d2')+rc(90,300,250,800,'#9a6b45',8)+rc(108,320,214,250,'#b58258')+rc(108,590,214,250,'#b58258')+rc(108,860,214,230,'#b58258')+''.join(el(300,y,9,9,'#f0d49a') for y in(450,720,980))+rc(80,280,270,26,'#7a4f30',4)
    return o+rg('ol',((0,'#fff2c4',.85),(1,'#fff2c4',0)))+'<circle cx="900" cy="420" r="620" fill="url(#ol)"/>'+rc(-700,1096,2500,1200,'#a87a4e')
# ---------- 10컷: 공책 ----------
def woodtop(a='#c08a52',b='#8d5c32',l='#6b4020'):
    o=lg('wt',((0,a),(1,b)))+BG%'url(#wt)'
    for y in range(-160,2080,88): o+=ln(f'M-700,{y} Q200,{y+22} 700,{y-6} T1800,{y+10}',l,5,.28)
    return o
def gridpage(x,y,w,h,c,i,edge=0): # 깍두기 공책 한 쪽
    o=rc(x,y,w,h,'#fdf9ec',6)+f'<clipPath id="{i}"><rect x="{x}" y="{y}" width="{w}" height="{h}" rx="6"/></clipPath><g clip-path="url(#{i})">'
    k=x+c*.35
    while k<x+w: o+=f'<path d="M{k:.0f},{y} V{y+h}" stroke="#a9cbb6" stroke-width="2.4" opacity=".8"/>'; k+=c
    k=y+c*.5
    while k<y+h: o+=f'<path d="M{x},{k:.0f} H{x+w}" stroke="#a9cbb6" stroke-width="2.4" opacity=".8"/>'; k+=c
    g=lg('e'+i,((0,'#6b4a2a'),(1,'#6b4a2a')),0)
    return o+f'<rect x="{x+(w-46 if edge else 0)}" y="{y}" width="46" height="{h}" fill="#7a5a34" opacity=".20" filter="url(#b10)"/></g>'
def notebook(): # 펼친 낡은 공책
    o=rc(24,196,1040,1010,'#3b2412',10,'opacity=".45" filter="url(#b22)"')+rc(14,176,1052,1010,'#d98e8a',14)+rc(24,170,512,1000,'#efe6cf',6)+rc(544,170,512,1000,'#efe6cf',6)+gridpage(20,164,518,996,50,'gp1',1)+gridpage(542,164,518,996,50,'gp2')
    o+='<path d="M540,160 V1166" stroke="#8a6a44" stroke-width="5" opacity=".6"/>'
    L1=['아버지 저 잘','도착했어요','아버지 저 잘','도착 햇어요','아버지 저 잘','도착했어요','아버지 저 잘','도착했어요']; L2=['식사는 하셨','어요','생신 축하드','려요','추워요 보일러','꼭 트세요','쉬엄쉬엄','하세요']
    for i,t in enumerate(L1): o+=hand(t,50,262+i*114,82-i*1.6,'#474a55',30+i,1.75-i*.12,gap=.82,sp=.36)
    for i,t in enumerate(L2): o+=hand(t,574,262+i*114,70,'#474a55',50+i,.75-i*.05,gap=.84,sp=.36)
    o+=ln('M196,572 q34,-44 80,-14 q26,52 -34,62 q-62,-2 -46,-48','#d0473c',5,.75)
    return o
def stub(x,y,r,s=1): return T(x,y,s,'<g>'+el(6,14,60,9,'#3b2412','opacity=".4" filter="url(#b4)"')+'</g><path d="M-44,-13 H34 L70,0 L34,13 H-44Z" fill="#e8b23a"/><path d="M-44,-13 H34 V-4 H-44Z" fill="#f7d473"/><path d="M34,-13 L70,0 L34,13Z" fill="#ecd3ae"/><path d="M58,-5 L70,0 L58,5Z" fill="#2d2a2c"/><rect x="-58" y="-13" width="16" height="26" fill="#b9bfc6"/>',r)
def eraser(x,y,r): return T(x,y,1,el(6,20,62,10,'#3b2412','opacity=".4" filter="url(#b4)"')+rc(-56,-22,112,44,'#f2f0ea',10)+rc(-56,-22,66,44,'#5d86a8',10)+'<path d="M40,-22 Q58,-18 56,4 Q48,20 34,22 L44,0Z" fill="#8f8a86" opacity=".6"/>'+''.join(f'<path d="M{x_},{y_} q8,-6 16,2" stroke="#8f8a86" stroke-width="6" stroke-linecap="round" fill="none"/>' for x_,y_ in((74,18),(96,-4),(-84,14))),r)
def pointhand(): # 오른쪽 아래에서 온 준호의 손. 집게손가락 끝 (0,0)
    c,s=S_SK,S_SS
    o=f'<path d="M232,196 L620,470 L500,760 L120,360Z" fill="{TC}"/><path d="M232,196 L290,236 L178,420 L120,360Z" fill="{TD}"/>'+ln('M390,330 Q350,430 380,540 M500,400 Q470,510 490,620',TD,8,.6)
    o+=f'<path d="M246,212 Q170,86 92,72 L36,140 Q56,260 140,352Z" fill="{c}"/>'+fingers([(120,232),(66,214),(40,190)],50,c,s)+fingers([(104,184),(46,160),(24,132)],50,c,s)+fingers([(112,130),(58,64),(8,8)],50,c,s)+'<path d="M2,-6 q18,2 22,22 q-14,10 -26,-4Z" fill="#fbe3d3" opacity=".9"/>'
    o+=fingers([(196,130),(140,58),(86,30)],52,c,s)+f'<path d="M238,214 Q166,100 100,90 L62,150 Q80,250 142,336Z" fill="{c}"/>'
    return o+ln('M104,150 q-20,8 -24,26 M112,206 q-18,4 -24,20',s,4,.7)
def nightpage(): # 등잔 밑에서 쓰던 첫 장. 칸 118, 첫 칸 x=92
    o=woodtop('#6e4a2a','#3a2413','#1f1108')+f'<g transform="rotate(-1.5 540 800)">'+rc(28,560,1100,900,'#120a04',10,'opacity=".6" filter="url(#b22)"')+rc(20,540,1120,1100,'#fdf6e0',8)
    for k in range(0,11): o+=f'<path d="M{62+k*118},540 V1640" stroke="#a9cbb6" stroke-width="3.4" opacity=".85"/>'
    for k in range(0,7): o+=f'<path d="M20,{612+k*150} H1140 M20,{612+k*150+118} H1140" stroke="#a9cbb6" stroke-width="3.4" opacity=".85"/>'
    o+='</g>'
    p='<rect x="-250" y="-170" width="500" height="340" rx="44" fill="#02050b" opacity=".5" filter="url(#b22)" transform="translate(10,20)"/><path d="M-250,-600 H250 V120 Q250,170 200,170 H-200 Q-250,170 -250,120Z" fill="#14171e" stroke="#3a404c" stroke-width="6"/><path d="M-232,-600 H232 V112 Q232,150 194,150 H-194 Q-232,150 -232,112Z" fill="#eaf1f6"/>'
    p+=pill(0,-134,'2021년 3월 2일')+rc(-210,-88,420,150,'#ffffff',30)+'<path d="M-184,-84 Q-220,-86 -232,-94 Q-226,-62 -204,-48Z" fill="#fff"/>'+tx(0,-26,40,'#1c2430','아버지, 저 잘',KB)+tx(0,28,40,'#1c2430','도착했어요',KB)+tx(-196,102,25,'#7f8c99','오후 9:14',KM,'start')
    o+=T(560,310,1.0,p,5)
    o+=stub(910,470,-24,1.1)+eraser(150,470,12)
    return o+rg('nl',((0,'#ffcf7a',.42),(.6,'#ffb95a',.10),(1,'#000',0)))+'<circle cx="360" cy="620" r="980" fill="url(#nl)"/>'+'<radialGradient id="nv" gradientUnits="userSpaceOnUse" cx="430" cy="640" r="1250"><stop offset="0" stop-color="#0a0603" stop-opacity="0"/><stop offset=".42" stop-color="#0a0603" stop-opacity=".10"/><stop offset="1" stop-color="#0a0603" stop-opacity=".88"/></radialGradient><rect x="-700" y="-240" width="2500" height="2500" fill="url(#nv)"/>'
def pword(t,x,y,seed): # 밤 공책에 쓰는 낱말 (칸 118)
    r=random.Random(seed); return '<g transform="rotate(-1.5 540 800)">'+''.join(f'<text x="0" y="0" transform="translate({x+i*118+r.uniform(-6,6):.0f},{y+r.uniform(-8,8):.0f}) rotate({r.uniform(-9,9):.0f}) scale({r.uniform(.92,1.1):.2f},{r.uniform(.92,1.1):.2f})" {PEN} font-size="122" fill="#3b3d48" text-anchor="middle">{c}</text>' for i,c in enumerate(t))+'</g>'
def writehand(sl='url(#ckw)',sd='#7a3b2c'): # 연필 쥔 아버지 손. 연필심 (0,0), 팔은 오른쪽 아래로
    c,s=SK,SKS
    o=chk('ckw')+f'<path d="M250,150 L1500,1289 L1260,1740 L140,330Z" fill="{sl}"/><path d="M250,150 L1500,1289 L1260,1740 L140,330Z" fill="#2a1408" opacity=".22"/><path d="M250,150 L306,200 L190,392 L140,330Z" fill="#c9604c"/><path d="M250,150 L306,200 L190,392 L140,330Z" fill="{sd}" opacity=".45"/>'
    o+=f'<path d="M262,166 Q214,66 130,40 L60,92 Q60,220 156,318Z" fill="{c}"/>'
    o+=fingers([(150,254),(92,232),(56,192)],50,c,s)+fingers([(140,204),(74,180),(46,136)],50,c,s)
    o+='<g transform="rotate(-52)"><path d="M0,0 L40,-15 H250 V15 H40Z" fill="#e8b23a"/><path d="M40,-15 H250 V-5 H40Z" fill="#f7d473"/><path d="M0,0 L40,-15 V15Z" fill="#ecd3ae"/><path d="M0,0 L14,-5 V5Z" fill="#2d2a2c"/><rect x="250" y="-15" width="20" height="30" fill="#b9bfc6"/><rect x="270" y="-15" width="24" height="30" rx="7" fill="#e07d72"/></g>'
    o+=fingers([(152,134),(96,66),(46,-26)],50,c,s)+fingers([(206,120),(156,44),(78,-46)],52,c,s)+f'<path d="M240,170 Q196,86 136,72 L92,120 Q104,220 160,296Z" fill="{c}"/>'
    return o+ln('M120,120 q-16,10 -18,26 M190,96 q-16,-6 -30,2',s,4.5,.7)+el(80,-48,10,12,'#f1cfae','opacity=".8" transform="rotate(30 80 -48)"')
# ---------- 11컷: 밤, 등불 아래 아버지 ----------
def nightroom():
    o=lg('nr',((0,'#3a2d2c'),(1,'#241a1a')))+BG%'url(#nr)'
    for x in range(-620,1760,120):
        for y in range(-120,1180,120): o+=f'<path d="M{x},{y} q9,-20 18,0 q20,9 0,18 q-9,20 -18,0 q-20,-9 0,-18Z" fill="#a37a52" opacity=".16"/>'
    o+=rc(700,120,330,430,'#5a3b26')+lg('nw',((0,'#0d1a35'),(1,'#2a3f66')))+rc(720,140,290,390,'url(#nw)')+'<circle cx="900" cy="236" r="46" fill="#ffeec0"/><circle cx="900" cy="236" r="100" fill="#ffeec0" opacity=".16" filter="url(#b22)"/>'+''.join(f'<circle cx="{x}" cy="{y}" r="{q}" fill="#fff" opacity=".85"/>' for x,y,q in((760,190,3),(800,320,2.4),(980,360,3),(752,420,2.4),(860,440,2.6),(968,190,2.2),(820,220,2)))+'<path d="M720,530 V478 Q790,440 850,470 T1010,460 V530Z" fill="#0b1426"/>'+rc(860,140,12,390,'#5a3b26')+rc(720,330,290,12,'#5a3b26')
    o+=rc(-420,160,300,380,'#4a3222',6)+rc(-400,180,260,340,'#33231a')+rc(1240,200,300,900,'#4a3222',6)
    return o
def nightlight(): return rg('nq',((0,'#ffd587',.80),(.35,'#ffbd63',.34),(1,'#ff9d3c',0)))+'<circle cx="230" cy="700" r="820" fill="url(#nq)"/>'
def desklamp(): # 탁자 위 스탠드. 갓 (210,640)
    return el(150,1112,120,18,'#120a04','opacity=".5" filter="url(#b10)"')+rc(70,1090,150,22,'#47625c',10)+ln('M142,1090 L96,880 L196,690','#47625c',17)+ln('M138,1086 L92,880 L190,694','#7fa199',4,.7)+'<circle cx="96" cy="880" r="16" fill="#33463f"/><path d="M150,650 Q196,590 262,624 L330,742 Q250,800 130,770Z" fill="#5a7d74"/><path d="M150,650 Q196,590 262,624 L276,650 Q206,640 146,690Z" fill="#8fb3a8" opacity=".7"/><path d="M130,770 Q250,800 330,742 Q240,744 130,770Z" fill="#fff3c4"/>'
def lowtable(y=1096): 
    return lg('lt',((0,'#a8683a'),(1,'#5f371b')))+f'<path d="M-700,{y} H1800 V2300 H-700Z" fill="url(#lt)"/><path d="M-700,{y} H1800 V{y+11} H-700Z" fill="#eab27c" opacity=".8"/>'+''.join(ln(f'M-700,{yy} Q540,{yy+14} 1800,{yy-6}','#3b2010',5,.28) for yy in range(y+70,y+900,80))
def writebook(): # 탁자 위 공책 (원근)
    return '<path d="M300,1218 L356,1106 H734 L800,1218Z" fill="#1e1006" opacity=".4" filter="url(#b10)" transform="translate(6,12)"/><path d="M296,1214 L352,1100 H734 L800,1214Z" fill="#d98e8a"/><path d="M304,1206 L358,1100 H546 L548,1206Z" fill="#fdf6e0"/><path d="M548,1206 L546,1100 H728 L790,1206Z" fill="#fff9e8"/><path d="M547,1100 V1206" stroke="#a98a62" stroke-width="4"/>'+''.join(ln(f'M{372-i*13},{1120+i*22} H{526+i*2}','#5b5e68',5,.55) for i in range(4))+''.join(ln(f'M{566},{1120+i*22} H{690+i*10-(i==2)*60}','#5b5e68',5,.55) for i in range(3))
def forearms(): # 탁자에 얹은 두 팔과 손. 왼쪽(화면) 손이 연필
    f=chk('cka'); o=f
    o+=ln('M246,1010 Q250,1170 372,1176','#8d5a48',118)+ln('M246,1010 Q250,1170 372,1176','url(#cka)',112)+ln('M838,1010 Q850,1176 742,1182','#8d5a48',118)+ln('M838,1010 Q850,1176 742,1182','url(#cka)',112)
    o+=f'<path d="M700,1132 Q650,1126 612,1150 L606,1196 Q660,1222 712,1226Z" fill="{SK}"/>'+''.join(fingers([(664,1148+i*18),(614,1150+i*17),(580,1156+i*17)],25) for i in range(4))
    return o
def penfist(): # 연필 쥔 손 (심 끝 0,0)
    o='<g transform="rotate(-116)"><path d="M0,0 L22,-8 H126 V8 H22Z" fill="#e8b23a"/><path d="M22,-8 H126 V-2 H22Z" fill="#f7d473"/><path d="M0,0 L22,-8 V8Z" fill="#ecd3ae"/><path d="M0,0 L8,-3 V3Z" fill="#2d2a2c"/><rect x="126" y="-8" width="14" height="16" fill="#e07d72"/></g>'
    return f'<path d="M-122,-36 Q-70,-70 -34,-50 L-10,-22 Q-30,20 -70,30 L-116,40Z" fill="{SK}"/>'+o+fingers([(-70,-44),(-36,-50),(-14,-24)],27)+fingers([(-78,-14),(-44,-22),(-18,-12)],27)+fingers([(-78,12),(-48,6),(-26,8)],26)
def bookstack(n,x=900,y=1090): return el(x+4,y+8,130,16,'#120a04','opacity=".45" filter="url(#b10)"')+''.join(rc(x-104+((i*37)%5)*4-8,y-24*(i+1),204,23,c,4)+rc(x-104+((i*37)%5)*4-8,y-24*(i+1),18,23,'#fff',4,'opacity=".4"')+rc(x-104+((i*37)%5)*4+176,y-24*(i+1)+3,20,17,'#fdf6e0',2) for i,c in ((i,('#d98e8a','#8fb3c9','#e0bf6a','#93b58c','#c79bc0')[i%5]) for i in range(n)))
# ---------- 12컷: 문가의 아버지 ----------
def doorway(): # 밝은 마당이 보이는 문
    o=G(T(-120,-120,1.25,farmyard()),'b10')+'<rect x="-700" y="-240" width="2500" height="2500" fill="#fff3cf" opacity=".34"/>'
    o+=rc(-700,-240,2500,300,'#b98a5a')+rc(-700,40,2500,34,'#6b4329')
    for x in(-620,930): o+=paperdoor(x,84,620 if x<0 else 420,1500,'#f7e8c4')
    o+=rc(-10,60,34,1600,'#6b4329')+rc(908,60,34,1600,'#6b4329')+rc(16,60,10,1600,'#a8764c')+rc(-700,1500,2500,800,'#8d6038')
    return o
def shyarm(): # 뒤통수를 긁는 팔 (머리 뒤에 놓음). 얼굴 좌표
    return chk('cks')+ln('M236,360 L398,196 L196,-60','#7a3b2c',128)+ln('M236,360 L398,196 L196,-60','url(#cks)',118)+f'<path d="M226,-10 L160,-100 L96,-110 L110,-30 L176,30Z" fill="{SK}"/>'+''.join(fingers([(176,-58+i*20),(132,-96+i*22),(98,-104+i*24)],27) for i in range(4))
def count(n): # 손가락으로 세기. 손바닥 가운데 (0,0)
    c,s=SK,SKS; o=chk('ckn')+ln('M-46,236 L20,452','url(#ckn)',122)+ln('M20,452 L8,120','#a97c6a',134)+ln('M20,452 L8,120','url(#ckn)',126)+ln('M-36,404 Q0,424 34,398 M-44,340 Q-24,356 -4,356','#8d5a48',6,.45)+f'<path d="M-62,96 H76 L86,146 H-56Z" fill="#c9604c"/><path d="M-62,96 H76 L86,146 H-56Z" fill="#7a3b2c" opacity=".35"/><path d="M-60,104 L-70,-30 Q-50,-74 0,-78 Q58,-74 70,-28 L70,104Z" fill="{c}"/>'
    up=((-50,-210,-14),(-16,-244,-4),(20,-236,6),(54,-196,16))
    for i,(x,h,a) in enumerate(up):
        if i<n: o+=fingers([(x,-46),(x+a*.6,-134),(x+a,h)],38,c,s)+el(x+a,h+2,11,14,'#f1cfae','opacity=".8"')
    if n==3: o+=fingers([(56,-40),(64,-84),(42,-44)],38,c,s)
    o+=f'<path d="M-56,98 L-62,-26 Q-44,-62 0,-66 Q50,-62 62,-24 L62,98Z" fill="{c}"/>'
    o+=(fingers([(-62,40),(-40,14),(24,-16)],40,c,s) if n==4 else fingers([(-62,44),(-26,8),(40,-22)],40,c,s))
    return o+ln('M-40,58 Q0,34 40,62 M-30,82 Q4,66 34,84',s,4,.5)
# ---------- 13컷: 메뉴판을 든 아버지 ----------
def menuheld(): # 앞에서 본, 두 손으로 세워 든 메뉴판. 가운데 (0,0)
    o='<path d="M-168,-112 L0,-128 L168,-112 V104 L0,120 L-168,104Z" fill="#5d2621" transform="translate(0,8)"/><path d="M-168,-112 L0,-128 V120 L-168,104Z" fill="#93423a"/><path d="M168,-112 L0,-128 V120 L168,104Z" fill="#a54f45"/><path d="M0,-128 V120" stroke="#5d2621" stroke-width="6"/><path d="M18,-108 L150,-96 V88 L18,100Z" fill="none" stroke="#e8c98f" stroke-width="4" opacity=".8"/>'+tx(84,12,40,'#f6dfae','메뉴판')
    for k in(-1,1): o+=''.join(fingers([(k*186,-30+i*28),(k*160,-34+i*28),(k*132,-30+i*28)],29) for i in range(4))
    return o
def heldarms(): # 메뉴판을 든 두 팔 (아버지 몸 앞). 메뉴판 가운데 기준
    o=chk('ckh')
    for k in(-1,1): o+=ln(f'M{k*246},-120 Q{k*300},90 {k*206},56','#a97c6a',100)+ln(f'M{k*246},-120 Q{k*300},90 {k*206},56','url(#ckh)',95)+f'<path d="M{k*214},-40 L{k*160},-46 L{k*156},84 L{k*210},92Z" fill="{SK}"/>'
    return o
def menupage(): # 아버지 눈으로 본 메뉴판
    o=woodtop('#d59a5b','#9c6230','#6b3d1c')+rc(60,150,980,1080,'#3b1a10',14,'opacity=".5" filter="url(#b22)"')+rc(40,120,1000,1090,'#93423a',18)+lg('mg',((0,'#fffaf0'),(1,'#f7e8c8')))+rc(74,152,932,1026,'url(#mg)',8)+rc(98,176,884,978,'none',4,'stroke="#c98f5a" stroke-width="5"')
    o+=tx(540,290,76,'#7a3b2c','메 뉴')+f'<path d="M250,322 H830" stroke="#c98f5a" stroke-width="5"/>'
    for i,(a,b) in enumerate(MENU): y=476+i*186; o+=tx(160,y,92,'#2f2622',a,KR,'start','letter-spacing="14"')+tx(930,y,54,'#7a5a44',b,KB,'end')+f'<path d="M160,{y+52} H930" stroke="#d9c09a" stroke-width="4" stroke-dasharray="4 12" stroke-linecap="round"/>'
    return o
def tracefinger(): # 글자를 짚는 아버지 손가락. 끝 (0,0), 아래에서
    c,s=SK,SKS
    o=chk('ckt')+f'<path d="M40,360 L300,330 L724,1814 L320,1860Z" fill="url(#ckt)"/><path d="M40,360 L110,352 L420,1850 L320,1860Z" fill="#43241c" opacity=".20"/><path d="M36,352 L302,320 L316,388 L52,420Z" fill="#c9604c"/><path d="M36,352 L302,320 L316,388 L52,420Z" fill="#7a3b2c" opacity=".35"/><path d="M54,372 L40,190 Q90,130 190,140 Q262,170 286,346Z" fill="{c}"/>'
    o+=fingers([(238,250),(232,176),(196,196)],54,c,s)+fingers([(192,240),(182,150),(148,176)],56,c,s)+fingers([(142,240),(128,140),(98,168)],56,c,s)+fingers([(92,250),(50,120),(6,14)],56,c,s)+'<path d="M-6,-8 q24,-6 32,20 q-14,14 -30,2Z" fill="#f1cfae" opacity=".9"/>'
    return o+fingers([(66,330),(60,270),(104,220)],54,c,s)+ln('M44,96 q14,-4 22,-14',s,5,.7)

# ---------- 11컷 뒤: 답장을 쓰다 지우는 전화기 ----------
def replyphone(): # 원점 = 전화기 가운데
    o='<rect x="-250" y="-450" width="500" height="900" rx="62" fill="#02050b" opacity=".5" filter="url(#b22)" transform="translate(14,26)"/><rect x="-250" y="-450" width="500" height="900" rx="62" fill="#10131a" stroke="#4b5362" stroke-width="6"/><clipPath id="rs"><rect x="-232" y="-432" width="464" height="864" rx="46"/></clipPath><g clip-path="url(#rs)">'+rc(-232,-432,464,864,'#e6ecf1')
    o+=rc(-232,-432,464,126,'#f7f9fb')+ln('M-232,-306 H232','#cfd8df',3)+ln('M-186,-385 l-16,16 l16,16','#41505e',6)+tx(0,-352,44,'#1f2933','준호',KR)
    o+=pill(0,-258,'2021년 5월 8일')+bubble(-196,-214,366,92,'#ffffff','식사는 하셨어요?',42)+tx(-180,-88,24,'#7f8c99','오후 12:30',KM,'start')
    o+=rc(-232,2,464,120,'#f7f9fb')+rc(-212,20,344,84,'#ffffff',26,'stroke="#c3ced6" stroke-width="3"')+'<circle cx="180" cy="62" r="34" fill="#b9c5cf"/><path d="M164,62 h30 m-13,-13 l13,13 l-13,13" stroke="#fff" stroke-width="6" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    o+=rc(-232,122,464,320,'#cdd6dd')+''.join(rc(-220+i*46.5,138+j*62,40,50,'#fbfcfd',8) for j in range(3) for i in range(10-(j>0)))+''.join(tx(-200+i*46.5,172+0*62,27,'#4a5663',c,KB) for i,c in enumerate('ㅂㅈㄷㄱㅅㅛㅕㅑㅐㅔ'))+''.join(tx(-200+i*46.5,234,27,'#4a5663',c,KB) for i,c in enumerate('ㅁㄴㅇㄹㅎㅗㅓㅏㅣ'))+''.join(tx(-200+i*46.5,296,27,'#4a5663',c,KB) for i,c in enumerate('ㅋㅌㅊㅍㅠㅜㅡ'))+rc(-100,326,200,50,'#fbfcfd',8)
    return o+'</g><circle cx="0" cy="-410" r="8" fill="#05070b"/>'
def typed(t): return tx(-190,80,50,'#1c2430',t,KB,'start')
