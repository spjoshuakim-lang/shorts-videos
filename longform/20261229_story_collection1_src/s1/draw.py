import sys,random; sys.path.insert(0,'/home/claude/shorts-videos/tools/story')
from art import *
KR='font-family="Noto Sans CJK KR" font-weight="900"'; KM='font-family="Noto Sans CJK KR" font-weight="500"'; PEN='font-family="Gaegu" font-weight="700"'
BG='<rect x="-80" y="-140" width="1240" height="2200" fill="%s"/>'
G=lambda s,f='b10':f'<g filter="url(#{f})">{s}</g>'
def ln(d,c,w): return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
def ym(**k):
    h=youngman_head(**k)
    for a,b in(('#b5545a','#9a5f52'),('#8d3338','#6a322c'),('fill="#f08f86" opacity=".4"','fill="#d98a6a" opacity=".22"'),('stroke="#2a2022" stroke-width="8"','stroke="#2a2022" stroke-width="12"')): h=h.replace(a,b)
    return h
JK='#a8532f'
def jacket(): 
    s=recolor(man_body(300,1500),JK)
    for a,b in(('#0e162c','#6d2f18'),('#0b1226','#6d2f18'),('#506596','#d98a5c'),('#24335a','#8f4425'),('#5a6d9c','#d98a5c'),('#3a4a70','#8f4425'),('#8792ad','#d9a27c')): s=s.replace(a,b)
    return s
def glove(s): return s.replace('#f3c8ab','#4a5a78').replace('#cf9576','#2c3850').replace('#f2d3bd','#4a5a78')
def callarm(sleeve,dark,land=False): # 화면 오른쪽 귀에 전화기. 얼굴 좌표(귀 130,12)
    c,s='#f3c8ab','#cf9576'
    o=f'<path d="M214,664 Q334,640 330,430 L262,150 Q206,128 160,170 L186,420 Q190,520 160,590 Q160,654 214,664Z" fill="{sleeve}"/><path d="M186,420 Q190,520 160,590 Q160,654 214,664 M330,430 Q300,400 262,396 M320,330 Q280,306 236,318" stroke="{dark}" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M262,150 Q206,128 160,170 L166,206 Q212,168 270,188Z" fill="{dark}"/>'
    o+=f'<path d="M168,160 L160,80 Q196,40 236,70 L256,148 Q210,132 168,160Z" fill="{c}"/>'
    if land: o+='<path d="M112,-56 Q150,-84 172,-50 L188,96 Q184,136 140,132 L96,140 Q82,112 100,100 L128,92 L118,-10 Q98,-28 112,-56Z" fill="#d9cdb8" stroke="#9c8f78" stroke-width="5"/>'
    else: o+='<rect x="112" y="-70" width="42" height="196" rx="14" fill="#191c23" stroke="#3a404c" stroke-width="4" transform="rotate(-7 133 28)"/>'
    for i in range(4): o+=fingers([(214,-6+i*31),(176,-14+i*31),(136,-6+i*31)],31,c,s)
    return o
def minsu(**k): return jacket()+ym(**k)
def ladyface(**k):
    s=grandma_head(**k)
    for a,b in(('#a9a4a8','#c3bfc4'),('#b8b3b7','#d6d2d6'),('#8d888d','#9d989f'),('stroke-width="13"','stroke-width="7"'),('stroke="#2c2728"','stroke="#8a8388"'),('stroke="#7c4437"','stroke="#b5545a"')): s=s.replace(a,b)
    return s
def granbody(h=1300,w=290):
    p=f'M-76,196 C-150,222 -{w-60},236 -{w-24},326 C-{w},420 -{w+6},620 -{w+8},{h} H{w+8} C{w+6},620 {w},420 {w-24},326 C{w-60},236 150,222 76,196 Q0,262 -76,196Z'
    o=f'<path d="{p}" fill="#efe3cf"/><clipPath id="gb"><path d="{p}"/></clipPath><g clip-path="url(#gb)"><path d="M-150,200 L-26,420 V{h} H-216 Q-196,430 -206,250Z M150,200 L26,420 V{h} H216 Q196,430 206,250Z" fill="#7d5a86"/>'
    for y in range(280,h,86): o+=f'<path d="M-216,{y} L-26,{y+30} M216,{y} L26,{y+30}" stroke="#5d4066" stroke-width="5" opacity=".7"/>'
    for x in(-150,-90,90,150): o+=f'<path d="M{x},230 V{h}" stroke="#a183aa" stroke-width="3" opacity=".6"/>'
    o+=f'<path d="M-{w+20},220 H-{w-90} Q-{w-50},520 -{w-70},{h} H-{w+20}Z" fill="#000" opacity=".2" filter="url(#b10)"/></g>'
    o+=f'<path d="M-76,192 Q-60,250 0,268 Q60,250 76,192 L100,214 Q70,290 0,304 Q-70,290 -100,214Z" fill="#e3b9b4"/>'
    for y in(470,600,730): o+=f'<circle cx="0" cy="{y}" r="12" fill="#c9a24a"/>'
    return o
def gran(**k): return granbody()+ladyface(**k)
# ---- 휴대폰 큰 화면 ----
def bigphone(inner,scr='#101a2c'):
    return f'<rect x="306" y="236" width="468" height="960" rx="64" fill="#04070f" opacity=".5" filter="url(#b22)" transform="translate(14,24)"/><rect x="306" y="236" width="468" height="960" rx="64" fill="#0b0d12" stroke="#4a5160" stroke-width="7"/><rect x="326" y="256" width="428" height="920" rx="48" fill="{scr}"/><circle cx="540" cy="284" r="10" fill="#05070b"/>{inner}'
def holdfing(gl=False): # 오른쪽 가장자리를 감싼 손가락, 왼쪽 엄지
    c,s='#e8b896','#b97f60'
    o=''.join(fingers([(866,770+i*82),(800,756+i*82),(738,764+i*82)],70,c,s) for i in range(4))
    return o
def palm():
    return f'<path d="M640,2060 Q700,1500 760,1230 Q820,900 850,700 Q930,690 930,800 L910,1180 Q900,1500 940,2060Z" fill="{JK}"/><path d="M420,1240 Q560,1160 860,730 Q920,740 910,820 L880,1230 Q800,1400 660,1420 Q460,1400 420,1240Z" fill="#d9a481"/><path d="M560,1420 Q720,1470 930,1240 L980,2060 H600Z" fill="{JK}"/><path d="M556,1424 Q726,1476 934,1236 L940,1300 Q760,1530 566,1494Z" fill="#6d2f18"/>'
def callscreen():
    o=f'<text x="540" y="440" {KM} font-size="40" fill="#a9b8d0" text-anchor="middle">전화가 왔어요</text><text x="540" y="540" {KR} font-size="80" fill="#fff" text-anchor="middle">오후 7:00</text><circle cx="540" cy="720" r="96" fill="#2b3a56"/><circle cx="540" cy="694" r="36" fill="#8fa3c4"/><path d="M470,776 Q476,738 540,738 Q604,738 610,776 Q540,824 470,776Z" fill="#8fa3c4"/><text x="540" y="888" {KR} font-size="50" fill="#fff" text-anchor="middle">모르는 번호</text>'
    for x,c,r in((430,'#d9584a',135),(650,'#36a873',0)): o+=f'<circle cx="{x}" cy="1040" r="58" fill="{c}"/><g transform="translate({x},1040) rotate({r})"><path d="M-26,-22 Q-34,8 -8,26 Q14,38 26,22 L12,6 L0,12 Q-10,6 -12,-4 L-4,-14 L-14,-30Z" fill="#fff"/></g>'
    return bigphone(o)
def logscreen(): return bigphone(f'<text x="368" y="390" {KR} font-size="52" fill="#fff">최근 통화</text><path d="M350,424 H730" stroke="#33425e" stroke-width="3"/>')
def logrow(i): 
    y=500+i*126; d=('11/20','11/21','11/22','11/23','11/24')[i]
    return f'<path d="M352,{y-34} q-4,24 18,38 q18,10 28,-4 l-12,-14 l-10,5 q-8,-6 -9,-14 l7,-8 l-9,-14Z" fill="#5fc48d"/><text x="420" y="{y}" {KM} font-size="36" fill="#c9d6ea">{d}</text><text x="730" y="{y}" {KR} font-size="38" fill="#fff" text-anchor="end">오후 7:00</text><path d="M350,{y+48} H730" stroke="#26334d" stroke-width="3"/>'
def lockscreen(d): return bigphone(f'<text x="540" y="560" {KM} font-size="46" fill="#a9b8d0" text-anchor="middle">12월 {d}일</text><text x="540" y="700" {KR} font-size="140" fill="#fff" text-anchor="middle">7:00</text><text x="540" y="860" {KM} font-size="38" fill="#7486a5" text-anchor="middle">새로운 알림 없음</text>','#0d1524')
def tabletop(): 
    o='<linearGradient id="tt" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#66788a"/><stop offset="1" stop-color="#2c3846"/></linearGradient>'+BG%'url(#tt)'
    for y in range(-100,2060,210): o+=f'<path d="M-80,{y} Q540,{y+30} 1160,{y-8}" stroke="#25303d" stroke-width="5" fill="none" opacity=".5"/>'
    return o+T(960,300,1.2,'<ellipse cx="6" cy="14" rx="96" ry="92" fill="#0a1019" opacity=".5" filter="url(#b10)"/><circle r="90" fill="#dfe4e8"/><circle r="74" fill="#5b3a26"/><path d="M-40,-30 q40,-30 80,0" stroke="#a87a58" stroke-width="7" fill="none"/>')+'<g transform="rotate(-24 120 1120)"><rect x="10" y="1040" width="170" height="56" rx="10" fill="#fdfbf4"/><path d="M30,1060 h120 M30,1078 h80" stroke="#8b97a5" stroke-width="5"/></g>'
# ---- 골목 ----
def alley(w=0):
    a,b=('#2a2240','#7a5560') if w else ('#081022','#22364f')
    o=f'<linearGradient id="as" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'+BG%'url(#as)'
    r=random.Random(12)
    for x,y,ww,c in((-660,520,340,'#18223a'),(-360,600,300,'#1c2740'),(-80,560,330,'#1a2438'),(220,480,280,'#16203200'[:7]),(470,600,300,'#1c2740'),(740,430,420,'#18223a'),(1150,560,330,'#1a2438'),(1460,480,300,'#162032')):
        o+=f'<path d="M{x-20},{y} L{x+ww/2},{y-110} L{x+ww+20},{y}Z" fill="{"#4a3a48" if w else "#0f1727"}"/><path d="M{x-20},{y-2} L{x+ww/2},{y-112} L{x+ww+20},{y-2} l-6,-20 L{x+ww/2},{y-136} L{x-14},{y-22}Z" fill="#dfe8f2" opacity=".85"/><rect x="{x}" y="{y}" width="{ww}" height="700" fill="{"#54424c" if w else c}"/>'
        for i in range(2): o+=f'<rect x="{x+50+i*130}" y="{y+80}" width="80" height="90" fill="{"#ffd890" if (w or r.random()<.35) else "#26344e"}"/><path d="M{x+90+i*130},{y+80} v90 M{x+50+i*130},{y+125} h80" stroke="#10182a" stroke-width="6"/>'
    o+=f'<path d="M-80,860 H1160 V1240 H-80Z" fill="{"#7d6460" if w else "#3b4860"}"/>'
    for j in range(5):
        for i in range(-4,13): o+=f'<rect x="{-80+i*150-(j%2)*70}" y="{872+j*74}" width="142" height="66" rx="8" fill="{"#8f746a" if w else "#48566f"}" opacity="{.5+.4*r.random():.2f}"/>'
    o+='<path d="M-80,862 Q200,836 520,854 T1160,850 V828 Q800,816 500,830 T-80,834Z" fill="#eef4fb"/>'
    o+=f'<linearGradient id="ag" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{"#d9c2b4" if w else "#a9bace"}"/><stop offset="1" stop-color="{"#5a4850" if w else "#2f3f58"}"/></linearGradient><path d="M-80,1230 Q500,1210 1160,1234 V2060 H-80Z" fill="url(#ag)"/>'
    return o
def lamp(x,on=1): return f'<rect x="{x-9}" y="250" width="18" height="1000" fill="#2a3242"/><path d="M{x},260 Q{x},200 {x-90},206" stroke="#2a3242" stroke-width="16" fill="none"/><path d="M{x-150},226 Q{x-110},180 {x-66},226Z" fill="#39455a"/><ellipse cx="{x-108}" cy="232" rx="38" ry="14" fill="#fff3c9"/><path d="M{x-140},236 L{x-470},1290 H{x+230} L{x-76},236Z" fill="#ffd98c" opacity=".17" filter="url(#b22)"/><ellipse cx="{x-108}" cy="240" rx="150" ry="110" fill="#ffd98c" opacity=".5" filter="url(#b22)"/>'
def scooter(): # 옆모습, 바퀴 바닥 y=0, 폭 약 560
    o='<ellipse cx="10" cy="4" rx="300" ry="20" fill="#060a14" opacity=".5" filter="url(#b10)"/>'
    for x in(-170,190): o+=f'<circle cx="{x}" cy="-66" r="66" fill="#151922"/><circle cx="{x}" cy="-66" r="38" fill="#9aa6b3"/><circle cx="{x}" cy="-66" r="13" fill="#434d5a"/>'
    o+='<path d="M190,-70 L150,-330" stroke="#8b97a5" stroke-width="18" stroke-linecap="round"/><path d="M-250,-150 Q-200,-240 -60,-232 L20,-120 H110 L130,-300 Q190,-310 196,-250 L170,-90 Q120,-66 40,-74 H-90 Q-100,-150 -180,-150Z" fill="#3f7f8c"/><path d="M-250,-150 Q-200,-240 -60,-232 L-48,-214 Q-190,-216 -240,-140Z" fill="#8cc3cb"/><path d="M-226,-232 Q-120,-276 -20,-240 L-30,-216 H-210Z" fill="#20242e"/>'
    o+='<path d="M150,-330 L104,-362 M150,-330 L172,-300" stroke="#20242e" stroke-width="16" stroke-linecap="round"/><circle cx="196" cy="-288" r="22" fill="#fff3c9"/><rect x="-300" y="-430" width="190" height="186" rx="14" fill="#c98a2c"/><rect x="-300" y="-430" width="190" height="44" rx="12" fill="#e2a945"/><path d="M-300,-330 h190" stroke="#8f5f18" stroke-width="6"/><path d="M-300,-430 q90,-26 190,0 v-10 q-90,-26 -190,0Z" fill="#eef4fb"/>'
    o+='<path d="M-96,-276 Q-100,-350 -40,-352 Q18,-350 14,-276Z" fill="#e9e4da"/><path d="M-20,-330 Q22,-320 16,-278 H-30Z" fill="#39455a"/>'
    return o
def standing(call=True): # 뒷모습 민수
    s=recolor(man_back(),JK)
    for a,b in(('#0e162c','#6d2f18'),('#5a6fa3','#d98a5c'),('#0b1226','#6d2f18'),('#2a3a64','#8f4425'),('#c9c7cb','#3a3540')): s=s.replace(a,b)
    if call: s+=ln('M118,-520 L168,-500 L92,-640','#6d2f18',62)+ln('M118,-520 L168,-500 L92,-640',JK,54)+'<rect x="60" y="-708" width="20" height="80" rx="7" fill="#191c23"/><circle cx="80" cy="-664" r="23" fill="#e2b08c"/>'
    return s
# ---- 복도 ----
def corridor():
    o='<linearGradient id="cr" x1="0" x2="1"><stop offset="0" stop-color="#6f8191"/><stop offset="1" stop-color="#a9b8c4"/></linearGradient>'+BG%'url(#cr)'+'<path d="M-80,-140 H1160 V90 H-80Z" fill="#c9d6df"/><rect x="220" y="-60" width="640" height="70" rx="20" fill="#fff"/><path d="M-80,1060 H1160 V2060 H-80Z" fill="#55636f"/>'
    for x,n in((-20,'301'),(700,'302')): o+=f'<rect x="{x}" y="230" width="340" height="850" fill="#33586a"/><rect x="{x+26}" y="256" width="288" height="824" fill="#3f6a7e"/><rect x="{x+110}" y="330" width="120" height="58" rx="6" fill="#e9eef2"/><text x="{x+170}" y="374" {KR} font-size="42" fill="#33424f" text-anchor="middle">{n}</text><rect x="{x+36}" y="660" width="36" height="110" rx="10" fill="#c9d1d8"/>'
    return G(o)
def bagfront(): return '<path d="M-90,-150 Q-90,-240 0,-240 Q90,-240 90,-150" stroke="#8d6a42" stroke-width="16" fill="none"/><path d="M-170,-150 H170 L156,260 H-156Z" fill="#c89a62"/><path d="M-170,-150 H-110 L-104,260 H-156Z" fill="#9a713f" opacity=".6"/><path d="M-170,-150 H170 l-4,34 H-166Z" fill="#dcb47e"/><rect x="-60" y="-60" width="130" height="150" fill="#fdfbf4"/><path d="M-40,-30 h90 M-40,0 h90 M-40,30 h56" stroke="#9aa6b3" stroke-width="7"/>'+''.join(fingers([(-52+i*34,-268),(-52+i*34,-232),(-50+i*33,-206)],34,'#f3c8ab','#cf9576') for i in range(4))+f'<path d="M-90,-262 Q0,-310 100,-262 L240,-150 Q330,-190 340,-330 L250,-400 Q160,-420 -60,-330Z" fill="{JK}"/><path d="M-90,-262 Q0,-310 100,-262 L84,-306 Q0,-346 -72,-310Z" fill="#6d2f18"/>'
# ---- 할머니 방 ----
def frame(x,y,s=1,face=True):
    f='' if not face else '<clipPath id="fr"><rect x="-82" y="-106" width="164" height="212"/></clipPath><g clip-path="url(#fr)">'+T(0,-6,.44,recolor(man_body(300,700),'#5b7d99')+ym(eo=.75,mouth='smile',uid='son').replace('#1d1a20','#2f2622'))+'</g>'
    return T(x,y,s,f'<rect x="-104" y="-128" width="208" height="256" rx="6" fill="#04070f" opacity=".4" filter="url(#b10)" transform="translate(8,12)"/><rect x="-104" y="-128" width="208" height="256" rx="6" fill="#7a5233"/><rect x="-88" y="-112" width="176" height="224" fill="#dfe8ea"/>{f}<path d="M-88,-112 h70 L-88,60Z" fill="#fff" opacity=".16"/>')
def room(w,fr=True):
    a,b,c=('#c99a68','#9a6c45','#ffe0a0') if w else ('#8d9aa2','#5d6b76','#cfe0ec')
    o=f'<linearGradient id="rm" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient>'+BG%'url(#rm)'
    for x in range(-620,1700,120):
        for y in range(-100,1200,140): o+=f'<path d="M{x},{y} q14,-20 28,0 q-14,20 -28,0Z" fill="{c}" opacity=".14"/>'
    o+=f'<rect x="60" y="180" width="330" height="430" fill="#14203a"/><g fill="#eef4fb" opacity=".8">'+''.join(f'<circle cx="{x}" cy="{y}" r="6"/>' for x,y in((110,240),(180,330),(260,260),(330,400),(130,470),(230,520),(350,560),(300,210)))+f'</g><g stroke="{"#e9cfa3" if w else "#c3ced6"}" stroke-width="18" fill="none"><rect x="60" y="180" width="330" height="430"/><path d="M225,180 V610 M60,395 H390"/></g>'
    o+=f'<rect x="740" y="620" width="560" height="640" fill="{"#7a5233" if w else "#4b4f58"}"/><rect x="720" y="600" width="600" height="34" fill="{"#95683f" if w else "#5f646e"}"/><path d="M760,800 H1280 M760,980 H1280" stroke="#000" stroke-opacity=".3" stroke-width="8"/>'
    if fr: o+=frame(900,470,.98)
    o+='<rect x="-330" y="250" width="200" height="270" fill="#f4ead2"/><rect x="-330" y="250" width="200" height="62" fill="#b8574a"/><path d="M-306,350 h152 M-306,390 h152 M-306,430 h152 M-306,470 h100" stroke="#a8957a" stroke-width="9" stroke-dasharray="16 12"/>'
    o+='<rect x="1390" y="250" width="150" height="330" rx="18" fill="#6b4a33"/><circle cx="1465" cy="330" r="54" fill="#f4ead2"/><path d="M1465,330 V292 M1465,330 L1492,346" stroke="#3d2819" stroke-width="7" stroke-linecap="round"/><rect x="1425" y="410" width="80" height="140" rx="8" fill="#3d2819"/><path d="M1465,412 V500" stroke="#d9b56a" stroke-width="5"/><circle cx="1465" cy="508" r="18" fill="#d9b56a"/>'
    o+=f'<path d="M-80,1240 H1160 V2060 H-80Z" fill="{"#8a5f39" if w else "#49525c"}"/>'
    if w: o+='<ellipse cx="560" cy="200" rx="620" ry="420" fill="#ffd27a" opacity=".38" filter="url(#b60)"/>'
    return G(o,'b4')
def bowl(x,y,s=1,rice=True):
    return T(x,y,s,'<ellipse cx="0" cy="66" rx="90" ry="14" fill="#2a1608" opacity=".45" filter="url(#b4)"/>'+('<path d="M-84,-26 Q-70,-92 0,-96 Q70,-92 84,-26Z" fill="#fffdf6"/><path d="M-50,-60 q10,-8 20,0 M-8,-78 q10,-8 20,0 M30,-54 q10,-8 20,0 M-16,-46 q10,-8 20,0" stroke="#d9d0bc" stroke-width="5" fill="none"/>' if rice else '')+'<path d="M-98,-30 Q-92,62 -40,66 H40 Q92,62 98,-30 Q0,-6 -98,-30Z" fill="#eef1ee"/><path d="M-94,2 Q0,30 94,2" stroke="#5a86a8" stroke-width="7" fill="none"/>')
def table():
    o='<path d="M-60,1130 H1140 L1240,1330 H-160Z" fill="#a5673a"/><path d="M-60,1130 H1140 l8,18 H-68Z" fill="#d99a62"/><path d="M-160,1330 H1240 V1390 H-160Z" fill="#70421f"/><path d="M-160,1390 H1240 V2060 H-160Z" fill="#4a2c1a"/>'
    o+=bowl(290,1170,1.05)+bowl(790,1170,1.05)
    for x in(420,920): o+=f'<path d="M{x},1130 L{x+16},1262 M{x+24},1128 L{x+44},1260" stroke="#c9ccd2" stroke-width="8" stroke-linecap="round"/>'
    o+=T(540,1180,.75,'<ellipse cx="0" cy="30" rx="120" ry="42" fill="#eef1ee"/><ellipse cx="0" cy="22" rx="96" ry="30" fill="#c8503a"/><path d="M-60,14 q30,-26 60,0 t60,4" stroke="#f0c9a0" stroke-width="12" fill="none"/>')
    return o
def photoscene(): # 액자와 유선전화, 전화번호 쪽지
    o='<linearGradient id="ps" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#8a6240"/><stop offset="1" stop-color="#d6a56b"/></linearGradient>'+BG%'url(#ps)'+'<ellipse cx="300" cy="260" rx="560" ry="460" fill="#ffd68a" opacity=".5" filter="url(#b60)"/><path d="M-80,1080 H1160 V2060 H-80Z" fill="#7a4c2b"/><path d="M-80,1080 H1160 V1104 H-80Z" fill="#c08450"/>'
    o+=frame(370,690,2.35)
    p='<ellipse cx="0" cy="150" rx="190" ry="24" fill="#2a1608" opacity=".5" filter="url(#b10)"/><path d="M-150,-10 H150 L190,140 Q0,164 -190,140Z" fill="#d9cdb8"/><path d="M-150,-10 H150 l8,28 H-158Z" fill="#efe5d2"/>'
    for i in range(3):
        for j in range(4): p+=f'<rect x="{-64+i*46}" y="{26+j*27}" width="34" height="19" rx="6" fill="#f8f3e8" stroke="#a89a80" stroke-width="2"/>'
    p+='<path d="M-196,-50 Q-200,-96 -130,-96 H130 Q200,-96 196,-50 L190,-20 Q150,-6 120,-24 L108,-52 H-108 L-120,-24 Q-150,-6 -190,-20Z" fill="#cbbda4" stroke="#9c8f78" stroke-width="5"/>'
    o+=T(820,1000,.95,p)
    o+=f'<g transform="translate(812,640) rotate(4)"><rect x="-150" y="-110" width="300" height="230" fill="#2a1608" opacity=".35" filter="url(#b10)" transform="translate(8,12)"/><rect x="-150" y="-110" width="300" height="230" fill="#fff6cf"/><rect x="-46" y="-132" width="92" height="40" fill="#f0d58c" opacity=".85"/><text x="0" y="0" {PEN} font-size="74" fill="#33405e" text-anchor="middle">우리 아들</text><path d="M-104,56 q20,-22 36,0 t36,0 t36,0 t36,0 t36,0" stroke="#33405e" stroke-width="7" fill="none" stroke-linecap="round"/></g>'
    return o
