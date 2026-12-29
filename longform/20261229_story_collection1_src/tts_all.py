import importlib.util,json,subprocess,os,shutil
R='/home/claude/long'; spec={}
for d in ('s1','s2','s3','host'):
    s=importlib.util.spec_from_file_location('l_'+d,f'{R}/{d}/lines.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)
    for k,(r,x,*sp) in m.LINES.items():
        if not os.path.exists(f'{R}/{d}/voice/{k}.wav'): spec[f'{d}_{k}']={'text':x,'voice':m.VOICES[r][0],'speed':(sp or [m.VOICES[r][1]])[0]}
print(len(spec),'줄',sum(len(v['text']) for v in spec.values()),'자')
json.dump({'lines':spec},open(R+'/tts_all.json','w'),ensure_ascii=False); subprocess.run(['python3','tools/tts_google.py',R+'/tts_all.json',R+'/voice_all'],cwd='/home/claude/shorts-videos',check=True)
for k in spec: d,n=k.split('_',1); shutil.copy(f'{R}/voice_all/{k}.wav',f'{R}/{d}/voice/{n}.wav')
print('ok')
