import subprocess,sys,importlib.util,os,json,time
from concurrent.futures import ThreadPoolExecutor
R='/home/claude/long'; T='/home/claude/shorts-videos/tools/story/wide.py'
def cuts(d):
    s=importlib.util.spec_from_file_location('e_'+d,f'{R}/{d}/ep.py'); sys.path.insert(0,f'{R}/{d}')
    for k in ('lines','draw'): sys.modules.pop(k,None)
    m=importlib.util.module_from_spec(s); s.loader.exec_module(m); sys.path.pop(0); return m.CUTS
C={d:cuts(d) for d in ('host','s1','s2','s3','s4')}; r=lambda t:round(t*30); h=C['host']
seg=[('intro','host',0,r(h[3]))]
for n in range(1,5): seg+=[(f'c{n}','host',r(h[2+n]),r(h[3+n])),(f's{n}',f's{n}',0,r(C[f's{n}'][-1]))]
seg.append(('outro','host',r(h[7]),r(h[8]))); json.dump(seg,open(R+'/seg.json','w'))
jobs=[]
os.makedirs(R+'/parts',exist_ok=True)
for name,d,a,b in seg:
    x=a;j=0
    while x<b: y=min(b,x+500) if b-x>650 else b; jobs.append((name,d,x,y,f'{R}/parts/{name}_{j:02d}.mp4')); x=y;j+=1
print(len(jobs),'조각',sum(j[3]-j[2] for j in jobs),'프레임',flush=True); t0=time.time(); done=0
def run(j):
    global done
    name,d,a,b,o=j; q=subprocess.run(['python3',T,f'{R}/{d}','part',str(a),str(b),o],capture_output=True,text=True)
    if q.returncode: print('FAIL',j,q.stderr[-400:],flush=True); return False
    done+=b-a; print(done,round(time.time()-t0),os.path.basename(o),flush=True); return True
with ThreadPoolExecutor(2) as p: ok=list(p.map(run,jobs))
print('ALLDONE' if all(ok) else 'SOMEFAIL',flush=True)
