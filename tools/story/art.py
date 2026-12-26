import random, math
SK='#e2b08c'; SKS='#c08a68'; SKD='#8f5f47'
def fing(x1,y1,x2,y2,w,c=SK,s=SKS):
    return f'<path d="M{x1},{y1}L{x2},{y2}" stroke="{s}" stroke-width="{w+5}" stroke-linecap="round"/><path d="M{x1},{y1}L{x2},{y2}" stroke="{c}" stroke-width="{w-3}" stroke-linecap="round"/>'
def fingers(pts,w,c=SK,s=SKS):  # polyline finger
    d='M'+'L'.join(f'{x},{y}' for x,y in pts)
    return f'<g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="{d}" stroke="{s}" stroke-width="{w+5}"/><path d="{d}" stroke="{c}" stroke-width="{w-3}"/></g>'
DEFS='''<defs>
<filter id="b4" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="4"/></filter>
<filter id="b10" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="10"/></filter>
<filter id="b22" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="22"/></filter>
<filter id="b60" x="-80%" y="-80%" width="260%" height="260%"><feGaussianBlur stdDeviation="60"/></filter>
<linearGradient id="skM" x1="0" x2="1"><stop offset="0" stop-color="#b9835f"/><stop offset=".45" stop-color="#d9a481"/><stop offset="1" stop-color="#e6b793"/></linearGradient>
<linearGradient id="skW" x1="0" x2="1"><stop offset="0" stop-color="#e2ab8d"/><stop offset=".5" stop-color="#f3c8ab"/><stop offset="1" stop-color="#f8d6bd"/></linearGradient>
<linearGradient id="nav" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="#1b2744"/><stop offset=".6" stop-color="#2c3d66"/><stop offset="1" stop-color="#1a2440"/></linearGradient>
<linearGradient id="hairB" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#2d2a30"/><stop offset="1" stop-color="#131217"/></linearGradient>
<linearGradient id="apr" x1="0" x2="1"><stop offset="0" stop-color="#15161a"/><stop offset="1" stop-color="#2b2d34"/></linearGradient>
<linearGradient id="gown" x1="0" x2="1"><stop offset="0" stop-color="#9dbfd8"/><stop offset="1" stop-color="#c9e0ee"/></linearGradient>
</defs>'''
def svg(body): return f'<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="2200" viewBox="-80 -140 1240 2200">{DEFS}{body}</svg>'
def T(x,y,s,b,r=0): return f'<g transform="translate({x},{y}) rotate({r}) scale({s})">{b}</g>'

# ---------- eyes ----------
def eye(cx,cy,w,open_,look=(0,0),lid='#5a3a2c',skin='#d9a481',iris='#2a1a14',lash=5,wet=0,uid=''):
    h=w*.36*open_
    if open_<.15:
        return f'<path d="M{cx-w/2},{cy} Q{cx},{cy+w*.22} {cx+w/2},{cy}" fill="none" stroke="{lid}" stroke-width="{lash}" stroke-linecap="round"/>'
    shape=f'M{cx-w/2},{cy+2} Q{cx-w*.1},{cy-h*1.5} {cx+w/2},{cy+2} Q{cx},{cy+h*1.15} {cx-w/2},{cy+2}Z'
    r=w*.23
    o=f'<clipPath id="e{uid}{int(cx+999)}"><path d="{shape}"/></clipPath><path d="{shape}" fill="#f3ece6"/>'
    o+=f'<g clip-path="url(#e{uid}{int(cx+999)})"><circle cx="{cx+look[0]}" cy="{cy+look[1]}" r="{r}" fill="{iris}"/><circle cx="{cx+look[0]}" cy="{cy+look[1]}" r="{r*.5}" fill="#0b0706"/><circle cx="{cx+look[0]+r*.35}" cy="{cy+look[1]-r*.35}" r="{r*.28}" fill="#fff"/>'
    o+=f'<path d="M{cx-w/2-4},{cy-h*2} H{cx+w/2+4} V{cy-h*.35} Q{cx},{cy-h*.8} {cx-w/2-4},{cy-h*.1}Z" fill="#7a5a4c" opacity=".3"/>'
    if wet: o+=f'<path d="M{cx-w/2},{cy+h*.28} Q{cx},{cy+h*.75} {cx+w/2},{cy+h*.28} V{cy+h} H{cx-w/2}Z" fill="#dff3ff" opacity=".85"/>'
    o+='</g>'
    o+=f'<path d="M{cx-w/2-2},{cy+3} Q{cx-w*.1},{cy-h*1.5-1} {cx+w/2+2},{cy+3}" fill="none" stroke="{lid}" stroke-width="{lash}" stroke-linecap="round"/>'
    return o

def man_head(eo=.62,look=(0,2),mouth='flat',turn=0,wet=0,bag=1,uid='m',hair='short'):
    t=turn
    face='M-128,-50 C-134,40 -124,112 -84,160 C-52,196 -24,206 4,206 C34,206 62,194 88,160 C124,112 134,40 128,-50 C128,-190 -128,-190 -128,-50Z'
    o='<path d="M-62,120 h124 v120 q-62,50 -124,0Z" fill="#a97354"/>'
    o+='<path d="M-62,170 q62,60 124,0 v30 q-62,50 -124,0Z" fill="#7d5039" opacity=".55" filter="url(#b4)"/>'
    o+='<ellipse cx="-130" cy="12" rx="20" ry="36" fill="#b07a5a"/><ellipse cx="130" cy="12" rx="20" ry="36" fill="#dba783"/><path d="M134,-6 q10,18 -2,38" stroke="#b07a5a" stroke-width="4" fill="none"/>'
    o+=f'<path d="{face}" fill="url(#skM)"/><clipPath id="f{uid}"><path d="{face}"/></clipPath><g clip-path="url(#f{uid})">'
    o+='<path d="M-140,-180 H-52 C-84,-60 -66,60 -44,130 C-30,180 -10,210 0,220 H-140Z" fill="#8a5a42" opacity=".28" filter="url(#b10)"/>'
    o+='<path d="M-90,130 Q0,250 96,120 V230 H-90Z" fill="#6d5146" opacity=".24" filter="url(#b10)"/>' # stubble
    o+=f'<ellipse cx="{66+t}" cy="66" rx="34" ry="22" fill="#d98a6a" opacity=".35" filter="url(#b10)"/><ellipse cx="{-62+t}" cy="66" rx="34" ry="22" fill="#c4775a" opacity=".3" filter="url(#b10)"/>'
    # forehead lines
    o+=f'<g fill="none" stroke="#9b6a50" stroke-width="3.5" stroke-linecap="round" opacity=".6"><path d="M{-52+t},-88 q52,-12 108,0"/><path d="M{-42+t},-68 q42,-9 88,0"/></g></g>'
    # brows
    o+=f'<g fill="none" stroke-linecap="round"><path d="M{-88+t},-24 Q{-60+t},-46 {-26+t},-34" stroke="#2c2728" stroke-width="13"/><path d="M{28+t},-34 Q{62+t},-46 {90+t},-24" stroke="#2c2728" stroke-width="13"/><path d="M{-80+t},-30 L{-62+t},-38 M{70+t},-38 L{84+t},-30" stroke="#a9a5a5" stroke-width="4"/></g>'
    for s in(-1,1):
        cx=s*56+t
        o+=eye(cx,6,56,eo,look,lash=5.5,wet=wet,uid=uid)
        o+=f'<path d="M{cx-29},{-10-6*eo} Q{cx-4},{-20-10*eo} {cx+29},{-8-6*eo}" fill="none" stroke="#9a664b" stroke-width="3.5" stroke-linecap="round"/>'
        o+=f'<path d="M{cx-24},26 Q{cx},{40} {cx+25},25" fill="none" stroke="#94614a" stroke-width="4" stroke-linecap="round" opacity=".75"/><path d="M{cx-26},16 Q{cx},46 {cx+26},16 Q{cx},34 {cx-26},16Z" fill="#8a5a4a" opacity=".28"/>'
        o+=f'<g stroke="#9a664b" stroke-width="3" stroke-linecap="round" opacity=".7"><path d="M{cx+s*36},4 l{s*15},-7"/><path d="M{cx+s*36},12 l{s*16},3"/></g>'
    o+=f'<path d="M{-6+t*1.3},4 C{-10+t*1.3},40 {-26+t*1.3},62 {-24+t*1.3},76 Q{-14+t*1.3},90 {2+t*1.3},88 Q{22+t*1.3},90 {28+t*1.3},74" fill="none" stroke="#94614a" stroke-width="5" stroke-linecap="round"/><path d="M{2+t*1.4},0 Q{8+t*1.4},44 {6+t*1.4},66" stroke="#f3cba9" stroke-width="9" stroke-linecap="round" opacity=".55" fill="none"/>'
    o+=f'<g fill="none" stroke="#94614a" stroke-width="4" stroke-linecap="round" opacity=".7"><path d="M{-40+t},78 Q{-62+t},100 {-60+t},126"/><path d="M{44+t},78 Q{66+t},100 {64+t},126"/></g>'
    m={'flat':f'M{-34+t},130 Q{t},124 {36+t},131','sad':f'M{-34+t},136 Q{t},122 {36+t},136','smile':f'M{-42+t},122 Q{t},148 {44+t},121','talk':''}[mouth]
    if mouth=='talk': o+=f'<path d="M{-26+t},128 Q{t},118 {28+t},128 Q{t},152 {-26+t},128Z" fill="#5a2a24"/>'
    else: o+=f'<path d="{m}" fill="none" stroke="#7c4437" stroke-width="6.5" stroke-linecap="round"/>'
    o+=f'<path d="M{-16+t},146 q18,7 34,0" stroke="#a36a52" stroke-width="4" fill="none" stroke-linecap="round" opacity=".7"/>'
    if hair=='perm': return perm_hair()+o.replace('opacity=".24"','opacity="0"')+perm_front()
    # hair
    o+='<path d="M-138,-8 C-152,-120 -120,-196 -40,-212 C40,-228 128,-196 140,-110 C146,-70 142,-30 136,-6 C130,-40 122,-66 108,-92 C84,-104 60,-122 40,-118 C0,-104 -60,-122 -96,-92 C-116,-70 -128,-40 -138,-8Z" fill="url(#hairB)"/>'
    rnd=random.Random(4); g=''
    for i in range(34):
        x=rnd.uniform(-118,118); y=-205+ (x/118)**2*70+rnd.uniform(4,40); g+=f'<path d="M{x:.0f},{y:.0f} q{x*.07:.0f},16 {x*.12:.0f},{rnd.uniform(28,52):.0f}"/>'
    o+=f'<g fill="none" stroke="#c9c7cb" stroke-width="2.6" stroke-linecap="round" opacity=".62">{g}</g>'
    o+='<g fill="none" stroke="#bdbabd" stroke-width="5" stroke-linecap="round" opacity=".8"><path d="M-136,-30 q0,-26 8,-48"/><path d="M-128,-40 q2,-22 10,-40"/><path d="M136,-30 q0,-26 -8,-48"/><path d="M128,-40 q-2,-22 -10,-40"/><path d="M-138,-54 q2,-26 8,-44"/><path d="M139,-54 q-2,-26 -8,-44"/></g>'
    return o
def perm_hair(c='#a9a4a8'):
    return ''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' for x,y,r in((-128,-40,44),(128,-40,44),(-134,20,36),(134,20,36),(-104,-110,52),(104,-110,52),(-52,-160,56),(52,-160,56),(0,-172,56)))
def perm_front(c='#b8b3b7'):
    o=''.join(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>' for x,y,r in((-106,-86,34),(-66,-122,38),(-20,-140,38),(28,-140,38),(72,-120,38),(108,-84,34)))
    return o+''.join(f'<path d="M{x-16},{y+4} q16,-24 32,0" fill="none" stroke="#8d888d" stroke-width="5" stroke-linecap="round" opacity=".7"/>' for x,y in((-106,-90),(-66,-126),(-20,-146),(28,-146),(72,-124),(108,-88)))
def grandma_head(**k): return man_head(hair='perm',**k)          # 할머니: 회색 파마
def youngman_head(**k): return alba_head(hair='man',**k)          # 20~30대 남성
def recolor(s,c): return s.replace('url(#nav)',c)                 # man_body/man_back 옷 색 바꾸기
def phone(on=True): # 손에 든 휴대폰 (화면은 빈 빛)
    return f'<rect x="-46" y="-90" width="92" height="180" rx="16" fill="#14161b"/><rect x="-39" y="-80" width="78" height="160" rx="9" fill="{"#dff0ff" if on else "#20242b"}"/>'
def man_body(w=330,h=760):
    p=f'M-118,196 C-190,220 -{w-60},240 -{w-20},330 C-{w},420 -{w+14},600 -{w+16},{h} H{w+16} C{w+14},600 {w},420 {w-20},330 C{w-60},240 190,220 118,196Z'
    o=f'<path d="{p}" fill="url(#nav)"/><clipPath id="jk"><path d="{p}"/></clipPath><g clip-path="url(#jk)">'
    for i,y in enumerate(range(300,h+80,92)):
        o+=f'<path d="M-{w+40},{y+26} Q-160,{y-20} 0,{y+6} Q160,{y-20} {w+40},{y+26}" fill="none" stroke="#0e162c" stroke-width="9" opacity=".75"/><path d="M-{w+40},{y+44} Q-160,{y-2} 0,{y+24} Q160,{y-2} {w+40},{y+44}" fill="none" stroke="#506596" stroke-width="12" opacity=".35" filter="url(#b4)"/>'
    o+=f'<path d="M-{w-86},330 q-24,180 -10,{h}" stroke="#0b1226" stroke-width="12" fill="none" opacity=".7"/><path d="M{w-86},330 q24,180 10,{h}" stroke="#0b1226" stroke-width="12" fill="none" opacity=".7"/>'
    o+=f'<path d="M0,240 V{h}" stroke="#0b1226" stroke-width="9"/><path d="M0,240 V{h}" stroke="#8a93a8" stroke-width="3" stroke-dasharray="5 5"/>'
    o+='<path d="M-226,470 l52,-8 l6,44 l-54,8Z" fill="#3a4a70" stroke="#8792ad" stroke-width="2.5" stroke-dasharray="7 6" opacity=".9"/></g>'
    o+='<path d="M-126,150 C-150,190 -146,250 -120,276 Q-40,300 0,296 Q40,300 120,276 C146,250 150,190 126,150 C116,196 60,232 0,250 C-60,232 -116,196 -126,150Z" fill="#24335a"/><path d="M-126,152 C-116,196 -60,232 0,250 C60,232 116,196 126,152" fill="none" stroke="#5a6d9c" stroke-width="5" opacity=".6"/><path d="M-136,230 Q0,300 136,230" fill="none" stroke="#0e162c" stroke-width="6" opacity=".6"/>'
    return o
def man_back():  # full figure from behind, ~ 720 tall, origin at feet center
    o='<ellipse cx="0" cy="6" rx="130" ry="20" fill="#0a1222" opacity=".5" filter="url(#b10)"/>'
    o+='<path d="M-66,-300 L-62,-10 H-12 L-4,-280 L8,-10 H60 L68,-300Z" fill="#5d626c"/><path d="M-62,-30 h50 v28 q-40,12 -58,0Z M8,-30 h52 l8,28 q-30,12 -60,0Z" fill="#22252c"/>'
    p='M-46,-590 C-110,-580 -128,-540 -134,-470 L-144,-300 Q-140,-262 -104,-262 L-96,-250 H96 L104,-262 Q140,-262 144,-300 L134,-470 C128,-540 110,-580 46,-590Z'
    o+=f'<path d="{p}" fill="url(#nav)"/><clipPath id="jb"><path d="{p}"/></clipPath><g clip-path="url(#jb)">'
    for y in range(-545,-250,48): o+=f'<path d="M-150,{y+8} Q0,{y-12} 150,{y+8}" stroke="#0e162c" stroke-width="6" fill="none" opacity=".8"/><path d="M-150,{y+18} Q0,{y-2} 150,{y+18}" stroke="#5a6fa3" stroke-width="7" fill="none" opacity=".3"/>'
    o+='<path d="M-98,-520 q-10,140 -4,280 M98,-520 q10,140 4,280" stroke="#0b1226" stroke-width="8" fill="none"/></g>'
    o+='<path d="M-54,-606 q54,-20 108,0 l6,34 q-60,20 -120,0Z" fill="#2a3a64"/><path d="M-30,-640 h60 v44 h-60Z" fill="#a97354"/><ellipse cx="-59" cy="-662" rx="9" ry="17" fill="#b9835f"/><ellipse cx="59" cy="-662" rx="9" ry="17" fill="#b9835f"/><path d="M-58,-670 C-62,-760 62,-760 58,-670 C56,-630 34,-612 0,-612 C-34,-612 -56,-630 -58,-670Z" fill="url(#hairB)"/>'
    o+='<g stroke="#c9c7cb" stroke-width="2.4" fill="none" opacity=".65" stroke-linecap="round">'+''.join(f'<path d="M{x},{-715+abs(x)*.5:.0f} q{x*.1:.0f},22 {x*.08:.0f},{44}"/>' for x in range(-48,50,8))+'</g>'
    return o
def alba_head(eo=.95,look=(0,0),mouth='flat',turn=0,brow=0,uid='a',hair='bob'):
    t=turn
    o='<path d="M-124,-60 C-150,60 -140,150 -112,190 H112 C140,150 150,60 124,-60Z" fill="#17161b"/>' if hair=='bob' else ''
    o+='<path d="M-44,120 h88 v120 q-44,40 -88,0Z" fill="#dba184"/><path d="M-44,160 q44,50 88,0 v26 q-44,44 -88,0Z" fill="#a8694f" opacity=".5" filter="url(#b4)"/>'
    face='M-112,-50 C-118,40 -104,100 -62,144 C-34,172 -16,180 0,180 C16,180 34,172 62,144 C104,100 118,40 112,-50 C112,-180 -112,-180 -112,-50Z'
    o+=f'<ellipse cx="-112" cy="10" rx="15" ry="27" fill="#dca283"/><ellipse cx="112" cy="10" rx="15" ry="27" fill="#f3c8ab"/><path d="{face}" fill="url(#skW)"/><clipPath id="f{uid}"><path d="{face}"/></clipPath><g clip-path="url(#f{uid})"><path d="M-130,-180 H-60 C-84,-40 -70,80 -30,190 H-130Z" fill="#b97a60" opacity=".22" filter="url(#b10)"/><path d="M-120,-130 H120 V-52 Q0,-84 -120,-52Z" fill="#a0664f" opacity=".25" filter="url(#b10)"/><ellipse cx="{-58+t}" cy="62" rx="28" ry="17" fill="#f08f86" opacity=".4" filter="url(#b10)"/><ellipse cx="{60+t}" cy="62" rx="28" ry="17" fill="#f08f86" opacity=".4" filter="url(#b10)"/></g>'
    b=brow
    o+=f'<g fill="none" stroke="#2a2022" stroke-width="8" stroke-linecap="round"><path d="M{-76+t},{-32} Q{-54+t},{-46} {-28+t},{-36+b}"/><path d="M{28+t},{-36+b} Q{54+t},{-46} {76+t},{-32}"/></g>'
    for s in(-1,1):
        cx=s*51+t; o+=eye(cx,8,52,eo,look,lid='#1f1517',iris='#3a2219',lash=6.5,uid=uid)
        if eo>.3: o+=f'<path d="M{cx-24},{-12-8*eo} Q{cx},{-22-9*eo} {cx+25},{-10-8*eo}" fill="none" stroke="#b9806a" stroke-width="3"/>'
    o+=f'<path d="M{-9+t*1.3},72 Q{t*1.3},82 {11+t*1.3},71" fill="none" stroke="#c07e66" stroke-width="4.5" stroke-linecap="round"/><path d="M{2+t*1.4},20 V58" stroke="#fff0e2" stroke-width="7" stroke-linecap="round" opacity=".5"/>'
    if mouth=='smile': o+=f'<path d="M{-36+t},108 Q{t},118 {38+t},107 Q{t},150 {-36+t},108Z" fill="#a83f45"/><path d="M{-28+t},112 Q{t},120 {30+t},111 Q{t},128 {-28+t},112Z" fill="#fff"/>'
    elif mouth=='talk': o+=f'<path d="M{-22+t},114 Q{t},106 {24+t},114 Q{t},138 {-22+t},114Z" fill="#8d3338"/>'
    else: o+=f'<path d="M{-24+t},118 Q{t},112 {26+t},119" fill="none" stroke="#b5545a" stroke-width="8" stroke-linecap="round"/>'
    if hair=='man':
        o+='<path d="M-122,4 C-142,-120 -96,-196 6,-198 C108,-196 142,-116 122,4 C118,-34 110,-58 98,-78 C60,-70 30,-96 10,-104 C-20,-80 -66,-72 -98,-74 C-110,-52 -118,-30 -122,4Z" fill="#1d1a20"/><path d="M-76,-148 Q0,-196 84,-144" fill="none" stroke="#66606e" stroke-width="10" opacity=".4" filter="url(#b4)"/>'
        return o
    # hair front: neat side-swept, tied back
    o+='<path d="M-122,20 C-140,-110 -96,-186 4,-188 C104,-186 140,-110 122,20 C116,-30 108,-60 92,-86 C50,-90 10,-112 -14,-136 C-34,-100 -74,-76 -96,-66 C-110,-40 -118,-10 -122,20Z" fill="#1b191f"/><path d="M-80,-140 Q0,-190 84,-138" fill="none" stroke="#66606e" stroke-width="10" opacity=".45" filter="url(#b4)"/>'
    return o
def alba_body(h=720):
    p=f'M-70,206 C-150,226 -226,240 -250,320 C-272,420 -276,560 -278,{h} H278 C276,560 272,420 250,320 C226,240 150,226 70,206 Q0,256 -70,206Z'
    o=f'<path d="{p}" fill="#e9e6e0"/><clipPath id="ab"><path d="{p}"/></clipPath><g clip-path="url(#ab)"><path d="M-290,220 H-150 Q-190,460 -170,{h} H-290Z" fill="#a9a8ab" opacity=".5" filter="url(#b10)"/><path d="M-176,340 q-12,200 -4,400 M176,340 q12,200 4,400" stroke="#b9b5b0" stroke-width="7" fill="none"/>'
    o+=f'<path d="M-118,214 L-84,208 L-78,400 H78 L84,208 L118,214 L128,440 Q160,560 164,{h} H-164 Q-160,560 -128,440Z" fill="url(#apr)"/><path d="M-78,400 H78" stroke="#4a4c55" stroke-width="5"/><path d="M-124,520 Q0,540 124,520" stroke="#4a4c55" stroke-width="4" fill="none" opacity=".6"/></g>'
    o+='<path d="M-72,200 L-10,262 L-52,300 L-96,216Z M72,200 L10,262 L52,300 L96,216Z" fill="#f7f5f0" stroke="#c9c4bc" stroke-width="3"/>'
    return o
def boy(eo=.9,mouth='smile',look=(0,6),hands=True,uid='b'):
    o='<path d="M-60,150 C-130,170 -176,200 -190,280 L-214,560 H214 L190,280 C176,200 130,170 60,150Z" fill="url(#gown)"/><path d="M-52,150 L6,236 L60,150" fill="none" stroke="#7fa6c2" stroke-width="7"/><path d="M6,236 L16,520" stroke="#7fa6c2" stroke-width="5"/><path d="M-120,300 q-6,120 -2,240 M120,300 q6,120 2,240" stroke="#7fa6c2" stroke-width="6" fill="none" opacity=".7"/>'
    o+='<path d="M-36,110 h72 v56 q-36,46 -72,0Z" fill="#d99f80"/>'
    face='M-120,-20 C-126,60 -100,112 -56,134 C-24,150 24,150 56,134 C100,112 126,60 120,-20 C120,-150 -120,-150 -120,-20Z'
    o+=f'<ellipse cx="-120" cy="22" rx="17" ry="26" fill="#dca283"/><ellipse cx="120" cy="22" rx="17" ry="26" fill="#f3c8ab"/><path d="{face}" fill="url(#skW)"/><ellipse cx="-66" cy="66" rx="28" ry="18" fill="#f08f86" opacity=".35" filter="url(#b10)"/><ellipse cx="66" cy="66" rx="28" ry="18" fill="#f08f86" opacity=".35" filter="url(#b10)"/>'
    o+='<g fill="none" stroke="#3a2c2a" stroke-width="7" stroke-linecap="round"><path d="M-74,-22 q20,-12 42,-3"/><path d="M32,-25 q22,-9 42,3"/></g>'
    for s in(-1,1): o+=eye(s*52,30,60,eo,look,lid='#2a1b1a',iris='#33201a',lash=6,uid=uid)
    o+='<path d="M-7,72 Q0,79 8,71" fill="none" stroke="#c07e66" stroke-width="4" stroke-linecap="round"/>'
    o+='<path d="M-24,98 Q0,118 26,97" fill="none" stroke="#a8484a" stroke-width="7" stroke-linecap="round"/>' if mouth=='smile' else ''
    # short cropped hair
    o+='<path d="M-124,2 C-138,-90 -96,-146 0,-148 C96,-146 138,-90 124,2 C118,-30 108,-52 94,-64 Q0,-92 -94,-64 C-108,-52 -118,-30 -124,2Z" fill="#29242a"/><path d="M-70,-112 Q0,-140 74,-110" fill="none" stroke="#6b626c" stroke-width="9" opacity=".4" filter="url(#b4)"/>'
    return o
# ---------- props ----------
def dosirak(open_=False):
    o='<ellipse cx="0" cy="70" rx="230" ry="22" fill="#0a0f1a" opacity=".35" filter="url(#b10)"/><path d="M-210,-30 H210 L186,66 Q0,84 -186,66Z" fill="#23242a"/><path d="M-216,-36 L-180,-96 H180 L216,-36 Q0,-18 -216,-36Z" fill="#2f3138"/>'
    o+='<path d="M-186,-42 L-158,-86 H-10 L-14,-34Z" fill="#f5f1e6"/><path d="M4,-34 L8,-86 H86 L96,-38Z" fill="#c8693f"/><path d="M106,-39 L98,-86 H158 L188,-46Z" fill="#6d9a4c"/><path d="M24,-50 q20,-26 44,-14" stroke="#e8a06c" stroke-width="12" fill="none" stroke-linecap="round"/><circle cx="-90" cy="-62" r="9" fill="#d0473c"/>'
    for x,y in((-150,-60),(-126,-76),(-60,-74),(-40,-54),(-120,-50)): o+=f'<ellipse cx="{x}" cy="{y}" rx="9" ry="4" fill="#dcd5c3"/>'
    o+='<path d="M-216,-36 L-180,-96 H180 L216,-36 Q0,-18 -216,-36Z" fill="#fff" opacity=".14"/><path d="M-150,-90 L-176,-44 M-120,-92 L-134,-60" stroke="#fff" stroke-width="7" opacity=".5" stroke-linecap="round"/>'
    return o
def milk(tag=False):
    o='<ellipse cx="0" cy="150" rx="90" ry="14" fill="#0a0f1a" opacity=".35" filter="url(#b10)"/><path d="M-72,-60 H46 V150 H-72Z" fill="#f7f7f3"/><path d="M46,-60 L82,-74 V134 L46,150Z" fill="#cfd6da"/><path d="M-72,-60 L-50,-128 H62 L46,-60Z" fill="#eceeee"/><path d="M46,-60 L62,-128 L82,-74Z" fill="#b9c3c9"/><path d="M-52,-160 H64 V-126 H-52Z" fill="#dfe5e8"/><path d="M-72,20 Q-40,-4 -12,20 T46,20 V150 H-72Z" fill="#8fc0dd"/><path d="M46,20 L82,6 V134 L46,150Z" fill="#6ea3c4"/><path d="M-13,60 c-22,30 -28,42 -28,54 a28,28 0 0 0 56,0 c0,-12 -6,-24 -28,-54Z" fill="#fff" opacity=".9"/>'
    return o
def coin(x,y,r,c='#c9ccd2',d='#8b9098'):
    return f'<g transform="translate({x},{y})"><ellipse cx="4" cy="9" rx="{r+3}" ry="{r*.8}" fill="#05080f" opacity=".4" filter="url(#b4)"/><ellipse cy="5" rx="{r}" ry="{r*.78}" fill="{d}"/><ellipse rx="{r}" ry="{r*.78}" fill="{c}"/><ellipse rx="{r*.8}" ry="{r*.6}" fill="none" stroke="{d}" stroke-width="3"/><path d="M{-r*.3},{r*.2} q{r*.3},{-r*.7} {r*.6},0" stroke="{d}" stroke-width="4" fill="none"/><path d="M{-r*.6},{-r*.35} Q0,{-r*.8} {r*.6},{-r*.35}" stroke="#fff" stroke-width="4" fill="none" opacity=".7"/></g>'
def shelves(seed,x0,y0,w,h,rows,warm=False):
    r=random.Random(seed); cols=['#b8433f','#d99a3c','#4b7fae','#5c9a68','#e4e2da','#8a5da0','#d5698a','#39566e','#e6cf62']
    o=f'<rect x="{x0}" y="{y0}" width="{w}" height="{h}" fill="{"#5b4632" if warm else "#3d4a57"}"/>'
    rh=h/rows
    for i in range(rows):
        y=y0+i*rh; o+=f'<rect x="{x0}" y="{y}" width="{w}" height="{rh*.92}" fill="{"#7d6040" if warm else "#566676"}"/>'
        x=x0+8
        while x<x0+w-30:
            c=r.choice(cols); ww=r.randint(26,48); hh=rh*r.uniform(.45,.74); n=r.randint(1,3)
            for _ in range(n):
                if x+ww>x0+w-6: break
                o+=f'<rect x="{x}" y="{y+rh*.92-hh}" width="{ww-4}" height="{hh}" rx="5" fill="{c}"/><rect x="{x+3}" y="{y+rh*.92-hh+hh*.3}" width="{ww-10}" height="{hh*.25}" fill="#fff" opacity=".4"/>'; x+=ww
            x+=4
        o+=f'<rect x="{x0}" y="{y+rh*.9}" width="{w}" height="{rh*.1}" fill="{"#e8c893" if warm else "#c3d2de"}"/>'
    return o
def interior(warm):
    a,b,c=('#8a6338','#c79354','#ffe3ad') if warm else ('#44566a','#7f95a8','#eef8ff')
    o=f'<linearGradient id="wl" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{b}"/><stop offset="1" stop-color="{a}"/></linearGradient><rect x="-80" y="-140" width="1240" height="2200" fill="url(#wl)"/>'
    o+=f'<path d="M-80,-140 H1160 V130 L900,250 H180 L-80,130Z" fill="{"#a87f4d" if warm else "#93a7b8"}"/>'
    for x,k in((300,1),(620,1)): o+=f'<path d="M{x-40},-140 h150 l{-30 if x>540 else 30},330 h-90Z" fill="{c}"/>'
    o+=shelves(3,-80,300,500,960,6,warm)+shelves(8,660,300,500,960,6,warm)
    o+=shelves(5,430,380,220,800,6,warm)
    return f'<g filter="url(#b10)">{o}</g><rect x="-80" y="-140" width="1240" height="2200" fill="{"#ffb65c" if warm else "#a9d4ff"}" opacity=".12"/><ellipse cx="540" cy="60" rx="560" ry="240" fill="{c}" opacity=".35" filter="url(#b60)"/>'
def counter(y,warm):
    a,b=('#e2b57c','#8d5f37') if warm else ('#cfd8df','#76858f')
    return f'<linearGradient id="ct" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset="1" stop-color="{b}"/></linearGradient><rect x="-80" y="{y}" width="1240" height="{2060-y}" fill="url(#ct)"/><rect x="-80" y="{y}" width="1240" height="9" fill="#fff" opacity=".6"/><rect x="-80" y="{y+230}" width="1240" height="1000" fill="{"#5f3d24" if warm else "#46535d"}"/><rect x="-80" y="{y+230}" width="1240" height="14" fill="#000" opacity=".25" filter="url(#b4)"/>'
def store(warm):
    lit,wall,sg=('#ffd894','#4a3524','#ffc36b') if warm else ('#e6f5ff','#28343f','#cfe6f2')
    o=f'<rect x="70" y="560" width="940" height="640" fill="{wall}"/><ellipse cx="540" cy="880" rx="640" ry="420" fill="{lit}" opacity=".28" filter="url(#b60)"/>'
    o+=f'<rect x="50" y="560" width="980" height="104" rx="8" fill="{sg}"/><rect x="50" y="586" width="980" height="22" fill="{"#e58b3a" if warm else "#5aa7a0"}"/><rect x="50" y="632" width="980" height="12" fill="{"#c96a2c" if warm else "#3b7f86"}"/>'
    o+=f'<rect x="100" y="690" width="880" height="500" fill="{lit}"/>'
    o+=f'<clipPath id="win"><rect x="100" y="690" width="880" height="500"/></clipPath><g clip-path="url(#win)" opacity=".8">'+shelves(11,110,850,270,340,4,warm)+shelves(12,700,850,270,340,4,warm)+f'<rect x="100" y="690" width="880" height="30" fill="#fff"/><path d="M160,740 h180 M440,740 h200 M740,740 h180" stroke="#fff" stroke-width="16"/></g>'
    # alba at counter silhouette
    o+=f'<g transform="translate(300,1010) scale(.33)">{alba_body(560)}{alba_head()}</g><rect x="190" y="1092" width="250" height="98" fill="{"#a87443" if warm else "#8fa1ad"}"/>'
    o+='<g stroke="#1a222b" stroke-width="10" fill="none"><rect x="100" y="690" width="880" height="500"/><path d="M430,690 V1190 M650,690 V1190 M540,690 V1190"/></g><rect x="524" y="930" width="10" height="90" fill="#8c97a1"/><rect x="546" y="930" width="10" height="90" fill="#8c97a1"/>'
    o+='<path d="M120,1180 L300,700 H360 L180,1180Z M700,1180 L880,700 H910 L730,1180Z" fill="#fff" opacity=".12"/>'
    o+='<path d="M40,566 Q200,530 340,556 T700,550 T1040,566 V548 Q700,500 540,520 T40,546Z" fill="#eef4fb"/>'
    return o
def night(warm=False):
    o=f'<linearGradient id="sky" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="#070d1c"/><stop offset="1" stop-color="{"#3b3140" if warm else "#22344e"}"/></linearGradient><rect x="-80" y="-140" width="1240" height="2200" fill="url(#sky)"/>'
    r=random.Random(9); x=-80
    while x<1160:
        w=r.randint(120,220); h=r.randint(380,860); y=1200-h
        o+=f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="#0f1828"/>'
        for a in range(int(x)+18,int(x)+w-24,36):
            for b in range(int(y)+24,1100,52):
                if r.random()<.2: o+=f'<rect x="{a}" y="{b}" width="17" height="24" fill="{r.choice(["#e8b765","#8fb1cc","#d9a45a"])}" opacity=".6"/>'
        x+=w+4
    return o
def ground(warm):
    c='#ffcf8c' if warm else '#cfe8fb'
    return f'<linearGradient id="gr" x1="0" x2="0" y1="0" y2="1"><stop offset="0" stop-color="{"#b9a088" if warm else "#9fb4c8"}"/><stop offset="1" stop-color="{"#4a4048" if warm else "#33455e"}"/></linearGradient><path d="M-80,1190 H1160 V2060 H-80Z" fill="url(#gr)"/><path d="M120,1195 H960 L1140,1640 H-60Z" fill="{c}" opacity=".45" filter="url(#b22)"/>'
