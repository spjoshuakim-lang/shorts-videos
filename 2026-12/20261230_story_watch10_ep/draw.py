import sys,random,math; sys.path.insert(0,'/home/claude/shorts-videos/tools/story')
from art import *
KR='font-family="Noto Sans CJK KR" font-weight="900"'; KB='font-family="Noto Sans CJK KR" font-weight="700"'; KM='font-family="Noto Sans CJK KR" font-weight="500"'; PEN='font-family="Gaegu" font-weight="700"'; SER='font-family="Noto Serif CJK KR" font-weight="700"'
BG='<rect x="-700" y="-240" width="2500" height="2500" fill="%s"/>'
G=lambda s,f='b10':f'<g filter="url(#{f})">{s}</g>'
def ln(d,c,w,o=1): return f'<path d="{d}" stroke="{c}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round" opacity="{o}"/>'
def lg(i,st,v=1): return f'<linearGradient id="{i}" x1="0" y1="0" x2="{0 if v else 1}" y2="{1 if v else 0}">'+''.join(f'<stop offset="{a}" stop-color="{c}"/>' for a,c in st)+'</linearGradient>'
def rg(i,st,cx=.5,cy=.5,r=.5): return f'<radialGradient id="{i}" cx="{cx}" cy="{cy}" r="{r}">'+''.join(f'<stop offset="{a}" stop-color="{c}" stop-opacity="{o}"/>' for a,c,o in st)+'</radialGradient>'
def rc(x,y,w,h,c,r=0,x2=''): return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}" {x2}/>'
def el(x,y,a,b,c,x2=''): return f'<ellipse cx="{x}" cy="{y}" rx="{a}" ry="{b}" fill="{c}" {x2}/>'
def tx(x,y,s,c,t,f=KR,a='middle',x2=''): return f'<text x="{x}" y="{y}" {f} font-size="{s}" fill="{c}" text-anchor="{a}" {x2}>{t}</text>'
def hand(t,x,y,s,c='#2f3442',seed=1,j=1.0,gap=.86,sp=.42,o=1):
    r=random.Random(seed); out=''; X=x
    for ch in t:
        if ch==' ': X+=s*sp; continue
        out+=f'<text x="0" y="0" transform="translate({X+s*.4:.1f},{y+r.uniform(-.05,.05)*s*j:.1f}) rotate({r.uniform(-6,6)*j:.1f}) scale({1+r.uniform(-.06,.08)*j:.2f},{1+r.uniform(-.06,.08)*j:.2f})" {PEN} font-size="{s}" fill="{c}" text-anchor="middle" opacity="{o}">{ch}</text>'; X+=s*gap
    return out
pol=lambda r,a:(r*math.sin(math.radians(a)),-r*math.cos(math.radians(a)))
# ---------- 손목시계 (문자판 반지름 200, 원점 = 가운데) ----------
LE,LD,LH='#8a5230','#58311a','#b87a4e'
def strap(up=1,dn=1,L=640):
    o=lg('lth',((0,LD),(.22,LE),(.62,'#9c6139'),(1,LD)),0)
    for q,on in((-1,up),(1,dn)):
        if not on: continue
        o+=f'<path d="M-104,{q*196} L-88,{q*L} Q0,{q*(L+16)} 88,{q*L} L104,{q*196}Z" fill="url(#lth)"/>'+ln(f'M-84,{q*250} L-70,{q*(L-6)} M84,{q*250} L70,{q*(L-6)}','#e2b98c',5,.75).replace('stroke-linejoin="round"','stroke-dasharray="18 12"')+f'<path d="M-104,{q*196} L-101,{q*262} Q0,{q*280} 101,{q*262} L104,{q*196}Z" fill="#000" opacity=".28"/>'
        if q>0: o+=''.join(f'<ellipse cx="0" cy="{y}" rx="9" ry="12" fill="#2b160b"/>' for y in range(360,L-20,74))
    return o
def dial():
    o=rg('dl',((0,'#fffcf3',1),(.7,'#f7ecd3',1),(1,'#e2d0aa',1)))+'<circle r="202" fill="url(#dl)"/><circle r="198" fill="none" stroke="#b79c6c" stroke-width="3" opacity=".6"/>'
    for i in range(60):
        a=i*6; (x1,y1),(x2,y2)=pol(192 if i%5 else 192,a),pol(182 if i%5 else 160,a); o+=f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="#4a3a2a" stroke-width="{3 if i%5 else 9}" stroke-linecap="round"/>'
    for t,a in(('12',0),('3',90),('6',180),('9',270)): x,y=pol(124,a); o+=tx(round(x,1),round(y+21,1),60,'#3c2f24',t,SER)
    return o
def hnd(L,w,c='#26313f',tail=26): return f'<path d="M{-w/2},{tail} L{-w*.72:.1f},{-L*.55:.1f} L0,{-L} L{w*.72:.1f},{-L*.55:.1f} L{w/2},{tail}Z" fill="{c}" stroke="{c}" stroke-width="3" stroke-linejoin="round"/><path d="M0,{tail} V{-L*.9:.0f}" stroke="#fff" stroke-width="2" opacity=".35"/>'
HH=hnd(112,15); MH=hnd(166,11)
def ang(h,m): return (h%12)*30+m*.5,m*6
def hands(h,m): a,b=ang(h,m); return f'<g transform="translate(4,7)" opacity=".28"><g transform="rotate({a})">{HH}</g><g transform="rotate({b})">{MH}</g></g><g transform="rotate({a})">{HH}</g><g transform="rotate({b})">{MH}</g><circle r="13" fill="#26313f"/><circle r="5" fill="#d9dde0"/>'
def case(crown=1):
    o='<circle cx="12" cy="24" r="246" fill="#05070c" opacity=".42" filter="url(#b22)"/>'
    o+=lg('ms',((0,'#f7fafb'),(.35,'#c3cad0'),(.62,'#8b949c'),(1,'#dfe4e8')))
    for sx in(-1,1):
        for sy in(-1,1): o+=f'<path d="M{sx*96},{sy*178} L{sx*150},{sy*176} L{sx*138},{sy*262} Q{sx*122},{sy*276} {sx*104},{sy*262}Z" fill="url(#ms)" stroke="#7b848c" stroke-width="3"/>'
    if crown: o+='<path d="M230,-15 h16 v30 h-16Z" fill="#9aa3aa"/>'+rc(244,-29,34,58,'url(#ms)',7,'stroke="#7b848c" stroke-width="3"')+''.join(f'<path d="M248,{y} h26" stroke="#6f7880" stroke-width="3.5"/>' for y in range(-21,26,8))
    o+='<circle r="240" fill="url(#ms)" stroke="#7b848c" stroke-width="3"/><circle r="216" fill="#767f87"/><circle r="209" fill="#e9edf0"/>'
    return o
GLASS='<path d="M-160,-96 A188,188 0 0 1 60,-176 A230,230 0 0 0 -112,-20Z" fill="#fff" opacity=".34"/><path d="M96,150 A180,180 0 0 0 168,62" fill="none" stroke="#fff" stroke-width="10" opacity=".4" stroke-linecap="round"/>'
def watch(h=8,m=30,up=1,dn=1,L=640,hd=1): return strap(up,dn,L)+case()+dial()+(hands(h,m) if hd else '')+GLASS
SECH='<path d="M0,44 V-172" stroke="#c0392b" stroke-width="5" stroke-linecap="round"/><circle r="9" fill="#c0392b"/>'
# ---------- 꼬리표 ----------
PAP=('#f3e3bd','#dcc592')
def string(d,w=7): return ln(d,'#7b2d26',w+3,.35)+ln(d,'#b5473c',w)
def minitag(x,y,r=0,s=1): return T(x,y,s,'<path d="M-40,-24 L-26,-40 H26 L40,-24 V46 H-40Z" fill="#f3e3bd" stroke="#c2a76c" stroke-width="3"/><circle cy="-26" r="6" fill="#8a6b3a"/><path d="M-24,-2 h48 M-24,14 h40 M-24,30 h44" stroke="#8d7a55" stroke-width="5" stroke-linecap="round" opacity=".7"/><path d="M-40,8 H40" stroke="#b59a63" stroke-width="3"/>',r)
# ---------- 벽시계 ----------
def wface(r,h,m,P): 
    a,b=ang(h,m); q=lambda k,an:pol(r*k,an)
    o=f'<circle r="{r}" fill="{P["dial"]}"/><circle r="{r}" fill="none" stroke="#000" stroke-width="{r*.06:.1f}" opacity=".18"/>'
    for i in range(12): (x1,y1),(x2,y2)=q(.90,i*30),q(.74 if i%3 else .66,i*30); o+=f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f}" stroke="{P["ink"]}" stroke-width="{r*(.05 if i%3 else .085):.1f}" stroke-linecap="round"/>'
    (x1,y1),(x2,y2)=q(.50,a),q(.80,b)
    return o+f'<path d="M0,0 L{x1:.1f},{y1:.1f}" stroke="{P["ink"]}" stroke-width="{r*.12:.1f}" stroke-linecap="round"/><path d="M0,0 L{x2:.1f},{y2:.1f}" stroke="{P["ink"]}" stroke-width="{r*.075:.1f}" stroke-linecap="round"/><circle r="{r*.08:.1f}" fill="{P["ink"]}"/><path d="M{-r*.7:.0f},{-r*.35:.0f} A{r*.8:.0f},{r*.8:.0f} 0 0 1 {r*.2:.0f},{-r*.76:.0f}" stroke="#fff" stroke-width="{r*.07:.1f}" fill="none" opacity=".5" stroke-linecap="round"/>'
def wc(x,y,r,h,m,k,P,c=0):
    w,d,l=P['wood'][c%len(P['wood'])]; S=f'<g transform="translate(8,14)" opacity=".35" filter="url(#b10)">%s</g>'
    if k=='round': b=f'<circle r="{r*1.2:.0f}" fill="{d}"/><circle r="{r*1.15:.0f}" fill="{w}"/><circle r="{r*1.04:.0f}" fill="{d}"/>'
    elif k=='sq': q=r*1.2; b=rc(-q,-q,q*2,q*2,d,r*.24)+rc(-q+4,-q+4,q*2-8,q*2-10,w,r*.22)+f'<circle r="{r*1.05:.0f}" fill="{d}"/>'
    elif k=='oct':
        p=lambda s:' '.join(f'{pol(r*s,22.5+45*i)[0]:.0f},{pol(r*s,22.5+45*i)[1]:.0f}' for i in range(8)); b=rc(-r*.72,r*.8,r*1.44,r*1.35,d,8)+rc(-r*.64,r*.84,r*1.28,r*1.22,w,8)+f'<circle cy="{r*1.52:.0f}" r="{r*.46:.0f}" fill="#1c1512"/><polygon points="{p(1.36)}" fill="{d}"/><polygon points="{p(1.29)}" fill="{w}"/><circle r="{r*1.05:.0f}" fill="{d}"/>'
    elif k=='case': 
        b=f'<path d="M{-r*1.36:.0f},{-r*1.22:.0f} Q{-r*.7:.0f},{-r*1.3:.0f} 0,{-r*1.86:.0f} Q{r*.7:.0f},{-r*1.3:.0f} {r*1.36:.0f},{-r*1.22:.0f}Z" fill="{d}"/><circle cy="{-r*1.9:.0f}" r="{r*.13:.0f}" fill="{l}"/>'+rc(-r*1.28,-r*1.24,r*2.56,r*4.5,d,8)+rc(-r*1.18,-r*1.16,r*2.36,r*4.3,w,6)+rc(-r*.82,r*1.24,r*1.64,r*1.7,'#1a1310',8)+f'<path d="M{-r*1.5:.0f},{r*3.2:.0f} H{r*1.5:.0f} L{r*1.3:.0f},{r*3.46:.0f} H{-r*1.3:.0f}Z" fill="{d}"/><circle r="{r*1.06:.0f}" fill="{l}"/>'
    else: # cuckoo
        b=f'<path d="M{-r*1.7:.0f},{-r*.5:.0f} L0,{-r*2.1:.0f} L{r*1.7:.0f},{-r*.5:.0f} L{r*1.5:.0f},{-r*.2:.0f} L0,{-r*1.6:.0f} L{-r*1.5:.0f},{-r*.2:.0f}Z" fill="{d}"/><path d="M{-r*1.2:.0f},{-r*.55:.0f} L0,{-r*1.66:.0f} L{r*1.2:.0f},{-r*.55:.0f} V{r*1.3:.0f} H{-r*1.2:.0f}Z" fill="{w}"/>'+rc(-r*.24,-r*1.34,r*.48,r*.3,'#1c1512',4)+f'<circle r="{r*1.04:.0f}" fill="{d}"/>'+ln(f'M{-r*.5:.0f},{r*1.3:.0f} V{r*2.5:.0f} M{r*.5:.0f},{r*1.3:.0f} V{r*2.1:.0f}','#6d6a66',3)+el(-r*.5,r*2.66,r*.16,r*.32,d)+el(r*.5,r*2.26,r*.16,r*.32,d)
    return f'<g transform="translate({x},{y})">'+S%b.replace('url(','url(')+b+wface(r,h,m,P)+'</g>'
def pend(L,r,P): return f'<path d="M0,0 V{L}" stroke="{P["brass"]}" stroke-width="{max(4,r*.18):.0f}"/><circle cy="{L}" r="{r}" fill="{P["brass"]}"/><circle cx="{-r*.25:.0f}" cy="{L-r*.25:.0f}" r="{r*.45:.0f}" fill="#fff" opacity=".45"/>'
# ---------- 시계방 ----------
PC=dict(k='c',w=('#8d9ba4','#66757f'),st='#a4b1b9',pn=('#5d5650','#3f3a37'),line='#2f2b2a',dial='#e9eef0',ink='#2a2f38',brass='#b59d62',lamp=0,wood=(('#6e5a4c','#463830','#94806f'),('#5a5f66','#3a3f46','#8b939b'),('#7a6757','#4e4037','#a08d7b'),('#586b66','#37453f','#7d938c')),gl=('#a9c0cc','#5d7280'),top='#d5e2e8',vel='#46546b')
PW=dict(k='w',w=('#f2d3a0','#d4a068'),st='#f8e0b6',pn=('#a4683b','#74431f'),line='#5a3217',dial='#fff8e6',ink='#3a2a20',brass='#e8b84c',lamp=1,wood=(('#a86a3c','#6e4020','#d79a62'),('#8a4f35','#582d1b','#b97a58'),('#c08a50','#80552b','#e6b67c'),('#6f7f5c','#46523a','#9aab82')),gl=('#ffe7b8','#b98a55'),top='#fff0cd',vel='#8c3f3a')
CLK=((540,176,88,'case',0),(300,150,86,'round',1),(790,150,80,'sq',2),(128,300,72,'oct',3),(958,288,70,'cuckoo',0),(318,392,58,'sq',0),(778,372,62,'round',3),(120,86,46,'round',2),(958,64,40,'round',1),
     (-90,170,84,'round',0),(-300,250,80,'case',2),(-500,180,86,'sq',1),(-110,430,60,'round',3),(1170,200,84,'round',2),(1370,180,80,'case',1),(1580,210,86,'oct',0),(1180,440,58,'sq',1))
def shopwall(P,dado=800):
    o=lg('sw',((0,P['w'][0]),(1,P['w'][1])))+BG%'url(#sw)'+''.join(rc(x,-240,34,1100,P['st'],0,'opacity=".28"') for x in range(-690,1800,92))
    o+=lg('sp',((0,P['pn'][0]),(1,P['pn'][1])))+rc(-700,dado,2500,1500,'url(#sp)')+''.join(ln(f'M{x},{dado+14} V1500',P['line'],5,.5) for x in range(-660,1800,88))+rc(-700,dado-18,2500,24,P['line'],0,'opacity=".8"')
    return o
def drawers(x,y,P,n=3,k=4): # 부품 서랍장
    w,d,l=P['wood'][0]; o=rc(x-14,y-14,n*96+28,k*66+30,d,8)
    for i in range(n):
        for j in range(k): o+=rc(x+i*96,y+j*66,90,58,w,5)+rc(x+i*96+6,y+j*66+5,78,5,l,2,'opacity=".6"')+f'<circle cx="{x+i*96+45}" cy="{y+j*66+38}" r="7" fill="{P["brass"]}"/>'+rc(x+i*96+22,y+j*66+13,46,14,'#efe6cf',2,'opacity=".8"')
    return o
def shop(P,h,m,dr=1):
    o=shopwall(P)
    if P['lamp']: o+=rg('lp',((0,'#fff0c4',.75),(1,'#ffe9b0',0)))+'<circle cx="540" cy="300" r="860" fill="url(#lp)"/>'
    for x,y,r,k,c in CLK: o+=wc(x,y,r,h,m,k,P,c)
    if dr: o+=drawers(-240,520,P)+drawers(1010,520,P)
    if P['lamp']: o+=rg('l2',((0,'#ffe9b0',.20),(1,'#ffe9b0',0)))+'<circle cx="540" cy="300" r="860" fill="url(#l2)"/>'
    else: o+=rg('lp',((0,'#dcefff',.30),(1,'#dcefff',0)))+'<circle cx="140" cy="240" r="800" fill="url(#lp)"/>'
    return o
def counter2(P,y=1080): # 유리 진열장
    w,d,l=P['wood'][0]; o=rc(-700,y,2500,1300,d)+lg('gx',((0,P['gl'][0]),(1,P['gl'][1])))+rc(-700,y+30,2500,190,'url(#gx)','','opacity=".9"')+rc(-700,y+150,2500,80,P['vel'])
    for i,x in enumerate(range(-650,1800,130)): o+=T(x,y+146,.2,el(0,60,190,40,'#000','opacity=".3"')+f'<path d="M-84,-60 L-70,-250 H70 L84,-60 M-84,60 L-70,230 H70 L84,60" fill="{("#7a4a2c","#2f3440","#8f959c")[i%3]}"/><circle r="150" fill="#cfd5da"/><circle r="122" fill="#f6f1e4"/><path d="M0,0 V-86 M0,0 L56,30" stroke="#2c2f36" stroke-width="16" stroke-linecap="round"/>')
    o+=f'<path d="M-700,{y+30} H1800 V{y+220} H-700Z" fill="#fff" opacity=".10"/>'+''.join(f'<path d="M{x},{y+30} h90 l-120,190 h-90Z" fill="#fff" opacity=".13"/>' for x in(-420,40,560,1120))
    o+=f'<path d="M-700,{y-16} H1800 V{y+30} H-700Z" fill="{P["top"]}"/><path d="M-700,{y-16} H1800 V{y-6} H-700Z" fill="#fff" opacity=".7"/><path d="M-700,{y+22} H1800 V{y+34} H-700Z" fill="#000" opacity=".25"/>'
    o+=lg('ck',((0,w),(1,d)))+rc(-700,y+226,2500,1100,'url(#ck)')+rc(-700,y+226,2500,10,l,0,'opacity=".6"')+''.join(rc(x,y+280,300,400,'#000',10,'opacity=".13"')+rc(x+12,y+292,276,376,w,8,'opacity=".5"') for x in range(-660,1800,340))
    return o
def wstand(h,m,P,tag=1): # 진열장 위 받침에 놓인 그 시계. 바닥 가운데 (0,0)
    o=el(6,2,96,14,'#000','opacity=".35" filter="url(#b4)"')+f'<path d="M-84,0 L-62,-52 H62 L84,0Z" fill="{P["vel"]}"/><path d="M-62,-52 H62 L66,-42 H-66Z" fill="#fff" opacity=".25"/>'
    o+=T(0,-104,.33,watch(h,m,L=360))
    if tag: o+=string('M52,-60 Q96,-54 104,-20',4)+minitag(110,8,8,.72)
    return o

# ---------- 시계방 주인 (예순 넘은 노인, 뒤로 넘긴 은발·흰 콧수염·이마에 확대경·청회색 작업 가운·넥타이) ----------
OG,OD,OL='#6f8593','#42525d','#a9bcc6'
def ownerhead(loupe=1,**k):
    t=k.get('turn',0); s=man_head(**k).split('<path d="M-138,-8')[0]
    for a,b in(('stroke="#2c2728" stroke-width="13"','stroke="#8d8a88" stroke-width="15"'),('stroke="#a9a5a5"','stroke="#dedbd7"')): s=s.replace(a,b)
    o=lg('sh'+k.get('uid','m'),((0,'#f2f1ee'),(.6,'#cfccc8'),(1,'#a7a4a2')))
    o+=f'<path d="M-139,6 C-156,-96 -140,-190 -66,-226 C14,-256 118,-230 142,-140 C154,-86 146,-34 139,6 C134,-20 130,-50 122,-74 C112,-118 86,-142 44,-150 C4,-156 -40,-152 -74,-138 C-104,-122 -118,-98 -124,-70 C-131,-46 -135,-20 -139,6Z" fill="url(#sh{k.get("uid","m")})"/>'
    o+=''.join(ln(d,'#9b9896',4,.55) for d in('M-116,-92 Q-104,-168 -30,-222','M-92,-122 Q-60,-184 16,-230','M-54,-142 Q-14,-196 58,-226','M-8,-150 Q34,-190 96,-204','M40,-150 Q82,-170 122,-164','M78,-138 Q112,-136 136,-112','M-126,-66 Q-140,-120 -112,-166','M126,-62 Q138,-90 136,-122'))+ln('M-70,-176 Q-10,-222 66,-206','#ffffff',12,.45)
    s+=o+f'<path d="M{-56+t},116 Q{-40+t},92 {-6+t},98 Q{t},101 {6+t},98 Q{40+t},92 {60+t},115 Q{34+t},124 {8+t},113 Q{2+t},116 {-4+t},113 Q{-30+t},125 {-56+t},116Z" fill="#dcd9d4"/>'+''.join(ln(f'M{x+t},{100+abs(x)*.1:.0f} q{x*.12:.0f},8 {x*.2:.0f},12','#a8a4a0',2.6,.8) for x in range(-44,50,11))
    if loupe:
        s+=ln('M-137,-52 Q-70,-104 0,-108 Q74,-104 138,-54','#2a2d33',13)+ln('M-137,-56 Q-70,-108 0,-112 Q74,-108 138,-58','#596069',3,.7)
        s+=f'<g transform="translate({62+t*.6:.0f},-104) rotate(14)"><path d="M-37,-8 L-31,-66 Q0,-78 31,-66 L37,-8 Q0,10 -37,-8Z" fill="#23262c"/><path d="M-30,-14 L-26,-62 Q-16,-68 -8,-69 L-12,-6Z" fill="#6a717b" opacity=".6"/><ellipse cy="-66" rx="30" ry="12" fill="#12151a"/><ellipse cy="-66" rx="23" ry="8.5" fill="#8fb4c4"/><path d="M-14,-69 Q-4,-73 8,-71" stroke="#fff" stroke-width="3.5" fill="none" opacity=".9" stroke-linecap="round"/><path d="M-36,-14 Q0,4 36,-14" stroke="#4b525c" stroke-width="5" fill="none"/></g>'
    return s
def gown(h=1500,w=302,i='gw'):
    p=f'M-90,190 C-160,216 -{w-62},238 -{w-22},330 C-{w},420 -{w+10},620 -{w+12},{h} H{w+12} C{w+10},620 {w},420 {w-22},330 C{w-62},238 160,216 90,190 Q0,262 -90,190Z'
    o=lg('g'+i,((0,OD),(.3,OG),(.8,'#7e95a3'),(1,OG)),0)+f'<path d="{p}" fill="url(#g{i})"/><clipPath id="{i}"><path d="{p}"/></clipPath><g clip-path="url(#{i})"><path d="M-{w+20},220 H-{w-90} Q-{w-46},520 -{w-70},{h} H-{w+20}Z" fill="#1d2a33" opacity=".32" filter="url(#b10)"/>'
    o+='<path d="M-92,190 L0,520 L92,190 Q0,264 -92,190Z" fill="#f4f2ec"/><path d="M-22,258 L22,258 L30,300 L16,470 L0,506 L-16,470 L-30,300Z" fill="#7b3034"/><path d="M-24,254 H24 L18,304 H-18Z" fill="#93393d"/><path d="M-14,330 L18,352 M-18,384 L20,408" stroke="#d9a25e" stroke-width="7" opacity=".8"/>'
    o+=f'<path d="M-98,196 L-6,540 L-60,560 L-186,372 L-150,330 L-178,236Z M98,196 L6,540 L60,560 L186,372 L150,330 L178,236Z" fill="{OL}" opacity=".55"/>'+ln('M-98,196 L-4,548 L-4,1500 M98,196 L4,548 M-186,372 L-60,560 M186,372 L60,560',OD,6,.75)
    o+=ln(f'M-{w-76},370 q-14,300 -6,{h} M{w-76},370 q14,300 6,{h}',OD,8,.6)+rc(96,560,128,140,OG,8,f'stroke="{OD}" stroke-width="5"')+rc(96,560,128,24,OL,6,'opacity=".6"')+ln('M126,560 V516','#c0392b',11)+ln('M150,560 V506','#2f3440',11)+ln('M174,560 V522','#d9a441',9)+''.join(f'<circle cx="-24" cy="{y}" r="11" fill="{OD}"/>' for y in(640,800))+'</g>'
    o+='<path d="M-94,168 L-8,262 L-62,312 L-124,204Z M94,168 L8,262 L62,312 L124,204Z" fill="#fdfcf8" stroke="#c4bfb4" stroke-width="3.5"/>'
    return o
def owner(h=1500,**k): return gown(h,i='gw'+k.get('uid',''))+ownerhead(**k)
# ---------- 동생 (까치집 머리·짙은 눈썹·빨간 목도리). a=0 열세 살 / 1 열네 살 / 2 열일곱 살 ----------
RS,RD='#c8453a','#8a2822'
HR,HL='#2a2226','#5c4c54'
def boyhead(a=0,eo=.95,look=(0,0),mouth='flat',turn=0,brow=0,wet=0,tear=0,uid='b'):
    t=turn; W,ch,ey,ew,bw,ny,my=((118,136,32,60,10,74,100),(117,156,26,56,11,80,112),(114,186,12,51,13,80,121))[a]
    o=f'<path d="M-{W+8},30 C-{W+34},-60 -{W+26},-150 -84,-196 C-30,-226 50,-226 96,-190 C{W+28},-146 {W+34},-60 {W+8},30 C{W},44 -{W},44 -{W+8},30Z" fill="#201a1e"/>'
    n=(40,44,50)[a]; o+=f'<path d="M-{n},{ch-34} h{2*n} v{236-ch} q-{n},38 -{2*n},0Z" fill="#d19a7a"/><path d="M-{n},{ch-6} q{n},50 {2*n},0 v28 q-{n},44 -{2*n},0Z" fill="#9b6048" opacity=".5" filter="url(#b4)"/>'
    face=f'M-{W},-30 C-{W+8},{ch*.40:.0f} -{W-16},{ch*.80:.0f} -{W*.56:.0f},{ch-8} C-{W*.24:.0f},{ch+10} {W*.24:.0f},{ch+10} {W*.56:.0f},{ch-8} C{W-16},{ch*.80:.0f} {W+8},{ch*.40:.0f} {W},-30 C{W},-172 -{W},-172 -{W},-30Z'
    o+=f'<ellipse cx="-{W+1}" cy="{ey-4}" rx="18" ry="29" fill="#d59d7e"/><ellipse cx="{W+1}" cy="{ey-4}" rx="18" ry="29" fill="#efc2a3"/><path d="M-{W+5},{ey-18} q-8,14 2,28 M{W+5},{ey-18} q8,14 -2,28" stroke="#b77d60" stroke-width="4" fill="none"/>'
    o+=lg('sk'+uid,((0,'#dba786'),(.5,'#f0c5a7'),(1,'#f6d2b7')),0)+f'<path d="{face}" fill="url(#sk{uid})"/><clipPath id="f{uid}"><path d="{face}"/></clipPath><g clip-path="url(#f{uid})"><path d="M-140,-180 H-66 C-90,-40 -76,80 -34,{ch+14} H-140Z" fill="#a9694e" opacity=".20" filter="url(#b10)"/><path d="M-130,-150 H130 V-46 Q0,-74 -130,-46Z" fill="#8c5540" opacity=".28" filter="url(#b10)"/><ellipse cx="{-68+t}" cy="{ey+38}" rx="30" ry="18" fill="#ea7f6d" opacity="{(.52,.40,.26)[a]}" filter="url(#b10)"/><ellipse cx="{70+t}" cy="{ey+38}" rx="30" ry="18" fill="#ea7f6d" opacity="{(.52,.40,.26)[a]}" filter="url(#b10)"/></g>'
    b=brow; y0=ey-46
    o+=f'<g fill="none" stroke="#2b2225" stroke-width="{bw}" stroke-linecap="round"><path d="M{-82+t},{y0+6-b*.3:.1f} Q{-58+t},{y0-8} {-29+t},{y0+1+b}"/><path d="M{29+t},{y0+1+b} Q{58+t},{y0-8} {82+t},{y0+6-b*.3:.1f}"/></g>'
    for s in(-1,1):
        cx=s*53+t; o+=eye(cx,ey,ew,eo,look,lid='#20171a',iris='#2f1d18',lash=6,uid=uid,wet=wet)
        if eo>.3: o+=f'<path d="M{cx-26},{ey-18-8*eo:.1f} Q{cx},{ey-29-9*eo:.1f} {cx+27},{ey-17-8*eo:.1f}" fill="none" stroke="#b47a60" stroke-width="3"/>'
    o+=f'<circle cx="{84+t}" cy="{ey+36}" r="4.5" fill="#6b3f30"/>'   # 눈 밑 점
    o+=f'<path d="M{-9+t*1.3},{ny} Q{t*1.3},{ny+10} {12+t*1.3},{ny-1}" fill="none" stroke="#b77860" stroke-width="5" stroke-linecap="round"/>'
    m='#9a4f48'
    if mouth=='smile': o+=ln(f'M{-30+t},{my-4} Q{t},{my+20} {32+t},{my-5}',m,7)
    elif mouth=='grin': o+=f'<path d="M{-34+t},{my-8} Q{t},{my+2} {36+t},{my-9} Q{28+t},{my+28} {t},{my+29} Q{-26+t},{my+28} {-34+t},{my-8}Z" fill="#7c2f30"/><path d="M{-26+t},{my-4} Q{t},{my+5} {28+t},{my-5} Q{t},{my+12} {-26+t},{my-4}Z" fill="#fff"/>'
    elif mouth=='talk': o+=f'<path d="M{-20+t},{my} Q{t},{my-8} {22+t},{my} Q{t},{my+24} {-20+t},{my}Z" fill="#6e2c2b"/>'
    elif mouth=='shout': o+=f'<path d="M{-28+t},{my-8} Q{t},{my-18} {30+t},{my-8} Q{28+t},{my+30} {t},{my+32} Q{-26+t},{my+30} {-28+t},{my-8}Z" fill="#5f2425"/><path d="M{-22+t},{my-7} Q{t},{my-14} {24+t},{my-7} L{21+t},{my+1} Q{t},{my-5} {-19+t},{my+1}Z" fill="#fff"/><path d="M{-15+t},{my+23} Q{t},{my+10} {17+t},{my+23} Q{t},{my+33} {-15+t},{my+23}Z" fill="#c4605a"/>'
    elif mouth=='sad': o+=ln(f'M{-23+t},{my+8} Q{t},{my-7} {25+t},{my+8}',m,7)
    else: o+=ln(f'M{-20+t},{my+2} Q{t},{my-2} {22+t},{my+2}',m,7)
    if tear:
        for q in(-1,1): X=q*57+t+q*4; Y=ey+52+34*tear; o+=ln(f'M{X:.0f},{ey+24} Q{X+q*5:.0f},{(ey+24+Y)/2:.0f} {X+q*2:.0f},{Y:.0f}','#f4fbff',6,.62)+f'<path d="M{X+q*2:.0f},{Y-6:.0f} q-8,12 -8,18 a8,8 0 0 0 16,0 q0,-6 -8,-18Z" fill="#eef9ff" opacity=".92" stroke="#a9cfe0" stroke-width="1.5"/>'
    # 앞머리와 까치집
    o+=f'<path d="M-{W+9},26 C-{W+34},-80 -{W+14},-176 -20,-206 C40,-216 {W+4},-190 {W+22},-110 C{W+30},-60 {W+20},-10 {W+9},26 C{W+6},-6 {W},-30 {W-8},-50 C{W-26},-36 62,-36 44,-40 C56,-50 60,-62 60,-74 C40,-52 10,-40 -18,-40 C-6,-52 0,-64 0,-78 C-22,-54 -50,-42 -84,-40 C-92,-44 -100,-50 -{W-10},-56 C-{W},-30 -{W+6},-4 -{W+9},26Z" fill="{HR}"/>'
    o+=ln('M-16,-200 Q-34,-236 -64,-240 M4,-204 Q4,-242 -14,-262 M24,-202 Q44,-232 72,-230',HR,13)+''.join(ln(d,HL,5,.7) for d in('M-10,-196 Q-70,-160 -94,-70','M4,-198 Q-24,-140 -38,-74','M16,-198 Q36,-140 28,-76','M34,-196 Q86,-150 92,-66','M-34,-188 Q-104,-140 -116,-36','M60,-184 Q116,-130 118,-40'))+ln('M-74,-150 Q0,-192 78,-148','#94828e',12,.32)
    return o
def scarfback(d='#74201c'): return f'<path d="M-124,150 Q-84,96 0,92 Q84,96 124,150 Q66,236 0,238 Q-66,236 -124,150Z" fill="{d}"/>'
def scarf(tail=1,c=RS,d=RD):
    o=f'<path d="M-122,146 Q-138,214 -100,256 Q0,308 100,256 Q138,214 122,146 Q62,212 0,214 Q-62,212 -122,146Z" fill="{c}"/>'+ln('M-118,170 Q-66,236 0,238 Q66,236 118,170',d,5,.55)+''.join(ln(f'M{x},{214+abs(x)*-.30:.0f} q7,26 2,56',d,5,.5) for x in range(-98,106,18))
    if tail: o+=f'<path d="M-104,226 L-26,254 L-40,520 L-122,510Z" fill="{c}"/><path d="M-104,226 L-26,254 L-28,300 Q-70,296 -108,272Z" fill="{d}" opacity=".4"/>'+''.join(ln(f'M{-112+j*3},{318+j*46} L{-34-j*1},{328+j*46}',d,7,.55) for j in range(4))+''.join(ln(f'M{-116+j*15},{512+j*2} v28',c,8) for j in range(6))
    return o
def coat(main,dk,hi,h=1500,w=272,i='ct',btn=1,quilt=0):
    p=f'M-78,196 C-146,220 -{w-60},238 -{w-24},326 C-{w},420 -{w+8},620 -{w+10},{h} H{w+10} C{w+8},620 {w},420 {w-24},326 C{w-60},238 146,220 78,196 Q0,262 -78,196Z'
    o=lg('c'+i,((0,dk),(.3,main),(.82,hi),(1,main)),0)+f'<path d="{p}" fill="url(#c{i})"/><clipPath id="{i}"><path d="{p}"/></clipPath><g clip-path="url(#{i})"><path d="M-{w+20},220 H-{w-90} Q-{w-50},520 -{w-76},{h} H-{w+20}Z" fill="#000" opacity=".22" filter="url(#b10)"/>'
    if quilt: o+=''.join(ln(f'M-{w+20},{y+22} Q-130,{y-16} 0,{y+4} Q130,{y-16} {w+20},{y+22}',dk,8,.55)+ln(f'M-{w+20},{y+38} Q-130,{y} 0,{y+20} Q130,{y} {w+20},{y+38}',hi,9,.35) for y in range(330,h,104))
    o+=ln(f'M-{w-70},360 q-14,300 -6,{h} M{w-70},360 q14,300 6,{h}',dk,8,.65)+ln(f'M0,250 V{h}',dk,8,.7)
    if btn: o+=''.join(f'<circle cx="26" cy="{y}" r="13" fill="{dk}"/><circle cx="23" cy="{y-3}" r="5" fill="#fff" opacity=".35"/>' for y in range(400,h,140))
    return o+'</g>'
def bagstraps(c='#7a5134',d='#4d3120'): return ''.join(f'<path d="M{k*112},212 Q{k*170},300 {k*176},640 H{k*128} Q{k*128},330 {k*84},236Z" fill="{c}"/>'+ln(f'M{k*120},236 Q{k*158},330 {k*160},640',d,4,.6)+rc(k*152-24,430,48,30,'#d9b25f',5,f'stroke="{d}" stroke-width="4"') for k in(-1,1))
YC=('#cf9238','#8d5d1e','#e6b566')
def kid(h=1500,**k): return coat(*YC,h=h,w=250,i='kc'+k.get('uid',''),btn=0,quilt=1)+bagstraps()+scarfback()+boyhead(0,**k).replace('<!--n-->','')+scarf()
UC=('#2b2f39','#15171d','#434957')
def unif(h=1500,w=262,i='un'): # 검은 교복, 금단추
    o=coat(*UC,h=h,w=w,i=i,btn=0)+f'<path d="M-84,158 Q-92,214 -70,244 Q0,286 70,244 Q92,214 84,158 Q40,216 0,218 Q-40,216 -84,158Z" fill="{UC[0]}" stroke="{UC[1]}" stroke-width="5"/>'
    return o+''.join(f'<circle cx="0" cy="{y}" r="17" fill="#8a6420"/><circle cx="-1" cy="{y-2}" r="14" fill="#e3b24c"/><circle cx="-5" cy="{y-6}" r="5" fill="#fff3c9"/>' for y in range(330,h,118))+rc(-190,470,110,14,UC[1],5)+ln('M-186,468 h102','#606777',4,.8)
def student(a=1,h=1500,sc=1,**k): return unif(h,w=(250,254,284)[a],i='un'+k.get('uid',''))+(scarfback() if sc else '')+boyhead(a,**k)+(scarf(0) if sc else '')

# ---------- 누나 (양 갈래 땋은 머리·빨간 목도리). old=1 이면 흰 카라 교복 ----------
SH,SHL='#2a2024','#5e4a50'
def sishead(**k): # 귀밑 단발, 옆가르마, 빨간 머리핀
    t=k.get('turn',0); tear=k.pop('tear',0); wet=k.pop('wet',0)
    f=alba_head(hair='man',**k).split('<path d="M-122,4 C-142,-120')[0]
    o=f'<path d="M-132,40 C-156,-70 -140,-196 0,-202 C140,-196 156,-70 132,40 C134,96 134,140 126,172 Q104,190 74,182 H-74 Q-104,190 -126,172 C-134,140 -134,96 -132,40Z" fill="#1d1619"/>'+f
    o+=f'<path d="M-128,60 C-152,-60 -138,-196 4,-202 C142,-198 152,-60 128,60 C130,100 130,140 122,172 Q108,184 92,178 C104,130 108,60 104,14 C100,-34 86,-74 58,-104 C28,-92 -44,-84 -92,-52 C-102,-36 -106,-8 -106,18 C-108,64 -104,130 -92,178 Q-108,184 -122,172 C-130,140 -130,100 -128,60Z" fill="{SH}"/>'
    o+=''.join(ln(d,SHL,4.5,.6) for d in('M52,-176 Q-70,-176 -112,-60','M56,-170 Q-30,-150 -96,-76','M60,-162 Q0,-122 -72,-84','M62,-176 Q122,-140 122,-20','M64,-160 Q104,-110 112,-10','M-114,40 Q-118,110 -108,166','M116,40 Q120,110 110,166'))+ln('M-60,-150 Q0,-186 62,-168','#a08a94',12,.32)
    o+='<g transform="translate(-86,-78) rotate(-38)">'+rc(-26,-9,52,18,'#c8453a',9)+rc(-20,-6,40,5,'#f4a398',3,'opacity=".8"')+'</g>'
    if wet:
        for q in(-1,1): o+=ln(f'M{q*51+t-20},18 Q{q*51+t},{26} {q*51+t+20},18','#e8f7ff',5,.8)
    if tear:
        for q in(-1,1): X=q*54+t+q*3; Y=58+34*tear; o+=ln(f'M{X:.0f},30 L{X+q*2:.0f},{Y:.0f}','#f4fbff',6,.62)+f'<path d="M{X+q*2:.0f},{Y-6:.0f} q-8,12 -8,18 a8,8 0 0 0 16,0 q0,-6 -8,-18Z" fill="#eef9ff" opacity=".92" stroke="#a9cfe0" stroke-width="1.5"/>'
    return o
SC=('#98907f','#5f584b','#b9b2a1')
def sis(h=1500,sc=1,**k):
    i='sc'+k.get('uid',''); b=coat(*SC,h=h,w=250,i=i)+f'<path d="M-92,196 L-20,340 L-120,360 L-176,262Z M92,196 L20,340 L120,360 L176,262Z" fill="{SC[2]}" stroke="{SC[1]}" stroke-width="5"/>'
    return b+(scarfback() if sc else '')+sishead(**k)+(scarf() if sc else '')
def sisuni(h=1500,**k): # 스물셋, 흰 카라 교복
    i='su'+k.get('uid',''); b=coat('#2c3753','#161d30','#465476',h=h,w=250,i=i,btn=1)
    b+='<path d="M-96,186 Q-160,226 -196,300 Q-130,372 -34,384 L0,300 L34,384 Q130,372 196,300 Q160,226 96,186 Q0,270 -96,186Z" fill="#fbfaf5" stroke="#c9c6bb" stroke-width="4"/>'
    return b+scarfback()+sishead(**k)+scarf(0)
# ---------- 손님 아주머니 (갈색 파마·자주색 외투·금 귀걸이) ----------
LA=('#83506f','#532f45','#a5708f')
def shopper(h=1500,**k):
    t=k.get('turn',0); s=alba_head(hair='man',**k).split('<path d="M-122,4 C-142,-120')[0].replace('stroke="#2a2022" stroke-width="8"','stroke="#4a352e" stroke-width="8"').replace('#b5545a','#b13a4e')
    s+=ln(f'M{-34+t},86 Q{-50+t},104 {-46+t},124 M{36+t},86 Q{52+t},104 {48+t},124 M{-84+t},20 l-13,-5 M{-84+t},28 l-12,4 M{88+t},20 l13,-5 M{88+t},28 l12,4','#c08a70',3.5,.7)
    b=coat(*LA,h=h,w=276,i='la'+k.get('uid',''))+f'<path d="M-96,182 Q-176,214 -186,300 Q-150,380 -30,400 L0,330 L30,400 Q150,380 186,300 Q176,214 96,182 Q0,280 -96,182Z" fill="#dcc9b0"/>'+''.join(ln(f'M{x},{y} q6,12 2,22','#b69f83',5,.7) for x,y in((-150,280),(-120,240),(-116,310),(-84,276),(-70,340),(150,280),(120,240),(116,310),(84,276),(70,340),(-40,310),(40,310)))+'<path d="M-60,190 L0,300 L60,190 Q0,250 -60,190Z" fill="#f0e6d6"/>'
    return b+T(0,0,.94,perm_hair('#5b3d33'))+s+T(0,2,.93,perm_front('#6d4b3f').replace('#8d888d','#94705f'))+''.join(f'<circle cx="{q*112}" cy="50" r="10" fill="#f0c65a"/><circle cx="{q*112-3}" cy="47" r="4" fill="#fff6d0"/>' for q in(-1,1))
# ---------- 손 ----------
CK,CS='#f0c5a7','#c98f70'   # 동생·누나 살색
def armR(sl,sd,c,s,pt=1,ex=''): # 왼쪽에서 오른쪽으로 뻗은 팔. 손끝 (0,0). pt=1 가리키는 손, 0 = 짚은 손
    o=ln('M-330,-150 Q-372,30 -262,18 L-138,4',sd,120)+ln('M-330,-150 Q-372,30 -262,18 L-138,4',sl,111)+ln('M-318,-60 Q-296,-30 -258,-26 M-352,-20 Q-322,10 -280,14',sd,6,.5)+f'<path d="M-150,-52 L-104,-44 L-106,50 L-154,58Z" fill="{sd}"/>'
    o+=f'<path d="M-120,-38 Q-70,-46 -44,-26 L-40,34 Q-70,50 -118,44Z" fill="{c}"/>'
    if pt: o+=fingers([(-78,34),(-40,40),(-54,22)],27,c,s)+fingers([(-74,18),(-28,24),(-46,10)],28,c,s)+fingers([(-76,-22),(-36,-16),(2,0)],27,c,s)+fingers([(-86,-6),(-52,6),(-34,4)],26,c,s)
    else: o+=''.join(fingers([(-60,y),(-24,y+3),(l,y+7)],27,c,s) for y,l in((-24,-4),(-4,8),(16,6),(34,-10)))
    return o
SLV=lambda i:lg(i,((0,'#2f363e'),(1,'#1b2026')))
def pinch(sl=OG,sd=OD,c=SK,s=SKS): # 오른쪽에서 온 손이 용두(0,0)를 잡음
    o=f'<path d="M250,-90 L980,120 L900,560 L170,220Z" fill="{sl}"/><path d="M250,-90 L980,120 L968,190 L236,-20Z" fill="#fff" opacity=".16"/><path d="M250,-90 L330,-68 L250,256 L170,220Z" fill="#30373f"/>'+ln('M430,20 Q400,130 420,260 M600,80 Q570,190 590,330',sd,9,.6)
    o+=fingers([(236,150),(164,168),(110,196)],60,c,s)+fingers([(226,112),(146,132),(92,166)],60,c,s)+fingers([(214,76),(130,92),(76,124)],60,c,s)
    o+=f'<path d="M282,-74 Q190,-118 118,-96 L84,-30 Q96,110 204,204Z" fill="{c}"/>'+fingers([(196,-64),(98,-86),(10,-34)],60,c,s)+fingers([(206,46),(112,58),(10,32)],62,c,s)+f'<path d="M280,-66 Q196,-106 130,-84 L108,-26 Q112,96 206,192Z" fill="{c}"/>'
    return o+'<path d="M-6,-34 q12,-20 32,-20 q2,18 -14,30Z" fill="#f1cfae" opacity=".9"/><path d="M-8,30 q12,-14 34,-8 q0,22 -18,26Z" fill="#f1cfae" opacity=".9"/>'+ln('M176,-50 q-10,14 -8,30 M166,30 q-14,-2 -22,10',s,5,.6)
def cradleB(c=SK,s=SKS,sl=OG,sd=OD): # 시계 뒤를 받친 왼손(시계 뒤에 그림). 원점 = 시계 가운데
    return f'<path d="M-300,250 L-820,760 L-420,1120 L-70,470Z" fill="{sl}"/><path d="M-300,250 L-372,322 L-150,548 L-70,470Z" fill="#30373f"/>'+ln('M-430,440 Q-330,500 -270,620',sd,9,.6)+f'<path d="M-316,262 Q-352,60 -262,-60 L-60,-120 L160,140 L60,330 Q-10,430 -90,490Z" fill="{c}"/>'+''.join(fingers([(-40,150+i*8),(120,186+i*22),(214-i*18,150+i*46)],66,c,s) for i in range(3))
def cradleF(c=SK,s=SKS): return fingers([(-306,196),(-300,60),(-196,-28)],72,c,s)+'<path d="M-216,-56 q24,-16 44,4 q-6,26 -32,32 q-20,-12 -12,-36Z" fill="#f1cfae" opacity=".9"/>'+ln('M-318,70 q18,8 34,2',s,5,.6)
def dangle(h,m,sl=OG,sd=OD,c=SK,s=SKS): # 오른쪽에서 뻗은 손이 시곗줄 위를 잡고 늘어뜨림. 원점 = 잡은 곳
    o=f'<path d="M196,-96 L900,-250 L960,90 L214,84Z" fill="{sl}"/><path d="M196,-96 L900,-250 L910,-196 L198,-46Z" fill="#fff" opacity=".18"/><path d="M196,-96 L268,-112 L286,86 L214,84Z" fill="#30373f"/>'+ln('M430,-120 Q410,-20 440,70 M600,-150 Q576,-40 610,70',sd,9,.6)
    o+=f'<path d="M224,-82 Q120,-100 70,-60 L60,40 Q120,84 232,72Z" fill="{c}"/>'
    o+=fingers([(150,46),(84,66),(34,60)],46,c,s)+fingers([(150,20),(70,38),(14,30)],46,c,s)
    o+=T(0,230,.66,strap(1,1,340)+case()+dial()+hands(h,m)+GLASS)
    o+=fingers([(160,-52),(74,-56),(-10,-10)],46,c,s)+fingers([(150,-8),(76,8),(6,14)],48,c,s)+f'<path d="M222,-74 Q130,-90 84,-54 L92,28 Q140,62 228,64Z" fill="{c}"/><path d="M-20,-14 q8,-16 26,-14 q2,16 -10,24Z" fill="#f1cfae" opacity=".9"/>'
    return o
def dtag(x=0,y=0): return string(f'M58,330 Q130,372 {128+x},{430+y}',6)
# ---------- 큰 꼬리표 (세 조각: 위 '찾는 날' / 접힌 가운데 '3년 뒤' / 아래 '3월 2일'). 폭 640, 가운데 x=540 ----------
TW=330; TY0=430; TH1=236; TH2=226; TH3=270
def paper(y,h,top=0,bot=0,sh=0):
    a=f'M{540-TW},{y} H{540+TW} V{y+h} H{540-TW}Z' if not top else f'M{540-TW},{y+70} L{540-TW+76},{y} H{540+TW-76} L{540+TW},{y+70} V{y+h} H{540-TW}Z'
    r=random.Random(int(y)); o=lg(f'pp{int(y)}',((0,PAP[0]),(1,'#ecd8a8')))+f'<path d="{a}" fill="url(#pp{int(y)})"/>'
    o+=''.join(f'<circle cx="{r.uniform(540-TW+14,540+TW-14):.0f}" cy="{r.uniform(y+74 if top else y+8,y+h-8):.0f}" r="{r.uniform(1.4,3):.1f}" fill="#a98a55" opacity=".35"/>' for _ in range(26))
    return o+ln(f'M{540-TW+3},{y+(70 if top else 0)} V{y+h} M{540+TW-3},{y+(70 if top else 0)} V{y+h}','#b59a63',5,.55)
def tagtop(): return f'<path d="M{540-TW},{TY0+70} L{540-TW+76},{TY0} H{540+TW-76} L{540+TW},{TY0+70} V{TY0+TH1} H{540-TW}Z" fill="#05070c" opacity=".35" filter="url(#b22)" transform="translate(8,20)"/>'+paper(TY0,TH1,top=1)+f'<circle cx="540" cy="{TY0+44}" r="21" fill="#8a6b3a"/><circle cx="540" cy="{TY0+44}" r="12" fill="#2b2016"/>'+tx(540,TY0+136,40,'#7a6337','시계 맡김표',SER,x2='letter-spacing="8"')+f'<path d="M{540-TW+40},{TY0+158} H{540+TW-40}" stroke="#a98a55" stroke-width="4"/>'+tx(540,TY0+220,50,'#5a4727','찾는 날',KR,x2='letter-spacing="14"')
def tagmid(): return paper(TY0+TH1,TH2)+hand('3년 뒤',540-236,TY0+TH1+168,172,'#23355e',7,.7,gap=.80,sp=.36)
def tagbot(): return f'<path d="M{540-TW},{TY0+TH1} H{540+TW} V{TY0+TH1+TH3} H{540-TW}Z" fill="#05070c" opacity=".38" filter="url(#b22)" transform="translate(8,22)"/>'+paper(TY0+TH1,TH3)+hand('3월 2일',540-292,TY0+TH1+186,172,'#23355e',11,.7,gap=.76,sp=.34)
def crease(o=.42): return lg('cz',((0,'#3b2a10',),(1,'#3b2a10')))+f'<path d="M{540-TW},{TY0+TH1-3} H{540+TW} V{TY0+TH1+7} H{540-TW}Z" fill="#6b5228" opacity="{o}"/><path d="M{540-TW},{TY0+TH1+5} H{540+TW} V{TY0+TH1+34} H{540-TW}Z" fill="#4a3614" opacity="{o*.45:.2f}" filter="url(#b4)"/><path d="M{540-TW},{TY0+TH1-7} H{540+TW}" stroke="#fff8df" stroke-width="4" opacity=".7"/>'
def pincer(sl,sd,cuff,c,s,nail='#f8dcc6'): # 아래에서 올라와 꼬리표 끝을 잡은 손: 엄지 앞. 잡은 곳 (0,0)
    o=f'<path d="M90,250 L420,900 L20,1040 L-110,330Z" fill="{sl}"/>'+ln('M130,470 Q60,540 20,640 M230,660 Q150,720 110,820',sd,9,.55)+f'<path d="M96,236 L138,322 Q20,390 -96,402 L-116,318 Q0,300 96,236Z" fill="{cuff}"/>'
    o+=f'<path d="M-100,330 Q-128,170 -84,70 Q-20,10 60,60 Q110,140 92,256 Q10,330 -100,330Z" fill="{c}"/>'
    return o+fingers([(78,180),(86,90),(66,40)],58,c,s)+fingers([(30,170),(20,70),(-6,-14)],66,c,s)+f'<path d="M-28,-22 q20,-26 42,-4 q6,30 -18,40 q-24,-8 -24,-36Z" fill="{nail}" opacity=".92"/>'+ln('M8,96 q18,8 34,0',s,5,.6)

# ---------- 일력 (하루에 한 장 뜯는 달력). 원점 = 종이 가운데, 종이 220x270 ----------
def ilpage(mon,day,wd,red=0,sub=''):
    c='#c23a30' if red else '#2b2f39'
    return rc(-110,-135,220,270,'#fdfaf0',4,'stroke="#cfc4a8" stroke-width="2.5"')+tx(0,-92,34,c,mon,KR,x2='letter-spacing="4"')+f'<path d="M-92,-78 H92" stroke="{c}" stroke-width="3" opacity=".5"/>'+tx(0,54,(150 if len(day)<2 else 132),c,day,SER)+f'<path d="M-92,80 H92" stroke="{c}" stroke-width="3" opacity=".5"/>'+tx(0,116,30,c,wd,KB,x2='letter-spacing="4"')+(tx(78,-22,19,c,sub,KB) if sub else '')
def ilback(P): return rc(-128,-196,272,352,'#000',8,'opacity=".28" filter="url(#b10)"')+rc(-134,-204,268,352,P['wood'][2][0],8)+rc(-134,-204,268,54,P['wood'][2][1],8)+rc(-98,-172,196,24,'#c9ced2',5)+''.join(f'<circle cx="{x}" cy="-160" r="6" fill="#7e868d"/>' for x in(-74,74))+''.join(rc(-110+i*1.6,-133+i*3.4,220,270,c,4,'stroke="#cfc4a8" stroke-width="1.5"') for i,c in enumerate(('#d9ceb2','#e6dcc2','#efe6cf')))
def ilr(P,mon,day,wd,red=0,sub=''): return ilback(P)+ilpage(mon,day,wd,red,sub)
# ---------- 6컷: 가게 문 (이른 봄 아침) ----------
def street(sn=1): # 문 밖 흐린 골목
    o=lg('st',((0,'#c9dbe8'),(.55,'#f1e6d2'),(1,'#e8dcc8')))+BG%'url(#st)'
    r=random.Random(5)
    for x,w,h,c in((-560,340,420,'#8f97a0'),(-200,300,360,'#a59a90'),(120,300,450,'#8e9aa5'),(440,280,380,'#a9958a'),(740,330,470,'#8f97a0'),(1090,320,400,'#a59a90'),(1420,300,430,'#8e9aa5')):
        y=900-h; o+=rc(x,y,w,h+200,c)+f'<path d="M{x-24},{y+10} L{x+40},{y-70} H{x+w-40} L{x+w+24},{y+10}Z" fill="#5a6470"/>'+(f'<path d="M{x-10},{y-4} L{x+44},{y-70} H{x+w-44} L{x+w+10},{y-4} Q{x+w*.5:.0f},{y-26} {x-10},{y-4}Z" fill="#f4f7fa"/>' if sn else '')+''.join(rc(x+40+i*110,y+80,66,80,'#ffe2a6' if (i+x)%3==0 else '#5d6b7a',4) for i in range(int(w//120)))
    return o+rc(-700,900,2500,900,'#d9d3c8')+'<path d="M-700,900 H1800 V960 Q540,930 -700,970Z" fill="#fff" opacity=".6"/>'
def doorbg(P): # 유리문 x 170~910
    o=shopwall(P,860)+rc(150,-240,780,1900,P['line'])+rc(176,-240,728,1880,P['wood'][0][0])
    o+='<clipPath id="dg"><rect x="250" y="40" width="580" height="900"/></clipPath><g clip-path="url(#dg)">'+G(street(),'b10')+'<path d="M250,940 L560,40 H700 L390,940Z M620,940 L830,330 V640 L730,940Z" fill="#fff" opacity=".26"/></g>'
    o+=f'<path d="M240,30 H840 V950 H240Z M250,40 V940 H830 V40Z" fill="{P["line"]}" fill-rule="evenodd"/>'+rc(530,40,20,900,P['wood'][0][0])+rc(250,480,580,20,P['wood'][0][0])+rc(250,1010,580,500,P['wood'][0][1],8)+rc(282,1042,516,436,P['wood'][0][0],8)+rc(848,640,30,150,P['brass'],14)
    for x,y,r,k,c in((60,200,70,'round',1),(1020,220,72,'oct',2),(50,470,52,'sq',0),(1030,560,54,'round',3),(-160,260,80,'case',0),(1240,240,80,'cuckoo',1),(-380,220,80,'round',2),(1480,250,84,'sq',3)): o+=wc(x,y,r,8,10,k,P,c)
    return o
def bell(): return '<path d="M0,-52 V-18" stroke="#6b5a3a" stroke-width="6"/><path d="M-34,24 Q-30,-22 0,-24 Q30,-22 34,24 L42,34 H-42Z" fill="#e0ae45"/><path d="M-22,20 Q-20,-10 -4,-16" stroke="#fff2c4" stroke-width="7" fill="none" stroke-linecap="round" opacity=".8"/><circle cy="42" r="10" fill="#a87a24"/>'
# ---------- 누나의 보따리 ----------
def bundle(): return el(6,6,150,18,'#000','opacity=".35" filter="url(#b10)"')+lg('bd',((0,'#d9899a'),(1,'#a75a70')))+'<path d="M-140,-10 Q-160,-120 -60,-140 Q0,-156 62,-140 Q160,-120 140,-10 Q120,10 0,10 Q-120,10 -140,-10Z" fill="url(#bd)"/>'+ln('M-30,-138 Q-80,-80 -110,-10 M30,-138 Q80,-80 106,-8 M-6,-130 Q-20,-60 -30,6','#8a455a',6,.55)+'<path d="M0,-140 Q-70,-230 -104,-196 Q-110,-160 0,-140Z M0,-140 Q70,-236 106,-198 Q110,-158 0,-140Z" fill="#c26f85"/><ellipse cy="-140" rx="26" ry="20" fill="#a75a70"/>'+''.join(f'<circle cx="{x}" cy="{y}" r="9" fill="#f7dfe2" opacity=".7"/>' for x,y in((-86,-70),(-40,-96),(50,-80),(92,-56),(10,-44),(-60,-30),(60,-24)))
# ---------- 11컷: 떠나는 버스 ----------
def dawn():
    o=lg('dn',((0,'#7f86ab'),(.24,'#d99a94'),(.42,'#f7cf9c'),(.5,'#fbe3b8')))+BG%'url(#dn)'+rg('su',((0,'#fff4d2',.95),(1,'#fff4d2',0)))+'<circle cx="560" cy="700" r="560" fill="url(#su)"/>'
    o+=G('<path d="M-700,760 Q-300,560 60,690 T760,650 T1800,740 V1100 H-700Z" fill="#a98a9c"/>','b4')+'<path d="M-700,830 Q-200,690 240,800 T1100,760 T1800,820 V1200 H-700Z" fill="#c9aab0"/>'
    for x,h,s_ in((-420,150,1),(-160,190,1),(60,130,1),(980,170,1),(1220,140,1),(1500,180,1)): y=880; o+=rc(x-90,y-h*.62,180,h*.62,'#8f7277')+f'<path d="M{x-124},{y-h*.56:.0f} L{x},{y-h*1.1:.0f} L{x+124},{y-h*.56:.0f}Z" fill="#6f5560"/><path d="M{x-124},{y-h*.56:.0f} L{x},{y-h*1.1:.0f} L{x+124},{y-h*.56:.0f} Q{x},{y-h*.74:.0f} {x-124},{y-h*.56:.0f}Z" fill="#fff6ea"/>'+rc(x-22,y-h*.42,44,40,'#ffd88a',3)
    o+=lg('sn',((0,'#fdeed8'),(1,'#c9b4c4')))+'<path d="M-700,880 Q540,850 1800,880 V2300 H-700Z" fill="url(#sn)"/>'
    o+='<path d="M470,884 H650 L1240,2300 H-160Z" fill="#b9a3b0" opacity=".75"/>'+ln('M520,890 L250,2100 M600,890 L870,2100','#94808f',18,.5)+ln('M534,890 L300,2100 M586,890 L820,2100','#fff3e2',7,.5)
    for x,h in((180,560),(940,600)): o+=rc(x-9,890-h,18,h+30,'#6f5a60')+rc(x-70,890-h+40,140,12,'#6f5a60')
    o+=ln('M-700,300 Q-260,400 180,384 Q560,440 940,346 Q1400,420 1800,300','#6f5a60',4,.8)
    return o
def busrear(): # 원점 = 바퀴 바닥 가운데, 폭 440
    o=el(0,6,250,24,'#5a4553','opacity=".5" filter="url(#b10)"')+rc(-170,-46,64,52,'#2b2530',10)+rc(106,-46,64,52,'#2b2530',10)
    o+=lg('bs',((0,'#f6ead0'),(1,'#e2cfae')))+'<path d="M-216,-60 V-380 Q-214,-452 -140,-462 Q0,-476 140,-462 Q214,-452 216,-380 V-60 Q216,-34 190,-34 H-190 Q-216,-34 -216,-60Z" fill="url(#bs)"/><path d="M-216,-210 H216 V-60 Q216,-34 190,-34 H-190 Q-216,-34 -216,-60Z" fill="#5c8f78"/><path d="M-216,-222 H216 V-206 H-216Z" fill="#c8553d"/>'
    o+=rc(-172,-410,344,166,'#3a2f38',22)+lg('bw',((0,'#ffdf9e'),(1,'#e6a565')))+rc(-160,-400,320,146,'url(#bw)',16)
    o+='<clipPath id="bwc"><rect x="-160" y="-400" width="320" height="146" rx="16"/></clipPath><g clip-path="url(#bwc)"><g transform="translate(-6,-312) scale(.42)">'+sishead(uid='bs',eo=.8,mouth='flat',brow=-6,wet=1)+'</g>'
    o+=f'<path d="M-78,-254 Q-70,-232 -6,-228 Q60,-232 68,-254Z" fill="{SC[0]}"/>'
    # 유리에 댄 손
    o+=T(94,-318,.40,''.join(fingers([(x,-40),(x+a_*.6,-110),(x+a_,h_)],38,CK,CS) for x,h_,a_ in((-48,-178,-14),(-16,-204,-4),(18,-200,6),(50,-168,16)))+fingers([(-54,40),(-96,-4),(-118,-52)],40,CK,CS)+f'<path d="M-64,90 L-66,-30 Q0,-70 66,-30 L62,90Z" fill="{CK}"/><path d="M-70,84 H70 L82,170 H-82Z" fill="{SC[0]}"/>')+'</g>'
    o+=rc(-172,-410,344,166,'none',22,'stroke="#3a2f38" stroke-width="12"')+rc(-5,-404,10,154,'#3a2f38',0,'opacity=".0"')+'<path d="M-140,-254 L-60,-400 H-20 L-100,-254Z" fill="#fff" opacity=".22"/>'
    for q in(-1,1): o+=rc(q*176-22,-176,44,64,'#b93a30',10)+rc(q*176-14,-168,28,24,'#ffb49a',6)
    return o+rc(-66,-130,132,46,'#f3efe2',6,'stroke="#8c8676" stroke-width="4"')+rc(-210,-64,420,26,'#8c8f94',10)+rc(-210,-64,420,8,'#d9dcdf',4)
def kidback(p=0): # 뒷모습. 발 가운데 (0,0), 키 약 560
    q=1 if p else -1; o=el(8,4,120,18,'#7a6274','opacity=".5" filter="url(#b10)"')
    o+=f'<path d="M-58,-220 L-52,{-14-(20 if p else 0)} H-8 L0,-200 L8,{-14-(0 if p else 20)} H52 L58,-220Z" fill="#4d4a5c"/><path d="M-56,{-40-(20 if p else 0)} h50 v40 h-54Z M6,{-40-(0 if p else 20)} h50 l4,40 h-54Z" fill="#5a3a2a"/>'
    o+=ln('M92,-370 Q176,-420 186,-520',YC[1],66)+ln('M92,-370 Q176,-420 186,-520',YC[0],56)+f'<circle cx="188" cy="-548" r="26" fill="{CK}"/>'+''.join(fingers([(178+i*8,-560),(172+i*11,-592)],15,CK,CS) for i in range(4))+ln('M-92,-370 Q-134,-290 -120,-226',YC[1],64)+ln('M-92,-370 Q-134,-290 -120,-226',YC[0],54)+f'<circle cx="-120" cy="-204" r="23" fill="{CK}"/>'
    o+=f'<path d="M-46,-420 C-104,-412 -118,-376 -124,-320 L-132,-190 Q0,-164 132,-190 L124,-320 C118,-376 104,-412 46,-420Z" fill="{YC[0]}"/>'+''.join(ln(f'M-126,{y} Q0,{y+22} 126,{y}',YC[1],6,.6)+ln(f'M-126,{y+11} Q0,{y+33} 126,{y+11}',YC[2],6,.4) for y in(-356,-300,-244))
    o+=f'<path d="M-92,-404 Q-96,-456 -50,-464 H50 Q96,-456 92,-404 Q0,-366 -92,-404Z" fill="{RS}"/>'+''.join(ln(f'M{x},{-452+abs(x)*.05:.0f} q4,24 0,52',RD,5,.5) for x in range(-70,76,20))+f'<path d="M-66,-404 L4,-388 L-8,-262 L-78,-272Z" fill="{RS}"/>'+''.join(ln(f'M{-68-j*2},{-372+j*34} L{0-j*3},{-360+j*34}',RD,6,.55) for j in range(4))+''.join(ln(f'M{-74+j*13},{-270+j*2} v22',RS,7) for j in range(6))
    o+=f'<ellipse cx="-88" cy="-534" rx="13" ry="23" fill="#d59d7e"/><ellipse cx="88" cy="-534" rx="13" ry="23" fill="#efc2a3"/><path d="M-90,-520 C-106,-700 106,-700 90,-520 C84,-470 52,-448 0,-446 C-52,-448 -84,-470 -90,-520Z" fill="{HR}"/>'+''.join(ln(f'M{x*.3:.0f},-644 Q{x*.95:.0f},-600 {x},{-478-abs(x)*.3:.0f}',HL,5,.6) for x in range(-72,80,18))+ln('M-10,-650 Q-26,-684 -50,-684 M4,-652 Q8,-692 -6,-706 M18,-648 Q40,-676 62,-670',HR,11)
    return o

# ---------- 5컷: 창가의 아침 (겨울·비·봄) ----------
def winbg(kind):
    sky={0:('#b9cbdc','#e6edf2'),1:('#8b9aa8','#b4bfc6'),2:('#bfdcec','#fdf1dc')}[kind]; o=shopwall(PC,900)
    o+=rc(90,-160,900,800,PC['line'])+lg('wk',((0,sky[0]),(1,sky[1])))+rc(120,-130,840,740,'url(#wk)')+'<clipPath id="wp"><rect x="120" y="-130" width="840" height="740"/></clipPath><g clip-path="url(#wp)">'
    r=random.Random(3+kind); roof=('#f6f9fb','#55616d','#6d7480')[kind]
    for x,w,h in((60,300,250),(340,280,330),(640,360,270)): o+=rc(x,640-h,w,h,('#9aa6b2','#7d8892','#b5a999')[kind])+f'<path d="M{x-26},{650-h} L{x+50},{580-h} H{x+w-50} L{x+w+26},{650-h}Z" fill="{roof}"/>'+rc(x+60,700-h,70,80,'#ffdf9c' if kind!=2 else '#7d93a5',4)
    if kind==0: o+=''.join(f'<circle cx="{r.randint(120,960)}" cy="{r.randint(-120,600)}" r="{r.uniform(5,13):.0f}" fill="#fff" opacity=".95"/>' for _ in range(80))
    elif kind==1: o+=''.join(ln(f'M{x},{y} l-14,64','#dfe9f0',5,.8) for x,y in((r.randint(120,980),r.randint(-120,580)) for _ in range(70)))
    else: o+=''.join(f'<circle cx="{840+r.gauss(0,120):.0f}" cy="{40+r.gauss(0,110):.0f}" r="{r.randint(24,46)}" fill="{r.choice(["#f7c2cf","#fbdbe2","#f2a9bb"])}"/>' for _ in range(46))+''.join(f'<ellipse cx="{r.randint(130,900)}" cy="{r.randint(0,590)}" rx="10" ry="6" fill="#f9cfd9"/>' for _ in range(26))
    o+='</g>'+rc(528,-130,24,740,PC['wood'][0][0])+rc(120,230,840,20,PC['wood'][0][0])+rc(60,640,960,34,PC['wood'][0][0])
    return G(o,'b10')+('' if kind!=2 else rg('wm',((0,'#ffe9b0',.35),(1,'#ffe9b0',0)))+'<circle cx="700" cy="200" r="900" fill="url(#wm)"/>')
# ---------- 학교 ----------
def cherry(x,y,s,seed,c=('#f7c2cf','#fbdbe2','#f2a9bb'),n=54):
    r=random.Random(seed); o=ln('M0,0 Q-10,-150 -6,-260 M-6,-200 Q-70,-270 -120,-310 M-4,-220 Q60,-290 120,-330','#6b4a44',30)
    return T(x,y,s,o+''.join(f'<circle cx="{r.gauss(0,105):.0f}" cy="{-350+r.gauss(0,74):.0f}" r="{r.randint(34,60)}" fill="{r.choice(c)}"/>' for _ in range(n)))
def school(h,m,night=0):
    sk=((0,'#a9d3ea'),(.45,'#fdf2df')) if not night else ((0,'#232c55'),(.30,'#6d5a85'),(.46,'#f0a878'))
    o=lg('sk',sk)+BG%'url(#sk)'; w,d,l=('#f3e3c4','#cdb48c','#fffaf0') if not night else ('#6f5f70','#4a3f55','#8d7a86'); rf=('#a85b48','#7d3f33') if not night else ('#4f3a4c','#352638')
    o+=G('<path d="M-700,800 Q-200,560 300,700 T1100,640 T1800,720 V1100 H-700Z" fill="%s"/>'%('#b9d0b0' if not night else '#54476a'),'b4')
    o+=rc(20,470,1040,430,w)+f'<path d="M-20,478 L60,400 H1020 L1100,478Z" fill="{rf[0]}"/>'+rc(-20,472,1120,14,rf[1])
    o+=rc(400,330,280,570,w)+f'<path d="M370,340 L540,200 L710,340Z" fill="{rf[0]}"/>'+rc(366,334,348,14,rf[1])+rc(400,346,280,8,d)
    P=dict(dial='#fffdf4' if not night else '#ffeebc',ink='#2f2a2c'); o+=T(540,448,1,f'<circle r="88" fill="{rf[1]}"/><circle r="80" fill="{l}"/>'+wface(74,h,m,P))
    wn='#8fb4c8' if not night else '#ffd98a'
    for x in(60,170,280,730,840,950):
        for y in(520,700): o+=rc(x,y,82,118,l if not night else '#3d3248',4)+rc(x+7,y+7,68,104,wn)+rc(x+38,y+7,6,104,l if not night else '#3d3248')+rc(x+7,y+52,68,6,l if not night else '#3d3248')+(f'<circle cx="{x+41}" cy="{y+60}" r="92" fill="#ffcf7a" opacity=".16" filter="url(#b22)"/>' if night else '')
    o+=rc(460,640,160,260,l if not night else '#3d3248',4)+rc(472,652,64,248,wn)+rc(544,652,64,248,wn)
    o+=lg('gd',((0,'#ecd9b2'),(1,'#c4a677')) if not night else ((0,'#8f6f70'),(1,'#3a2f44')))+'<path d="M-700,896 H1800 V2300 H-700Z" fill="url(#gd)"/>'+f'<path d="M440,900 H640 L1080,2300 H0Z" fill="{"#f7ead0" if not night else "#ffcf8a"}" opacity="{.75 if not night else .32}"/>'
    c=('#f7c2cf','#fbdbe2','#f2a9bb') if not night else ('#8d6a86','#a67d92','#74587a')
    o+=cherry(-60,960,1.0,2,c)+cherry(1150,960,1.05,4,c)+cherry(-420,980,1.1,6,c)+cherry(1520,980,1.1,8,c)
    for x in(-10,990): o+=rc(x,770,100,330,('#b9836a','#86586a')[night],4)+rc(x-10,750,120,30,('#e0c09c','#a5808a')[night],4)+''.join(rc(x+(j%2)*50,790+j*34,50,3,'#000',0,'opacity=".18"') for j in range(9))+(f'<circle cx="{x+50}" cy="726" r="26" fill="#fff0bd"/><circle cx="{x+50}" cy="726" r="180" fill="#ffd98a" opacity=".35" filter="url(#b22)"/>' if night else '')
    return o
def wrist(h,m): # 왼 손목의 시계. 원점 = 시계 가운데
    c,s=CK,CS; o='<path d="M-760,-150 Q0,-110 640,-60 V300 Q0,260 -760,330Z" fill="#3a2a20" opacity=".28" filter="url(#b22)" transform="translate(0,50)"/>'
    o+=''.join(fingers([(560,-104+i*66),(740,-84+i*60),(900,-50+i*56)],74,c,s) for i in(3,2,1,0))
    o+=lg('wr',((0,'#f8d9c0'),(.5,c),(1,'#d9a283')))+'<path d="M-230,-166 Q0,-150 190,-170 Q330,-214 470,-196 Q600,-176 640,-110 V150 Q560,214 420,204 Q290,196 190,170 Q0,150 -230,166Z" fill="url(#wr)"/>'+fingers([(330,168),(470,232),(610,226)],80,c,s)+ln('M520,-120 q30,20 34,52 M520,-40 q28,16 32,44 M512,40 q26,14 30,36',s,5,.55)
    o+=rc(-250,-184,56,368,'#f7f5ee',10,'stroke="#cfcabd" stroke-width="4"')+lg('us',((0,'#4a5062'),(.4,UC[0]),(1,UC[1])))+'<path d="M-900,-290 L-232,-206 L-228,206 L-900,300Z" fill="url(#us)"/>'+ln('M-262,-200 L-258,202',UC[1],8,.8)+''.join(f'<circle cx="{-330-i*62}" cy="{150+i*8}" r="19" fill="#8a6420"/><circle cx="{-331-i*62}" cy="{148+i*8}" r="16" fill="#e3b24c"/><circle cx="{-336-i*62}" cy="{143+i*8}" r="5" fill="#fff3c9"/>' for i in range(3))
    return o+T(0,0,.62,strap(1,1,264)+case()+dial()+hands(h,m)+GLASS)
def lookwatch(sl='#2c3753',sd='#161d30',h=6,m=50): # 손목시계를 보는 두 팔 (얼굴 좌표)
    c,s=CK,CS; o=''
    q='M244,372 Q318,560 286,668 Q258,716 206,664 L92,556'; o+=ln(q,sd,122)+ln(q,sl,112)+ln('M262,560 Q244,600 214,612 M286,620 Q262,640 236,640',sd,6,.5)
    o+=T(74,540,.98,f'<path d="M36,-32 L-30,-92 Q-64,-104 -84,-74 Q-96,-40 -70,-10 L-6,46Z" fill="{c}"/>'+fingers([(-26,-84),(-70,-104),(-92,-70)],27,c,s)+fingers([(-44,-64),(-90,-76),(-102,-42)],27,c,s)+fingers([(-58,-40),(-98,-46),(-98,-14)],26,c,s)+fingers([(-62,-16),(-90,-16),(-80,10)],24,c,s)+fingers([(-4,-54),(-38,-60),(-64,-38)],28,c,s))
    o+=T(98,562,.27,strap(1,1,264)+case()+dial()+hands(h,m)+GLASS,222)
    q='M-244,372 Q-320,580 -276,690 Q-246,732 -190,704 L-62,650'; o+=ln(q,sd,122)+ln(q,sl,112)+ln('M-266,580 Q-250,622 -214,636',sd,6,.5)
    return o+T(-30,634,1,f'<path d="M-50,-40 Q10,-66 50,-40 L58,14 Q10,44 -38,44Z" fill="{c}"/>'+fingers([(20,18),(64,8),(98,-10)],25,c,s)+fingers([(24,-2),(72,-14),(108,-32)],26,c,s)+fingers([(24,-22),(70,-38),(104,-58)],26,c,s)+fingers([(14,-36),(48,-62),(74,-86)],25,c,s))
def dangleT(h,m,**k): return dangle(h,m,**k)+dtag()+minitag(128,470,6,1.3)

def nightgate(): return G(f'<g transform="translate(0,-120)">{school(6,50,1)}</g>','b4')
def crowd2(): # 웃는 사람들 뒷모습
    h=lambda x,y,s,hair,coat:G(T(x,y,s,f'<path d="M-52,60 C-150,84 -196,120 -206,220 L-226,1100 H226 L206,220 C196,120 150,84 52,60Z" fill="{coat}"/><path d="M-40,20 H40 V84 Q0,110 -40,84Z" fill="#a97354"/><ellipse cx="0" cy="-40" rx="88" ry="98" fill="{hair}"/>'),'b10')
    return h(70,1130,1.25,'#4b342c','#5f3b51')+h(1030,1160,1.3,'#26242a','#3f4a56')
def timepill(t,c='#1c2430',f='#fff'): return rc(-118,-46,236,92,c,46,'opacity=".92"')+tx(0,22,64,f,t,KR,x2='letter-spacing="2"')
def cushion(P): return el(540,1150,430,60,'#000','opacity=".4" filter="url(#b22)"')+lg('cu',((0,P['vel']),(1,'#20283a' if P['k']=='c' else '#5d2522')))+'<path d="M150,1010 Q150,900 270,890 H810 Q930,900 930,1010 L960,1130 Q940,1190 860,1190 H220 Q140,1190 120,1130Z" fill="url(#cu)"/><path d="M270,892 H810 Q900,900 922,960 Q540,900 158,960 Q180,900 270,892Z" fill="#fff" opacity=".14"/>'
def deskP(P,y=1130): w,d,l=P['wood'][0]; return lg('dq',((0,l),(.12,w),(1,d)))+rc(-700,y,2500,1300,'url(#dq)')+rc(-700,y,2500,10,'#fff',0,'opacity=".35"')
