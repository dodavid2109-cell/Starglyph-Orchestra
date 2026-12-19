#!/usr/bin/env python3
"""Give every note one glyph across the starter books.

In Tone mode each of the 15 notes can be written with three or four glyphs.
This rewrites the Tone-mode channels of every starter book so each note is
always written with the same glyph: the one with the fewest strokes (ties go
to lowercase, then alphabetical).  Path-mode channels are left alone, since
there every glyph plays its own path.  A chord that doubles a note takes the
next glyph for the second copy, and those places are reported.

The books as they were before are kept in STARTER_OLD, so shelves whose
starter books were never edited move to the new spelling on their next visit.
"""
import json, re, sys

SITE = '/home/claude/starglyph-orchestra/index.html'
C = json.load(open('/home/claude/build/canon.json'))
PITCH = {c: v['p'] for c, v in C['map'].items()}
ORDER = {int(k): v for k, v in C['canon'].items()}
CANON = {p: v[0] for p, v in ORDER.items()}

s = open(SITE).read()
i = s.index('var STARTERS = [') + len('var STARTERS = ')
j = s.index('\n];', i) + 2
STARTERS = json.loads(s[i:j])
before = json.loads(json.dumps(STARTERS))

doubles = []
def respell(text, title, ch):
    out, word = [], ''
    def flush():
        nonlocal word
        used = []
        for c in word:
            p = PITCH[c]
            pick = next(g for g in ORDER[p] if g not in used)
            if pick != CANON[p]: doubles.append((title, ch, word))
            used.append(pick)
        out.append(''.join(used)); word = ''
    for c in text:
        if c.isalpha() and c.isascii(): word += c
        else:
            if word: flush()
            out.append(c)
    if word: flush()
    return ''.join(out)

changed = {}
for st in STARTERS:
    n = 0
    for k, t in enumerate(st['piece']['tracks']):
        if t.get('mode') != 'tone' or not t.get('text'): continue
        nt = respell(t['text'], st['title'], k + 1)
        if nt != t['text']: n += 1
        t['text'] = nt
    changed[st['title']] = n

# write STARTERS back
s = s[:i] + json.dumps(STARTERS, indent=1) + s[j:]

# keep the previous spelling as an old version of each book
m = re.search(r'var STARTER_OLD = \{.*?\};\n', s)
PREV = {b['title']: [b['piece']] for b in before if changed[b['title']]}
add = ('/* the starter books as they were spelled before every note got one glyph */\n'
       'var STARTER_PREV = ' + json.dumps(PREV) + ';\n'
       'Object.keys(STARTER_PREV).forEach(function(k){ (STARTER_OLD[k] = STARTER_OLD[k] || []).push.apply(STARTER_OLD[k], STARTER_PREV[k]); });\n')
s = s[:m.end()] + add + s[m.end():]

# unchanged starter books on any older shelf move to the current spelling
old = "      if (ver < 3) books.forEach(function(b){"
assert s.count(old) == 1
s = s.replace(old, "      if (ver < 9) books.forEach(function(b){")
assert s.count("localStorage.setItem('sg-starters', '8')") == 1
s = s.replace("localStorage.setItem('sg-starters', '8')", "localStorage.setItem('sg-starters', '9')")
open(SITE, 'w').write(s)

json.dump({'before': before, 'after': STARTERS}, open('/home/claude/build/canon_result.json', 'w'))
print('canonical glyphs:', ' '.join('%d:%s' % (p, CANON[p]) for p in sorted(CANON)))
print('channels rewritten per book:', changed)
print('doubled notes in chords:', sorted(set(doubles)) or 'none')
