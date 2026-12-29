import sys,random; sys.path.insert(0,'/home/claude/shorts-videos/tools/story')
from art import *
KR='font-family="Noto Sans CJK KR" font-weight="900"'; PEN='font-family="Gaegu" font-weight="700"'
def led(x,y,t,s=60,c='#ffb347',w=None,h=None):
    w=w or s*.62*len(t)+50; h=h or s*1.4
    return f'<rect x="{x-w/2}" y="{y-h/2}" width="{w}" height="{h}" rx="10" fill="#0c0f14"/><rect x="{x-w/2+5}" y="{y-h/2+5}" width="{w-10}" height="{h-10}" rx="7" fill="none" stroke="#2b313c" stroke-width="4"/><text x="{x}" y="{y+s*.36}" {KR} font-size="{s}" fill="{c}" text-anchor="middle" letter-spacing="2">{t}</text>'
def body(main,inner,coat=True,h=1300,w=300,tie=None,vest=None):
    p=f'M-76,196 C-150,222 -{w-60},236 -{w-24},326 C-{w},420 -{w+6},620 -{w+8},{h} H{w+8} C{w+6},620 {w},420 {w-24},326 C{w-60},236 150,222 76,196 Q0,262 -76,196Z'
    i=str(abs(hash(main+inner))%9999)
    o=f'<path d="{p}" fill="{main}"/><clipPath id="bd{i}"><path d="{p}"/></clipPath><g clip-path="url(#bd{i})"><path d="M-{w+20},220 H-{w-110} Q-{w-60},520 -{w-90},{h} H-{w+20}Z" fill="#000" opacity=".22" filter="url(#b10)"/>'
    o+=f'<path d="M-84,196 L0,560 L84,196Z" fill="{inner}"/>' if coat else ''
    if vest: o+=f'<path d="M-130,206 L-20,520 V{h} H-{w-70} Q-{w-50},420 -190,240Z M130,206 L20,520 V{h} H{w-70} Q{w-50},420 190,240Z" fill="{vest}"/>'
    if tie: o+=f'<path d="M-20,262 H20 L14,300 L34,500 L0,548 L-34,500 L-14,300Z" fill="{tie}"/>'
    if coat and not vest: o+=f'<path d="M-96,200 L-20,560 L-70,520 L-150,380 L-126,330 L-160,250Z M96,200 L20,560 L70,520 L150,380 L126,330 L160,250Z" fill="#fff" opacity=".1"/><path d="M0,560 V{h}" stroke="#000" stroke-width="7" opacity=".4"/><circle cx="26" cy="640" r="11" fill="#000" opacity=".45"/><circle cx="26" cy="800" r="11" fill="#000" opacity=".45"/>'
    o+=f'<path d="M-{w-74},360 q-14,300 -6,{h} M{w-74},360 q14,300 6,{h}" stroke="#000" stroke-width="7" opacity=".28" fill="none"/></g>'
    o+=f'<path d="M-78,188 L-8,268 L-60,318 L-108,214Z M78,188 L8,268 L60,318 L108,214Z" fill="{inner}" stroke="#000" stroke-opacity=".18" stroke-width="3"/>'
    return o
def cap_hat(): return '<path d="M-146,-92 C-150,-210 -90,-250 0,-252 C90,-250 150,-210 146,-92 Q0,-140 -146,-92Z" fill="#233250"/><path d="M-148,-96 Q0,-146 148,-96 L146,-66 Q0,-116 -146,-66Z" fill="#17223a"/><path d="M-120,-74 Q0,-122 120,-74 Q70,-46 0,-50 Q-70,-46 -120,-74Z" fill="#0f1728"/><circle cx="0" cy="-150" r="17" fill="#c9a24a"/>'
def driver(**k): return body('#dfe6ee','#f4f7fa',tie='#33496f',vest='#26365a')+man_head(**k)+cap_hat()
def ym(**k):
    h=youngman_head(**k)
    for a,b in(('#b5545a','#9a5f52'),('#8d3338','#6a322c'),('fill="#f08f86" opacity=".4"','fill="#d98a6a" opacity=".22"'),('stroke="#2a2022" stroke-width="8"','stroke="#2a2022" stroke-width="12"')): h=h.replace(a,b)
    return h
def rider(**k): return body('#4d5a4a','#d9d4c8')+ym(**k)
def driverback(): return recolor(man_back(),'#26365a')+'<path d="M-64,-664 C-68,-772 68,-772 64,-664 Q0,-636 -64,-664Z" fill="#233250"/><path d="M-65,-676 Q0,-648 65,-676 L64,-656 Q0,-628 -64,-656Z" fill="#17223a"/>'
def newdriver(**k): return body('#dfe6ee','#f4f7fa',tie='#33496f',vest='#26365a')+ym(**k).replace('#1d1a20','#3a2b22')+cap_hat()
def ladyface(**k):
    s=grandma_head(**k)
    for a,b in(('#a9a4a8','#4b4147'),('#b8b3b7','#5a4e55'),('#8d888d','#352c31'),('stroke-width="13"','stroke-width="7"'),('#a9a5a5','#2c2728'),('stroke="#7c4437"','stroke="#b5545a"')): s=s.replace(a,b)
    return s
def lady(**k): return body('#5f9c97','#e8a9a0',vest='#4b8580')+ladyface(**k)
def runner(p):  # 옆모습, 오른쪽으로 달림. 발 기준 (0,0), 키 약 620
    sk='#d9a481'; L=lambda d,c,w:f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>'
    pant='#56606f'; leg={0:('M-6,-270 L58,-160 L34,-40','M-10,-270 L-52,-150 L-128,-96','M-30,-430 L-92,-350 L-40,-296','M-6,-430 L58,-360 L112,-410'),1:('M-6,-270 L14,-140 L-10,-16','M-10,-270 L20,-164 L-44,-92','M-30,-430 L-60,-336 L10,-310','M-6,-430 L26,-336 L88,-350')}[p]
    o='<ellipse cx="0" cy="6" rx="120" ry="16" fill="#060a14" opacity=".45" filter="url(#b10)"/>'
    x,y=map(float,leg[1].split('L')[-1].split(',')); X,Y=map(float,leg[0].split('L')[-1].split(','))
    o+=L(leg[2],'#477f7a',46)+L(leg[1],'#434c59',52)+f'<ellipse cx="{x-4}" cy="{y+10}" rx="36" ry="17" fill="#e9e4da" transform="rotate(38 {x} {y})"/>'
    o+=L(leg[0],pant,54)+f'<path d="M{X-28},{Y+2} h48 q34,4 36,24 h-84Z" fill="#fff8ec"/>'
    o+='<path d="M-62,-468 Q-10,-500 44,-462 Q62,-370 40,-250 Q-10,-232 -58,-252 Q-78,-370 -62,-468Z" fill="#5f9c97"/><path d="M-60,-300 Q-10,-282 46,-300 L40,-250 Q-10,-232 -58,-252Z" fill="#4b8580"/>'
    o+='<path d="M-40,-470 L-84,-300" stroke="#6b4a35" stroke-width="9"/><path d="M-138,-318 h84 l10,92 h-104Z" fill="#8a5d43"/><path d="M-128,-318 q32,-50 64,0" stroke="#6b4a35" stroke-width="8" fill="none"/>'
    e=leg[3].split('L')[-1].split(','); o+=L(leg[3],'#6cadA7',46)+f'<circle cx="{e[0]}" cy="{e[1]}" r="21" fill="{sk}"/>'
    o+=f'<path d="M-10,-510 h40 v44 h-40Z" fill="#b9835f"/><ellipse cx="20" cy="-556" rx="54" ry="60" fill="{sk}"/><path d="M70,-560 q16,12 2,20Z" fill="{sk}"/>'
    o+=''.join(f'<circle cx="{a}" cy="{b}" r="{r}" fill="#4b4147"/>' for a,b,r in((-30,-560,34),(-24,-600,36),(8,-624,34),(42,-612,26),(-32,-526,26)))
    o+='<path d="M44,-566 q8,-6 15,0" stroke="#2a1a14" stroke-width="6" fill="none" stroke-linecap="round"/><path d="M42,-582 q10,-8 20,-2" stroke="#3a2c2a" stroke-width="5" fill="none" stroke-linecap="round"/><path d="M48,-526 q10,8 18,0" stroke="#a8484a" stroke-width="6" fill="none" stroke-linecap="round"/><ellipse cx="38" cy="-540" rx="13" ry="8" fill="#e98b7c" opacity=".5"/>'
    return o
def head_sil(x,y,c='#2a3140',s=1): return f'<g transform="translate({x},{y}) scale({s})"><circle r="34" fill="{c}"/><path d="M-60,110 Q-56,34 0,34 Q56,34 60,110Z" fill="{c}"/></g>'
def bus(warm,opened=True,sign='막차'):
    lit,b1,b2=('#ffe2a6','#3f7f78','#e9e0cd') if warm else ('#dcefff','#336c78','#cfd9e0')
    o='<ellipse cx="200" cy="1262" rx="940" ry="30" fill="#04070f" opacity=".6" filter="url(#b10)"/>'
    o+=f'<path d="M-640,520 H930 Q1010,524 1022,620 L1040,980 V1200 H-640Z" fill="{b2}"/><path d="M-640,930 H1037 L1040,1200 H-640Z" fill="{b1}"/><path d="M-640,914 H1036 v18 H-640Z" fill="#f2b84b"/>'
    for x in(-720,-510,-300,-90,120,330,540): o+=f'<rect x="{x}" y="620" width="190" height="250" rx="16" fill="{lit}"/><rect x="{x}" y="620" width="190" height="46" rx="14" fill="#fff" opacity=".45"/>'
    o+=head_sil(-410,774,'#465066')+head_sil(-190,770,'#3b4356')+head_sil(20,770,'#3b4356')+head_sil(230,776,'#465066')+head_sil(620,772,'#3b4356')
    o+=f'<path d="M960,600 Q1000,606 1006,660 L1020,880 H960Z" fill="{lit}"/>'
    if opened: o+=f'<rect x="756" y="610" width="186" height="580" rx="10" fill="#1b2230"/><rect x="772" y="624" width="154" height="566" fill="{lit}"/><path d="M772,1060 h154 v40 h-154Z M772,1120 h154 v70 h-154Z" fill="#8b97a5"/><rect x="756" y="610" width="26" height="580" fill="#93a4b4"/><rect x="916" y="610" width="26" height="580" fill="#93a4b4"/><path d="M850,700 V1050" stroke="#e8b04a" stroke-width="10"/>'
    else: o+=f'<rect x="756" y="610" width="186" height="580" rx="10" fill="#1b2230"/><rect x="768" y="624" width="76" height="552" rx="8" fill="{lit}" opacity=".8"/><rect x="854" y="624" width="76" height="552" rx="8" fill="{lit}" opacity=".8"/>'
    o+=led(640,572,sign,54,w=190,h=70)
    for x in(-470,140): o+=f'<path d="M{x-100},1200 a100,100 0 0 1 200,0Z" fill="#10151f"/><circle cx="{x}" cy="1200" r="76" fill="#171b24"/><circle cx="{x}" cy="1200" r="40" fill="#9aa6b3"/><circle cx="{x}" cy="1200" r="15" fill="#4c5663"/>'
    o+='<rect x="1012" y="1040" width="30" height="50" rx="10" fill="#fff3c9"/><ellipse cx="1060" cy="1066" rx="180" ry="90" fill="#ffe9a8" opacity=".4" filter="url(#b22)"/>'
    return o
def street(warm,spring=False):
    a,b=('#1a1830','#4a3b56') if warm else ('#070c19','#1d2c45')
    o=f'<linearGradient id="sk" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient><rect x="-80" y="-140" width="1240" height="2200" fill="url(#sk)"/>'
    r=random.Random(5)
    o+='<path d="M-620,300 H-330 V1230 H-620Z" fill="#131d30"/><path d="M-330,120 H-80 V1230 H-330Z" fill="#0d1524"/><path d="M1160,260 H1430 V1230 H1160Z" fill="#0d1524"/><path d="M1430,170 H1700 V1230 H1430Z" fill="#111a2b"/><path d="M-80,180 H420 V1230 H-80Z" fill="#111a2b"/><path d="M420,320 H760 V1230 H420Z" fill="#0d1524"/><path d="M760,100 H1160 V1230 H760Z" fill="#131d30"/>'
    for x0,y0,n,m in((-50,220,9,5),(450,360,6,3),(790,140,7,7),(-600,340,5,4),(-310,160,4,7),(1180,300,5,5),(1450,210,5,6)):
        for i in range(n):
            for j in range(m):
                f=r.random(); o+=f'<rect x="{x0+i*50}" y="{y0+j*62}" width="30" height="40" fill="{"#e8b765" if f<.08 else "#1c2940"}"/>'
    o+='<path d="M-80,1190 H1160 V1300 H-80Z" fill="#3a4354"/>'+f'<linearGradient id="rd" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{"#6d6470" if warm else "#5d6b7e"}"/><stop offset="1" stop-color="#1b2230"/></linearGradient><path d="M-80,1290 H1160 V2060 H-80Z" fill="url(#rd)"/><path d="M-80,1290 H1160 v16 H-80Z" fill="#8d99a8"/>'
    return o
def stop(x=600): return f'<rect x="{x-8}" y="420" width="16" height="880" fill="#7e8a98"/><g transform="translate(0,130)"><rect x="{x-74}" y="230" width="148" height="110" rx="14" fill="#2f6fa8"/><path d="M{x-40},262 h80 v40 h-80Z" fill="#fff"/><circle cx="{x-22}" cy="308" r="9" fill="#fff"/><circle cx="{x+22}" cy="308" r="9" fill="#fff"/></g>'
def businside(warm):
    w1,w2,l=('#caa06a','#8a6338','#fff0c4') if warm else ('#a9bccb','#5b6c7c','#f0f9ff')
    o=f'<linearGradient id="bi" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{w1}"/><stop offset="1" stop-color="{w2}"/></linearGradient><rect x="-80" y="-140" width="1240" height="2200" fill="url(#bi)"/><path d="M-80,-140 H1160 V60 L840,240 H240 L-80,60Z" fill="{w1}"/><path d="M360,-140 H480 L470,230 H410Z M600,-140 H720 L670,230 H610Z" fill="{l}"/>'
    o+='<path d="M-80,300 L200,360 V860 L-80,960Z M1160,300 L880,360 V860 L1160,960Z" fill="#0f1a2c"/><path d="M330,380 H750 V840 H330Z" fill="#142036"/>'
    r=random.Random(2)
    for _ in range(22): x=r.choice([r.randint(-70,170),r.randint(350,720),r.randint(900,1130)]); o+=f'<rect x="{x}" y="{r.randint(420,780)}" width="16" height="24" fill="#e8b765" opacity=".6"/>'
    o+='<g stroke="#e8b04a" stroke-width="16" fill="none"><path d="M-80,210 L240,270 H840 L1160,210"/><path d="M250,270 V1300 M830,270 V1300"/></g>'
    for x in(330,450,630,750): o+=f'<path d="M{x},268 v90" stroke="#4a5564" stroke-width="9"/><circle cx="{x}" cy="388" r="30" fill="none" stroke="#f2efe6" stroke-width="12"/>'
    c='#7a4a4a' if warm else '#3f5f7d'
    for x,s in((60,1.2),(1020,1.2),(420,.8),(660,.8)): o+=f'<g transform="translate({x},1000) scale({s})"><rect x="-90" y="-120" width="180" height="420" rx="34" fill="{c}"/><rect x="-64" y="-150" width="128" height="60" rx="24" fill="{c}"/></g>'
    return f'<g filter="url(#b10)">{o}</g>'
def cockpit(warm):
    a='#4a3a35' if warm else '#26313f'; l='#ffd993' if warm else '#cfe6f7'
    o=f'<rect x="-80" y="-140" width="1240" height="2200" fill="{a}"/><path d="M-80,-140 H1160 V120 H-80Z" fill="{l}" opacity=".5"/><path d="M-80,200 H300 V900 H-80Z M780,200 H1160 V900 H780Z" fill="#101a2c"/><rect x="330" y="180" width="420" height="700" rx="30" fill="{l}" opacity=".22"/>'
    r=random.Random(8)
    for _ in range(16): o+=f'<circle cx="{r.choice([r.randint(-60,270),r.randint(800,1140)])}" cy="{r.randint(300,860)}" r="{r.randint(14,30)}" fill="{r.choice(["#e8b765","#d96b5b","#8fb8d8"])}" opacity=".5"/>'
    return f'<g filter="url(#b22)">{o}</g><g filter="url(#b10)"><rect x="300" y="430" width="480" height="800" rx="80" fill="#1d2633"/></g>'
def wheel(): 
    o='<ellipse cx="540" cy="1470" rx="430" ry="250" fill="none" stroke="#11151c" stroke-width="62"/><ellipse cx="540" cy="1460" rx="430" ry="250" fill="none" stroke="#39424f" stroke-width="10"/><path d="M540,1470 L160,1420 M540,1470 L920,1420 M540,1470 V1720" stroke="#1a2029" stroke-width="56"/><ellipse cx="540" cy="1480" rx="120" ry="80" fill="#242c38"/>'
    for k in(-1,1):
        x=540+k*330; o+=f'<path d="M{x+k*240},2200 Q{x+k*190},1480 {x+k*40},1370 L{x-k*50},1440 Q{x+k*40},1560 {x+k*60},2200Z" fill="#dfe6ee"/>'
        o+=f'<path d="M{x-60},1370 Q{x-60},1290 {x},1284 Q{x+62},1290 {x+60},1370 Q{x},1420 {x-60},1370Z" fill="{SK}"/>'+''.join(fingers([(x-42+i*28,1300),(x-44+i*29,1262),(x-40+i*27,1296)],27) for i in range(4))
    return o
def clock(t,w=False): 
    return f'<rect x="-80" y="-140" width="1240" height="2200" fill="#0e131b"/><path d="M-80,900 Q540,760 1160,900 V2060 H-80Z" fill="#1b222d"/><path d="M-80,900 Q540,760 1160,900" stroke="#3d4858" stroke-width="10" fill="none"/><ellipse cx="540" cy="640" rx="520" ry="330" fill="#ff8a3c" opacity=".16" filter="url(#b60)"/><rect x="150" y="430" width="780" height="380" rx="46" fill="#05070a" stroke="#323c4a" stroke-width="12"/><text x="540" y="712" {KR} font-size="250" fill="#ffa04d" text-anchor="middle">{t}</text><text x="540" y="712" {KR} font-size="250" fill="#ffa04d" text-anchor="middle" opacity=".6" filter="url(#b10)">{t}</text>'+''.join(f'<circle cx="{x}" cy="1010" r="34" fill="#0c1016" stroke="#3d4858" stroke-width="8"/><circle cx="{x}" cy="1010" r="13" fill="{c}"/>' for x,c in((240,'#59c98a'),(390,'#e8b04a'),(690,'#5a6675'),(840,'#d9584a')))
def desk(): return '<linearGradient id="dk" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#8397a6"/><stop offset="1" stop-color="#3b4a58"/></linearGradient><rect x="-80" y="-140" width="1240" height="2200" fill="url(#dk)"/>'
def note(x,y,r,t): return f'<g transform="translate({x},{y}) rotate({r})"><rect x="-190" y="-120" width="380" height="250" fill="#04070f" opacity=".35" filter="url(#b10)" transform="translate(10,16)"/><rect x="-190" y="-120" width="380" height="250" fill="#f3f1ea"/><path d="M-190,-120 h380 v54 h-380Z" fill="#c9574b"/><text x="0" y="-80" {KR} font-size="36" fill="#fff" text-anchor="middle">민원 접수</text><text x="0" y="30" {PEN} font-size="62" fill="#2f3850" text-anchor="middle">{t}</text></g>'
def simal(): 
    return f'<g transform="rotate(-3 540 800)"><rect x="210" y="330" width="660" height="960" fill="#04070f" opacity=".5" filter="url(#b22)" transform="translate(16,26)"/><rect x="210" y="330" width="660" height="960" fill="#fdfbf4"/><text x="540" y="470" {KR} font-size="92" fill="#1f2636" text-anchor="middle" letter-spacing="30">시말서</text><path d="M280,520 H800" stroke="#1f2636" stroke-width="5"/>'+''.join(f'<path d="M280,{y} H800" stroke="#c4cbd4" stroke-width="3"/>' for y in(640,740,840,940))+f'<g {PEN} font-size="56" fill="#26324f"><text x="290" y="625">막차가 3분 늦었습니다.</text><text x="290" y="725">다시는 늦지 않도록</text><text x="290" y="825">하겠습니다.</text></g></g>'
def penhand():
    o='<path d="M560,1000 L70,150 L-40,190 L330,1080Z" fill="#dfe6ee"/><path d="M96,140 L-56,196 L-40,236 L112,176Z" fill="#fff"/>'
    o+='<path d="M-190,-60 L30,-150" stroke="#23283a" stroke-width="20" stroke-linecap="round"/><path d="M-214,-50 L-184,-72 L-178,-54Z" fill="#c9a24a"/>'
    o+=f'<path d="M-70,-60 Q-40,-130 40,-110 Q110,-60 96,150 L-40,196 Q-90,60 -70,-60Z" fill="{SK}"/>'
    for i,(a,b) in enumerate(((-20,20),(6,50),(30,82))): o+=fingers([(40+i*8,-40+b),(-50+i*10,-20+b),(-86+i*16,2+b)],40)
    return o+fingers([(40,-86),(-50,-106),(-110,-66)],40)+fingers([(30,40),(-60,0),(-104,-40)],40)
def lobby():
    o='<rect x="-80" y="-140" width="1240" height="2200" fill="#0b1220"/><path d="M-620,-140 H1700 V1230 H-620Z" fill="#141e31"/><path d="M-40,-140 H60 V1230 H-40Z" fill="#0b1220"/>'
    for i in list(range(-5,-1))+list(range(11)):
        for j in range(8): o+=f'<rect x="{110+i*146}" y="{-90+j*108}" width="112" height="74" fill="#1b2840"/>'
    o+='<rect x="250" y="800" width="420" height="430" fill="#24344f"/><rect x="270" y="820" width="185" height="410" fill="#f7cf87" opacity=".75"/><rect x="465" y="820" width="185" height="410" fill="#f7cf87" opacity=".55"/><ellipse cx="460" cy="1040" rx="380" ry="300" fill="#ffc870" opacity=".28" filter="url(#b60)"/><path d="M200,770 H720 V806 H200Z" fill="#33455f"/>'
    o+='<linearGradient id="pv" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#6a6d79"/><stop offset="1" stop-color="#20283a"/></linearGradient><path d="M-80,1230 H1160 V2060 H-80Z" fill="url(#pv)"/><path d="M270,1232 H650 L860,1560 H120Z" fill="#ffcf85" opacity=".35" filter="url(#b22)"/>'
    return o
def winframe(): return '<path d="M-80,-140 H1160 V2060 H-80Z M110,180 V1190 Q110,1240 160,1240 H1160 V130 H160 Q110,130 110,180Z" fill="#2b3644" fill-rule="evenodd"/><path d="M110,180 V1190 Q110,1240 160,1240 H1160 M1160,130 H160 Q110,130 110,180" fill="none" stroke="#526173" stroke-width="14"/><path d="M260,130 L620,1240 H760 L400,130Z" fill="#fff" opacity=".07"/>'
def mirror(): return '<rect x="100" y="330" width="880" height="560" rx="110" fill="#10151d"/><rect x="126" y="356" width="828" height="508" rx="90" fill="#6b4a36"/>'
def button(): # 문 닫힘 단추와 손
    return '<rect x="-80" y="-140" width="1240" height="2200" fill="#26303d"/><path d="M-80,-140 H1160 V420 H-80Z" fill="#141c29" filter="url(#b22)"/><rect x="250" y="380" width="580" height="760" rx="50" fill="#39475a" stroke="#536377" stroke-width="10"/>'+f'<text x="540" y="500" {KR} font-size="74" fill="#dfe8f2" text-anchor="middle">앞문</text>'+f'<circle cx="540" cy="670" r="84" fill="#1c6b48"/><circle cx="540" cy="662" r="72" fill="#36a873"/><text x="540" y="686" {KR} font-size="60" fill="#fff" text-anchor="middle">열림</text><circle cx="540" cy="930" r="96" fill="#7c2a22"/><circle cx="540" cy="920" r="84" fill="#d9584a"/><text x="540" y="942" {KR} font-size="60" fill="#fff" text-anchor="middle">닫힘</text>'
def pointing():
    return '<path d="M120,900 L60,360 Q150,310 250,350 L330,900Z" fill="#dfe6ee"/><path d="M56,370 Q150,318 256,360 L262,410 Q150,366 60,424Z" fill="#fff"/>'+f'<path d="M72,370 L56,170 Q100,96 190,120 Q246,170 232,360 Q150,320 72,370Z" fill="{SK}"/>'+fingers([(84,190),(40,70),(4,-20)],50)+f'<path d="M-10,-34 q14,-18 28,-4 l4,22 q-16,12 -30,2Z" fill="#f2d3bd"/>'+fingers([(130,170),(112,96),(150,150)],48)+fingers([(172,180),(164,112),(190,166)],46)+fingers([(210,206),(208,146),(222,196)],42)+fingers([(70,270),(20,210),(60,160)],46)
def tree(x,s=1): 
    r=random.Random(int(x)); o=f'<path d="M{x-14},1150 Q{x-6},900 {x-30},560 M{x},900 Q{x+60},760 {x+130},640 M{x-8},800 Q{x-90},700 {x-160},600" stroke="#3a2a2c" stroke-width="{26*s}" fill="none" stroke-linecap="round"/>'
    for _ in range(70): a,b=r.gauss(0,130),r.gauss(0,95); o+=f'<circle cx="{x-10+a:.0f}" cy="{500+b:.0f}" r="{r.randint(22,50)}" fill="{r.choice(["#f4b9c6","#f9d3da","#e99fb2","#fbe3e6"])}" opacity=".8"/>'
    return o
