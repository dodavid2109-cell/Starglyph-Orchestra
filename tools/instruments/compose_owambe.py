#!/usr/bin/env python3
"""'Owambe', an original highlife for Starglyph Orchestra.

The piece is written as notes on a sixteenth-note grid, then spelled into
starglyph text for Tone mode: each word sounds one sixteenth, a comma holds
it one more, a dot rests one.  Only the star's five notes are used, so it
sits in C major pentatonic, which is home ground for highlife anyway.

Form (124 bpm, 4/4): intro 4 bars, verse 8, chorus 8, talking-drum break 4,
verse 8, chorus 8, ending 2.  42 bars, about 81 seconds.
"""
import json, random

# one glyph per note, the one with the fewest strokes (see canon_glyphs.py)
BY = {int(k): v for k, v in json.load(open('/home/claude/build/canon.json'))['canon'].items()}
NOTE = {'C': 0, 'D': 2, 'E': 4, 'G': 7, 'A': 9}
def M(s):                       # 'E5' -> midi
    return NOTE[s[0]] + 12 * (int(s[1:]) + 1)

BAR = 16
# chord cycle, four bars: C6 | Am7 | D(no 3rd) | G(sus2)
CHORDS = ['C', 'Am', 'D', 'G']

def spell(events, total, oct_=0, rnd=None):
    """events: list of (start, dur, [midi...]) on the sixteenth grid."""
    rnd = rnd or random.Random(7)
    ev = sorted(events, key=lambda e: e[0])
    out, t = [], 0
    for st, du, ms in ev:
        assert st >= t, ('overlap', st, t, ms)
        if st > t: out.append('.' * (st - t))
        word = ''
        for m in ms:
            p = m - 60 - 12 * oct_
            cand = [c for c in BY.get(p, []) if c not in word]
            if not cand: raise ValueError('no glyph for midi %d (p=%d)' % (m, p))
            word += cand[0]
        out.append(word + ',' * (du - 1))
        t = st + du
    assert t <= total, (t, total)
    if total > t: out.append('.' * (total - t))
    return ' '.join(out)

def at(bar, ev):                # shift a one-bar pattern to a bar
    return [(bar * BAR + s, d, ms) for s, d, ms in ev]

def P(spec):                    # 'pos:dur:E5+G5 ...'
    ev = []
    for tok in spec.split():
        s, d, ns = tok.split(':')
        ev.append((int(s), int(d), [M(n) for n in ns.split('+')]))
    return ev

# ------------------------------------------------------------------ form
INTRO, V1, C1, BRK, V2, C2, END = 0, 4, 12, 20, 24, 32, 40
TOTAL_BARS = 42
TOTAL = TOTAL_BARS * BAR
def chord(bar): return CHORDS[bar % 4]

# ------------------------------------------------------------------ guitar
# the interlocking lead-guitar figure, one per chord
GTR = {
  'C':  P('0:2:E5 2:1:C5 3:2:G4 5:1:C5 6:2:E5 8:2:G5 10:1:E5 11:2:C5 13:1:D5 14:2:E5'),
  'Am': P('0:2:E5 2:1:C5 3:2:A4 5:1:C5 6:2:E5 8:2:A5 10:1:E5 11:2:C5 13:1:D5 14:2:E5'),
  'D':  P('0:2:A5 2:1:D5 3:2:A4 5:1:C5 6:2:D5 8:2:A5 10:1:D5 11:2:C5 13:1:A4 14:2:C5'),
  'G':  P('0:2:D5 2:1:G4 3:2:A4 5:1:D5 6:2:G5 8:2:D5 10:1:A4 11:2:G4 13:1:A4 14:2:D5'),
}
gtr = []
for b in range(INTRO, END):
    gtr += at(b, GTR[chord(b)])
gtr += at(END, P('0:2:E5 2:1:C5 3:2:G4 5:1:C5 6:2:E5 8:2:G5 10:1:E5 11:2:C5 13:1:D5 14:2:E5'))
gtr += at(END + 1, P('0:8:C5+E5+G5'))

# ------------------------------------------------------------------ bass
BASS = {
  'C':  P('0:3:C2 3:1:C2 4:2:G2 6:2:A2 8:3:C3 11:1:G2 12:2:E2 14:2:G2'),
  'Am': P('0:3:A1 3:1:A1 4:2:E2 6:2:G2 8:3:A2 11:1:E2 12:2:C2 14:2:E2'),
  'D':  P('0:3:D2 3:1:D2 4:2:A2 6:2:C3 8:3:D3 11:1:A2 12:2:D2 14:2:E2'),
  'G':  P('0:3:G1 3:1:G1 4:2:D2 6:2:E2 8:3:G2 11:1:D2 12:2:A1 14:2:A1'),
}
bass = []
for b in range(INTRO + 2, END):
    bass += at(b, BASS[chord(b)])
bass += at(END, P('0:3:C2 3:1:C2 4:2:G2 6:2:A2 8:3:C3 11:1:G2 12:2:A2 14:2:G2'))
bass += at(END + 1, P('0:8:C2'))

# ------------------------------------------------------------------ rhodes chops
CH = {'C': 'E4+G4+C5', 'Am': 'E4+A4+C5', 'D': 'D4+A4+C5', 'G': 'D4+G4+A4'}
rho = []
for b in list(range(V1, BRK)) + list(range(V2, END)):
    c = CH[chord(b)]
    pat = '2:1:%s 6:1:%s 10:1:%s 14:1:%s' % (c, c, c, c)
    if b in range(C1, BRK) or b in range(C2, END):
        pat = '2:1:%s 5:1:%s 6:1:%s 10:1:%s 13:1:%s 14:1:%s' % (c, c, c, c, c, c)
    rho += at(b, P(pat))
rho += at(END + 1, P('0:8:E4+G4+C5'))

# ------------------------------------------------------------------ tenor sax verse melody
VERSE = [
  '2:2:G4 4:2:A4 6:4:C5 10:2:A4 12:2:G4 14:2:E4',
  '0:6:G4 8:2:E4 10:2:D4 12:4:E4',
  '2:2:A4 4:2:C5 6:4:D5 10:2:C5 12:2:A4 14:2:C5',
  '0:4:A4 4:2:G4 6:2:E4 8:6:D4',
  '2:2:G4 4:2:A4 6:4:C5 10:2:D5 12:4:E5',
  '0:2:D5 2:2:C5 4:4:A4 8:2:C5 10:2:A4 12:4:G4',
  '0:2:A4 2:2:G4 4:2:E4 6:2:D4 8:2:E4 10:2:G4 12:4:A4',
  '0:8:G4 10:2:E4 12:2:D4 14:2:C4',
]
sax = []
for v in (V1, V2):
    for i, s in enumerate(VERSE):
        sax += at(v + i, P(s))

# ------------------------------------------------------------------ chorus horns
RIFF = [
  '0:1:E5 2:1:E5 3:1:D5 4:2:C5 6:2:A4 8:1:C5 10:1:C5 11:1:D5 12:4:E5',
  '0:2:G5 3:2:E5 6:2:D5 8:4:C5 12:2:D5 14:2:E5',
  '0:1:D5 2:1:D5 3:1:C5 4:2:A4 6:2:G4 8:1:A4 10:1:A4 11:1:C5 12:4:D5',
  '0:2:E5 3:2:D5 6:2:C5 8:2:A4 10:2:G4 12:4:A4',
  '0:1:E5 2:1:E5 3:1:D5 4:2:C5 6:2:A4 8:1:C5 10:1:C5 11:1:D5 12:4:E5',
  '0:2:G5 3:2:E5 6:2:D5 8:4:C5 12:2:D5 14:2:E5',
  '0:1:D5 2:1:D5 3:1:C5 4:2:A4 6:2:G4 8:1:A4 10:1:A4 11:1:C5 12:4:D5',
  '0:2:G5 2:2:E5 4:2:D5 6:6:C5',
]
PENT = [M(n + str(o)) for o in range(2, 7) for n in 'CDEGA']
def under(m, k=2):              # the pentatonic note k steps below
    return PENT[PENT.index(m) - k]
tpt, sax_h = [], []
for c in (C1, C2):
    for i, s in enumerate(RIFF):
        ev = at(c + i, P(s))
        tpt += ev
        sax_h += [(st, du, [under(ms[0])]) for st, du, ms in ev]
tpt += at(END, P('0:1:E5 2:1:E5 3:1:D5 4:2:C5 6:2:A4 8:1:C5 10:1:C5 11:1:D5 12:4:E5'))
tpt += at(END + 1, P('0:8:G5'))
sax += sax_h
sax += at(END, P('0:1:C5 2:1:C5 3:1:A4 4:2:G4 6:2:E4 8:1:G4 10:1:G4 11:1:A4 12:4:C5'))
sax += at(END + 1, P('0:8:E5'))

# ------------------------------------------------------------------ talking drum
# a call at the end of the intro, answers in the gaps of the verses, and a
# four-bar solo in the break; notes close together slide into each other
td = []
td += at(3, P('8:1:C3 9:1:D3 10:2:E3 12:1:G3 13:1:A3 14:2:C4'))
ANS = {3: '10:1:G3 11:1:A3 12:2:C4 14:2:A3', 7: '12:1:E3 13:1:G3 14:2:A3'}
for v in (V1, V2):
    for i, s in ANS.items():
        td += at(v + i, P(s))
SOLO = [
  '0:2:C4 2:1:A3 3:1:G3 4:2:A3 6:2:C4 8:3:G3 11:1:E3 12:2:G3 14:2:A3',
  '0:1:C4 1:1:C4 2:2:A3 4:1:G3 5:1:E3 6:2:D3 8:2:E3 10:1:G3 11:1:A3 12:4:G3',
  '0:2:E3 2:1:G3 3:1:A3 4:2:C4 6:1:A3 7:1:C4 8:2:D4 10:2:C4 12:1:A3 13:1:G3 14:2:E3',
  '0:1:D3 1:1:E3 2:1:G3 3:1:E3 4:2:D3 6:2:C3 8:1:C4 9:1:C4 10:1:C4 12:1:A3 13:1:G3 14:2:C4',
]
for i, s in enumerate(SOLO):
    td += at(BRK + i, P(s))
td += at(END + 1, P('0:4:C3'))

# ------------------------------------------------------------------ bell, shekere and shaker
# kit glyphs: 0 deg low agogo (C), 36 shekere (D), 72 shaker (E),
# 108 high agogo (G), 144 claves (A); octave 0 glyphs keep the drums at pitch
BELL = P('0:1:C4 2:1:D4 3:1:G4 4:1:E4 6:1:G4+D4 8:1:C4 10:1:G4+D4 12:1:G4+E4 14:1:D4')
BELL_LITE = P('0:1:G4 3:1:G4 6:1:G4 8:1:C4 10:1:G4 12:1:G4')
bell = []
for b in range(INTRO, END):
    bell += at(b, BELL_LITE if b < 2 else BELL)
bell += at(END, BELL)
bell += at(END + 1, P('0:1:C4+G4+A4'))

# ------------------------------------------------------------------ congas and bongos
# 0 tumba (C), 36 conga (D), 72 high bongo (E), 108 quinto (G), 144 low bongo (A)
CONGA = P('0:1:C4 3:1:G4 4:1:E4 6:1:D4 8:1:C4 11:1:G4 12:1:E4 14:1:D4 15:1:A4')
CONGA_FILL = P('0:1:C4 2:1:D4 3:1:D4 4:1:E4 6:1:G4 7:1:G4 8:1:C4 10:1:E4 11:1:E4 12:1:G4 13:1:G4 14:1:A4 15:1:A4')
cga = []
for b in range(INTRO + 2, END):
    cga += at(b, CONGA_FILL if (b + 1) % 8 == 4 and b > INTRO + 3 else CONGA)
cga += at(END, CONGA_FILL)
cga += at(END + 1, P('0:1:C4+D4'))

# ------------------------------------------------------------------ piece
def track(text, inst, vol, pan, oct_=0, on=True):
    return dict(text=text, inst=inst, oct=oct_, rate=4, vol=vol, pan=pan, on=on, mode='tone')

tracks = [
  track(spell(gtr, TOTAL), 'guitar', .72, -.3),
  track(spell(sax, TOTAL), 'tenorsax', .78, .18),
  track(spell(tpt, TOTAL), 'trumpet', .75, -.12),
  track(spell(rho, TOTAL), 'rhodes', .22, .32),
  track(spell(bass, TOTAL, oct_=-2), 'contrabass', .7, 0, oct_=-2),
  track(spell(td, TOTAL), 'talkingdrum', .8, .12),
  track(spell(bell, TOTAL), 'k_shekere', .5, .38),
  track(spell(cga, TOTAL), 'k_congas', .62, -.22),
]
piece = dict(tracks=tracks, bpm=124, bar=4, legato=50, spread=25, echo=16, vol=80)
json.dump(piece, open('/home/claude/build/owambe.json', 'w'), indent=1)
for t in tracks:
    print(t['inst'], len(t['text']), t['text'][:90])
