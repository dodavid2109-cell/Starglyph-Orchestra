#!/usr/bin/env python3
"""'Kite Season', an original pop song for Starglyph Orchestra.

118 bpm, 4/4, straight sixteenths (Tone mode at speed 4), 68 bars, about 2:18.
  intro 4 | verse 8 | pre 4 | chorus 8 | hook 4 | verse 8 | pre 4 | chorus 8 |
  bridge 8 | chorus 8 | outro 4
Chords, star notes only:
  verse   Am9 | Em11 | Cmaj9 | G6/9
  pre     Dm9 | Em11 | Dm9 | G13sus      (climbing to the chorus)
  chorus  C | G6/9 | Am9 | Dm9            (the I V vi IV of pop, with Dm9 for F)
  bridge  Em11 | C | Dm9 | G13sus, twice
Parts: grand piano, sub bass, studio kit, saw lead (the voice), glockenspiel
doubling the chorus, nylon guitar picking the verses, a synth pad under the
choruses and bridge, and a shaker.
"""
import json

BY = {int(k): v for k, v in json.load(open('/home/claude/build/canon.json'))['canon'].items()}
NOTE = {'C': 0, 'D': 2, 'E': 4, 'G': 7, 'A': 9}
def M(s): return NOTE[s[0]] + 12 * (int(s[1:]) + 1)
U = 16

def spell(events, total, oct_=0):
    ev = sorted(events, key=lambda e: e[0])
    out, t = [], 0
    for st, du, ms in ev:
        assert st >= t, ('overlap', st, t, ms)
        if st > t: out.append('.' * (st - t))
        word = ''
        for m in sorted(set(ms)):
            word += [c for c in BY[m - 60 - 12 * oct_] if c not in word][0]
        out.append(word + ',' * (du - 1))
        t = st + du
    assert t <= total
    if total > t: out.append('.' * (total - t))
    return ' '.join(out)
def P(spec):
    ev = []
    for tok in spec.split():
        s, d, ns = tok.split(':')
        ev.append((int(s), int(d), [M(n) for n in ns.split('+')]))
    return ev
def at(bar, ev): return [(bar * U + s, d, ms) for s, d, ms in ev]

SECTIONS = [('intro', 4), ('verse', 8), ('pre', 4), ('chorus', 8), ('hook', 4), ('verse', 8), ('pre', 4),
            ('chorus', 8), ('bridge', 8), ('chorus', 8), ('outro', 4)]
SEC, START = [], {}
for name, n in SECTIONS:
    for i in range(n): SEC.append((name, i, len(SEC) - i))
NB = len(SEC); TOTAL = NB * U
CYCLE = {'intro': ['Am9', 'Em11', 'Cmaj9', 'G69'], 'verse': ['Am9', 'Em11', 'Cmaj9', 'G69'],
         'pre': ['Dm9', 'Em11', 'Dm9', 'G13'], 'chorus': ['C', 'G69', 'Am9', 'Dm9'], 'hook': ['C', 'G69', 'Am9', 'Dm9'],
         'bridge': ['Em11', 'C', 'Dm9', 'G13'], 'outro': ['C', 'G69', 'Am9', 'C']}
CH = [CYCLE[n][i % 4] for n, i, _ in SEC]

PIANO = {'C': 'C4+E4+G4', 'G69': 'G3+D4+E4+A4', 'Am9': 'A3+C4+E4+G4', 'Dm9': 'C4+D4+A4', 'Em11': 'G3+D4+E4',
         'Cmaj9': 'E4+G4+D5', 'G13': 'A3+C4+D4+G4'}
ROOT = {'C': 'C2', 'G69': 'G1', 'Am9': 'A1', 'Dm9': 'D2', 'Em11': 'E2', 'Cmaj9': 'C2', 'G13': 'G1'}
UP = {k: v[0] + str(int(v[1]) + 1) for k, v in ROOT.items()}
PAD = {'C': 'E4+G4+C5', 'G69': 'D4+G4+A4', 'Am9': 'E4+G4+C5', 'Dm9': 'D4+A4+C5', 'Em11': 'D4+G4+A4',
       'Cmaj9': 'E4+G4+D5', 'G13': 'D4+G4+C5'}
ARP = {'C': 'C4 G4 E5 G4', 'G69': 'G3 D4 A4 D4', 'Am9': 'A3 E4 C5 E4', 'Dm9': 'D4 A4 C5 A4',
       'Em11': 'E4 G4 D5 G4', 'Cmaj9': 'C4 G4 D5 G4', 'G13': 'G3 D4 C5 D4'}

# ------------------------------------------------------------------ melody (saw lead)
VERSE = ['2:2:E4 4:2:G4 6:2:A4 8:3:G4 11:1:E4 12:4:D4', '0:2:E4 2:2:D4 4:4:C4 10:2:D4 12:2:E4 14:2:G4',
         '0:3:A4 3:1:G4 4:2:E4 6:2:G4 8:4:A4 12:2:G4 14:2:E4', '0:8:D4 10:2:E4 12:2:D4 14:2:C4',
         '2:2:E4 4:2:G4 6:2:A4 8:3:G4 11:1:E4 12:4:D4', '0:2:E4 2:2:G4 4:4:A4 10:2:C5 12:4:A4',
         '0:3:G4 3:1:A4 4:2:C5 6:2:D5 8:4:C5 12:2:A4 14:2:G4', '0:12:A4']
PRE = ['0:2:A4 2:2:A4 4:2:C5 6:2:A4 8:4:D5 12:4:C5', '0:2:A4 2:2:G4 4:4:E4 8:2:G4 10:2:A4 12:4:C5',
       '0:2:A4 2:2:A4 4:2:C5 6:2:D5 8:4:E5 12:4:D5', '0:4:C5 4:4:D5 8:8:E5']
CHORUS = ['0:3:G5 3:3:E5 6:2:D5 8:3:E5 11:1:D5 12:4:C5', '0:2:D5 2:2:E5 4:4:D5 10:2:C5 12:2:A4 14:2:C5',
          '0:3:A5 3:3:G5 6:2:E5 8:3:G5 11:1:E5 12:4:D5', '0:2:C5 2:2:D5 4:4:E5 8:4:D5 12:4:C5',
          '0:3:G5 3:3:E5 6:2:D5 8:3:E5 11:1:D5 12:4:C5', '0:2:D5 2:2:E5 4:4:D5 10:2:C5 12:2:A4 14:2:C5',
          '0:3:A5 3:3:G5 6:2:E5 8:2:D5 10:2:E5 12:4:G5', '0:12:C5']
HOOK = ['0:2:E5 2:2:G5 4:2:A5 6:2:G5 8:2:E5 10:2:D5 12:4:C5', '0:2:D5 2:2:E5 4:4:D5 8:8:G4']
BRIDGE = ['0:8:E5 8:8:D5', '0:8:C5 8:4:A4 12:4:G4', '0:8:A4 8:8:C5', '0:16:D5',
          '0:4:E5 4:4:G5 8:8:E5', '0:4:D5 4:4:E5 8:8:C5', '0:4:A4 4:4:C5 8:8:D5', '0:8:E5 8:4:G5 12:4:A5']

lead, glk, pno, bass, drm, gtr, pad, shk = [], [], [], [], [], [], [], []
for b, (name, i, s0) in enumerate(SEC):
    ch = CH[b]; nch = CH[b + 1] if b + 1 < NB else ch
    # ---- melody and glockenspiel
    if name == 'verse': lead += at(b, P(VERSE[i]))
    elif name == 'pre': lead += at(b, P(PRE[i]))
    elif name == 'chorus':
        lead += at(b, P(CHORUS[i])); glk += at(b, P(CHORUS[i]))
    elif name in ('hook', 'outro'):
        h = HOOK[i % 2] if not (name == 'outro' and i == 3) else '0:12:C5'
        glk += at(b, P(h))
        if name == 'outro' and i == 3: lead += at(b, P('0:12:C5'))
    elif name == 'bridge': lead += at(b, P(BRIDGE[i]))
    # ---- piano
    c = PIANO[ch]
    if name == 'intro': pat = '0:16:%s' % c if i < 2 else '0:6:%s 6:2:%s 8:8:%s' % (c, c, c)
    elif name == 'verse': pat = '0:6:%s 6:4:%s 10:6:%s' % (c, c, c)
    elif name == 'pre': pat = '0:4:%s 4:4:%s 8:4:%s 12:4:%s' % (c, c, c, c)
    elif name == 'bridge': pat = '0:16:%s' % c if i < 7 else '0:4:%s 4:4:%s 8:2:%s 10:2:%s 12:2:%s 14:2:%s' % ((c,) * 6)
    elif name == 'outro' and i == 3: pat = '0:12:C4+E4+G4+C5'
    else: pat = ' '.join('%d:2:%s' % (p, c) for p in range(0, 16, 2))
    pno += at(b, P(pat))
    # ---- bass
    R, O = ROOT[ch], UP[ch]
    if name == 'intro': pat = '0:16:%s' % R if i >= 2 else ''
    elif name == 'verse': pat = '0:6:%s 6:2:%s 8:8:%s' % (R, R, R)
    elif name == 'pre': pat = '0:4:%s 4:4:%s 8:4:%s 12:4:%s' % (R, R, R, R)
    elif name == 'bridge': pat = '0:12:%s 12:4:%s' % (R, O) if i < 7 else '0:16:%s' % R
    elif name == 'outro' and i == 3: pat = '0:12:C2'
    else: pat = ' '.join('%d:2:%s' % (p, O if p in (2, 6, 10, 14) else R) for p in range(0, 16, 2))
    if pat: bass += at(b, P(pat))
    # ---- drums: kick 0 deg (C4), snare 36 (D4), hat 72 (E4), toms 108 (G3/G4/G5), cymbal 144 (A4)
    hits = {}
    def add(p, n): hits.setdefault(p, set()).add(n)
    last_of_section = (b + 1 == NB) or SEC[b + 1][0] != name
    if name == 'intro':
        if i >= 2:
            for p in range(0, 16, 2): add(p, 'E4')
        if i == 3:
            for p in (8, 10, 12, 13, 14, 15): add(p, 'D4')
    elif name == 'verse':
        for p in range(0, 16, 2): add(p, 'E4')
        for p in (0, 7, 10): add(p, 'C4')
        for p in (4, 12): add(p, 'D4')
    elif name == 'pre':
        for p in (0, 4, 8, 12): add(p, 'C4')
        for p in (4, 12): add(p, 'D4')
        for p in range(2, 16, 4): add(p, 'E4')
        if i == 3: hits = {0: {'C4', 'D4'}}; add(4, 'D4'); add(8, 'D4')   # the last bar empties out before the drop
    elif name in ('chorus', 'hook', 'outro'):
        if name == 'outro' and i == 3: hits = {0: {'C4', 'A4'}}
        else:
            for p in (0, 4, 8, 12): add(p, 'C4')
            for p in (4, 12): add(p, 'D4')
            for p in (2, 6, 10, 14): add(p, 'E4')
            if i == 0: add(0, 'A4')
    elif name == 'bridge':
        if i < 6:
            add(0, 'C4'); add(8, 'D4')
            for p in (4, 12): add(p, 'E4')
        elif i == 6:
            for p in (0, 4, 8, 12): add(p, 'C4')
            for p in range(0, 16, 2): add(p, 'D4')
        else:
            for p in range(0, 16): add(p, 'D4')
            for p in (0, 4, 8, 12): add(p, 'C4')
            add(12, 'G5'); add(13, 'G4'); add(14, 'G3'); add(15, 'G3')
    if last_of_section and name in ('verse', 'hook', 'chorus') and b + 1 < NB:
        for p in (12, 13, 14, 15): hits.pop(p, None)
        add(12, 'G5'); add(13, 'G4'); add(14, 'G3'); add(15, 'D4')
    drm += at(b, [(p, 1, [M(n) for n in ns]) for p, ns in sorted(hits.items())])
    # ---- guitar picks the verses and bridge
    if name in ('verse', 'bridge') or (name == 'intro' and i >= 0):
        ns = ARP[ch].split()
        seq = [ns[0], ns[1], ns[2], ns[3], ns[1], ns[2], ns[3], ns[1]]
        gtr += at(b, [(p, 2, [M(n)]) for p, n in zip(range(0, 16, 2), seq)])
    # ---- pad under choruses, hook and bridge
    if name in ('chorus', 'hook', 'bridge'): pad += at(b, P('0:16:%s' % PAD[ch]))
    if name == 'outro': pad += at(b, P('0:%d:%s' % (12 if i == 3 else 16, PAD[ch] if i < 3 else 'E4+G4+C5')))
    # ---- shaker on the choruses and hook
    if name in ('chorus', 'hook') or (name == 'outro' and i < 3):
        shk += at(b, [(p, 1, [M('E4')]) for p in range(16)])

def track(ev, inst, vol, pan, oct_=0):
    return dict(text=spell(ev, TOTAL, oct_), inst=inst, oct=oct_, rate=4, vol=vol, pan=pan, on=True, mode='tone')
tracks = [
  track(lead, 'lead', 1, 0),
  track(pno, 'piano', .3, -.15),
  track(bass, 'subbass', .45, 0, oct_=-2),
  track(drm, 'studio', .65, 0),
  track(glk, 'glock', .3, .3),
  track(gtr, 'guitar', .4, -.35),
  track(pad, 'pad', .3, .2),
  track(shk, 'k_shekere', .22, .4),
]
piece = dict(tracks=tracks, bpm=118, bar=4, legato=55, spread=25, echo=24, vol=80)
json.dump(piece, open('/home/claude/build/kiteseason.json', 'w'), indent=1)
for t in tracks: print(t['inst'], len(t['text']))
print(NB, 'bars,', round(NB * 4 * 60 / 118), 's')
