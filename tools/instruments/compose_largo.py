#!/usr/bin/env python3
"""'Going Home', our take on the Largo from Dvořák's Symphony No. 9 (1893).

The theme is read note for note from the Mutopia Project edition of the
symphony (from the 1894 Simrock score; the music is in the public domain),
cor anglais part, bars 7 to 18, and moved from D-flat down to C.  It is
almost entirely the star's five notes already.  The one outside note, the
leading tone (B in C), falls three times, each time as a step down from C
on its way to G; it becomes A, which keeps the line falling.

Our take, at 60 bpm:
  intro 4    a pentatonic brass chorale, where Dvořák opens with his brass chords
  theme 12   cor anglais over muted strings, the cellos holding an open fifth
             as Dvořák's do
  again 12   the same theme on harmonica, over Rhodes, mbira, sub bass and a
             slow swung kit
  home 4     the last phrase back on cor anglais and strings
  close 2    the chorale chord, and the mbira climbing out
"""
import json, sys
sys.path.insert(0, '/home/claude/build')
from midinotes import notes

BY = {int(k): v for k, v in json.load(open('/home/claude/build/canon.json'))['canon'].items()}
NOTE = {'C': 0, 'D': 2, 'E': 4, 'G': 7, 'A': 9}
def M(s): return NOTE[s[0]] + 12 * (int(s[1:]) + 1)
U = 48
PENT = {0, 2, 4, 7, 9}

def spell(events, total, oct_=0):
    ev = sorted(events, key=lambda e: e[0])
    out, t = [], 0
    for st, du, ms in ev:
        assert st >= t, ('overlap', st, t, ms)
        assert du >= 1
        if st > t: out.append('.' * (st - t))
        word = ''
        for m in sorted(set(ms)):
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
def sw(t16, swing):
    return 6 * (t16 // 2) + ((4 if swing else 3) if t16 % 2 else 0)
def at(bar, ev, swing=False):
    out = []
    for s, d, ms in ev:
        a = bar * U + sw(s, swing); b = bar * U + sw(s + d, swing)
        out.append((a, max(1, b - a), ms))
    return out

# ------------------------------------------------------------------ the theme, from the score
src = notes('/home/claude/dl/abc/mids/Mvt2_Largo.mid', 'oboe')
THEME = [[] for _ in range(12)]          # 12 bars, events on a sixteenth grid
for s, d, n in src:
    bar = int(s // 4) + 1
    if 7 <= bar <= 18:
        m = n - 1                        # D-flat major -> C major
        if m % 12 not in PENT:
            assert m % 12 == 11, m       # only the leading tone falls outside
            m -= 2                       # B -> A, still a step down from C
        THEME[bar - 7].append((round((s % 4) * 4), round(d * 4), [m]))
theme_notes = [[n for _, _, ms in b for n in ms] for b in THEME]

# ------------------------------------------------------------------ harmony (two chords a bar)
H = [('C', 'C'), ('G13', 'G13'), ('C', 'Am'), ('G13', 'C'),
     ('Am', 'Am'), ('Am', 'Em11'), ('Am', 'Am'), ('Dm9', 'Am'),
     ('C', 'C'), ('G13', 'G13'), ('C', 'Am'), ('G13', 'C')]
STR = {'C': 'G4+C5', 'G13': 'A4+D5', 'Am': 'A4+C5', 'Em11': 'G4+D5', 'Dm9': 'A4+C5'}
VIO_LOW = {'C': 'E4', 'G13': 'D4', 'Am': 'E4', 'Em11': 'E4', 'Dm9': 'D4'}
ROOT = {'C': 'C2', 'G13': 'G2', 'Am': 'A2', 'Em11': 'E2', 'Dm9': 'D2'}
RHO = {'C': 'E3+G3+D4', 'G13': 'A3+C4+D4+E4', 'Am': 'G3+C4+E4', 'Em11': 'D4+G4+A4', 'Dm9': 'A3+C4+E4'}
ARP = {'C': ['C4', 'G4', 'D5', 'E5'], 'G13': ['G3', 'D4', 'A4', 'C5'], 'Am': ['A3', 'E4', 'G4', 'C5'],
       'Em11': ['E4', 'A4', 'D5', 'G5'], 'Dm9': ['D4', 'A4', 'C5', 'E5']}

INTRO, A, B, HOME, CLOSE = 0, 4, 16, 28, 32
NB = 34
TOTAL = NB * U

ca, hrm, vln, cel, hrn, rho, mbi, drm = [], [], [], [], [], [], [], []

# ------------------------------------------------------------------ intro: the chorale
CHORALE = ['C3+E3+G3+C4', 'E3+G3+A3+D4', 'A2+E3+G3+C4', 'G2+D3+A3+C4']
for i, c in enumerate(CHORALE):
    hrn += at(INTRO + i, P('0:16:%s' % c))
cel += at(INTRO, P('0:16:C2+G2')) + at(INTRO + 1, P('0:16:E2+A2')) + at(INTRO + 2, P('0:16:A2')) + at(INTRO + 3, P('0:16:G2+D3'))

# ------------------------------------------------------------------ theme on cor anglais, strings beneath
def strings(bar0, bars):
    for k in bars:
        b = bar0 + k
        h1, h2 = H[k]
        if h1 == h2:
            vln_ev = '0:16:%s+%s' % (VIO_LOW[h1], STR[h1])
        else:
            vln_ev = '0:8:%s+%s 8:8:%s+%s' % (VIO_LOW[h1], STR[h1], VIO_LOW[h2], STR[h2])
        vln.extend(at(b, P(vln_ev)))
        # an open fifth on C under the first two bars of each phrase, as in the score
        if k % 4 in (0, 1) and k < 4 or k in (8, 9):
            cel.extend(at(b, P('0:16:C2+G2')))
        elif h1 == h2:
            cel.extend(at(b, P('0:16:%s' % ROOT[h1])))
        else:
            cel.extend(at(b, P('0:8:%s 8:8:%s' % (ROOT[h1], ROOT[h2]))))
for k in range(12):
    ca += at(A + k, THEME[k])
strings(A, range(12))

# ------------------------------------------------------------------ again: harmonica over a slow swung groove
for k in range(12):
    b = B + k
    hrm += at(b, THEME[k], swing=True)
    h1, h2 = H[k]
    if h1 == h2: rho += at(b, P('0:6:%s 6:2:%s 10:6:%s' % (RHO[h1], RHO[h1], RHO[h1])), swing=True)
    else: rho += at(b, P('0:6:%s 6:2:%s 8:8:%s' % (RHO[h1], RHO[h1], RHO[h2])), swing=True)
    a1, a2 = ARP[h1], ARP[h2]
    seq = [a1[0], a1[2], a1[1], a1[3], a2[0], a2[2], a2[1], a2[3]]
    mbi += at(b, [(2 * i, 2, [M(n)]) for i, n in enumerate(seq)], swing=True)
    cel += at(b, P('0:6:%s 6:2:%s 8:8:%s' % (ROOT[h1], ROOT[h1], ROOT[h2])), swing=True)
    # kit: kick 0 deg (C4), snare 36 (D4), hat 72 (E4); half-time, swung
    hits = {0: ['C4'], 7: ['C4'], 10: ['C4'], 4: ['D4'], 12: ['D4']}
    for p in range(0, 16, 2): hits.setdefault(p, []).append('E4')
    if k == 0: hits[0].append('A4')
    if k == 11: hits = {0: ['C4', 'E4'], 4: ['D4'], 8: ['E4'], 12: ['G5'], 13: ['G4'], 14: ['G3'], 15: ['G3']}
    drm += at(b, [(p, 1, [M(n) for n in ns]) for p, ns in sorted(hits.items())], swing=True)

# ------------------------------------------------------------------ home: the last phrase on cor anglais
for j, k in enumerate(range(8, 12)):
    ca += at(HOME + j, THEME[k])
strings(HOME - 8, range(8, 12))
for j, k in enumerate(range(8, 12)):
    a1 = ARP[H[k][0]]
    mbi += at(HOME + j, [(0, 4, [M(a1[0])]), (4, 4, [M(a1[2])]), (8, 4, [M(a1[1])]), (12, 4, [M(a1[3])])])

# ------------------------------------------------------------------ close
hrn += at(CLOSE, P('0:16:C3+E3+G3+D4')) + at(CLOSE + 1, P('0:12:C3+G3+E4'))
cel += at(CLOSE, P('0:16:C2+G2')) + at(CLOSE + 1, P('0:12:C2'))
vln += at(CLOSE, P('0:16:E4+G4+C5')) + at(CLOSE + 1, P('0:12:G4+C5+E5'))
mbi += at(CLOSE, P('0:2:C4 2:2:G4 4:2:D5 6:2:E5 8:2:G5 10:6:A5'))
mbi += at(CLOSE + 1, P('0:12:C5'))

def track(ev, inst, vol, pan, oct_=0, on=True):
    return dict(text=spell(ev, TOTAL, oct_), inst=inst, oct=oct_, rate=12, vol=vol, pan=pan, on=on, mode='tone')
tracks = [
  track(ca, 'coranglais', .85, .05),
  track(hrm, 'harmonica', .85, .1),
  track(vln, 'violin', .32, .3),
  track(cel, 'cello', .42, -.25, oct_=-1),
  track(hrn, 'horn', .32, -.1, oct_=-1),
  track(rho, 'rhodes', .26, -.3),
  track(mbi, 'mbira', .36, .35),
  track(drm, 'studio', .6, 0),
]
piece = dict(tracks=tracks, bpm=60, bar=4, legato=78, spread=25, echo=36, vol=80)
json.dump(piece, open('/home/claude/build/goinghome.json', 'w'), indent=1)
print('theme bars, as notes in C:')
NM = ['C', 'Db', 'D', 'Eb', 'E', 'F', 'Gb', 'G', 'Ab', 'A', 'Bb', 'B']
for k, b in enumerate(THEME): print(' ', k + 1, ' '.join('%s%d/%d' % (NM[m[0] % 12], m[0] // 12 - 1, d) for s, d, m in b))
for t in tracks: print(t['inst'], len(t['text']))
