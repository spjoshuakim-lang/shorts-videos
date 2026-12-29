import sys,random,math; sys.path.insert(0,'/home/claude/shorts-videos/tools/story')
from art import *
BG='<rect x="-760" y="-240" width="2720" height="2500" fill="%s"/>'
G=lambda s,f='b10':f'<g filter="url(#{f})">{s}</g>'
def ln(d,c,w,o=1): return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/>'
def lg(i,st,v=1): return f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">'+''.join(f'<stop offset="{a}" stop-color="{c}"/>' for a,c in st)+'</linearGradient>'
# 빛: D 흐린 낮 · S 노을 · N 밤 · M 눈 갠 아침
DAY=dict(k='d',sky=('#aebccb','#dfe7ee'),wall=('#d3d2ca','#aeb5ba'),trim='#eef1f2',band='#96a1aa',gl=('#6b8096','#43566d'),lit='#e9edf0',snow=('#f7fafd','#d3deea'),sh='#9fb3cb',deep='#7d94b6',road=('#808b98','#525c6a'),rl='#9aa5b1',pl='#7f8890',leaf='#53695e',room=('#46546a','#2e3a4b'))
SUN=dict(k='s',sky=('#e79a72','#f8d6aa'),wall=('#e6bf97','#b98f7b'),trim='#fbe9d0',band='#b48a72',gl=('#a06a62','#f1b47a'),lit='#ffd592',snow=('#ffeedd','#cdb9d2'),sh='#a08dba',deep='#7d6b9c',road=('#9c8180','#62505d'),rl='#b99a94',pl='#94756c',leaf='#6c5f52',room=('#7a5248','#4b343a'))
NIG=dict(k='n',sky=('#0a1328','#22334f'),wall=('#3a4b66','#28364e'),trim='#62738e',band='#1f2b41',gl=('#141f33','#1d2b45'),lit='#ffd68a',snow=('#a6bad6','#5c7294'),sh='#475d80',deep='#2c3f60',road=('#33415a','#1b2433'),rl='#465672',pl='#202b3e',leaf='#22303a',room=('#c98f52','#80552f'))
MOR=dict(k='m',sky=('#f6c98e','#fdebc6'),wall=('#f7e0ba','#d9b68e'),trim='#fff6e2',band='#cda880',gl=('#b89a84','#ffe6b6'),lit='#fff0c4',snow=('#ffffff','#d5dff3'),sh='#a3b4da',deep='#7a8dbd',road=('#a79aa0','#74687a'),rl='#cfb5a4',pl='#b08f78',leaf='#7d8662',room=('#d9a56a','#9a6a40'))
COL={'red':('#d0452f','#8d2418','#ee8a70','#a93222'),'blue':('#3f7fb8','#234f7d','#8bbbe0','#2f659a'),'green':('#4f9a62','#2c6340','#97cfa3','#3c7d4e'),'steel':('#c3ccd3','#7e8a95','#f8fbfd','#a0abb5'),'yellow':('#ecb93f','#a87a1c','#ffe193','#cd9a2c'),'pink':('#e88fa2','#a9566b','#fbc6d0','#cc7388'),'mint':('#7cc4bb','#438078','#bfe8e2','#5ea59c'),'brown':('#9a6238','#5e381c','#c99469','#7c4c2a')}
def basin(c='red',cap=0,sh='#9fb3cb',snow='#ffffff'): # 엎어 놓은 고무 대야. 바닥 가운데 (0,0), 반너비 112, 높이 100
    a,b,h,m=COL[c]; i='bs'+c
    o=f'<ellipse cx="18" cy="12" rx="132" ry="32" fill="{sh}" opacity=".85" filter="url(#b4)"/>' if sh else ''
    o+=lg(i,((0,b),(.2,a),(.38,h),(.56,a),(1,b)),0)+f'<path d="M-102,-6 L-80,-80 Q0,-102 80,-80 L102,-6 Q0,28 -102,-6Z" fill="url(#{i})"/>'
    o+=ln('M-86,-56 Q0,-30 86,-56',m,4,.8)+ln('M-94,-31 Q0,-3 94,-31',m,4,.8)
    o+=f'<ellipse cx="0" cy="-81" rx="80" ry="17" fill="{a}"/><ellipse cx="0" cy="-83" rx="62" ry="12" fill="{h}" opacity=".6"/><ellipse cx="0" cy="-80" rx="58" ry="10" fill="{m}"/><ellipse cx="0" cy="-78" rx="52" ry="7.5" fill="{a}"/>'
    o+=f'<path d="M-113,-9 Q-112,-20 -101,-15 Q0,19 101,-15 Q112,-20 113,-9 Q113,3 100,7 Q0,40 -100,7 Q-113,3 -113,-9Z" fill="{a}"/><path d="M-113,-9 Q-113,3 -100,7 Q0,40 100,7 Q113,3 113,-9 Q100,-4 90,0 Q0,28 -90,0 Q-104,-4 -113,-9Z" fill="{b}" opacity=".65"/>'+ln('M-98,-9 Q0,24 98,-9',h,3.5,.8)
    o+=ln('M-62,-66 L-78,-20','#fff',9,.34)
    if cap: o+=f'<path d="M-128,14 Q-104,-12 -66,8 Q0,24 64,10 Q100,-14 128,12 Q112,44 0,48 Q-112,44 -128,14Z" fill="{snow}" filter="url(#b4)"/><path d="M-88,-78 Q-100,-124 -48,-131 Q0,-143 50,-130 Q100,-122 88,-76 Q80,-60 62,-69 Q44,-56 22,-67 Q0,-56 -24,-67 Q-46,-56 -62,-69 Q-80,-60 -88,-78Z" fill="#7f92c4" opacity=".6" transform="translate(5,2)" filter="url(#b4)"/><linearGradient id="cp" x1="0" y1="0" x2=".25" y2="1"><stop offset=".35" stop-color="#ffffff"/><stop offset="1" stop-color="#d3dcf1"/></linearGradient><path d="M-88,-78 Q-100,-124 -48,-131 Q0,-143 50,-130 Q100,-122 88,-76 Q80,-60 62,-69 Q44,-56 22,-67 Q0,-56 -24,-67 Q-46,-56 -62,-69 Q-80,-60 -88,-78Z" fill="url(#cp)"/>'
    return o
SOLE='M-21,-40 Q-25,-60 0,-62 Q25,-60 23,-38 Q22,-12 15,2 Q0,9 -13,2 Q-21,-12 -21,-40Z'; HEEL='M-14,14 Q0,8 15,14 Q19,42 0,47 Q-19,42 -14,14Z'
def fprint(P): # 아이 장화 발자국, 길이 약 110, 앞코가 위
    a,d='#ffffff',P['sh']; e=P['deep']; o=f'<g transform="translate(3,5)" fill="none" stroke="{a}" stroke-width="9" opacity=".9"><path d="{SOLE}"/><path d="{HEEL}"/></g><g fill="{d}"><path d="{SOLE}"/><path d="{HEEL}"/></g>'
    o+=f'<g stroke="{e}" stroke-width="5" fill="none" opacity=".85" stroke-linecap="round"><path d="M-19,-14 Q-26,-60 0,-60 Q18,-60 21,-48"/><path d="M-13,38 Q-17,22 -12,14 Q0,9 13,13"/></g>'
    st=' '.join(f'{(13 if j%2==0 else 5.5)*math.sin(j*math.pi/5):.1f},{-37-(13 if j%2==0 else 5.5)*math.cos(j*math.pi/5):.1f}' for j in range(10))
    return o+f'<polygon points="{st}" fill="{a}" opacity=".62"/><path d="M-12,-13 H13 M-11,-4 H12 M-9,24 H10 M-9,34 H9" stroke="{a}" stroke-width="4.5" opacity=".55" stroke-linecap="round"/>'
def bprint(P): # 어른 신발 자국, 길이 약 170
    s='M-27,-58 Q-31,-92 0,-94 Q32,-92 30,-54 Q29,-16 20,6 Q0,15 -17,6 Q-27,-16 -27,-58Z'; h='M-19,24 Q0,16 21,24 Q26,62 0,70 Q-25,62 -19,24Z'
    o=f'<g transform="translate(4,6)" fill="none" stroke="#fff" stroke-width="10" opacity=".9"><path d="{s}"/><path d="{h}"/></g><g fill="{P["sh"]}"><path d="{s}"/><path d="{h}"/></g><g stroke="{P["deep"]}" stroke-width="6" fill="none" opacity=".85" stroke-linecap="round"><path d="M-25,-26 Q-33,-92 0,-92 Q24,-92 28,-74"/><path d="M-18,56 Q-23,36 -17,24 Q0,17 18,23"/></g>'
    return o+'<path d="M-17,-70 L0,-78 L18,-70 M-19,-54 L0,-62 L21,-54 M-18,-38 L0,-46 L20,-38 M-15,-22 L0,-30 L17,-22 M-12,38 H13 M-12,51 H12" stroke="#fff" stroke-width="5" opacity=".5" stroke-linecap="round" fill="none"/>'
# 발자국 열한 개의 자리 (현관에서 창문 앞을 지나 한 바퀴)
FP=[(330,1030),(430,1050),(532,1040),(634,1030),(738,1044),(844,1070),(950,1058),(1040,1104),(948,1174),(826,1202),(702,1224)]
def fps(i): 
    x,y=FP[i]; a=FP[max(i-1,0)]; b=FP[min(i+1,10)]; return x,y,.40+.17*(y-1030)/194,math.degrees(math.atan2((b[1]-a[1])/.5,b[0]-a[0]))+90
RED={3:'red',4:'red',5:'red',6:'red'}
ALL={0:'blue',1:'steel',2:'green',3:'red',4:'red',5:'red',6:'red',7:'yellow',8:'pink',9:'mint',10:'brown'}
def veranda(x,y,w,h,P,lit=0,rail=1):
    o=f'<rect x="{x-12}" y="{y-12}" width="{w+24}" height="{h+24}" fill="{P["trim"]}"/><rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{P["lit"] if lit else "url(#gl)"}"/>'
    o+=f'<path d="M{x},{y} h{w*.13} q14,{h*.5} -6,{h} h-{w*.13-6}Z M{x+w},{y} h-{w*.13} q-14,{h*.5} 6,{h} h{w*.13-6}Z" fill="{P["trim"]}" opacity=".5"/>'
    for k in(.34,.67): o+=f'<rect x="{x+w*k-5}" y="{y}" width="10" height="{h}" fill="{P["trim"]}"/>'
    o+=f'<path d="M{x+w*.1},{y+h} L{x+w*.32},{y} h{w*.07} L{x+w*.17},{y+h}Z" fill="#fff" opacity=".13"/>'
    if rail:
        o+=f'<rect x="{x-20}" y="{y+h*.56}" width="{w+40}" height="{h*.5}" fill="{P["band"]}"/><path d="'+' '.join(f'M{x-6+j*22},{y+h*.6} V{y+h*1.02}' for j in range(int((w+20)/22)+1))+f'" stroke="{P["pl"]}" stroke-width="5" opacity=".7"/><path d="M{x-26},{y+h*.57} q30,-20 90,-14 t120,-2 t130,2 t{w-310},0 v18 H{x-26}Z" fill="{P["snow"][0]}"/>'
    return o
def shrub(x,y,s,P): return T(x,y,s,f'<ellipse cx="0" cy="6" rx="120" ry="18" fill="{P["sh"]}" opacity=".7" filter="url(#b4)"/><path d="M-110,0 Q-124,-70 -60,-84 Q-20,-120 34,-92 Q104,-90 112,0Z" fill="{P["leaf"]}"/><path d="M-116,-46 Q-104,-96 -58,-96 Q-18,-134 36,-106 Q104,-104 114,-44 Q92,-60 70,-46 Q46,-66 20,-48 Q-10,-70 -36,-48 Q-64,-64 -80,-44 Q-100,-56 -116,-46Z" fill="{P["snow"][0]}"/>')
def yard(P,cols,cap=0,fp=1,gp=None,lit=(),mid=''): # 오래된 아파트 앞마당 정면
    o=lg('wl',((0,P['wall'][0]),(1,P['wall'][1])),0)+lg('gl',((0,P['gl'][0]),(1,P['gl'][1])))+lg('sn',((0,P['snow'][0]),(1,P['snow'][1])))+lg('rd',((0,P['road'][0]),(1,P['road'][1])))+lg('sc',((0,'#e2e9f7'),(1,'#bfcbe6')))+BG%'url(#wl)'
    o+=f'<path d="M-760,540 H1960 V562 H-760Z M-760,206 H1960 V228 H-760Z" fill="{P["band"]}" opacity=".75"/><path d="M-760,562 H1960 V575 H-760Z M-760,228 H1960 V240 H-760Z" fill="#000" opacity=".1"/>'
    o+=f'<rect x="96" y="-240" width="320" height="800" fill="#000" opacity=".07"/>'
    for y in(-60,270): o+=f'<rect x="168" y="{y}" width="176" height="130" fill="{P["trim"]}"/><rect x="178" y="{y+10}" width="156" height="110" fill="{P["lit"] if "s" in lit else "url(#gl)"}"/><path d="M256,{y+10} v110" stroke="{P["trim"]}" stroke-width="9"/><path d="M160,{y+132} h192 v-14 q-90,-12 -192,2Z" fill="{P["snow"][0]}"/>'
    o+=veranda(540,262,450,226,P,'2' in lit)+veranda(540,-80,450,240,P,'3' in lit)+veranda(1070,262,450,226,P,'4' in lit)+veranda(1070,-80,450,240,P)+veranda(-560,262,450,226,P,'5' in lit)+veranda(-560,-80,450,240,P)+veranda(1640,262,450,226,P)+veranda(1640,-80,450,240,P,'6' in lit)
    for x_ in(-540,1110,1660): o+=f'<rect x="{x_-12}" y="590" width="424" height="276" fill="{P["trim"]}"/><rect x="{x_}" y="602" width="400" height="252" fill="{P["room"][0]}"/><path d="M{x_},602 h186 q12,126 0,252 h-186Z M{x_+400},602 h-186 q-12,126 0,252 h186Z" fill="{P["trim"]}" opacity=".7"/><path d="M{x_+60},602 q8,126 -4,252 M{x_+120},602 q8,126 -4,252 M{x_+280},602 q-8,126 4,252 M{x_+340},602 q-8,126 4,252" stroke="{P["band"]}" stroke-width="4" fill="none" opacity=".5"/><path d="M{x_-26},864 q60,-24 160,-14 t170,-2 t122,16Z" fill="{P["snow"][0]}"/>'
    o+=f'<rect x="30" y="-240" width="18" height="1210" fill="{P["pl"]}" opacity=".6"/><rect x="1560" y="-240" width="18" height="1210" fill="{P["pl"]}" opacity=".6"/>'
    # 현관
    o+=f'<rect x="126" y="604" width="262" height="372" fill="{P["pl"]}"/><rect x="142" y="618" width="230" height="358" fill="{P["lit"] if ("e" in lit) else P["room"][1]}"/><rect x="142" y="618" width="230" height="358" fill="url(#gl)" opacity=".5"/><path d="M257,618 V976 M142,700 H372" stroke="{P["trim"]}" stroke-width="12"/><path d="M142,618 H372 V976 H142Z" fill="none" stroke="{P["trim"]}" stroke-width="12"/><path d="M238,800 v64 M276,800 v64" stroke="{P["trim"]}" stroke-width="9" stroke-linecap="round"/>'
    o+=f'<path d="M84,572 H430 V606 H84Z" fill="{P["band"]}"/><path d="M76,576 Q120,540 220,546 T430,548 Q444,556 440,578 Q300,590 76,576Z" fill="{P["snow"][0]}"/>'
    o+=f'<rect x="462" y="-240" width="18" height="1210" fill="{P["pl"]}" opacity=".7"/>'
    # 1층 창
    o+=f'<rect x="526" y="586" width="484" height="286" fill="{P["trim"]}"/><rect x="540" y="600" width="456" height="258" fill="{"url(#rm)" if "1" in lit else P["room"][0]}"/>'+lg('rm',((0,'#ffe2a4'),(1,'#d99b58')))
    if gp: o+=f'<clipPath id="gw"><rect x="540" y="600" width="456" height="258"/></clipPath><g clip-path="url(#gw)">{T(772,736,.46,gp)}</g>'
    o+=f'<path d="M540,600 h70 q16,130 -10,258 h-60Z M996,600 h-70 q-16,130 10,258 h60Z" fill="{P["trim"]}" opacity=".72"/><path d="M560,600 q12,130 -4,258 M584,600 q14,130 -4,258 M976,600 q-12,130 4,258 M952,600 q-14,130 4,258" stroke="{P["band"]}" stroke-width="4" fill="none" opacity=".5"/><rect x="664" y="600" width="12" height="258" fill="{P["trim"]}"/><rect x="872" y="600" width="12" height="258" fill="{P["trim"]}"/><path d="M590,858 L720,600 h40 L630,858Z" fill="#fff" opacity=".14"/>'
    o+=f'<rect x="512" y="866" width="512" height="20" fill="{P["band"]}"/><path d="M506,870 Q540,842 640,850 T860,848 T1030,870Z" fill="{P["snow"][0]}"/><path d="M-760,906 H1960 V980 H-760Z" fill="{P["pl"]}"/>'
    # 바닥
    o+=f'<path d="M-760,972 H1960 V2300 H-760Z" fill="url(#rd)"/>'
    r=random.Random(6)
    for _ in range(130): x,y=r.randint(-700,1700),r.randint(1300,2040); o+=f'<path d="M{x},{y} q{r.randint(50,120)},{r.randint(-26,-8)} {r.randint(130,240)},{r.randint(-6,16)}" stroke="{P["rl"]}" stroke-width="{r.randint(3,8)}" fill="none" opacity=".35" stroke-linecap="round"/>'
    if cap: o+=f'<path d="M-760,968 H1960 V2300 H-760Z" fill="url(#sc)"/><path d="M-760,1420 Q200,1370 620,1430 T1960,1400 V2300 H-760Z" fill="{P["sh"]}" opacity=".22" filter="url(#b22)"/>'
    else:
        p='M226,986 Q420,956 700,968 T1290,964 Q1400,1120 1300,1268 Q1120,1350 880,1326 T560,1322 T300,1288 Q170,1170 226,986Z'
        o+=f'<path d="{p}" fill="{P["deep"]}" transform="translate(-4,16)"/><path d="{p}" fill="url(#sn)"/><path d="M-760,980 Q-120,950 40,972 Q100,990 60,1016 Q-160,1044 -760,1030Z" fill="url(#sn)"/><path d="M1460,980 Q1600,950 1960,968 V1030 Q1640,1046 1500,1016 Q1440,996 1460,980Z" fill="url(#sn)"/>'
        for x,y,a in((330,1190,90),(520,1290,120),(1090,1260,110),(610,1130,70),(420,1130,60)): o+=f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{a*.16}" fill="{P["sh"]}" opacity=".3" filter="url(#b10)"/>'
    o+=shrub(486,986,.62,P)+shrub(1050,980,.7,P)+shrub(1200,984,.8,P)+shrub(1400,978,.66,P)+shrub(1640,984,.8,P)+shrub(-120,980,.66,P)+shrub(-420,984,.8,P)+mid
    for i in sorted(range(11),key=lambda i:FP[i][1]):
        x,y,s,a=fps(i)
        if i in cols: o+=T(x,y,s,basin(cols[i],cap,P['sh'],P['snow'][0]))
        elif fp: o+=f'<g transform="translate({x},{y}) scale({s*.95:.2f},{s*.56:.2f}) rotate({a:.0f})">{fprint(P)}</g>'
    return o
# ---------- 인물 ----------
def guardhead(**k):
    s=man_head(**k)
    s=s.replace('stroke="#2c2728" stroke-width="13"','stroke="#5b5654" stroke-width="12"')
    s+='<path d="M-50,112 Q-30,92 -4,100 Q0,103 4,100 Q30,92 52,111 Q30,116 4,111 Q0,113 -4,111 Q-28,117 -50,112Z" fill="#8f8a86"/>'
    fur='#8f6d50'; o=''
    for k in(-1,1): o+=f'<path d="M{k*150},-120 Q{k*182},-20 {k*160},86 Q{k*142},116 {k*112},88 Q{k*134},0 {k*122},-96Z" fill="{fur}"/>'+''.join(ln(f'M{k*(150+4*math.sin(i))},{-90+i*24} q{k*8},10 {k*2},20','#c39c74',5,.8) for i in range(7))
    o+='<path d="M-148,-96 C-158,-222 -86,-266 0,-268 C86,-266 158,-222 148,-96 Q0,-150 -148,-96Z" fill="#3b4652"/><path d="M-60,-256 Q-86,-190 -78,-140 M60,-256 Q86,-190 78,-140" stroke="#2a333d" stroke-width="6" fill="none"/>'
    o+=f'<path d="M-146,-150 Q0,-214 146,-150 L148,-76 Q0,-128 -148,-76Z" fill="{fur}"/>'
    r=random.Random(3)
    for i in range(38): x=r.uniform(-134,134); y=-168+x*x*.0022+r.uniform(0,56); o+=ln(f'M{x:.0f},{y:.0f} q{r.uniform(-6,6):.0f},8 {r.uniform(-4,4):.0f},17','#c9a27a' if i%2 else '#5f4530',5,.85)
    return s+o
GC,GD,GL='#4a6152','#2b3b32','#7d9a86'
def parka(i='gk'):
    s=recolor(man_body(300,1500),GC)
    for a,b in(('#0e162c',GD),('#0b1226',GD),('#506596',GL),('#24335a','#3a4d41'),('#5a6d9c',GL),('#3a4a70','#5d7565'),('#8792ad','#8fa898'),('"jk"',f'"{i}"'),('#jk)',f'#{i})')): s=s.replace(a,b)
    return s+f'<g clip-path="url(#{i})"><path d="M-330,456 H330 V500 H-330Z" fill="#e3ea6d"/><path d="M-330,470 H330 V486 H-330Z" fill="#f7f8ee"/></g>'
def guard(**k): return parka()+guardhead(**k)
def body(main,inner,h=1300,w=290,line='#000',i='bd'):
    p=f'M-76,196 C-150,222 -{w-60},236 -{w-24},326 C-{w},420 -{w+6},620 -{w+8},{h} H{w+8} C{w+6},620 {w},420 {w-24},326 C{w-60},236 150,222 76,196 Q0,262 -76,196Z'
    o=f'<path d="{p}" fill="{main}"/><clipPath id="{i}"><path d="{p}"/></clipPath><g clip-path="url(#{i})"><path d="M-{w+20},220 H-{w-110} Q-{w-60},520 -{w-90},{h} H-{w+20}Z" fill="#000" opacity=".2" filter="url(#b10)"/><path d="M-84,196 L0,560 L84,196Z" fill="{inner}"/>'
    o+=f'<path d="M-96,200 L-20,560 L-74,520 L-152,380 L-128,330 L-162,250Z M96,200 L20,560 L74,520 L152,380 L128,330 L162,250Z" fill="#fff" opacity=".16"/><path d="M0,560 V{h}" stroke="{line}" stroke-width="7" opacity=".35"/>'+''.join(f'<circle cx="26" cy="{y}" r="12" fill="{line}" opacity=".45"/>' for y in(630,780,930))
    return o+f'<path d="M-{w-74},360 q-14,300 -6,{h} M{w-74},360 q14,300 6,{h}" stroke="{line}" stroke-width="7" opacity=".25" fill="none"/></g>'
def muffler(c,d,tail=1): 
    o=f'<path d="M-112,150 Q-126,214 -92,250 Q0,300 92,250 Q126,214 112,150 Q60,214 0,216 Q-60,214 -112,150Z" fill="{c}"/>'+''.join(ln(f'M{x},{212+abs(x)*-.28:.0f} q6,24 2,50',d,5,.6) for x in range(-90,100,20))
    if tail: o+=f'<path d="M30,236 L104,214 L120,470 L44,478Z" fill="{c}"/>'+ln('M40,300 L112,292 M42,350 L114,342 M44,400 L118,392',d,7,.6)+''.join(ln(f'M{50+j*14},478 v26',c,7) for j in range(5))
    return o
CC,CD,CL='#cf9632','#8d6118','#f0c878'
def ladyhead(**k):
    t=k.get('turn',0); s=alba_head(**k)
    for a,b in(('#17161b','#4a2f27'),('#1b191f','#5b3a2f'),('#66606e','#b08a72')): s=s.replace(a,b)
    s+=ln(f'M{-34+t},84 Q{-48+t},102 {-46+t},122 M{36+t},84 Q{50+t},102 {48+t},122','#c08a70',3.5,.75)+ln(f'M{-84+t},22 l-12,6 M{88+t},22 l12,6','#c08a70',3.5,.7)
    return s+'<circle cx="-114" cy="44" r="8" fill="#f2e3b0"/><circle cx="114" cy="44" r="8" fill="#f2e3b0"/>'
def lady(**k): return body(CC,'#efe6d8',line=CD)+muffler('#7a4b52','#54303a')+ladyhead(**k)
def gramphead(**k):
    s=man_head(**k).split('<path d="M-138,-8')[0].replace('stroke="#2c2728" stroke-width="13"','stroke="#efece7" stroke-width="13"').replace('stroke="#a9a5a5"','stroke="#c9c4bd"')
    w,g='#ece8e2','#c3bdb5'; o=''
    for k_ in(-1,1): o+=f'<path d="M{k_*122},-92 Q{k_*168},-84 {k_*158},-20 Q{k_*156},30 {k_*134},48 Q{k_*138},0 {k_*126},-30 Q{k_*112},-60 {k_*108},-104Z" fill="{w}"/>'+ln(f'M{k_*136},-70 q{k_*12},30 {k_*6},66 M{k_*124},-80 q{k_*10},26 {k_*8},52',g,4,.8)
    o+=ln('M-112,-88 Q-104,-140 -62,-160 M112,-88 Q104,-140 66,-160',w,20,.9)+''.join(ln(f'M{-104+i*5},{-112-i*11} Q{-20+i*6},{-186-i*4} {84-i*3},{-150+i*2}',w,6,.75) for i in range(4))+'<ellipse cx="16" cy="-118" rx="46" ry="16" fill="#fff" opacity=".14" filter="url(#b4)"/>'
    t=k.get('turn',0)
    o+=f'<g fill="#fff" fill-opacity=".07" stroke="#5d5148" stroke-width="7"><rect x="{-102+t}" y="-34" width="90" height="78" rx="34"/><rect x="{12+t}" y="-34" width="90" height="78" rx="34"/></g><path d="M{-12+t},-2 q12,-10 24,0 M{-102+t},-4 L-130,-10 M{102+t},-4 L130,-10" stroke="#5d5148" stroke-width="6.5" fill="none"/>'
    return s+o
def cardigan(i='cd'):
    o=body('#94434b','#ece5d6',line='#4d1d24',i=i)
    return o+''.join(ln(f'M{x},{300+abs(x)*.12:.0f} V1290','#b3626a',5,.35) for x in(-240,-200,-160,-120,120,160,200,240))
def gramp(**k): return cardigan()+gramphead(**k)
def grampout(**k): return body('#8b7a62','#94434b',line='#42382a',i='go')+'<path d="M-52,214 L0,330 L52,214 Q0,262 -52,214Z" fill="#ece5d6"/>'+muffler('#d8d2c4','#a59c8a')+gramphead(**k)
# 대야를 두 손으로 든 팔 (원점 = 대야 바닥 가운데)
def hold(col,sl,sd,hi,gl,gd,glove=0,s=2.7,up=0):
    o=''
    for k in(-1,1):
      if up: q=f'M{k*280},-104 L{k*408},74 L{k*342},-62'; o+=ln(q,sd,122)+ln(q,sl,110)+ln(f'M{k*318},-20 Q{k*350},20 {k*350},60 M{k*440},40 Q{k*410},30 {k*392},4',sd,7,.6)+ln(f'M{k*300},-140 Q{k*372},-70 {k*420},20',hi,8,.3)
      else: o+=f'<path d="M{k*232},-398 Q{k*396},-416 {k*448},-256 Q{k*476},-90 {k*402},-6 Q{k*360},34 {k*312},16 L{k*296},-170 Q{k*326},-226 {k*252},-268Z" fill="{sl}"/>'+ln(f'M{k*300},-180 Q{k*336},-226 {k*276},-262',sd,8,.75)+ln(f'M{k*420},-250 Q{k*372},-226 {k*340},-170 M{k*446},-150 Q{k*400},-140 {k*366},-90',sd,7,.55)+ln(f'M{k*300},-382 Q{k*400},-376 {k*424},-262',hi,9,.35)
    o+=T(0,0,s,basin(col,0,None))
    for k in(-1,1):
        o+=f'<path d="M{k*334},-176 Q{k*246},-196 {k*232},-140 L{k*226},10 Q{k*262},46 {k*334},16Z" fill="{gl}"/><path d="M{k*300},-178 Q{k*352},-186 {k*356},-150 L{k*352},10 Q{k*330},34 {k*304},20Z" fill="{sd}"/>'
        for i in range(4): o+=fingers([(k*292,-138+i*42),(k*228,-132+i*40),(k*(172+i*5),-116+i*37)],42,gl,gd)
        if glove: o+=''.join(f'<circle cx="{k*(176+i*5)}" cy="{-115+i*37}" r="17" fill="#c9503f"/>' for i in range(4))
    return o
GH=lambda c='red',up=0:hold(c,GC,GD,GL,'#e9e6df','#aaa698',1,up=up)
LH=lambda c='red',up=0:hold(c,CC,CD,CL,'#f3c8ab','#cf9576',up=up)
def full(head,coat,dk,pants,shoe,hs=.33,arms='',front=''): # 정면 전신. 발 가운데 (0,0), 키 약 620
    o='<ellipse cx="14" cy="2" rx="112" ry="17" fill="#33415c" opacity=".35" filter="url(#b10)"/>'
    o+=f'<path d="M-54,-262 L-48,-30 H-6 L0,-220 L6,-30 H48 L54,-262Z" fill="{pants}"/><path d="M-50,-36 h46 v28 q-6,10 -52,8 q-14,-8 6,-36Z M4,-36 h46 q20,28 6,36 q-46,2 -52,-8Z" fill="{shoe}"/>{arms}'
    o+=f'<path d="M-40,-470 C-86,-462 -98,-424 -102,-362 L-108,-232 Q0,-206 108,-232 L102,-362 C98,-424 86,-462 40,-470Z" fill="{coat}"/><path d="M0,-440 V-216" stroke="{dk}" stroke-width="5"/><path d="M-70,-400 q-10,80 -8,170 M70,-400 q10,80 8,170" stroke="{dk}" stroke-width="5" fill="none" opacity=".6"/>{front}'
    return o+T(0,-548,hs,head)
def arm(d,c,dk,w=44): return ln(d,dk,w+7)+ln(d,c,w)
BROOM='<path d="M84,-420 L196,-70" stroke="#8a6238" stroke-width="13" stroke-linecap="round"/>'+''.join(f'<path d="M{190+j*2},-92 Q{196+j*9},-50 {176+j*17},{-2+abs(j-3)*2}" stroke="{"#6d4c2a" if j%2 else "#a67a48"}" stroke-width="9" fill="none" stroke-linecap="round"/>' for j in range(8))+'<path d="M178,-96 L214,-108" stroke="#c9503f" stroke-width="10"/>'
def guardfull(**k):
    st='<path d="M-104,-352 Q0,-330 103,-352 L105,-322 Q0,-300 -106,-322Z" fill="#e3ea6d"/>'
    return full(guardhead(**k),GC,GD,'#3a4350','#23282f',front=st+BROOM+arm('M-84,-430 L-92,-330 L86,-332',GC,GD)+arm('M84,-430 L122,-360 L104,-346',GC,GD)+'<circle cx="104" cy="-344" r="21" fill="#e9e6df"/><circle cx="96" cy="-372" r="21" fill="#e9e6df"/>')
def ladyfull(b='blue',**k): return full(ladyhead(**k),CC,CD,'#5a4a4a','#3a2c2c',front=T(0,-455,.33,muffler('#7a4b52','#54303a',0).replace('150','40'))+(T(0,-250,.92,basin(b,0,None)) if b else '')+arm('M-84,-430 L-116,-340 L-88,-290',CC,CD)+arm('M84,-430 L116,-340 L88,-290',CC,CD)+'<circle cx="-84" cy="-286" r="19" fill="#f3c8ab"/><circle cx="84" cy="-286" r="19" fill="#f3c8ab"/>')
def manfull(c,d,hair='#1d1a20',b=None,**k):
    h=youngman_head(**k).replace('#1d1a20',hair).replace('#b5545a','#9a5f52')
    return full(h,c,d,'#454b58','#2a2c33',front=(T(0,-250,.92,basin(b,0,None)) if b else '')+arm('M-84,-430 L-116,-340 L-88,-290',c,d)+arm('M84,-430 L116,-340 L88,-290',c,d)+'<circle cx="-84" cy="-286" r="19" fill="#e8bb9c"/><circle cx="84" cy="-286" r="19" fill="#e8bb9c"/>')
def grampfull(p=0,**k):
    c,d='#8b7a62','#5b4e3c'; q=16 if p else -6
    leg=f'<path d="M-54,-262 L{-52-q},-30 H{-8-q} L0,-220 L{8+q},-30 H{52+q} L54,-262Z" fill="#5a5f6b"/>'
    o=full(gramphead(**k),c,d,'#5a5f6b','#3a2c26',hs=.33,front='<path d="M-30,-470 L0,-330 L30,-470Z" fill="#94434b"/>'+T(0,-455,.34,muffler('#d8d2c4','#a59c8a').replace('150','60'))+ln('M150,-330 L166,4','#6b4526',13)+ln('M150,-330 Q146,-362 118,-356','#6b4526',13)+arm('M-84,-430 L-122,-330 L-104,-256',c,d)+f'<circle cx="-103" cy="-244" r="20" fill="{SK}"/>'+arm('M84,-430 L136,-366 L146,-334',c,d)+f'<circle cx="148" cy="-330" r="22" fill="{SK}"/>')
    return o
def girlhead(eo=.95,mouth='open',uid='gi'):
    o=''.join(f'<path d="M{k*96},40 Q{k*176},60 {k*156},150 Q{k*140},186 {k*118},150 Q{k*120},100 {k*92},90Z" fill="#4a2f26"/><circle cx="{k*112}" cy="66" r="15" fill="#f4c02e"/>' for k in(-1,1))
    face='M-120,-20 C-126,60 -100,112 -56,134 C-24,150 24,150 56,134 C100,112 126,60 120,-20 C120,-150 -120,-150 -120,-20Z'
    o+=f'<path d="{face}" fill="url(#skW)"/><ellipse cx="-70" cy="72" rx="28" ry="18" fill="#f08f86" opacity=".55" filter="url(#b10)"/><ellipse cx="70" cy="72" rx="28" ry="18" fill="#f08f86" opacity=".55" filter="url(#b10)"/>'
    for s in(-1,1): o+=eye(s*52,34,60,eo,(0,0),lid='#2a1b1a',iris='#33201a',lash=7,uid=uid)
    o+=ln('M-76,-8 q22,-12 44,-3 M32,-11 q22,-9 44,3','#4a2f26',7)+ln('M-6,70 Q0,76 7,70','#c07e66',4)
    o+='<path d="M-34,88 Q0,98 34,88 Q26,130 0,130 Q-26,130 -34,88Z" fill="#a83f45"/><path d="M-26,92 Q0,100 26,92 Q0,108 -26,92Z" fill="#fff"/>' if mouth=='open' else ln('M-26,96 Q0,118 28,95','#a8484a',7)
    o+='<path d="M-120,0 C-128,-90 -70,-120 0,-122 C70,-120 128,-90 120,0 C104,-34 92,-44 70,-48 Q20,-30 -20,-44 Q-70,-48 -96,-28 Q-112,-14 -120,0Z" fill="#4a2f26"/>'
    o+='<circle cx="0" cy="-214" r="40" fill="#ee7f6d"/><path d="M-134,-34 C-142,-154 -72,-200 0,-200 C72,-200 142,-154 134,-34 Q0,-92 -134,-34Z" fill="#fff1d4"/>'+''.join(ln(f'M{x},{-70-(90-abs(x))*.2:.0f} Q{x*.8:.0f},-140 {x*.45:.0f},-190','#e6cf9f',5,.8) for x in range(-100,110,25))
    return o+'<path d="M-140,-30 Q0,-96 140,-30 L136,8 Q0,-58 -136,8Z" fill="#f6dba4"/>'
def girl(p=0,mouth='open',**k): # 정면 전신, 발 (0,0), 키 약 620
    c,d='#ee7f6d','#b9503f'; o='<ellipse cx="10" cy="2" rx="110" ry="16" fill="#8fa3c4" opacity=".6" filter="url(#b4)"/><path d="M-46,-160 L-42,-60 H-6 L0,-140 L6,-60 H42 L46,-160Z" fill="#5a5f86"/>'
    for s in(-1,1): o+=f'<path d="M{s*4},-84 H{s*50} V-34 Q{s*66},-14 {s*56},2 H{s*8} Q{s*2},-10 {s*4},-84Z" fill="#f6c22d"/><path d="M{s*6},-6 H{s*58} V6 H{s*8}Z" fill="#c98f17"/><path d="M{s*2},-88 H{s*54} V-72 H{s*3}Z" fill="#ffdc6b"/>'
    a=('M56,-300 L132,-352 L150,-450','M56,-300 L142,-330 L190,-418')[p]; b=('M-56,-300 L-128,-346 L-166,-430','M-56,-300 L-124,-356 L-140,-452')[p]
    for q in(a,b): x,y=q.split('L')[-1].split(','); o+=ln(q,d,60)+ln(q,c,52)+f'<circle cx="{x}" cy="{int(y)-10}" r="30" fill="#6fb7c4"/>'
    o+=f'<path d="M-60,-326 Q0,-352 60,-326 Q96,-240 116,-130 Q0,-94 -116,-130 Q-96,-240 -60,-326Z" fill="{c}"/><path d="M-116,-130 Q0,-94 116,-130 L120,-108 Q0,-70 -120,-108Z" fill="#fff1d4"/><path d="M0,-330 V-106" stroke="{d}" stroke-width="5"/><path d="M-70,-190 q22,10 42,4 M70,-190 q-22,10 -42,4" stroke="{d}" stroke-width="6" fill="none"/>'
    return o+T(0,-424,.8,girlhead(mouth=mouth,**k))
def grampback():
    s=recolor(man_back(),'#94434b')
    for a,b in(('stroke="#0e162c" stroke-width="6"','stroke="#94434b" stroke-width="1"'),('stroke="#5a6fa3" stroke-width="7"','stroke="#94434b" stroke-width="1"'),('#0b1226','#5c232b'),('#2a3a64','#7a333b'),('url(#hairB)','#e6e2db'),('#c9c7cb','#bdb7ae')): s=s.replace(a,b)
    return s+''.join(ln(f'M{x},{-560+abs(x)*.12:.0f} L{x*1.08:.0f},-268','#b3626a',3.5,.4) for x in range(-100,110,20))+ln('M-104,-272 Q0,-258 104,-272','#5c232b',5,.6)+'<ellipse cx="0" cy="-716" rx="37" ry="20" fill="#d9a481"/><ellipse cx="-6" cy="-721" rx="20" ry="9" fill="#eec5a4" opacity=".7"/>'
def wavehand(): # 흔드는 손(손등). 팔꿈치 (0,0)
    o=ln('M-120,-96 Q-60,20 0,-6 L-6,-170','#5c232b',98)+ln('M-120,-96 Q-60,20 0,-6 L-6,-170','#94434b',88)+f'<path d="M-52,-196 H42 L40,-168 H-50Z" fill="#7a333b"/><path d="M-40,-196 L-46,-274 Q-6,-300 38,-274 L32,-196Z" fill="{SK}"/>'
    for i,(x,h,a) in enumerate(((-34,-366,-10),(-11,-386,-3),(13,-382,4),(35,-356,12))): o+=fingers([(x,-262),(x+a*.6,-320),(x+a,h)],27)
    return o+fingers([(36,-216),(66,-250),(80,-286)],28)
def glasshand(): # 유리에 댄 손바닥 (바깥에서 봄)
    c,s='#efc3a2','#c08a68'; o=ln('M2,96 L34,300','#5c232b',134)+ln('M2,96 L34,300','#94434b',122)+'<path d="M-62,62 H62 L72,112 H-60Z" fill="#7a333b"/>'+''.join(ln(f'M{x},66 l4,40','#b3626a',4,.6) for x in range(-48,56,16))+f'<path d="M-60,70 L-66,-40 Q-50,-84 0,-88 Q56,-84 66,-36 L56,70Z" fill="{c}"/>'
    for x,h,a in((-48,-196,-12),(-16,-226,-4),(18,-222,5),(50,-190,14)): o+=fingers([(x,-50),(x+a*.6,-128),(x+a,h)],35,c,s)+f'<ellipse cx="{x+a}" cy="{h+4}" rx="12" ry="15" fill="#fbdcc4"/>'
    o+=fingers([(-56,30),(-96,-14),(-116,-66)],37,c,s)+f'<path d="M-52,56 L-58,-34 Q-40,-72 0,-76 Q48,-72 58,-32 L48,56Z" fill="{c}"/><ellipse cx="0" cy="20" rx="42" ry="34" fill="#fbdcc4" opacity=".8"/>'
    return o+ln('M-44,-24 Q0,-46 46,-22 M-40,8 Q0,-12 30,28',s,4,.6)
# ---------- 장면별 배경 ----------
def yblur(P,cols,tx,ty,s,f='b10',**k): return G(T(tx,ty,s,yard(P,cols,**k)),f)
def snowfloor(P,y,cy=60): # 가까운 눈밭
    o=lg('sf',((0,P['snow'][0]),(1,P['snow'][1])))+f'<path d="M-760,{y} Q200,{y-cy*.5} 560,{y-10} T1960,{y-20} V2300 H-760Z" fill="url(#sf)"/>'
    r=random.Random(8)
    for _ in range(26): x,yy,w=r.randint(-600,1680),r.randint(y+30,y+900),r.randint(60,190); o+=f'<ellipse cx="{x}" cy="{yy}" rx="{w}" ry="{w*.13:.0f}" fill="{P["sh"]}" opacity=".28" filter="url(#b10)"/>'
    for _ in range(130): x,yy=r.randint(-610,1690),r.randint(y+10,y+900); o+=f'<circle cx="{x}" cy="{yy}" r="{r.uniform(1.6,3.6):.1f}" fill="#fff" opacity=".9"/>'
    return o
def closeyard(P): # 1·8컷: 눈밭에 앉은 눈높이
    o=yblur(P,{},-560,-560,1.45,fp=0)+snowfloor(P,870)
    for x,y,s in((150,985,.62),(930,975,.6),(800,905,.42)): o+=T(x,y,s,basin('red',0,P['sh']))
    for x,y,s,a in((330,952,.42,70),(420,1010,.52,80),(1010,1060,.6,200)): o+=f'<g transform="translate({x},{y}) scale({s},{s*.5}) rotate({a})">{fprint(P)}</g>'
    return o
def back(x,y,s,hair,coat,long=0): # 구경하는 이웃의 뒷모습
    o=f'<path d="M-52,60 C-150,84 -196,120 -206,220 L-226,1100 H226 L206,220 C196,120 150,84 52,60Z" fill="{coat}"/><path d="M-120,170 q-20,300 -16,800 M120,170 q20,300 16,800" stroke="#000" stroke-width="8" opacity=".25" fill="none"/>'
    o+=f'<path d="M-40,20 H40 V84 Q0,110 -40,84Z" fill="#a97354"/><ellipse cx="0" cy="-40" rx="86" ry="98" fill="{hair}"/>'
    if long: o+=f'<path d="M-88,-50 Q-108,60 -76,104 H76 Q108,60 88,-50Z" fill="{hair}"/>'
    return G(T(x,y,s,o),'b4')
def windowbg(P,warm):
    a,b=('#ffe3ad','#b9793f') if warm else ('#5a6a7d','#2b3745')
    o=lg('wl',((0,P['wall'][0]),(1,P['wall'][1])),0)+BG%'url(#wl)'
    for y in range(-120,2060,150): o+=f'<path d="M-760,{y} H1960" stroke="{P["band"]}" stroke-width="4" opacity=".3"/>'
    for x_ in(-860,1140): o+=f'<rect x="{x_}" y="190" width="800" height="1040" fill="{P["trim"]}"/><rect x="{x_+34}" y="224" width="732" height="972" fill="{"#e2b478" if warm else "#4a5a6e"}"/><path d="M{x_+34},224 h350 q26,480 -6,972 h-344Z M{x_+766},224 h-350 q-26,480 6,972 h344Z" fill="#f2e8d6" opacity="{.8 if warm else .5}"/><path d="M{x_+110},224 q20,480 -8,972 M{x_+200},224 q20,480 -8,972 M{x_+290},224 q20,480 -8,972 M{x_+690},224 q-20,480 8,972 M{x_+600},224 q-20,480 8,972 M{x_+510},224 q-20,480 8,972" stroke="#b9a98c" stroke-width="5" opacity=".45" fill="none"/><rect x="{x_-30}" y="1230" width="860" height="40" fill="{P["band"]}"/><path d="M{x_-34},1236 q180,-40 420,-34 t480,34Z" fill="{P["snow"][0]}"/>'
    o+=f'<rect x="92" y="150" width="896" height="1120" fill="#1a2433" opacity=".35" filter="url(#b22)" transform="translate(8,16)"/><rect x="92" y="150" width="896" height="1120" fill="{P["trim"]}"/>'+lg('rr',((0,a),(1,b)))+'<rect x="132" y="190" width="816" height="1040" fill="url(#rr)"/>'
    i=f'<rect x="150" y="430" width="230" height="800" fill="#6b4a33"/><path d="M265,430 V1230" stroke="#3d2819" stroke-width="7"/><rect x="700" y="320" width="190" height="150" fill="#f4ead2"/><path d="M716,352 h158 M716,384 h158 M716,416 h158 M756,336 v120 M796,336 v120 M836,336 v120" stroke="#9c8a70" stroke-width="5"/><rect x="620" y="790" width="330" height="440" fill="#7d5a3c"/>'
    o+=f'<clipPath id="wc"><rect x="132" y="190" width="816" height="1040"/></clipPath><g clip-path="url(#wc)"><g filter="url(#b10)" opacity="{.85 if warm else .42}">{i}</g>'+('<ellipse cx="620" cy="260" rx="420" ry="330" fill="#fff0c0" opacity=".6" filter="url(#b60)"/>' if warm else '')+'</g>'
    return o
def windowfg(P,warm):
    o=f'<path d="M132,190 h118 q34,520 -22,1040 h-96Z M948,190 h-104 q-30,520 20,1040 h84Z" fill="#f7efe0" opacity="{.9 if warm else .62}"/>'+''.join(ln(f'M{x},196 q{d},520 {-d*.7:.0f},1030','#b9a98c',5,.45) for x,d in((160,20),(190,24),(220,28),(916,-18),(888,-22),(862,-24)))
    o+='<clipPath id="wd"><rect x="132" y="190" width="816" height="1040"/></clipPath><g clip-path="url(#wd)">'
    if not warm: o+='<g filter="url(#b4)" opacity=".42">'+T(330,1150,.9,basin('red',0,None))+T(560,1178,.95,basin('red',0,None))+T(800,1156,.9,basin('red',0,None))+'</g>'
    o+=f'<path d="M210,1230 L560,190 h150 L360,1230Z M430,1230 L770,190 h40 L470,1230Z" fill="#fff" opacity="{.08 if warm else .13}"/>'
    o+='<g fill="#fff" opacity=".5" filter="url(#b10)"><path d="M132,1230 V1060 Q190,1160 330,1190 L360,1230Z M948,1230 V1080 Q900,1170 780,1196 L760,1230Z M132,190 h170 Q180,220 132,330Z"/></g></g>'
    o+=f'<path d="M92,150 H988 V1270 H92Z M132,190 V1230 H948 V190Z" fill="{P["trim"]}" fill-rule="evenodd"/><path d="M132,190 H948 V1230 H132Z" fill="none" stroke="{P["band"]}" stroke-width="6" opacity=".7"/><rect x="262" y="190" width="26" height="1040" fill="{P["trim"]}"/><path d="M288,190 V1230" stroke="{P["band"]}" stroke-width="5" opacity=".6"/>'
    return o+f'<rect x="60" y="1262" width="960" height="42" fill="{P["band"]}"/><path d="M52,1268 Q110,1222 240,1232 T520,1226 T800,1230 T1030,1268Z" fill="{P["snow"][0]}"/>'
def printscene(P): # 7컷: 위에서 본 대야 자국과 작은 발자국
    o=lg('ps',((0,'#fdfaf4'),(1,'#d9dcea')))+BG%'url(#ps)'; r=random.Random(12)
    for _ in range(36): x,y,w=r.randint(-600,1680),r.randint(-100,2000),r.randint(80,240); o+=f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{w*.5:.0f}" fill="{r.choice(["#b9c5de","#ffffff","#cfd4e6"])}" opacity=".4" filter="url(#b22)"/>'
    for _ in range(230): x,y=r.randint(-610,1690),r.randint(-130,2050); o+=f'<circle cx="{x}" cy="{y}" r="{r.uniform(1.6,4.2):.1f}" fill="#fff"/>'
    o+='<radialGradient id="rg" cx=".5" cy=".46" r=".55"><stop offset="0" stop-color="#fffaf0"/><stop offset=".72" stop-color="#e9e6ee"/><stop offset="1" stop-color="#c3cbe0"/></radialGradient>'
    o+='<circle cx="548" cy="752" r="392" fill="#fff" opacity=".9" filter="url(#b10)"/><circle cx="540" cy="740" r="372" fill="#93a5c6"/><circle cx="546" cy="750" r="362" fill="url(#rg)"/><circle cx="540" cy="740" r="334" fill="none" stroke="#b4c0da" stroke-width="7" opacity=".7"/>'
    return o+T(530,740,2.05,f'<g transform="rotate(14)"><ellipse cx="0" cy="-6" rx="46" ry="76" fill="#c9d2e6" opacity=".55" filter="url(#b10)"/>{fprint(DAY)}</g>')
def reachhand(): # 망설이는 손 (오른쪽 아래에서)
    c,s='#f3c8ab','#cf9576'
    o=f'<ellipse cx="20" cy="70" rx="170" ry="60" fill="#8fa0c2" opacity=".45" filter="url(#b22)" transform="rotate(24)"/><path d="M150,-10 L520,150 L470,420 L90,130Z" fill="{CC}"/><path d="M150,-10 L206,14 L150,176 L90,130Z" fill="{CD}"/>'+ln('M300,70 Q280,170 300,270 M400,110 Q380,210 390,340',CD,8,.6)
    o+=f'<path d="M160,6 Q60,-60 -10,-56 L-46,10 Q-30,90 104,122Z" fill="{c}"/>'
    for a in(((-6,-40),(-86,-92),(-150,-104)),((-20,-12),(-116,-44),(-190,-42)),((-20,20),(-110,8),(-180,22)),((0,54),(-76,56),(-136,78))): o+=fingers(a,43,c,s)
    return o+fingers([(70,-26),(20,-96),(-30,-132)],44,c,s)+f'<path d="M150,4 Q60,-52 -4,-46 L-34,10 Q-20,78 98,112Z" fill="{c}"/>'+ln('M-2,-22 q-18,6 -20,20 M4,14 q-18,2 -22,16',s,4,.7)
def outside(): # 9컷 창밖
    P=MOR; o=lg('os',((0,'#dfe9f2'),(1,'#fff3dc')))+BG%'url(#os)'
    t=lambda x,y,s:T(x,y,s,'<path d="M-12,0 L-8,-190 H8 L12,0Z" fill="#7d6a5c"/>'+''.join(ln(d,'#7d6a5c',9) for d in('M0,-150 L-60,-240','M0,-120 L66,-226','M0,-180 L-10,-290'))+'<path d="M-96,-230 Q-90,-300 -20,-300 Q20,-350 70,-290 Q120,-270 96,-220 Q40,-250 0,-226 Q-50,-206 -96,-230Z" fill="#fff"/>')
    o+=G('<path d="M60,560 V330 H300 V560Z M330,560 V260 H640 V560Z M700,560 V350 H1000 V560Z" fill="#cbd3da"/><path d="M50,336 Q180,300 310,336Z M320,266 Q480,226 650,266Z M690,356 Q850,320 1010,356Z" fill="#fff"/>'+''.join(f'<rect x="{x}" y="{y}" width="26" height="34" fill="#a9b7c4"/>' for x in(90,150,210,360,430,500,570,730,800,870,940) for y in(390,460)),'b4')
    o+=G(t(470,640,1.0)+t(930,650,1.15))+'<path d="M-760,600 Q300,570 700,596 T1960,590 V2300 H-760Z" fill="#fffaf2"/><path d="M-760,760 Q300,720 760,756 T1960,740 V2300 H-760Z" fill="#eee4e6" opacity=".6" filter="url(#b22)"/>'
    car='<ellipse cx="0" cy="8" rx="240" ry="16" fill="#8fa3c4" opacity=".6" filter="url(#b10)"/><path d="M-220,-20 V-92 Q-210,-116 -150,-120 L-100,-190 H140 Q200,-186 210,-110 L216,-20Z" fill="#7f9db0"/><path d="M-136,-122 L-92,-176 H-10 V-122Z M10,-122 V-176 H130 Q170,-172 176,-122Z" fill="#dfeaf0"/><path d="M-226,-24 H222 V-6 H-226Z" fill="#55707f"/><circle cx="-130" cy="-8" r="36" fill="#2b323c"/><circle cx="130" cy="-8" r="36" fill="#2b323c"/><circle cx="-130" cy="-8" r="16" fill="#aeb8c2"/><circle cx="130" cy="-8" r="16" fill="#aeb8c2"/><path d="M-104,-194 Q20,-220 146,-194 L140,-180 H-98Z" fill="#fff"/>'
    case=lambda x,c,h:f'<rect x="{x}" y="{-h}" width="62" height="{h}" rx="9" fill="{c}"/><path d="M{x+18},{-h} v-22 h26 v22" stroke="#4a4038" stroke-width="7" fill="none"/><path d="M{x+16},{-h+8} v{h-16} M{x+46},{-h+8} v{h-16}" stroke="#000" stroke-width="4" opacity=".25"/>'
    o+=''.join(f'<g transform="translate({x},{y}) scale({k},{k*.5}) rotate({a})">{fprint(P)}</g>' for x,y,k,a in((930,872,.36,240),(852,900,.42,238),(880,960,.48,150),(640,1010,.52,262),(560,1050,.58,250)))
    return o+G(T(500,770,.86,car+case(250,'#a5653c',92)+case(322,'#4f7f86',74)),'b4')
def roomframe(): # 9컷 방 안쪽 벽과 창틀 (가운데는 뚫림)
    o='<path d="M-760,-240 H1960 V2300 H-760Z M120,150 V1150 H1000 V150Z" fill="#7b5a40" fill-rule="evenodd"/><path d="M-760,-240 H1960 V150 H-760Z" fill="#000" opacity=".12"/>'
    o+='<path d="M84,114 H1036 V1186 H84Z M120,150 V1150 H1000 V150Z" fill="#e9d8b8" fill-rule="evenodd"/><path d="M120,150 H1000 V1150 H120Z" fill="none" stroke="#a98a62" stroke-width="6"/><rect x="484" y="150" width="24" height="1000" fill="#e9d8b8"/><path d="M508,150 V1150" stroke="#a98a62" stroke-width="5"/>'
    o+='<path d="M120,150 h70 q22,400 -14,1000 h-56Z M1000,150 h-60 q-20,400 14,1000 h46Z" fill="#fff6e2" opacity=".8"/><path d="M40,1186 H1080 V1236 H40Z" fill="#c9a877"/><path d="M40,1236 H1080 V1256 H40Z" fill="#000" opacity=".22"/>'
    o+=T(930,1186,.9,'<path d="M-52,-84 H52 L40,0 H-40Z" fill="#b5623f"/><path d="M-58,-98 H58 V-78 H-58Z" fill="#cf7a52"/>'+''.join(ln(f'M0,-96 Q{x*.5},{-150} {x},{y}','#5d7f4a',7) for x,y in((-50,-180),(-10,-210),(40,-190)))+''.join(f'<circle cx="{x}" cy="{y}" r="22" fill="#e5594c"/><circle cx="{x-6}" cy="{y-6}" r="9" fill="#ff9a88"/>' for x,y in((-52,-188),(-12,-220),(42,-198))))
    o+='<rect x="1150" y="330" width="230" height="290" fill="#5c3f2a"/><rect x="1168" y="348" width="194" height="254" fill="#efe3cb"/>'+T(1265,500,.36,girlhead(uid='pic'))+'<path d="M1168,560 h194 v42 h-194Z" fill="#ee7f6d"/><rect x="1110" y="800" width="520" height="900" fill="#5c3f2a"/><rect x="1090" y="780" width="560" height="34" fill="#74523a"/><path d="M1130,960 h480 M1130,1130 h480" stroke="#3f2a1b" stroke-width="9"/><ellipse cx="1520" cy="560" rx="260" ry="240" fill="#ffd27a" opacity=".25" filter="url(#b60)"/><path d="M1460,560 h120 l36,110 h-192Z" fill="#ffe2a6"/><rect x="1512" y="670" width="16" height="110" fill="#3f2a1b"/><rect x="-420" y="280" width="260" height="190" fill="#5c3f2a"/><rect x="-402" y="298" width="224" height="154" fill="#cfdbe0"/><path d="M-402,452 l70,-84 l50,52 l44,-40 l60,72Z" fill="#8fa58c"/>'
    return o+ln('M760,1290 L812,2060','#5e3c20',22)+ln('M760,1290 Q742,1220 800,1214 Q836,1216 834,1250','#5e3c20',24)+ln('M764,1300 L812,2040','#9a6a40',6,.6)
def entrance(P): # 13컷 앞부분: 현관 앞. 대야를 걷어 낸 자리
    o=T(-30,-420,1.42,yard(P,{},cap=1,fp=0,gp=None,lit=('e','2')))
    for x,y,s,a in((470,1120,.95,96),(640,1160,1.05,100),(815,1214,1.12,112)): o+=T(x,y,s,f'<ellipse cx="6" cy="5" rx="120" ry="46" fill="#fff"/><ellipse rx="114" ry="42" fill="{P["deep"]}" opacity=".75"/><ellipse cx="3" cy="5" rx="110" ry="39" fill="{P["snow"][1]}"/><g transform="scale(.86,.46) rotate({a})">{fprint(P)}</g>')
    return o
# 14컷: 위에서 본 길
WAY=[(-440+i*196,640+66*math.sin(i*.72+.5)) for i in range(11)]
def wayang(i): a=WAY[max(i-1,0)]; b=WAY[min(i+1,10)]; return math.degrees(math.atan2(b[0]-a[0],a[1]-b[1]))
def topsnow():
    o='<linearGradient id="tp" x1="0" y1="1" x2=".7" y2="0"><stop offset="0" stop-color="#cfd9f0"/><stop offset=".5" stop-color="#f3f5fb"/><stop offset="1" stop-color="#fffaf0"/></linearGradient>'+BG%'url(#tp)'; r=random.Random(21)
    for _ in range(40): x,y,w=r.randint(-600,1680),r.randint(-140,2050),r.randint(80,240); o+=f'<ellipse cx="{x}" cy="{y}" rx="{w}" ry="{w*.4:.0f}" fill="{r.choice(["#b9c6e6","#ffffff","#ffe9c9"])}" opacity=".42" filter="url(#b22)" transform="rotate(-24 {x} {y})"/>'
    o+='<g filter="url(#b10)" opacity=".34">'+ln('M-700,1150 L500,300 M-250,830 L-60,420 M60,610 L420,640 M300,440 L380,160','#93a6d4',40)+ln('M500,1500 L1800,420 M900,1168 L1120,760 M1240,884 L1600,900 M1480,684 L1560,340','#93a6d4',36)+'</g>'
    for _ in range(280): x,y=r.randint(-610,1690),r.randint(-130,2050); o+=f'<circle cx="{x}" cy="{y}" r="{r.uniform(1.6,4):.1f}" fill="#fff"/>'
    for i,(x,y) in enumerate(WAY): o+=T(x,y,1,f'<circle cx="5" cy="7" r="88" fill="#fff"/><circle r="84" fill="#8fa2cf"/><circle cx="4" cy="6" r="80" fill="#e9eefa"/><circle cx="2" cy="3" r="72" fill="none" stroke="#b7c4e4" stroke-width="4"/><g transform="rotate({wayang(i):.0f}) translate({(-1)**i*9},4) scale(.98)">{fprint(MOR)}</g>')
    return o
def bigstep(i): # 할아버지 발자국 (0..8) 과 지팡이 자국
    k=i*1.18+.35; j=int(k); f=k-j; x=WAY[j][0]*(1-f)+WAY[j+1][0]*f; y=WAY[j][1]*(1-f)+WAY[j+1][1]*f; a=wayang(j); n=math.radians(a); d=182+(-1)**i*40
    return T(x+math.cos(n)*d,y+math.sin(n)*d,.98,bprint(MOR),a+(-1)**i*5)+(T(x+math.cos(n)*(d+112)+34,y+math.sin(n)*(d+112),1,'<circle cx="2" cy="3" r="16" fill="#fff"/><circle r="13" fill="#6f82b4"/><circle cx="2" cy="3" r="9" fill="#a3b4da"/>') if i%2==0 else '')

def frontsnow(P,ring=0,y=1072): # 인물 앞쪽 눈(무릎 아래를 가림)
    o=lg('fs',((0,P['snow'][0]),(1,P['snow'][1])))+f'<path d="M-760,{y+34} Q-60,{y+18} 180,{y+8} T560,{y-8} T960,{y+10} T1960,{y+26} V2300 H-760Z" fill="{P["sh"]}" opacity=".75" transform="translate(0,-9)" filter="url(#b4)"/><path d="M-760,{y+34} Q-60,{y+18} 180,{y+8} T560,{y-8} T960,{y+10} T1960,{y+26} V2300 H-760Z" fill="url(#fs)"/>'
    r=random.Random(5)
    for _ in range(24): x,yy,w=r.randint(-600,1680),r.randint(y+120,y+800),r.randint(70,200); o+=f'<ellipse cx="{x}" cy="{yy}" rx="{w}" ry="{w*.13:.0f}" fill="{P["sh"]}" opacity=".3" filter="url(#b10)"/>'
    for _ in range(110): x,yy=r.randint(-610,1690),r.randint(y+50,y+880); o+=f'<circle cx="{x}" cy="{yy}" r="{r.uniform(1.6,3.8):.1f}" fill="#fff" opacity=".9"/>'
    for x,yy,a in((92,1168,64),(1002,1196,110),(196,1262,250)): o+=f'<g transform="translate({x},{yy}) scale(.82,.42) rotate({a})">{fprint(P)}</g>'
    if ring: o+=f'<ellipse cx="546" cy="1142" rx="280" ry="70" fill="#fff"/><ellipse cx="540" cy="1136" rx="274" ry="66" fill="{P["deep"]}" opacity=".85"/><ellipse cx="546" cy="1144" rx="266" ry="60" fill="{P["snow"][1]}"/><ellipse cx="540" cy="1140" rx="190" ry="40" fill="{P["deep"]}" opacity=".45" filter="url(#b10)"/>'
    return o
