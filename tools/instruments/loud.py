import sys, json, re, subprocess, numpy as np
sys.path.insert(0,'/home/claude/build')
from build import SR, OUT, loud_metric
site='/home/claude/starglyph-orchestra'
s=open(site+'/index.html').read()
SMP=json.loads(re.search(r'var SMP = (\{.*?\});\n',s).group(1))
LOUD=json.loads(re.search(r'var LOUD = (\{.*?\});',s).group(1))
def metric(fn, rows):
    d=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',fn,'-f','f32le','-ac','1','-'],capture_output=True).stdout,np.float32).astype(float)
    mk=int(np.argmax(np.abs(d[:SR])>.3))
    dy='l' if any(r[2]=='l' for r in rows) else 's'
    v=[loud_metric(d[mk+r[3]:mk+r[3]+r[4]]*(r[6] if len(r)>6 else 1)) for r in rows if r[2]==dy and r[1] in ('S','M')] or \
      [loud_metric(d[mk+r[3]:mk+r[3]+r[4]]*(r[6] if len(r)>6 else 1)) for r in rows if r[2]==dy]
    return float(np.median(v))
old={k:metric(site+'/smp/'+k+'.mp3',v['t']) for k,v in SMP['inst'].items()}
# effective loudness after the existing trim
eff={k:old[k]*LOUD.get(k,1) for k in old}
for k in old: print('%-11s M=%.4f LOUD=%.3f eff=%.4f'%(k,old[k],LOUD.get(k,1),eff[k]))
med=float(np.median(list(old.values()))); effmed=float(np.median(list(eff.values())))
print('median', med)
# check the existing rule LOUD = (med/M)^0.5
for k in list(old)[:5]: print(k, round((med/old[k])**.5,3), LOUD.get(k))
res=json.load(open(OUT+'/result.json'))
newL={}
for k,v in res['inst'].items():
    m=metric(OUT+'/'+k+'.mp3',v['t']); newL[k]=round(float(np.clip(effmed/m,.25,1.8)),3)
    print('NEW %-11s M=%.4f LOUD=%.3f'%(k,m,newL[k]))
json.dump(newL,open(OUT+'/loud.json','w'))
