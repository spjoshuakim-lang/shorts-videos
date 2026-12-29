import sys,os,importlib.util,random,math; sys.path.insert(0,'/home/claude/shorts-videos/tools/story')
from art import *
WORK=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def mod(n):
    sys.path.insert(0,f'{WORK}/{n}'); s=importlib.util.spec_from_file_location('d_'+n,f'{WORK}/{n}/draw.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
D1,D2,D3,D4=[mod(n) for n in ('s1','s2','s3','s4')]
SERIF='font-family="Noto Serif CJK KR" font-weight="900"'; SANS='font-family="Noto Sans CJK KR" font-weight="700"'
WX=[-325,135,595,1055]; WY=210; WW,WH=380,440      # 네 창문 (화면 왼쪽 끝 = -420)
def facade():
    o='<linearGradient id="hw" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#33435f"/><stop offset="1" stop-color="#1b2740"/></linearGradient><rect x="-620" y="-140" width="2320" height="1840" fill="url(#hw)"/>'
    r=random.Random(4)
    for y in range(-120,1240,44):
        for x in range(-640,1720,120): o+=f'<rect x="{x+(60 if (y//44)%2 else 0)}" y="{y}" width="114" height="38" fill="#{r.choice(["3a4b69","2f3f5b","35465f","2a3853"])}" opacity=".45"/>'
    for y in (120,770): o+=f'<rect x="-620" y="{y}" width="2320" height="30" fill="#4a5c7c"/><rect x="-620" y="{y+30}" width="2320" height="12" fill="#000" opacity=".25"/><path d="M-620,{y+4} '+' '.join(f'Q{x+50},{y-r.randint(10,22)} {x+100},{y-r.randint(2,10)}' for x in range(-620,1700,100))+f' V{y+8} H-620Z" fill="#c9d6ea"/>'
    for x in WX:
        for y in (-330,850): o+=f'<rect x="{x-14}" y="{y-14}" width="{WW+28}" height="{WH+28}" fill="#4a5c7c"/><rect x="{x}" y="{y}" width="{WW}" height="{WH}" fill="#121b2e"/><path d="M{x+WW/2},{y} v{WH}" stroke="#4a5c7c" stroke-width="14"/><path d="M{x+30},{y+WH} L{x+190},{y} h50 L{x+80},{y+WH}Z" fill="#fff" opacity=".04"/>'
    for x in (-392,1484): o+=f'<rect x="{x}" y="-140" width="20" height="1840" fill="#24324c"/><rect x="{x}" y="-140" width="6" height="1840" fill="#4a5c7c"/>'
    return o+'<rect x="-620" y="-140" width="2320" height="260" fill="#070d1a" opacity=".35"/>'
import re
def widen(s):
    s=s.replace('x="-80"','x="-620"').replace('width="1240"','width="2320"'); s=re.sub(r'(?<=[MLTQCSH ])-80(?=[, ZVHL])','-620',s); return re.sub(r'(?<=[MLTQCS ])1160(?=,)|(?<=H)1160(?![\d.])','1700',s)
def frame(w,h,lit,snow='#dfe8f5'):
    c='#efe2c6' if lit else '#4a5c7c'; o=f'<path d="M-20,-20 H{w+20} V{h+20} H-20Z M0,0 V{h} H{w} V0Z" fill="{c}" fill-rule="evenodd"/><path d="M0,0 H{w} V{h} H0Z" fill="none" stroke="#000" stroke-opacity=".25" stroke-width="6"/>'
    if not lit: o+=f'<path d="M{w/2},0 V{h}" stroke="{c}" stroke-width="14"/>'
    return o+f'<rect x="-42" y="{h+18}" width="{w+84}" height="26" fill="{"#d9c49a" if lit else "#4a5c7c"}"/><path d="M-46,{h+22} Q{w*.1},{h-6} {w*.35},{h+4} T{w*.75},{h+2} T{w+46},{h+22}Z" fill="{snow}"/>'
def dio(n): # 창문 안에 보이는 이야기 (세로판 좌표)와 가운데·배율
    if n==1: return D1.room(1).replace('id="b4"','id="b4"')+T(500,690,1.2,D1.gran(eo=.6,mouth='smile',look=(-4,3),uid='hg')+D1.callarm('#efe3cf','#cbb795',True)),(560,690,.43)
    if n==2: return widen(D2.street(0))+D2.bus(0)+D2.stop(1200),(800,900,.36)
    if n==3: return D3.night()+D3.store(False)+widen(D3.ground(False))+T(640,1375,.86,D3.man_back()),(545,980,.38)
    return D4.yard(D4.DAY,D4.RED,gp=D4.gramp(eo=.45,look=(0,8),uid='hr'))+T(430,1290,.8,D4.guardfull(eo=.5,look=(6,8),uid='hq')),(735,985,.43)
def window(n,x,y,w,h,lit=1):
    if not lit: return T(x,y,1,f'<rect width="{w}" height="{h}" fill="#121b2e"/><path d="M{w*.1},{h} L{w*.5},0 h{w*.14} L{w*.22},{h}Z" fill="#fff" opacity=".05"/>'+frame(w,h,0,'#c9d6ea'))
    b,(cx,cy,s)=dio(n); s=s*w/WW
    o=f'<clipPath id="hc{n}"><rect width="{w}" height="{h}"/></clipPath><g clip-path="url(#hc{n})"><g transform="translate({w/2-cx*s},{h/2-cy*s}) scale({s})">{b}</g>'
    o+=f'<path d="M0,0 h{w*.11} q{w*.03},{h*.5} {-w*.02},{h} h{-w*.09}Z M{w},0 h{-w*.11} q{-w*.03},{h*.5} {w*.02},{h} h{w*.09}Z" fill="#f3dcae" opacity=".92"/><path d="M{w*.04},0 q{w*.03},{h*.5} {-w*.01},{h} M{w*.08},0 q{w*.03},{h*.5} {-w*.01},{h} M{w*.96},0 q{-w*.03},{h*.5} {w*.01},{h} M{w*.92},0 q{-w*.03},{h*.5} {w*.01},{h}" stroke="#c9a56a" stroke-width="4" fill="none" opacity=".6"/><rect width="{w}" height="{h}" fill="#ffc56a" opacity=".10"/></g>'
    return T(x,y,1,o+frame(w,h,1))
def glow(x,y,w,h): return f'<ellipse cx="{x+w/2}" cy="{y+h/2}" rx="{w*.82}" ry="{h*.8}" fill="#ffc873" opacity=".55" filter="url(#b60)"/>'
def title(a,b,x=540,y=470,s=150,anchor='middle',sub=54): return f'<g text-anchor="{anchor}"><text x="{x+4}" y="{y+8}" {SERIF} font-size="{s}" fill="#050912" opacity=".55" filter="url(#b10)">{a}</text><text x="{x}" y="{y}" {SERIF} font-size="{s}" fill="#fff6e2" stroke="#0a1020" stroke-width="10" paint-order="stroke" letter-spacing="-2">{a}</text><text x="{x}" y="{y+s*.62+26}" {SANS} font-size="{sub}" fill="#ffd98a" stroke="#0a1020" stroke-width="8" paint-order="stroke">{b}</text></g>'
def card(no,name): return f'<g><rect x="-300" y="352" width="86" height="8" fill="#ffc94d"/><text x="-300" y="330" {SANS} font-size="52" fill="#ffc94d" stroke="#0a1020" stroke-width="8" paint-order="stroke">{no}</text>'+''.join(f'<text x="-304" y="{500+i*146}" {SERIF} font-size="124" fill="#fff6e2" stroke="#0a1020" stroke-width="12" paint-order="stroke" letter-spacing="-3">{t}</text>' for i,t in enumerate(name))+'</g>'
