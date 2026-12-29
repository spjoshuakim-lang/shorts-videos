import sys; sys.path.insert(0,"/home/claude/shorts-videos/tools/story")
import art
from art import *
import random
W,C=True,False
import inspect
_n=inspect.getsource(art.night).replace("r=random.Random(9); x=-80","r=random.Random(9); x=-640").replace("while x<1160","while x<1720").replace('x="-80"','x="-640"').replace('width="1240"','width="2360"')
exec(_n)
pen='font-family="Gaegu" font-weight="700"'
def shoulder(): # blurred OTS man, right foreground
    return f'<g filter="url(#b10)">{T(1065,2230,2.55,man_back())}</g>'
def hand_left_top():
    # back of LEFT hand seen by owner: thumb to the right
    o='<path d="M-190,980 L-150,330 Q0,270 160,330 L210,980Z" fill="url(#nav)"/><path d="M-160,430 Q0,370 168,430 M-170,560 Q0,500 180,560 M-178,690 Q0,630 190,690 M-186,820 Q0,760 200,820" stroke="#0e162c" stroke-width="10" fill="none"/><path d="M-158,450 Q0,390 166,450 M-168,580 Q0,520 178,580" stroke="#5a6fa3" stroke-width="12" fill="none" opacity=".35"/><path d="M-154,338 Q0,274 162,338 L164,384 Q0,320 -156,384Z" fill="#1a2543"/>'
    o+='<path d="M-96,360 L-112,190 Q-120,60 -100,20 Q0,-30 96,16 Q124,80 112,190 L100,360 Q0,310 -96,360Z" fill="'+SK+'"/><path d="M-96,350 L-112,190 Q-120,60 -100,20 L-60,0 Q-84,120 -50,340Z" fill="#b57f5f" opacity=".45" filter="url(#b4)"/>'
    o+=fingers([(92,190),(150,110),(150,30)],58)+f'<path d="M96,140 L70,250 L108,240Z" fill="{SK}"/>'
    for x1,y1,x2,y2,x3,y3 in((-82,40,-104,-60,-96,-138),(-28,16,-36,-100,-32,-196),(28,14,28,-104,24,-200),(80,34,86,-66,74,-150)):
        o+=fingers([(x1,y1),(x2,y2),(x3,y3)],52)
        o+=f'<path d="M{x3-13},{y3-14} q13,-16 26,0 v18 q-13,8 -26,0Z" fill="#f2d3bd"/><path d="M{x2-14},{y2-2} q14,8 28,0 M{x2-12},{y2+9} q12,6 24,0" stroke="#a8735a" stroke-width="3.5" fill="none"/>'
    o+=f'<path d="M-104,60 Q0,20 104,56 L100,110 H-108Z" fill="{SK}"/><g fill="none" stroke="#b27c5e" stroke-width="5" stroke-linecap="round" opacity=".7"><path d="M-78,56 q-6,70 4,120"/><path d="M-26,40 q-4,80 2,130"/><path d="M28,38 q2,80 0,130"/></g><g fill="none" stroke="#b27c5e" stroke-width="4" opacity=".8"><path d="M-92,34 q12,-9 24,0 M-38,20 q12,-9 24,0 M18,18 q12,-9 24,0 M68,32 q12,-9 24,0"/></g>'
    # scar
    o+='<path d="M-40,232 Q-8,196 34,190" stroke="#f6d9cb" stroke-width="11" fill="none" stroke-linecap="round"/><path d="M-40,232 Q-8,196 34,190" stroke="#bf6a5d" stroke-width="4" fill="none" stroke-linecap="round"/><path d="M-24,206 l12,20 M-2,192 l10,20 M18,184 l6,20" stroke="#c98476" stroke-width="4" stroke-linecap="round"/>'
    return o
def receipt():
    o='<path d="M250,190 H830 V1330 l-29,-18 -29,18 -29,-18 -29,18 -29,-18 -29,18 -29,-18 -29,18 -29,-18 -29,18 -29,-18 -29,18 -29,-18 -29,18 -29,-18 -29,18 -29,-18 -29,18 -29,-18 -29,18 -29,-18Z" fill="#04060c" opacity=".55" filter="url(#b22)" transform="translate(18,26)"/>'
    o+='<linearGradient id="pp" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#fbf4e4"/><stop offset="1" stop-color="#e2d2b4"/></linearGradient><path d="M250,190 H830 V1330 l-29,-18 -29,18 -29,-18 -29,18 -29,-18 -29,18 -29,-18 -29,18 -29,-18 -29,18 -29,-18 -29,18 -29,-18 -29,18 -29,-18 -29,18 -29,-18 -29,18 -29,-18Z" fill="url(#pp)"/><path d="M250,560 H830 M250,930 H830" stroke="#cbb78f" stroke-width="4" opacity=".7"/><path d="M250,566 H830 M250,936 H830" stroke="#fff" stroke-width="4" opacity=".6"/><path d="M700,190 q30,300 -10,560" stroke="#cbb78f" stroke-width="3" fill="none" opacity=".5"/>'
    return o
rows=['11/20','11/27','12/4','12/11','12/18']
def row(i):
    y=370+i*150
    return f'<g {pen} fill="#26324f" transform="rotate(-1.5 540 {y})"><text x="305" y="{y}" font-size="62">{rows[i]}</text><text x="775" y="{y}" font-size="84" text-anchor="end">1,800원</text></g>'
def ward():
    o='<linearGradient id="wd" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#8d6a45"/><stop offset="1" stop-color="#e0b071"/></linearGradient><rect x="-80" y="-140" width="1240" height="2200" fill="url(#wd)"/>'
    o+='<rect x="110" y="200" width="400" height="470" rx="6" fill="#17233c"/><g fill="#e8b765" opacity=".7"><rect x="150" y="520" width="18" height="26"/><rect x="230" y="560" width="18" height="26"/><rect x="330" y="500" width="18" height="26"/><rect x="420" y="570" width="18" height="26"/></g><path d="M110,670 V590 H200 V540 H280 V610 H380 V520 H450 V670Z" fill="#0d1629" opacity=".8"/><g stroke="#f0ddbc" stroke-width="16" fill="none"><rect x="110" y="200" width="400" height="470"/><path d="M310,200 V670"/></g><path d="M80,170 H170 Q190,420 150,700 H80Z M540,170 H450 Q430,420 470,700 H540Z" fill="#e9d5ae"/>'
    o+='<path d="M820,330 h130 l40,130 H780Z" fill="#fff0c4"/><rect x="878" y="460" width="14" height="340" fill="#7a5a38"/><ellipse cx="885" cy="470" rx="340" ry="320" fill="#ffd27a" opacity=".55" filter="url(#b60)"/>'
    return f'<g filter="url(#b4)">{o}</g>'
def bed_back(): return '<rect x="60" y="640" width="900" height="560" rx="40" fill="#cdb48c"/><rect x="100" y="680" width="820" height="520" rx="30" fill="#b89a6e"/><path d="M190,760 Q500,690 810,760 Q860,900 820,1120 H180 Q140,900 190,760Z" fill="#fff6e6"/><path d="M230,800 Q300,900 240,1050" stroke="#dcc9a8" stroke-width="10" fill="none"/>'
def blanket(): return '<linearGradient id="bk" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fbeed6"/><stop offset=".5" stop-color="#d8bd92"/><stop offset="1" stop-color="#8d6c48"/></linearGradient><path d="M10,1236 Q200,1150 520,1190 T1020,1216 V2060 H10Z" fill="url(#bk)"/><path d="M60,1290 Q300,1240 420,1420 M700,1260 Q640,1360 760,1520 M900,1250 Q980,1330 960,1480" stroke="#c0a071" stroke-width="12" fill="none" opacity=".5" filter="url(#b4)"/>'
def cup():
    c='#f3c8ab'; s='#cf9576'
    o='<path d="M-74,-90 H74 L60,90 Q0,108 -60,90Z" fill="#fdfaf2"/><ellipse cx="0" cy="-90" rx="74" ry="17" fill="#fff"/><ellipse cx="0" cy="-88" rx="62" ry="12" fill="#f1e6d2"/><path d="M-74,-90 L-60,90 Q-40,98 -24,100 L-34,-80Z" fill="#cdbfa6" opacity=".45"/>'
    o+='<path d="M-250,-60 Q-290,60 -210,110 L-90,76 L-104,4 L-160,-10Z M250,-60 Q290,60 210,110 L90,76 L104,4 L160,-10Z" fill="url(#gown)"/>'
    for i in range(4):
        y=-44+i*32; o+=fingers([(-98,y+14),(-40,y+2),(-14,y)],30,c,s)+fingers([(98,y+14),(40,y+2),(14,y)],30,c,s)
    o+=f'<path d="M-120,-10 Q-86,-60 -66,-34 L-70,70 Q-100,90 -124,60Z M120,-10 Q86,-60 66,-34 L70,70 Q100,90 124,60Z" fill="{c}"/>'
    return o
def corridor():
    o='<linearGradient id="co" x1="0" x2="1"><stop offset="0" stop-color="#2d2a35"/><stop offset=".6" stop-color="#6d543f"/><stop offset="1" stop-color="#b98a52"/></linearGradient><rect x="-80" y="-140" width="1240" height="2200" fill="url(#co)"/><path d="M-80,1200 H1160 V2060 H-80Z" fill="#3b3035"/><rect x="760" y="240" width="300" height="980" fill="#ffd892"/><rect x="800" y="290" width="220" height="420" fill="#fff0c8"/><path d="M740,220 h340 v1000 h-26 V246 H766 V1220 h-26Z" fill="#6a4c33"/><path d="M760,1220 H1060 L980,1700 H420Z" fill="#ffc877" opacity=".4"/><rect x="60" y="300" width="380" height="250" rx="8" fill="#4d4550"/><rect x="80" y="320" width="340" height="210" fill="#5d5560"/><path d="M-80,860 H1160" stroke="#8a6b4c" stroke-width="22"/>'
    o+='<ellipse cx="900" cy="640" rx="420" ry="560" fill="#ffcf84" opacity=".4" filter="url(#b60)"/>'
    return f'<g filter="url(#b10)">{o}</g>'
def gimbap_hand():
    o='<path d="M-20,360 L70,60 L210,120 L190,520 H-60Z" fill="url(#nav)"/><path d="M60,110 L200,170 M30,210 L196,270 M6,310 L190,370" stroke="#0e162c" stroke-width="9"/>'
    o+='<path d="M20,110 L46,-10 Q80,-44 128,-10 L150,80 L110,150Z" fill="'+SK+'"/>'
    o+='<path d="M0,-150 Q14,-164 28,-150 L118,-2 Q122,20 100,24 H-72 Q-94,20 -90,-2Z" fill="#fbf7ec"/><path d="M-44,-46 H72 L118,-2 Q122,20 100,24 H-72 Q-94,20 -90,-2Z" fill="#1c2b25"/><path d="M-2,-120 q6,-10 14,-14" stroke="#fff" stroke-width="6" fill="none"/>'
    for i,(x,y) in enumerate(((96,-30),(100,0),(96,30),(84,56))): o+=fingers([(x+34,y+24),(x-14,y+4),(x-46,y+2)],30)
    o+=fingers([(40,80),(10,56),(-6,30)],34)
    return o
def alba_arms():
    c='#f3c8ab'; s='#cf9576'; o=''
    for k in(-1,1):
        o+=f'<path d="M{k*256},-118 Q{k*338},-20 {k*300},50 L{k*214},14 Q{k*226},-50 {k*176},-110Z" fill="#e9e6e0"/><path d="M{k*214},14 Q{k*226},-50 {k*190},-96" stroke="#b9b5b0" stroke-width="6" fill="none"/><path d="M{k*304},44 L{k*212},12 L{k*204},40 L{k*292},76Z" fill="#fff"/>'
        o+=f'<path d="M{k*290},66 L{k*210},40 Q{k*160},70 {k*164},120 Q{k*220},150 {k*270},110Z" fill="{c}"/>'
        for i in range(4): o+=fingers([(k*(236-i*4),76+i*17),(k*(180-i*3),92+i*16),(k*(138-i*2),92+i*15)],25,c,s)
    return o
def bag(): # plastic bag w/ dosirak + milk
    o='<path d="M-60,-150 Q-70,-260 0,-262 Q70,-260 60,-150" fill="none" stroke="#f5efe2" stroke-width="16"/>'+T(56,-70,.95,milk())+'<path d="M-150,-120 Q0,-160 150,-120 L176,170 Q0,200 -176,170Z" fill="#fff8ea" opacity=".8"/><path d="M-120,60 H60 L52,130 H-112Z" fill="#33343b" opacity=".45"/><path d="M-100,-120 q-20,140 -10,280 M90,-124 q30,140 20,280 M-10,-140 q10,120 -6,220" stroke="#d9cdb4" stroke-width="7" fill="none" opacity=".8"/>'
    return o
def grip():
    return '<path d="M-90,14 L-330,190 Q-390,290 -290,350 Q-200,380 -110,300 L56,80Z" fill="url(#nav)" stroke="#0e162c" stroke-width="7"/><path d="M-160,76 Q-90,110 -50,196 M-236,130 Q-160,180 -130,276" stroke="#0e162c" stroke-width="8" fill="none"/>'+f'<path d="M-96,40 Q-90,-40 0,-46 Q80,-40 74,20 Q40,76 -40,84Z" fill="{SK}"/>'+''.join(fingers([(-46+i*33,-26+abs(i-1.5)*5),(-42+i*33,16),(-40+i*32,38)],33) for i in range(4))+'<path d="M-60,-20 Q-30,-34 6,-32" stroke="#c98476" stroke-width="5" fill="none" stroke-linecap="round"/>'
def pos():
    return '<rect x="-14" y="60" width="28" height="150" fill="#2a3038"/><rect x="-150" y="-80" width="300" height="160" rx="14" fill="#20262e"/><rect x="-134" y="-64" width="268" height="128" rx="6" fill="#0c1a1c"/><text x="0" y="-18" font-family="Noto Sans CJK KR" font-weight="700" font-size="32" fill="#7fd6c0" text-anchor="middle">부족한 금액</text><text x="0" y="44" font-family="Noto Sans CJK KR" font-weight="900" font-size="60" fill="#ff8f6b" text-anchor="middle">500원</text>'
def tag(): return f'<g transform="rotate(-8)"><path d="M-160,-66 H160 V66 H-160Z" fill="#ffe27a"/><path d="M-160,44 H160 V66 H-160Z" fill="#e9c14e" opacity=".5"/><text x="0" y="46" {pen} font-size="122" fill="#c8452f" text-anchor="middle">1+1</text></g>'
S={}
S['1_bg']=night(); S['1_store']=store(C)+ground(C); S['1_man']=T(620,1370,.84,man_back())
S['2_bg']=interior(C); 
for n,a in(('o',dict(eo=.72,mouth='flat',look=(5,6),brow=-4,turn=5)),('c',dict(eo=.1,mouth='flat',brow=-4,turn=5)),('t',dict(eo=.72,mouth='talk',look=(5,6),brow=-4,turn=5))):
    S['2_al_'+n]=T(370,650,1.35,alba_body()+alba_head(**a))
S['2_ct']=counter(1180,C)+T(300,1190,.95,dosirak())+T(668,1035,.82,pos())
S['2_fg']=shoulder()
S['3_bg']='<linearGradient id="tb" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#dfe9f0"/><stop offset="1" stop-color="#7b8d9c"/></linearGradient><rect x="-80" y="-140" width="1240" height="2200" fill="url(#tb)"/><path d="M-80,-140 H1160 V60 Q540,130 -80,60Z" fill="#39485a" filter="url(#b22)"/><path d="M100,-140 L420,2060 H620 L240,-140Z" fill="#fff" opacity=".22" filter="url(#b22)"/><path d="M200,2060 Q220,1100 520,820 Q860,800 1160,1500 V2060Z" fill="#1c2836" opacity=".35" filter="url(#b60)"/>'+coin(690,330,58)+coin(560,270,46,'#d2d4d8')
S['3_hand']=coin(330,560,62)+coin(478,500,48,'#d0d3d8')+coin(622,520,48,'#d6d8dc')+coin(745,610,36,'#d59b62','#94602f')+T(520,960,1.35,hand_left_top())
S['4_bg']=night()+'<g filter="url(#b10)"><rect x="-620" y="-140" width="870" height="2200" fill="#9fb3c2"/><rect x="830" y="-140" width="870" height="2200" fill="#8fa5b6"/>'+shelves(21,-620,420,830,800,5)+shelves(22,870,420,830,800,5)+'<path d="M250,-140 H830 V200 H250Z" fill="#b9cbd8"/><path d="M250,1180 H830 L1160,2060 H-80Z" fill="#a9bac6"/><g stroke="#e4eef5" stroke-width="22" fill="none"><rect x="250" y="200" width="580" height="1000"/></g></g><ellipse cx="540" cy="40" rx="500" ry="180" fill="#f0f9ff" opacity=".6" filter="url(#b60)"/>'
S['4_man']=f'<g filter="url(#b4)">{T(540,1200,1.05,man_back())}</g>'
S['4_ct']='<linearGradient id="c4" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#e6edf2"/><stop offset="1" stop-color="#8494a0"/></linearGradient><path d="M-80,1130 H1160 V2060 H-80Z" fill="url(#c4)"/><rect x="-80" y="1130" width="1240" height="10" fill="#fff"/>'
S['4_rc']='<g transform="translate(500,1240) skewX(-24) rotate(-3)"><path d="M-150,-70 H170 V150 H-150Z" transform="translate(12,16)" fill="#1c2836" opacity=".4" filter="url(#b10)"/><path d="M-150,-76 Q0,-60 170,-82 V142 Q10,160 -150,142Z" fill="#fdfaf0"/><path d="M-150,-76 Q0,-60 170,-82 V-20 Q0,0 -150,-14Z" fill="#fff"/><g stroke="#3b4a6b" stroke-width="7" stroke-linecap="round" fill="none" opacity=".75"><path d="M-116,-20 q14,-14 24,4 t26,0 M-20,-22 q20,-14 34,4 t40,-4 M-116,34 q14,-14 24,4 t26,0 M-20,32 q20,-14 34,4 t40,-4 M-116,88 q14,-14 24,4 t26,0 M-20,86 q20,-14 34,4 t40,-4"/></g></g>'
S['5_bg']='<radialGradient id="dk" cx=".5" cy=".4" r=".8"><stop offset="0" stop-color="#5a4028"/><stop offset="1" stop-color="#120d10"/></radialGradient><rect x="-80" y="-140" width="1240" height="2200" fill="url(#dk)"/>'
S['5_pp']=receipt()
for i in range(5): S[f'5_r{i}']=row(i)
S['5_milk']=f'<g {pen} fill="#b5352a" transform="rotate(-4 540 1200)"><text x="540" y="1205" font-size="150" text-anchor="middle">우유</text></g>'
S['5_circ']='<path d="M395,1180 C370,1080 560,1050 660,1090 C760,1140 700,1260 540,1262 C420,1262 370,1210 420,1120" fill="none" stroke="#b5352a" stroke-width="10" stroke-linecap="round"/>'
S['6_bg']=ward(); S['6_man']=T(850,600,.86,man_body(330,1150)+man_head(eo=.5,look=(-10,6),mouth='smile',turn=-16,uid='m6')); S['6_man_c']=T(850,600,.86,man_body(330,1150)+man_head(eo=.1,mouth='smile',turn=-16,uid='m6'))
S['6_bed']=bed_back()
S['6_boy']=T(420,860,1.12,boy(eo=.98)); S['6_boy_c']=T(420,860,1.12,boy(eo=.1)); S['6_bl']=blanket(); S['6_cup']=T(424,1190,1.0,cup())
S['7_bg']=corridor()
for n,a in(('o',dict(eo=.55,look=(-4,6),mouth='sad',turn=-8)),('c',dict(eo=.1,mouth='sad',turn=-8))): S['7_man_'+n]=T(500,680,1.3,man_body(330,1150)+man_head(uid='m7',**a))
S['7_hand']=T(690,1230,1.35,gimbap_hand())
S['8_bg']=interior(W)
for n,a in(('o',dict(eo=.85,mouth='smile',look=(0,2))),('c',dict(eo=.1,mouth='smile')),('t',dict(eo=.85,mouth='talk',look=(0,2)))): S['8_al_'+n]=T(540,560,1.35,alba_body()+alba_head(**a))
S['8_ct']=counter(1200,W)
S['8_gift']=T(470,1230,1.15,dosirak())+T(740,1120,1.1,milk())+T(405,1070,.8,tag())+T(540,1130,1.3,alba_arms())
S['9_bg']=night(W)+f'<g filter="url(#b10)">{store(W)}{ground(W)}</g><ellipse cx="540" cy="860" rx="600" ry="460" fill="#ffc46e" opacity=".35" filter="url(#b60)"/>'
for n,a in(('o',dict(eo=.62,look=(0,2),mouth='smile',wet=1)),('c',dict(eo=.1,mouth='smile'))): S['9_man_'+n]=T(540,720,1.28,man_body(330,1150)+man_head(uid='m9',**a))
S['9_tear']='<path d="M640,752 q7,34 3,70" stroke="#e9f7ff" stroke-width="7" stroke-linecap="round" fill="none" opacity=".85"/>'
S['9_bag']=T(690,1330,1.05,bag())+T(690,1080,1.05,grip())
