import sys,importlib.util,subprocess,base64,os
R='/home/claude/long'
if len(sys.argv)>2: # frame dump: thumb.py EP t out
    d,t,o=sys.argv[1],float(sys.argv[2]),sys.argv[3]; sys.argv=['wide.py',f'{R}/{d}']
    s=importlib.util.spec_from_file_location('w','/home/claude/shorts-videos/tools/story/wide.py'); w=importlib.util.module_from_spec(s); s.loader.exec_module(w)
    import cv2; w.NOCAP=True; w.VIG[:]=255; cv2.imwrite(o,w.frame(int(t*30)),[1,96]); sys.exit()
P=[('s1',57.6,960,'0% 22%'),('s2',12.2,0,''),('s3',48.6,0,''),('s4',0.75,0,'')]
for d,t,*_ in P: subprocess.run(['python3',__file__,d,str(t),f'{R}/th_{d}.jpg'],check=True)
b=lambda d:base64.b64encode(open(f'{R}/th_{d}.jpg','rb').read()).decode()
from playwright.sync_api import sync_playwright
W=1920; sl=70; w=W/4
pan=''
for i,(d,t,*_) in enumerate(P):
    x0,x1=i*w,(i+1)*w; a=[(x0+(sl/2 if i else -10),0),(x1+(sl/2 if i<3 else 10),0),(x1-(sl/2 if i<3 else -10),1080),(x0-(sl/2 if i else 10),1080)]
    poly=','.join(f'{x:.0f}px {y}px' for x,y in a); z,dx,dy={'s1':(1.12,-958,-20),'s2':(1.18,-893,-70),'s3':(1.06,-960,0),'s4':(1.10,-960,0)}[d]
    pan+=f'<div style="position:absolute;inset:0;clip-path:polygon({poly})"><img src="data:image/jpeg;base64,{b(d)}" style="position:absolute;width:{1920*z}px;left:{x0+w/2-960*z+{"s1":14,"s2":10,"s3":0,"s4":0}[d]}px;top:{dy}px"></div>'
lines=''.join(f'<div style="position:absolute;left:{i*w-7}px;top:-40px;width:14px;height:1160px;background:#fff6e2;transform:rotate({3.7}deg)"></div>' for i in(1,2,3))
html=f'''<body style="margin:0;width:1920px;height:1080px;overflow:hidden;background:#0a0f1c;position:relative">{pan}{lines}
<div style="position:absolute;inset:0;background:linear-gradient(transparent 46%,rgba(5,8,16,.55) 62%,rgba(5,8,16,.95) 82%)"></div>
<div style="position:absolute;left:0;right:0;bottom:34px;text-align:center;font:900 250px/1.08 'Noto Sans CJK KR';letter-spacing:-12px;color:#fff;-webkit-text-stroke:34px #0a0c14;paint-order:stroke fill;white-space:nowrap">감동 사연 <span style="color:#ffc94d">모음</span></div>
<div style="position:absolute;left:44px;top:36px;background:#d0452f;color:#fff;font:900 74px/1 'Noto Sans CJK KR';padding:20px 34px 26px;border-radius:18px;letter-spacing:-2px;box-shadow:0 8px 24px rgba(0,0,0,.45)">반전 이야기 4편</div></body>'''
with sync_playwright() as p:
    g=p.chromium.launch().new_page(viewport={'width':1920,'height':1080}); g.set_content(html); g.wait_for_timeout(300); g.screenshot(path=f'{R}/thumb.jpg',type='jpeg',quality=90)
