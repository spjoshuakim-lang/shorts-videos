"""예시: 편의점 1,800원 (2026-12-26). 구조 참고용 — 이야기·대사·장면을 다시 쓰지 말 것."""
import math, numpy as np
from art import *
CUTS=[0,7.0,10.6,15.4,23.3,29.6,34.8,39.9,46.8,53.0]
V={'n1':.8,'a2':7.6,'m3':11.0,'n4':15.8,'n5':24.0,'n6':30.1,'n7':35.2,'n8':40.3,'a8':42.8,'n9':47.9}
v=lambda k,o:V[k]+o
CAPS=[(v('n1',0),v('n1',1.4),'금요일 밤마다','n'),
(v('n1',1.6),v('n1',5.9),'꼭 <b>500원, 1,000원</b>이<br>모자란 손님이 있었습니다','n'),
(v('a2',0),v('a2',2.8),'“손님, 오늘도<br>돈이 모자라요.”','say'),
(v('m3',0),v('m3',4.35),'“미안해요. 다음 주엔,<br>꼭 맞춰 올게요.”','say'),
(v('n4',0),v('n4',2.1),'알바생도 지쳐 갔죠','n'),
(v('n4',2.95),v('n4',4.15),'그런데 그날','n'),
(v('n4',4.4),v('n4',7.2),'그가 <b>영수증 한 장</b>을<br>두고 갔습니다','n'),
(v('n5',0),v('n5',2.4),'뒷면엔 매주 똑같은 숫자','n'),
(v('n5',3.38),29.45,'<b>1,800원</b>','big'),
(v('n6',0),v('n6',2.0),'항암 치료 중인 손자의','n'),
(v('n6',2.28),34.65,'<b>따뜻한 우유값</b>이었습니다','n'),
(v('n7',0),v('n7',1.7),'자기 저녁값을 줄여','n'),
(v('n7',1.95),39.7,'매주 그 돈을<br>남겨 온 겁니다','n'),
(v('n8',0),v('n8',2.1),'그리고, 다음 금요일','n'),
(v('a8',0),v('a8',3.8),'“도시락이랑 우유,<br>오늘 <b>1+1</b>이에요.”','say'),
(v('n9',0),52.4,'그런 행사는, 없었습니다','n'),
(50.6,52.4,'AI 음성으로 제작','foot')]

FADES=(6,7,9)
VOICES={'narr':('ko-KR-InJoonNeural','-6%','-4Hz'),'clerk':('ko-KR-SunHiNeural','-2%','+0Hz'),'man':('ko-KR-HyunsuMultilingualNeural','-14%','-14Hz')}
GAIN={'n9':.105,'m3':.11}
LINES={'n1': ('narr', '금요일 밤마다, 꼭 오백 원, 천 원이 모자란 손님이 있었습니다.'),
 'n4': ('narr', '알바생도 지쳐 갔죠. 그런데 그날, 그가 영수증 한 장을 두고 갔습니다.'),
 'n5': ('narr', '뒷면엔 매주 똑같은 숫자. 천팔백 원.'),
 'n6': ('narr', '항암 치료 중인 손자의, 따뜻한 우유값이었습니다.'),
 'n7': ('narr', '자기 저녁값을 줄여, 매주 그 돈을 남겨 온 겁니다.'),
 'n8': ('narr', '그리고, 다음 금요일.'),
 'n9': ('narr', '그런 행사는, 없었습니다.'),
 'a2': ('clerk', '손님, 오늘도 돈이 모자라요.'),
 'a8': ('clerk', '도시락이랑 우유, 오늘 원 플러스 원이에요.'),
 'm3': ('man', '미안해요. 다음 주엔, 꼭 맞춰 올게요.')}
W,C=True,False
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
def blanket(): return '<linearGradient id="bk" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#fbeed6"/><stop offset=".5" stop-color="#d8bd92"/><stop offset="1" stop-color="#8d6c48"/></linearGradient><path d="M-80,1230 Q200,1150 520,1190 T1160,1210 V2060 H-80Z" fill="url(#bk)"/><path d="M60,1290 Q300,1240 420,1420 M700,1260 Q640,1360 760,1520 M900,1250 Q980,1330 960,1480" stroke="#c0a071" stroke-width="12" fill="none" opacity=".5" filter="url(#b4)"/>'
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
S['4_bg']=night()+'<g filter="url(#b10)"><rect x="-80" y="-140" width="330" height="2200" fill="#9fb3c2"/><rect x="830" y="-140" width="330" height="2200" fill="#8fa5b6"/>'+shelves(21,-80,420,290,800,5)+shelves(22,870,420,290,800,5)+'<path d="M250,-140 H830 V200 H250Z" fill="#b9cbd8"/><path d="M250,1180 H830 L1160,2060 H-80Z" fill="#a9bac6"/><g stroke="#e4eef5" stroke-width="22" fill="none"><rect x="250" y="200" width="580" height="1000"/></g></g><ellipse cx="540" cy="40" rx="500" ry="180" fill="#f0f9ff" opacity=".6" filter="url(#b60)"/>'
S['4_man']=f'<g filter="url(#b4)">{T(540,1200,1.05,man_back())}</g>'
S['4_ct']='<linearGradient id="c4" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#e6edf2"/><stop offset="1" stop-color="#8494a0"/></linearGradient><path d="M-80,1130 H1160 V2060 H-80Z" fill="url(#c4)"/><rect x="-80" y="1130" width="1240" height="10" fill="#fff"/>'
S['4_rc']='<g transform="translate(500,1240) skewX(-24) rotate(-3)"><path d="M-150,-70 H170 V150 H-150Z" transform="translate(12,16)" fill="#1c2836" opacity=".4" filter="url(#b10)"/><path d="M-150,-76 Q0,-60 170,-82 V142 Q10,160 -150,142Z" fill="#fdfaf0"/><path d="M-150,-76 Q0,-60 170,-82 V-20 Q0,0 -150,-14Z" fill="#fff"/><g stroke="#3b4a6b" stroke-width="7" stroke-linecap="round" fill="none" opacity=".75"><path d="M-116,-20 q14,-14 24,4 t26,0 M-20,-22 q20,-14 34,4 t40,-4 M-116,34 q14,-14 24,4 t26,0 M-20,32 q20,-14 34,4 t40,-4 M-116,88 q14,-14 24,4 t26,0 M-20,86 q20,-14 34,4 t40,-4"/></g></g>'
S['5_bg']='<radialGradient id="dk" cx=".5" cy=".4" r=".8"><stop offset="0" stop-color="#5a4028"/><stop offset="1" stop-color="#120d10"/></radialGradient><rect x="-80" y="-140" width="1240" height="2200" fill="url(#dk)"/>'
S['5_pp']=receipt()
for i in range(5): S[f'5_r{i}']=row(i)
S['5_milk']=f'<g {pen} fill="#b5352a" transform="rotate(-4 540 1200)"><text x="540" y="1205" font-size="150" text-anchor="middle">우유</text></g>'
S['5_circ']='<path d="M395,1180 C370,1080 560,1050 660,1090 C760,1140 700,1260 540,1262 C420,1262 370,1210 420,1120" fill="none" stroke="#b5352a" stroke-width="10" stroke-linecap="round"/>'
S['6_bg']=ward(); S['6_man']=T(850,600,.86,man_body()+man_head(eo=.5,look=(-10,6),mouth='smile',turn=-16,uid='m6')); S['6_man_c']=T(850,600,.86,man_body()+man_head(eo=.1,mouth='smile',turn=-16,uid='m6'))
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
LAYERS=S
def scene(E,c,t,l,u):
    put,M,flakes,dust,steam,wipe,blink,talking,ease,out=E.put,E.M,E.flakes,E.dust,E.steam,E.wipe,E.blink,E.talking,E.ease,E.out
    im=E.new(); br=math.sin(t*1.9)*2.2
    if c==1:
        z=1+.10*ease(u)
        put(im,'1_bg',M(1+.04*u,540,900)); put(im,'1_store',M(z,540,1000)); 
        wk=ease(l/4.6); bob=abs(math.sin(l*3.93))*7*(1-ease((l-4.2)/.6)) if l<4.9 else 0
        flakes(im,t,0,0,False); put(im,'1_man',M(z*(1.30-.30*wk),620-0,1370,0,-bob+150*(1-wk),math.sin(l*3.93)*.8*(1-ease((l-4.2)/.6)))); flakes(im,t,0,0,True); g='neutral'
    elif c==2:
        z=1.02+.05*u; put(im,'2_bg',M(1+.02*u)); n='c' if blink(t,(8.35,10.1)) else 't' if talking('a2',t) else 'o'
        put(im,'2_al_'+n,M(z,540,1100,0,br)); put(im,'2_ct',M(z,540,1100)); put(im,'2_fg',M(z*1.02,900,1300,14*math.sin(t*.8)+18*u,br)); g='cold'
    elif c==3:
        z=1.03+.05*u; put(im,'3_bg',M(z)); k=out((l-.1)/.95); put(im,'3_hand',M(z,540,960,(1-k)*60,(1-k)*560+math.sin(t*9)*1.3,(1-k)*5)); g='cold'
    elif c==4:
        put(im,'4_bg',M(1.02+.05*u,540,700)); w=ease((l-.8)/5.5); st=math.sin(l*5)*(1-ease((l-5.6)/.6))
        put(im,'4_man',M(1.28-.52*w,540,1190,st*4,-30*w-abs(st)*6)); f=ease((l-3.0)/2.4)
        put(im,'4_ct',M(1.02+.12*f,500,1240)); put(im,'4_rc',M(1.02+.22*f,500,1240,0,-20*f,math.sin(t*2.1)*.7)); g='cold'
    elif c==5:
        z=1.0+.07*ease(u); r=1.6*(1-out(l/.8)); m=M(z,540,800,0,60*(1-out(l/.6))+60,r); put(im,'5_bg',M(z)); put(im,'5_pp',m)
        for i in range(5):
            k=(l-.9-i*.42)/.36
            if k<=0: continue
            wipe(im,f'5_r{i}',m,min(k,1))
        if l>4.0: wipe(im,'5_milk',m,min((l-4.0)/.4,1))
        if l>4.45: wipe(im,'5_circ',m,min((l-4.45)/.5,1))
        g='neutral'
    elif c==6:
        z=1.0+.07*ease(u); m=lambda p,dy=0:M(1+(z-1)*p,480,1000,(1-p)*-14*u,dy)
        put(im,'6_bg',m(.6)); dust(im,t); put(im,'6_bed',m(.9)); put(im,'6_man_c' if blink(t,(31.6,33.7)) else '6_man',m(.9,br)); put(im,'6_boy_c' if blink(t,(30.6,32.8,34.2)) else '6_boy',m(1,br*.7)); put(im,'6_bl',m(1,br*.4)); put(im,'6_cup',m(1,br*.7))
        steam(im,t,424*z-480*(z-1),1095); g='warm'
    elif c==7:
        z=1.02+.07*ease(u); put(im,'7_bg',M(1+.02*u,540,900,-20*u)); dust(im,t); n='c' if blink(t,(36.1,37.9)) or 38.6<t<39.0 else 'o'
        put(im,'7_man_'+n,M(z,500,800,0,br*1.2)); put(im,'7_hand',M(z,500,800,0,br*.5+14*ease((l-1.5)/2))); g='warm'
    elif c==8:
        z=1.0+.05*u; put(im,'8_bg',M(1+.02*u)); dust(im,t); n='c' if blink(t,(41.2,46.0)) else 't' if talking('a8',t) else 'o'
        k=out((l-1.6)/.9); put(im,'8_al_'+n,M(z,540,1100,0,br+6*k)); put(im,'8_ct',M(z,540,1100)); put(im,'8_gift',M(z*(.93+.13*k),540,1200,0,30*k-10)); g='warm'
    else:
        z=1.16-.14*ease(u); put(im,'9_bg',M(1.10-.07*ease(u),540,900)); dust(im,t); flakes(im,t,0,0,False)
        n='c' if blink(t,(48.4,)) or 49.9<t<50.35 else 'o'; put(im,'9_man_'+n,M(z,540,800,0,br))
        if l>3.5: put(im,'9_tear',M(z,540,800,0,br-30+30*out((l-3.5)/1.6)),min((l-3.5)/.5,1)*.9)
        put(im,'9_bag',M(z,540,800,0,br*.6)); flakes(im,t,0,0,True); g='warm'
    if c==5: import cv2; im=cv2.convertScaleAbs(im,alpha=.15+.85*ease(l/.6))
    return E.grade(im,g,c in(2,4),t)
def sound(A):
    add,piano,pad,bars,chime,beep,coin,noise,wind,bgm,fx,SR=A.add,A.piano,A.pad,A.bars,A.chime,A.beep,A.coin,A.noise,A.wind,A.bgm,A.fx,A.SR
    cold=[(38,57,62,65),(34,53,58,62),(41,57,60,65),(36,55,60,64)]
    bars(.5,22.2,cold,.42,[[],[(2,74)],[(1,72)],[(2,67)],[(0,69),(2,74)],[(2,77)],[(0,76),(2,72)]])
    add(bgm,piano(38,5,.35),27.4)
    warm=[(41,60,65,69),(36,60,64,67),(38,57,62,65),(34,58,62,65)]
    mel=[[(0,81),(2,79)],[(0,76),(3,79)],[(0,77),(2,74)],[(0,70),(2,72)],[(0,81),(2,84)],[(0,79),(3,76)],[(0,77),(2,81)],[(0,79)]]
    bars(29.7,51.5,warm,.5,mel)
    for i in range(8):
        t=29.7+i*3
        if t<51: add(bgm,pad(warm[i%4][1:]+(warm[i%4][0]+12,),4.4,.012+.0018*i),t)
    add(bgm,pad((41,60,65,69),3,.02),50.6)
    add(fx,wind(7.3),0,.35); 
    for t in(1.3,2.1,2.9,3.7,4.5): add(fx,noise(.28,300,2600,16),t,.16)
    add(fx,chime(),6.55,.10); add(fx,beep(),7.25,.09)
    hum=np.arange(int(16.3*SR))/SR; hum=(np.sin(2*np.pi*120*hum)+.4*np.sin(2*np.pi*360*hum))*np.minimum(hum/.3,1)*np.minimum((16.3-hum)/.5,1); add(fx,hum,7.0,.006)
    for t,g in((10.95,.07),(11.02,.05),(11.1,.06),(11.24,.04),(11.36,.03)): add(fx,coin(),t,g)
    add(fx,noise(.8,600,5000,4),10.7,.05)
    add(fx,chime(),17.3,.07); add(fx,noise(.9,150,900,3),17.5,.25)
    add(fx,noise(.35,1500,9000,9),22.95,.09); add(fx,noise(.25,1500,9000,12),23.12,.07)
    for i in range(5):
        for j in range(3): add(fx,noise(.12,2500,9000,22),24.2+i*.42+j*.1,.05)
    for j in range(4): add(fx,noise(.2,1800,7000,12),27.3+j*.16,.05)
    add(fx,chime(),39.95,.09); add(fx,beep(),42.35,.07); add(fx,noise(.5,200,1500,8),42.0,.15)
    add(fx,wind(6.2),46.8,.28)
    A.bgm_env=([0,22.4,23.3,23.35,27.2,27.4],[1,1,0,0,0,1]); A.silence=[(23.5,24.0)]
