#!/usr/bin/env python3
"""'Afterglow', an original R&B groove for Starglyph Orchestra (second take).

The first take leaned cinematic: harp, string pads and a vibraphone double.
This one leans on what modern R&B runs on: a swung, laid-back sixteenth
feel, a sub bass that moves, a syncopated Rhodes, snare on two and four, a
shaker, short brass stabs answering the hook, and a stripped-down bridge
with a clean guitar.

The grid is 12 steps per beat (Tone mode at speed 12), so sixteenths can
swing: the second sixteenth of each pair lands two-thirds of the way through
the eighth, the triplet swing neo-soul is built on.  Parts are written on a
plain sixteenth grid and swung when they are placed.

92 bpm, 4/4, 56 bars (about 2:26):
  intro 4 | verse 8 | chorus 8 | verse 8 | chorus 8 | bridge 8 | chorus 8 | outro 4
Chords (only the star's five notes, so every chord is an open ninth or sus):
  verse  Dm9 | G13sus | Cmaj9 | Am9      (ii V I vi)
  chorus Cmaj9 | Am9 | Dm9 | G13sus
  bridge Em11 | Am9 | Em11 | D9sus, twice, the last bar on G13sus
"""
import json

BY = {int(k): v for k, v in json.load(open('/home/claude/build/canon.json'))['canon'].items()}
NOTE = {'C': 0, 'D': 2, 'E': 4, 'G': 7, 'A': 9}
def M(s): return NOTE[s[0]] + 12 * (int(s[1:]) + 1)
U = 48                      # grid steps per bar

def sw(t16):                # a sixteenth position (may pass the bar) -> swung grid step
    return 6 * (t16 // 2) + (4 if t16 % 2 else 0)

def spell(events, total, oct_=0):
    ev = sorted(events, key=lambda e: e[0])
    out, t = [], 0
    for st, du, ms in ev:
        assert st >= t, ('overlap', st, t, ms)
        assert du >= 1
        if st > t: out.append('.' * (st - t))
        word = ''
        for m in ms:
            p = m - 60 - 12 * oct_
            word += [c for c in BY[p] if c not in word][0]
        out.append(word + ',' * (du - 1))
        t = st + du
    assert t <= total, (t, total)
    if total > t: out.append('.' * (total - t))
    return ' '.join(out)

def P(spec):
    ev = []
    for tok in spec.split():
        s, d, ns = tok.split(':')
        ev.append((int(s), int(d), [M(n) for n in ns.split('+')]))
    return ev

def at(bar, ev):            # place a one-bar sixteenth pattern, swung, on the grid
    out = []
    for s, d, ms in ev:
        a = bar * U + sw(s); b = bar * U + sw(s + d)
        out.append((a, max(1, b - a), ms))
    return out

# ------------------------------------------------------------------ form and chords
INTRO, V1, C1, V2, C2, BR, C3, OUT = 0, 4, 12, 20, 28, 36, 44, 52
NB = 56
TOTAL = NB * U
VERSE = ['Dm9', 'G13', 'Cmaj9', 'Am9']
CHOR = ['Cmaj9', 'Am9', 'Dm9', 'G13']
BRID = ['Em11', 'Am9', 'Em11', 'D9sus', 'Em11', 'Am9', 'Em11', 'G13']
def section(b):
    for name, a, z in (('intro', INTRO, V1), ('verse', V1, C1), ('chorus', C1, V2), ('verse', V2, C2),
                       ('chorus', C2, BR), ('bridge', BR, C3), ('chorus', C3, OUT), ('outro', OUT, NB)):
        if a <= b < z: return name
def chord(b):
    sec = section(b)
    if sec in ('intro', 'verse'): return VERSE[b % 4]
    if sec == 'bridge': return BRID[b - BR]
    if sec == 'outro': return ['Am9', 'Am9', 'Dm9', 'Am9'][b - OUT]
    return CHOR[b % 4]
CH = [chord(b) for b in range(NB)]

VOICE = {'Dm9': 'A3+C4+E4', 'G13': 'A3+C4+D4+E4', 'Cmaj9': 'G3+D4+E4', 'Am9': 'G3+C4+E4+A4',
         'Em11': 'D4+G4+A4', 'D9sus': 'C4+E4+G4+A4'}
ROOT = {'Dm9': 'D2', 'G13': 'G1', 'Cmaj9': 'C2', 'Am9': 'A1', 'Em11': 'E2', 'D9sus': 'D2'}
FIVE = {'Dm9': 'A1', 'G13': 'D2', 'Cmaj9': 'G1', 'Am9': 'E2', 'Em11': 'A1', 'D9sus': 'A1'}
SEVN = {'Dm9': 'C2', 'G13': 'E2', 'Cmaj9': 'A1', 'Am9': 'G2', 'Em11': 'D2', 'D9sus': 'C2'}
UP = {'Dm9': 'D3', 'G13': 'G2', 'Cmaj9': 'C3', 'Am9': 'A2', 'Em11': 'E3', 'D9sus': 'D3'}

# ------------------------------------------------------------------ Rhodes: syncopated, leaves holes
rho = []
for b in range(NB):
    c, sec = VOICE[CH[b]], section(b)
    nxt = VOICE[CH[b + 1]] if b + 1 < NB else c
    if b == NB - 1: pat = '0:16:G3+C4+E4+A4'
    elif sec in ('intro', 'bridge', 'outro'): pat = '0:6:%s 7:5:%s' % (c, c)
    elif sec == 'verse': pat = '0:3:%s 3:1:%s 6:4:%s 14:2:%s' % (c, c, c, nxt)
    else: pat = '0:2:%s 3:2:%s 6:2:%s 10:1:%s 11:3:%s 14:2:%s' % (c, c, c, c, c, nxt)
    rho += at(b, P(pat))

# ------------------------------------------------------------------ sub bass: the groove
bass = []
for b in range(2, NB):
    k, sec = CH[b], section(b)
    nroot = ROOT[CH[b + 1]] if b + 1 < NB else ROOT[k]
    R, F, S7, O = ROOT[k], FIVE[k], SEVN[k], UP[k]
    if b == NB - 1: pat = '0:12:A1'
    elif sec == 'bridge': pat = '0:10:%s 10:2:%s 13:3:%s' % (R, F, R)
    elif sec in ('intro', 'outro'): pat = '0:6:%s 7:1:%s 8:6:%s' % (R, R, R)
    elif sec == 'verse': pat = '0:3:%s 3:1:%s 6:2:%s 10:2:%s 13:1:%s 14:2:%s' % (R, R, O, R, S7, nroot)
    else: pat = '0:2:%s 3:1:%s 4:1:%s 6:1:%s 7:2:%s 10:2:%s 12:1:%s 13:1:%s 14:2:%s' % (R, R, O, F, R, R, S7, F, nroot)
    bass += at(b, P(pat))

# ------------------------------------------------------------------ drums (studio kit)
# kick 0 deg (C4), snare 36 (D4), hat 72 (E4), toms 108 (G3 / G4 / G5), cymbal 144 (A4)
K, S, H, TL, T, TH, CY = 'C4', 'D4', 'E4', 'G3', 'G4', 'G5', 'A4'
def drums(kind):
    hit = {}
    def add(pos, n): hit.setdefault(pos, set()).add(n)
    if kind == 'groove':
        for p in (0, 2, 4, 6, 8, 10, 12, 14, 15): add(p, H)
        for p in (0, 7, 10): add(p, K)
        for p in (4, 12): add(p, S)
    elif kind == 'drive':
        for p in (0, 2, 3, 4, 6, 8, 10, 11, 12, 14, 15): add(p, H)
        for p in (0, 3, 7, 10, 13): add(p, K)
        for p in (4, 12): add(p, S)
    elif kind == 'sparse':
        for p in (0, 11): add(p, K)
        add(8, S)
        for p in (6, 14): add(p, H)
    elif kind == 'hats':
        for p in (2, 6, 10, 14): add(p, H)
    elif kind == 'fill':
        for p in (0, 2, 4, 6, 8): add(p, H)
        for p in (0, 7): add(p, K)
        add(4, S); add(10, S); add(11, S)
        add(12, TH); add(13, T); add(14, TL); add(15, K)
    return [(p, 1, [M(n) for n in sorted(ns, key=M)]) for p, ns in sorted(hit.items())]
drm = []
for b in range(2, NB - 1):
    sec = section(b)
    if b < V1: kind = 'hats'
    elif b + 1 in (C1, C2, C3, BR, OUT): kind = 'fill'
    elif sec in ('bridge', 'outro'): kind = 'sparse'
    elif sec == 'chorus': kind = 'drive'
    else: kind = 'groove'
    ev = at(b, drums(kind))
    if b in (V1, C1, V2, C2, C3):
        ev = [(s, d, ms + [M(CY)]) if s == b * U else (s, d, ms) for s, d, ms in ev]
    drm += ev
drm += at(NB - 1, P('0:1:C4+A4'))

# ------------------------------------------------------------------ shaker (shekere kit, 72 deg = shaker)
shk = []
for b in range(V1, NB - 1):
    if section(b) in ('bridge', 'outro'): continue
    shk += at(b, [(p, 1, [M('E4')]) for p in range(16)])

# ------------------------------------------------------------------ tenor sax: the voice
V1M = [
  '2:1:A4 3:1:C5 4:2:A4 6:2:G4 8:3:E4',
  '2:1:G4 3:1:A4 4:2:C5 6:1:A4 7:3:G4 12:1:E4 13:1:G4 14:2:A4',
  '0:6:G4 8:1:E4 9:1:D4 10:2:E4 12:2:G4',
  '0:8:E4',
  '2:1:A4 3:1:C5 4:2:D5 6:1:C5 7:1:A4 8:4:C5',
  '0:2:A4 2:2:G4 4:4:E4 10:1:D4 11:1:E4 12:4:G4',
  '2:1:E4 3:1:G4 4:1:A4 5:1:G4 6:2:E4 8:2:D4 10:4:C4',
  '0:4:A3 6:1:C4 7:1:D4 8:2:E4 10:1:G4 11:1:A4 12:4:C5',
]
V2M = V1M[:4] + [
  '2:1:C5 3:1:D5 4:2:E5 6:1:D5 7:1:C5 8:4:A4',
  '0:2:C5 2:1:A4 3:3:G4 10:1:E4 11:1:G4 12:4:A4',
  '2:1:G4 3:1:A4 4:1:C5 5:1:A4 6:2:G4 8:2:E4 10:4:D4',
  '0:4:E4 6:1:G4 7:1:A4 8:2:C5 10:1:D5 11:1:C5 12:4:E5',
]
HOOK = [
  '0:2:E5 2:1:D5 3:3:C5 6:2:A4 8:2:C5 10:2:D5 12:4:E5',
  '0:2:G5 2:2:E5 4:1:D5 5:3:C5',
  '0:2:E5 2:1:D5 3:3:C5 6:2:A4 8:2:C5 10:2:D5 12:2:E5 14:2:G5',
  '0:3:A5 3:1:G5 4:4:E5 8:4:D5',
  '0:2:E5 2:1:D5 3:3:C5 6:2:A4 8:2:C5 10:2:D5 12:4:E5',
  '0:2:G5 2:2:E5 4:1:D5 5:3:C5',
  '0:2:E5 2:1:D5 3:3:C5 6:2:A4 8:2:C5 10:2:D5 12:2:D5 14:2:C5',
  '0:6:A4',
]
BRIDGE = [
  '4:8:E5',
  '0:2:D5 2:2:C5 4:8:A4',
  '4:4:G5 8:4:E5',
  '0:12:D5',
  '4:8:G5',
  '0:2:E5 2:2:D5 4:8:C5',
  '2:1:A4 3:1:C5 4:2:D5 6:2:E5 8:4:G5',
  '0:8:A5 10:1:G5 11:1:E5 12:2:D5 14:2:C5',
]
sax = []
for i, s in enumerate(V1M): sax += at(V1 + i, P(s))
for i, s in enumerate(V2M): sax += at(V2 + i, P(s))
for c in (C1, C2, C3):
    for i, s in enumerate(HOOK): sax += at(c + i, P(s))
for i, s in enumerate(BRIDGE): sax += at(BR + i, P(s))
sax += at(OUT + 1, P('2:1:C5 3:1:A4 4:4:G4 10:6:E4'))
sax += at(OUT + 3, P('0:12:A4'))

# ------------------------------------------------------------------ horns: short stabs answering the hook
STAB = {
  1: ('8:1:E5 10:1:E5 11:1:D5 12:2:C5', '8:1:A4 10:1:A4 11:1:G4 12:2:E4'),
  3: ('12:1:G5 13:1:A5 14:2:G5', '12:1:D5 13:1:E5 14:2:D5'),
  5: ('8:1:E5 10:1:E5 11:1:D5 12:2:C5', '8:1:A4 10:1:A4 11:1:G4 12:2:E4'),
  7: ('8:1:C5 9:1:D5 10:1:E5 12:1:G5 14:2:A5', '8:1:E4 9:1:G4 10:1:A4 12:1:C5 14:2:D5'),
}
INTRO_RIFF = {2: ('10:1:E5 11:1:G5 12:2:A5', '10:1:A4 11:1:C5 12:2:D5'),
              3: ('8:1:G5 10:1:E5 11:1:D5 12:4:E5', '8:1:C5 10:1:A4 11:1:G4 12:4:A4')}
tpt, tbn = [], []
for c in (C1, C2, C3):
    for i, (a, z) in STAB.items():
        tpt += at(c + i, P(a)); tbn += at(c + i, P(z))
for i, (a, z) in INTRO_RIFF.items():
    tpt += at(INTRO + i, P(a)); tbn += at(INTRO + i, P(z))
tpt += at(NB - 1, P('0:1:E5')); tbn += at(NB - 1, P('0:1:A4'))

# ------------------------------------------------------------------ guitar: clean, sparse
ARP = {'Dm9': 'D4 A4 C5 E5', 'G13': 'G3 D4 A4 E5', 'Cmaj9': 'C4 G4 D5 E5', 'Am9': 'A3 E4 G4 C5',
       'Em11': 'E4 A4 D5 G5', 'D9sus': 'D4 G4 C5 E5'}
gtr = []
for b in range(NB):
    sec, ns = section(b), ARP[CH[b]].split()
    if b == NB - 1:
        gtr += at(b, P('0:1:A3 1:1:E4 2:1:G4 3:1:C5 4:12:E5'))
    elif sec in ('intro', 'bridge', 'outro'):
        seq = [ns[0], ns[2], ns[1], ns[3], ns[2], ns[1]]
        gtr += at(b, [(p, 2, [M(n)]) for p, n in zip([0, 3, 6, 8, 11, 14], seq)])
    elif sec == 'verse' and b >= V2:
        gtr += at(b, [(6, 2, [M(ns[3])]), (14, 2, [M(ns[2])])])

def track(ev, inst, vol, pan, oct_=0):
    return dict(text=spell(ev, TOTAL, oct_), inst=inst, oct=oct_, rate=12, vol=vol, pan=pan, on=True, mode='tone')
tracks = [
  track(rho, 'rhodes', .34, -.18),
  track(bass, 'subbass', .6, 0, oct_=-2),
  track(drm, 'studio', .8, 0),
  track(shk, 'k_shekere', .22, .32),
  track(sax, 'tenorsax', 1, .05),
  track(tpt, 'trumpet', .8, .28),
  track(tbn, 'trombone', .75, -.3),
  track(gtr, 'guitar', .55, .22),
]
piece = dict(tracks=tracks, bpm=92, bar=4, legato=45, spread=25, echo=20, vol=80)
json.dump(piece, open('/home/claude/build/afterglow.json', 'w'), indent=1)
for t in tracks: print(t['inst'], len(t['text']))
