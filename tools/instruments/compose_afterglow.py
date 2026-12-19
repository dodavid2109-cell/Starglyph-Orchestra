#!/usr/bin/env python3
"""'Afterglow', an original R&B slow jam for Starglyph Orchestra.

80 bpm in 4/4 on a sixteenth-note grid, spelled for Tone mode with one
glyph per note.  The star's five notes give A minor / C major pentatonic,
so the chords are the open, ninth-heavy kind R&B loves:
Am9, D9sus, Cmaj9, G6/9 and Em11.

Form (50 bars, 150 seconds):
  intro 4 | verse 8 | chorus 8 | verse 8 | chorus 8 | bridge 8 | chorus 4 | outro 2
"""
import json

BY = {int(k): v for k, v in json.load(open('/home/claude/build/canon.json'))['canon'].items()}
NOTE = {'C': 0, 'D': 2, 'E': 4, 'G': 7, 'A': 9}
def M(s): return NOTE[s[0]] + 12 * (int(s[1:]) + 1)
BAR = 16

def spell(events, total, oct_=0):
    ev = sorted(events, key=lambda e: e[0])
    out, t = [], 0
    for st, du, ms in ev:
        assert st >= t, ('overlap', st, t, ms)
        if st > t: out.append('.' * (st - t))
        word = ''
        for m in ms:
            p = m - 60 - 12 * oct_
            cand = [c for c in BY[p] if c not in word]
            word += cand[0]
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
def at(bar, ev): return [(bar * BAR + s, d, ms) for s, d, ms in ev]

# ------------------------------------------------------------------ form and chords
INTRO, V1, C1, V2, C2, BR, C3, OUT = 0, 4, 12, 20, 28, 36, 44, 48
TOTAL = 50 * BAR
VERSE_CH = ['Am9', 'D9sus', 'Cmaj9', 'G69']
CHORUS_CH = ['Cmaj9', 'G69', 'Am9', 'D9sus']
BRIDGE_CH = ['Em11', 'Am9', 'Cmaj9', 'D9sus', 'Em11', 'Am9', 'Cmaj9', 'G69']
def chord_of(b):
    if b < V1: return VERSE_CH[b % 4]
    if C1 <= b < V2 or C2 <= b < BR or C3 <= b < OUT: return CHORUS_CH[(b - (C1 if b < V2 else C2 if b < BR else C3)) % 4]
    if BR <= b < C3: return BRIDGE_CH[b - BR]
    if b >= OUT: return ['Am9', 'Cmaj9'][b - OUT]
    return VERSE_CH[(b - V1) % 4]
CHORDS = [chord_of(b) for b in range(50)]

VOICE = {'Am9': 'A3+C4+E4+G4', 'D9sus': 'C4+D4+G4+A4', 'Cmaj9': 'C4+E4+G4+D5',
         'G69': 'A3+D4+E4+G4', 'Em11': 'D4+E4+G4+A4'}
ROOT = {'Am9': 'A1', 'D9sus': 'D2', 'Cmaj9': 'C2', 'G69': 'G1', 'Em11': 'E2'}
FIFTH = {'Am9': 'E2', 'D9sus': 'A2', 'Cmaj9': 'G2', 'G69': 'D2', 'Em11': 'A2'}  # Em takes the fourth
OCT = {'Am9': 'A2', 'D9sus': 'D3', 'Cmaj9': 'C3', 'G69': 'G2', 'Em11': 'E3'}

# ------------------------------------------------------------------ Rhodes
rho = []
for b in range(0, OUT):
    c = VOICE[CHORDS[b]]
    nxt = VOICE[CHORDS[b + 1]] if b + 1 < 50 else c
    if b < V1 or BR <= b < C3:
        pat = '0:10:%s 10:6:%s' % (c, c)                        # long, open
    else:
        pat = '0:6:%s 6:2:%s 10:4:%s 14:2:%s' % (c, c, c, nxt)  # push into the next bar
    rho += at(b, P(pat))
rho += at(OUT, P('0:10:A3+C4+E4+G4 10:6:A3+C4+E4+G4'))
rho += at(OUT + 1, P('0:16:C4+E4+G4+D5'))
# the push on beat 4-and already sounds the next chord, so drop the first hit's restrike clash
rho = sorted(rho, key=lambda e: e[0])

# ------------------------------------------------------------------ bass
bass = []
for b in range(2, OUT):
    ch = CHORDS[b]
    nroot = ROOT[CHORDS[b + 1]] if b + 1 < 50 else ROOT[ch]
    if BR <= b < C3:
        pat = '0:8:%s 10:4:%s 14:2:%s' % (ROOT[ch], FIFTH[ch], OCT[ch])
    elif b < V1:
        pat = '0:12:%s 14:2:%s' % (ROOT[ch], FIFTH[ch])
    else:
        pat = '0:6:%s 6:2:%s 8:2:%s 10:3:%s 14:2:%s' % (ROOT[ch], OCT[ch], ROOT[ch], FIFTH[ch], OCT[ch])
    bass += at(b, P(pat))
bass += at(OUT, P('0:12:A1 14:2:E2'))
bass += at(OUT + 1, P('0:16:C2'))

# ------------------------------------------------------------------ drums (studio kit)
# kick 0 deg (C4 glyph g), snare 36 (D4 j), hat 72 (E4 n), tom 108 (G3/G4/G5: i, L, N), cymbal 144 (A4 P)
K, S, H, T, TL, TH, CY = 'C4', 'D4', 'E4', 'G4', 'G3', 'G5', 'A4'
def drum_bar(kind):
    hits = {}
    def add(pos, n): hits.setdefault(pos, []).append(n)
    if kind == 'verse':
        for pos in range(0, 16, 2): add(pos, H)
        for pos in (0, 7, 10): add(pos, K)
        for pos in (4, 12): add(pos, S)
    elif kind == 'chorus':
        for pos in range(0, 16, 2): add(pos, H)
        for pos in (11, 15): add(pos, H)
        for pos in (0, 3, 7, 10): add(pos, K)
        for pos in (4, 12): add(pos, S)
    elif kind == 'bridge':
        for pos in range(0, 16, 4): add(pos, H)
        for pos in (0, 10): add(pos, K)
        add(8, S)
    elif kind == 'hats':
        for pos in range(0, 16, 4): add(pos, H)
    elif kind == 'fill':
        for pos in range(0, 12, 2): add(pos, H)
        for pos in (0, 7): add(pos, K)
        add(4, S)
        add(12, TH); add(13, T); add(14, TL); add(15, TL)
    return [(pos, 1, [M(n) for n in sorted(set(ns))]) for pos, ns in sorted(hits.items())]
drm = []
for b in range(2, OUT):
    if b in (2,): kind = 'hats'
    elif b + 1 in (V1, C1, V2, C2, BR, C3, OUT): kind = 'fill'
    elif BR <= b < C3: kind = 'bridge'
    elif C1 <= b < V2 or C2 <= b < BR or C3 <= b < OUT: kind = 'chorus'
    else: kind = 'verse'
    ev = at(b, drum_bar(kind))
    if b in (V1, C1, V2, C2, BR, C3):            # a cymbal marks each new section
        ev = [(s, d, ms + [M(CY)]) if s == b * BAR else (s, d, ms) for s, d, ms in ev]
    drm += ev
drm += at(OUT, P('0:1:C4+A4 4:1:D4 8:1:E4 12:1:D4'))
drm += at(OUT + 1, P('0:1:C4+A4'))

# ------------------------------------------------------------------ tenor sax, the voice
VERSE_A = [
  '2:2:E4 4:2:G4 6:4:A4 10:1:G4 11:1:E4 12:4:D4',
  '0:6:E4 8:2:C4 10:2:D4 12:2:E4 14:2:G4',
  '0:4:E4 4:2:D4 6:6:C4 14:2:A3',
  '0:2:C4 2:2:D4 4:8:E4',
  '2:2:A4 4:2:C5 6:2:A4 8:2:G4 10:4:E4 14:2:G4',
  '0:6:A4 6:1:G4 7:1:A4 8:2:G4 10:2:E4 12:4:D4',
  '0:2:E4 2:2:G4 4:2:E4 6:2:D4 8:4:C4 12:2:D4 14:2:E4',
  '0:10:D4 12:2:G4 14:2:A4',
]
VERSE_B = VERSE_A[:4] + [
  '2:2:A4 4:2:C5 6:4:D5 10:1:C5 11:1:A4 12:4:G4',
  '0:4:A4 4:2:C5 6:2:A4 8:4:G4 12:4:E4',
  '0:2:G4 2:2:E4 4:2:D4 6:2:E4 8:4:G4 12:2:A4 14:2:C5',
  '0:10:A4 12:2:G4 14:2:A4',
]
CHORUS = [
  '0:4:C5 4:2:D5 6:6:E5 12:2:D5 14:2:C5',
  '0:6:D5 6:2:C5 8:4:A4 12:4:G4',
  '0:2:A4 2:2:C5 4:4:E5 8:2:D5 10:2:C5 12:4:A4',
  '0:8:D5 8:2:C5 10:2:A4 12:2:C5 14:2:D5',
  '0:4:E5 4:2:G5 6:6:E5 12:2:D5 14:2:C5',
  '0:6:D5 6:2:E5 8:4:D5 12:2:C5 14:2:A4',
  '0:2:C5 2:2:A4 4:4:G4 8:2:A4 10:2:C5 12:4:D5',
  '0:10:C5',
]
sax, vib = [], []
for i, s in enumerate(VERSE_A): sax += at(V1 + i, P(s))
for i, s in enumerate(VERSE_B): sax += at(V2 + i, P(s))
for c in (C1, C2):
    for i, s in enumerate(CHORUS):
        sax += at(c + i, P(s)); vib += at(c + i, P(s))
for i, s in enumerate(CHORUS[4:]):
    sax += at(C3 + i, P(s)); vib += at(C3 + i, P(s))
# sax answers in the bridge, then leads back in
sax += at(BR + 3, P('8:2:E4 10:2:G4 12:4:A4'))
sax += at(BR + 7, P('8:2:A4 10:2:C5 12:2:D5 14:2:E5'))
sax += at(OUT, P('0:4:E4 4:2:G4 6:10:A4'))
sax += at(OUT + 1, P('0:16:E4'))

# ------------------------------------------------------------------ vibraphone leads the bridge
BRIDGE = [
  '0:2:G4 2:2:A4 4:6:D5 10:2:E5 12:4:D5',
  '0:6:C5 6:2:A4 8:4:G4 12:4:E4',
  '0:2:G4 2:2:C5 4:6:E5 10:2:D5 12:2:C5 14:2:D5',
  '0:8:A4',
  '0:2:D5 2:2:E5 4:6:G5 10:2:E5 12:4:D5',
  '0:6:E5 6:2:D5 8:4:C5 12:4:A4',
  '0:2:C5 2:2:D5 4:4:E5 8:4:G5 12:4:A5',
  '0:8:G5',
]
for i, s in enumerate(BRIDGE): vib += at(BR + i, P(s))
vib += at(OUT + 1, P('0:12:E5'))

# ------------------------------------------------------------------ strings
CEL = {'Am9': 'A2', 'D9sus': 'A2', 'Cmaj9': 'G2', 'G69': 'D3', 'Em11': 'G2'}
VLN = {'Am9': 'G5', 'D9sus': 'A5', 'Cmaj9': 'E5', 'G69': 'D5', 'Em11': 'D5'}
cel, vln = [], []
for b in range(0, OUT):
    ch = CHORDS[b]
    if b < V1 or b >= V2: cel += at(b, P('0:16:%s' % CEL[ch]))
    if C1 <= b < V2 or C2 <= b < OUT: vln += at(b, P('0:16:%s' % VLN[ch]))
cel += at(OUT, P('0:16:A2')); cel += at(OUT + 1, P('0:16:G2'))
vln += at(OUT, P('0:16:E5')); vln += at(OUT + 1, P('0:16:G5'))

# ------------------------------------------------------------------ harp
ARP = {'Am9': 'A3 C4 E4 G4 A4 C5 E5 G5', 'D9sus': 'D4 G4 A4 C5 D5 G5 A5 C5', 'Cmaj9': 'C4 E4 G4 D5 E5 G5 D5 C5',
       'G69': 'G3 A3 D4 E4 G4 A4 D5 E5', 'Em11': 'E4 G4 A4 D5 E5 G5 A5 D5'}
hrp = []
def arp(b, ch, start=0, n=8, step=2):
    ns = ARP[ch].split()
    return at(b, [(start + i * step, step, [M(ns[i])]) for i in range(n)])
for b in range(0, V1): hrp += arp(b, CHORDS[b])
for b in (V2 - 1, BR - 1, C3 - 1): hrp += arp(b, CHORDS[b], start=8, n=4, step=2)
for b in range(BR, C3 - 1): hrp += arp(b, CHORDS[b], start=0, n=4, step=4)
hrp += arp(OUT, 'Am9'); hrp += at(OUT + 1, P('0:1:C4 1:1:E4 2:1:G4 3:1:D5 4:1:E5 5:1:G5 6:10:C5'))

def track(ev, inst, vol, pan, oct_=0):
    return dict(text=spell(ev, TOTAL, oct_), inst=inst, oct=oct_, rate=4, vol=vol, pan=pan, on=True, mode='tone')
tracks = [
  track(rho, 'rhodes', .3, -.22),
  track(bass, 'contrabass', .65, 0, oct_=-2),
  track(drm, 'studio', .85, 0),
  track(sax, 'tenorsax', .9, .08),
  track(vib, 'vibes', .45, .3),
  track(cel, 'cello', .35, -.35, oct_=-1),
  track(vln, 'violin', .35, .4),
  track(hrp, 'harp', .45, .2),
]
piece = dict(tracks=tracks, bpm=80, bar=4, legato=70, spread=25, echo=34, vol=80)
json.dump(piece, open('/home/claude/build/afterglow.json', 'w'), indent=1)
for t in tracks: print(t['inst'], len(t['text']))
