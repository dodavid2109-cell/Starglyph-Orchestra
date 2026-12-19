import mido, sys
NM=['C','Db','D','Eb','E','F','Gb','G','Ab','A','Bb','B']
def notes(f, track):
    m=mido.MidiFile(f); tpb=m.ticks_per_beat
    for t in m.tracks:
        if t.name.startswith(track):
            now=0; on={}; out=[]
            for msg in t:
                now+=msg.time
                if msg.type=='note_on' and msg.velocity>0: on.setdefault(msg.note,[]).append(now)
                elif msg.type in('note_off','note_on'):
                    if on.get(msg.note): s=on[msg.note].pop(0); out.append((s/tpb, (now-s)/tpb, msg.note))
            return sorted(out)
def show(f, track, b0, b1, bpb=4):
    for s,d,n in notes(f,track):
        bar=int(s//bpb)+1
        if b0<=bar<=b1: print('bar %d beat %.2f dur %.2f %s%d'%(bar, s%bpb+1, d, NM[n%12], n//12-1))
if __name__=='__main__':
    show(sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]))
