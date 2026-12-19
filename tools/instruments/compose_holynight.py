#!/usr/bin/env python3
"""'O Holy Night', an orchestral arrangement for Starglyph Orchestra.

Adolphe Adam's Cantique de Noël ("Minuit, chrétiens", 1847) is in the public
domain.  The melody and the harmony are read from the Mutopia Project edition
(voice and piano, after the Léon Grus edition), which is already in C.

Five notes only.  The tune leans on F and B (and one F sharp).  Each such
note becomes the nearer star note that keeps the line moving the way it
moved: up stays up, down stays down; when both neighbours cannot be kept,
the closer note wins.  A run of the same note is treated as one note.  The
chords follow the same rule: F becomes Dm9, G7 becomes G13sus, B7 becomes
G13sus, Em becomes Em11, Dm becomes Dm9, C7 becomes C6.

The edition writes the lilting 12/8 of the tune as dotted pairs in 4/4; here
the pairs are played as triplets (long two-thirds, short one-third), the way
it is sung.  Grid: 12 steps per beat (Tone mode at speed 12), 54 bpm.

  bar 1        harp alone, as in the score
  verse 14     cello sings the tune; harp, violas, double bass; flute joins
               on "a thrill of hope"
  refrain 12   violins take the tune, horns hold the harmony, bells on
               "O night divine"
  refrain 12   everything: violins and flute in octaves, horn on the tune,
               bells at each phrase
  close 1      the last chord held
"""
import json, sys, mido
sys.path.insert(0, '/home/claude/build')

BY = {int(k): v for k, v in json.load(open('/home/claude/build/canon.json'))['canon'].items()}
NOTE = {'C': 0, 'D': 2, 'E': 4, 'G': 7, 'A': 9}
def M(s): return NOTE[s[0]] + 12 * (int(s[1:]) + 1)
PENT = {0, 2, 4, 7, 9}
U = 48

def spell(events, total, oct_=0):
    ev = sorted(events, key=lambda e: e[0])
    out, t = [], 0
    for st, du, ms in ev:
        assert st >= t, ('overlap', st, t, ms)
        assert du >= 1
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

# ------------------------------------------------------------------ the tune, from the edition
mid = mido.MidiFile('/home/claude/dl/holy/mc.mid'); tpb = mid.ticks_per_beat
now, on, raw = 0, {}, []
for msg in mid.tracks[2]:
    now += msg.time
    if msg.type == 'note_on' and msg.velocity > 0: on.setdefault(msg.note, []).append(now)
    elif msg.type in ('note_off', 'note_on') and on.get(msg.note):
        s = on[msg.note].pop(0); raw.append((s / tpb, (now - s) / tpb, msg.note))
raw.sort()
# grace notes off the sixteenth grid are left out
raw = [r for r in raw if abs(r[0] * 4 - round(r[0] * 4)) < .02]

def lilt(beats):
    """dotted pairs as triplets: .75 of a beat -> 2/3, .25 -> 1/3"""
    b = int(beats + 1e-6); f = round((beats - b) * 4) / 4
    return b * 12 + {0: 0, .25: 4, .5: 6, .75: 8}[f]

def pentify(seq):
    """seq: list of midi notes. Returns star notes, keeping each step's direction."""
    groups = []
    for n in seq:
        if groups and groups[-1][0] == n: groups[-1][1] += 1
        else: groups.append([n, 1])
    out = []
    for gi, (n, cnt) in enumerate(groups):
        if n % 12 in PENT:
            out += [n] * cnt; continue
        lo = n - 1
        while lo % 12 not in PENT: lo -= 1
        hi = n + 1
        while hi % 12 not in PENT: hi += 1
        prev = out[-1] if out else None
        nxt = groups[gi + 1][0] if gi + 1 < len(groups) else None
        def score(c):
            sc = 0
            if prev is not None:
                d0 = (n > prev) - (n < prev); d1 = (c > prev) - (c < prev); sc += d0 == d1
            if nxt is not None:
                d0 = (nxt > n) - (nxt < n); d1 = (nxt > c) - (nxt < c); sc += d0 == d1
            return (sc, -abs(c - n))
        pick = max((lo, hi), key=score)
        out += [pick] * cnt
    return out

tune_notes = pentify([n for _, _, n in raw])
TUNE = []                                   # (bar, start step in bar, dur steps, midi)
for (s, d, n), m in zip(raw, tune_notes):
    a, z = lilt(s), lilt(s + d)
    bar = a // U
    TUNE.append((bar + 1, a - bar * U, max(1, z - a), m))
changes = sum(1 for (_, _, n), m in zip(raw, tune_notes) if n != m)

def tune_bars(b0, b1, shift=0, dest_bar0=None, oct_up=0):
    """events for score bars b0..b1 placed so that score bar b0 lands on dest_bar0"""
    out = []
    for bar, st, du, m in TUNE:
        if b0 <= bar <= b1:
            out.append(((dest_bar0 + bar - b0) * U + st, du, [m + 12 * oct_up]))
    return out

# ------------------------------------------------------------------ harmony, two chords a bar
H = {1: ('C', 'C/E'), 2: ('C', 'C/E'), 3: ('C', 'Dm9'), 4: ('C', 'C'), 5: ('C/G', 'G13'), 6: ('C', 'C/E'),
     7: ('C', 'C/E'), 8: ('C', 'Dm9'), 9: ('C', 'C6'), 10: ('Em11', 'G13'), 11: ('Em11', 'Em11'),
     12: ('G13', 'G13'), 13: ('C', 'C/G'), 14: ('G13', 'G13'), 15: ('C', 'Am9'), 16: ('Am9', 'Am9/E'),
     17: ('Em11', 'D9sus'), 18: ('Dm9', 'Dm9/A'), 19: ('Am9', 'Am9/E'), 20: ('C/G', 'G13'), 21: ('C/E', 'Dm9'),
     22: ('C/G', 'G13'), 23: ('C', 'C/G'), 24: ('G13', 'G13'), 25: ('C/E', 'Dm9'), 26: ('C/G', 'G13'), 27: ('C', 'C')}
BASS = {'C': 'C2', 'C/E': 'E2', 'C/G': 'G1', 'Dm9': 'D2', 'Dm9/A': 'A1', 'G13': 'G1', 'C6': 'C2', 'Em11': 'E2',
        'Am9': 'A1', 'Am9/E': 'E2', 'D9sus': 'D2'}
def base(c): return c.split('/')[0]
VIOLA = {'C': 'E3+G3+C4', 'Dm9': 'D3+A3+C4', 'G13': 'D3+G3+C4', 'C6': 'E3+A3+C4', 'Em11': 'E3+G3+D4',
         'Am9': 'E3+A3+C4', 'D9sus': 'D3+G3+C4'}
HARP = {'C': ['C3', 'G3', 'C4', 'E4', 'G4', 'E4'], 'Dm9': ['D3', 'A3', 'C4', 'E4', 'A4', 'E4'],
        'G13': ['G2', 'D3', 'G3', 'C4', 'D4', 'A3'], 'C6': ['C3', 'G3', 'A3', 'E4', 'G4', 'E4'],
        'Em11': ['E3', 'G3', 'D4', 'E4', 'A4', 'E4'], 'Am9': ['A2', 'E3', 'A3', 'C4', 'E4', 'C4'],
        'D9sus': ['D3', 'A3', 'C4', 'D4', 'G4', 'D4']}
HORN = {'C': 'E3+G3', 'Dm9': 'D3+A3', 'G13': 'D3+G3', 'C6': 'E3+A3', 'Em11': 'E3+G3', 'Am9': 'E3+A3', 'D9sus': 'D3+A3'}
CELLO = {'C': 'G3', 'Dm9': 'A3', 'G13': 'D4', 'C6': 'A3', 'Em11': 'G3', 'Am9': 'E3', 'D9sus': 'A3'}

# ------------------------------------------------------------------ plan: score bar -> piece bar
PLAN = [(b, b - 1, 'verse' if b < 16 else 'ref1') for b in range(1, 28)] + [(b, b + 11, 'ref2') for b in range(16, 28)]
NB = 40
TOTAL = NB * U

hrp, cel, vln, vla, cb, flt, hrn, bel = [], [], [], [], [], [], [], []
for sb, pb, sec in PLAN:
    h1, h2 = H[sb]
    halves = [(0, h1), (24, h2)]
    o = pb * U
    for st, c in halves:
        bc = base(c)
        # harp: six triplet eighths every half bar (the edition's piano figure)
        notes = HARP[bc]
        hrp += [(o + st + 4 * i, 4, [M(n)]) for i, n in enumerate(notes)]
        # double bass
        if not (pb == 0):
            cb += [(o + st, 24, [M(BASS[c])])]
        # violas hold the chord
        vla += [(o + st, 24, [M(n) for n in VIOLA[bc].split('+')])]
        # horns hold the inner harmony in the refrains
        if sec in ('ref1', 'ref2'):
            hrn_line = HORN[bc] if sec == 'ref1' else None
            if hrn_line: hrn += [(o + st, 24, [M(n) for n in hrn_line.split('+')])]
        # in the refrains the violas take a lower voice too, so the cellos are free
        if sec in ('ref1', 'ref2'):
            vla[-1] = (vla[-1][0], vla[-1][1], vla[-1][2] + [M(CELLO[bc]) - 12])

# ---- the tune
cel += tune_bars(1, 15, dest_bar0=0)                            # verse on cello
flt += tune_bars(12, 15, dest_bar0=11, oct_up=1)                # flute joins: "a thrill of hope"
vln += tune_bars(16, 27, dest_bar0=15)                          # refrain 1 on violins
vln += tune_bars(16, 27, dest_bar0=27)                          # refrain 2 violins
flt += tune_bars(16, 27, dest_bar0=27, oct_up=1)                # flute an octave above
hrn += tune_bars(16, 27, dest_bar0=27, oct_up=-1)               # horn on the tune, an octave below


# ---- bells: on "O night divine" and at the end
for b in (19, 24, 31, 36):
    bel += [(b * U, 24, [M('C5')])]
for b in (27, 33):
    bel += [(b * U, 24, [M('G4')])]
bel += [(38 * U, 24, [M('E5')]), (39 * U, 36, [M('C5')])]

# ---- close: everyone on C
END = (NB - 1) * U
for lst, chord in ((vla, 'E3+G3+C4'), (cb, 'C2'), (cel, 'C3'), (hrn, 'C3+G3')):
    lst[:] = [e for e in lst if e[0] < END]
    lst.append((END, 36, [M(n) for n in chord.split('+')]))
hrp[:] = [e for e in hrp if e[0] < END] + [(END + 4 * i, 4 if i < 5 else 16, [M(n)]) for i, n in enumerate(['C2', 'G2', 'C3', 'E3', 'G3', 'C4'])]
vln = [e for e in vln if e[0] < END] + [(END, 36, [M('E4'), M('C5')])]
flt = [e for e in flt if e[0] < END] + [(END, 36, [M('G5')])]

def fix(ev):
    """trim any note that runs into the next one on the same line"""
    ev = sorted(ev, key=lambda e: e[0]); out = []
    for i, (s, d, ms) in enumerate(ev):
        if out and out[-1][0] == s:
            out[-1] = (s, max(out[-1][1], d), sorted(set(out[-1][2] + ms))); continue
        out.append((s, d, ms))
    for i in range(len(out) - 1):
        s, d, ms = out[i]
        if s + d > out[i + 1][0]: out[i] = (s, out[i + 1][0] - s, ms)
    return [e for e in out if e[1] >= 1]

def track(ev, inst, vol, pan, oct_=0):
    return dict(text=spell(fix(ev), TOTAL, oct_), inst=inst, oct=oct_, rate=12, vol=vol, pan=pan, on=True, mode='tone')
tracks = [
  track(vln, 'violin', .95, .25),
  track(cel, 'cello', .9, -.2),
  track(flt, 'flute', .5, .35, oct_=1),
  track(hrn, 'horn', .3, -.35, oct_=-1),
  track(vla, 'viola', .26, -.05, oct_=-1),
  track(hrp, 'harp', .32, .15, oct_=-1),
  track(cb, 'contrabass', .4, 0, oct_=-2),
  track(bel, 'tubular', .8, .4),
]
piece = dict(tracks=tracks, bpm=54, bar=4, legato=80, spread=25, echo=42, vol=80)
json.dump(piece, open('/home/claude/build/holynight.json', 'w'), indent=1)
NM = ['C', 'C#', 'D', 'Eb', 'E', 'F', 'F#', 'G', 'Ab', 'A', 'Bb', 'B']
print('notes changed to star notes:', changes, 'of', len(raw))
for (s, d, n), m in zip(raw, tune_notes):
    if n != m: print('  bar %d beat %.2f  %s%d -> %s%d' % (int(s // 4) + 1, s % 4 + 1, NM[n % 12], n // 12 - 1, NM[m % 12], m // 12 - 1))
for t in tracks: print(t['inst'], len(t['text']))
