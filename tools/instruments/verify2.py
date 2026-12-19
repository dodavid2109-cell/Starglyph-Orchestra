import sys, json, subprocess, numpy as np
sys.path.insert(0,'/home/claude/build')
from build import SR, OUT, midi2nm, spec_peak
res=json.load(open(OUT+'/result.json'))
want=set(sys.argv[1:])
for key,meta in res['inst'].items():
    if want and key not in want: continue
    d=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',OUT+'/'+key+'.mp3','-f','f32le','-ac','1','-'],capture_output=True).stdout,np.float32).astype(float)
    mk=int(np.argmax(np.abs(d[:SR])>.3)); probs=[]; devs=[]
    for t in meta['t']:
        x=d[mk+t[3]:mk+t[3]+t[4]]; f=440*2**((t[0]-69)/12)
        pf,lv=spec_peak(x,f*2**(-.7/12),f*2**(.7/12))
        _,lsub=spec_peak(x,f/2*2**(-.4/12),f/2*2**(.4/12))
        c=1200*np.log2(pf/f) if pf else 999
        tag=[]
        if abs(c)>25: tag.append('%+dc'%c)
        if lv<-20: tag.append('weak%d'%lv)
        if lsub>lv+3 and lsub>-20: tag.append('sub%d'%lsub)
        if tag: probs.append(midi2nm(t[0])+t[2]+':'+','.join(tag))
        else: devs.append(abs(c))
    print('%-12s %3d  med %4.1fc  issues %d %s'%(key,len(meta['t']),np.median(devs) if devs else -1,len(probs),probs[:10]))
