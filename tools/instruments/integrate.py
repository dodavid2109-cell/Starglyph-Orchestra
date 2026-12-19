#!/usr/bin/env python3
"""Patch the Starglyph Orchestra page and service worker with the new voices:
sprite maps, loudness trims, the instrument table regrouped by family, the
talking drum glide, kit alternates, credits and the offline list."""
import json, re, os, shutil, hashlib, glob, sys
sys.path.insert(0, '/home/claude/build')
import specs

SITE = '/home/claude/starglyph-orchestra'
OUT = '/home/claude/build/out'
res = json.load(open(OUT + '/result.json'))
newL = json.load(open(OUT + '/loud.json'))
p = SITE + '/index.html'
s = open(p).read()

def sub1(old, new):
    global s
    if s.count(old) != 1: raise SystemExit('anchor not unique/missing: ' + old[:80])
    s = s.replace(old, new)

# ------------------------------------------------ sprite maps
m = re.search(r'var SMP = (\{.*?\});\n', s)
SMP = json.loads(m.group(1))
SMP['inst'].update(res['inst'])
SMP['kit'].update(res['kit'])
s = s[:m.start(1)] + json.dumps(SMP, separators=(',', ':')) + s[m.end(1):]

m = re.search(r'var LOUD = (\{.*?\});', s)
LOUD = json.loads(m.group(1)); LOUD.update(newL)
s = s[:m.start(1)] + json.dumps(LOUD) + s[m.end(1):]

# ------------------------------------------------ instrument table
KIT_GAIN = {'dundun': .55, 'djembe': .75, 'udu': 1.1, 'shekere': 1.05, 'congas': .85, 'cajon': 1.2, 'darbuka': .95}
KIT_NAME = {'dundun': 'Dundun strokes'}
FAM_OLD = {'violin': 'Bowed strings', 'viola': 'Bowed strings', 'cello': 'Bowed strings', 'contrabass': 'Bowed strings',
           'pizz': 'Plucked strings', 'guitar': 'Plucked strings', 'banjo': 'Plucked strings', 'mandolin': 'Plucked strings',
           'studio': 'Drums & percussion', 'orch': 'Drums & percussion', 'hand': 'Drums & percussion'}

m = re.search(r'var RECORDED = \{\n(.*?)\n\};', s, re.S)
lines = m.group(1).split('\n')
out = []
for ln in lines:
    k = re.match(r'\s*(\w+)\s*:', ln).group(1)
    if k in FAM_OLD:
        ln = re.sub(r"f:'[^']*'", "f:'%s'" % FAM_OLD[k], ln)
    out.append(ln.rstrip(',') + ',')
for sp in specs.PITCHED:
    if sp['key'] not in res['inst']: continue
    out.append("  %-12s{ n:'%s', f:'%s', gain:1 }," % (sp['key'] + ':', sp['n'], sp['f']))
for kp in specs.KITS:
    if kp['key'] not in res['kit']: continue
    out.append("  %-12s{ n:'%s', f:'%s', gain:%s, kit:'%s' }," % (
        'k_' + kp['key'] + ':', KIT_NAME.get(kp['key'], kp['n']), kp['f'], KIT_GAIN[kp['key']], kp['key']))
out[-1] = out[-1].rstrip(',')
s = s[:m.start(1)] + '\n'.join(out) + s[m.end(1):]

ORDER = [
  # bowed strings
  'violin', 'viola', 'cello', 'contrabass',
  # plucked strings
  'pizz', 'harp', 'guitar', 'banjo', 'mandolin', 'dantranh',
  # keys
  'piano', 'upright', 'rhodes', 'harpsi', 'pipeorgan',
  # woodwinds
  'flute', 'recorder', 'ocarina', 'oboe', 'coranglais', 'clarinet', 'bassclar', 'bassoon', 'contrabsn',
  'sax', 'tenorsax', 'harmonica',
  # brass
  'horn', 'trumpet', 'trombone', 'tuba',
  # mallets and bells
  'marimba', 'vibes', 'xylo', 'glock', 'tubular', 'handchimes',
  # African
  'talkingdrum', 'k_dundun', 'balafon', 'kalimba', 'mbira', 'nyunga', 'k_djembe', 'k_udu', 'k_shekere',
  # drums and percussion
  'studio', 'orch', 'hand', 'k_congas', 'k_cajon', 'k_darbuka',
  # synth
  'epiano', 'organ', 'pad', 'lead', 'glass', 'subbass', 'kit', 'electro']
m = re.search(r"\nINST_ORDER = \[.*?\];", s, re.S)
rows, cur = [], []
for k in ORDER:
    cur.append("'%s'" % k)
    if len(cur) == 8: rows.append(','.join(cur)); cur = []
if cur: rows.append(','.join(cur))
s = s[:m.start()] + '\nINST_ORDER = [' + ',\n  '.join(rows) + '];' + s[m.end():]

# synth family label: keep the five synth voices under one heading
sub1("var SYNTH_KEEP = { epiano:'Electric piano', organ:'Organ',",
     "var SYNTH_KEEP = { epiano:'Synth e-piano', organ:'Synth organ',")

# library: families are distinct now, so no 'Recorded' prefix
sub1("var d = INSTR[k], f = (d.rec ? 'Recorded ' : '') + d.f;", "var d = INSTR[k], f = d.f;")

# ------------------------------------------------ talking drum glide
old = """      src.playbackRate.value = sg.rate;
      var g = ac.createGain();"""
new = """      src.playbackRate.value = sg.rate;
      /* a talking drum player squeezes the drum's cords as the stroke
         rings, so the pitch slides on toward the next note             */
      if (meta.glide && i < last && si === segs.length - 1){
        var gnt = seq[i + 1].when + jit, gap = ms[i + 1] - ms[i];
        if (gap && Math.abs(gap) <= 7 && gnt - sg.at < 1.2){
          var gs = Math.max(sg.at + .05, gnt - .16), ge = Math.min(gnt, end);
          if (ge > gs + .02){
            src.playbackRate.setValueAtTime(sg.rate, gs);
            src.playbackRate.linearRampToValueAtTime(sg.rate * Math.pow(2, gap / 12), ge);
          }
        }
      }
      var g = ac.createGain();"""
sub1(old, new)

# ------------------------------------------------ kit alternates
old = """  if (!slot) return;
  var src = ac.createBufferSource(); src.buffer = buf;"""
new = """  else if (kit[axis + 'b']){
    /* two recordings of the same stroke, taken in turn, so repeated hits
       never sound like one sample fired twice                          */
    var fk = def.kit + axis; kitFlip[fk] = !kitFlip[fk];
    if (kitFlip[fk]) slot = kit[axis + 'b'];
  }
  if (!slot) return;
  var src = ac.createBufferSource(); src.buffer = buf;"""
sub1(old, new)
sub1("var snareFlip = false;\n", "var snareFlip = false, kitFlip = {};\n")

# ------------------------------------------------ credits and offline size
total = sum(os.path.getsize(f) for f in glob.glob(SITE + '/smp/*.mp3'))
total += sum(os.path.getsize(f) for f in glob.glob(OUT + '/*.mp3'))
mb = round(total / 1e6)
s = re.sub(r'Keep all sounds offline \(\d+ MB\)', 'Keep all sounds offline (%d MB)' % mb, s)
old = re.search(r'    <p>Everything marked REC is a real player.*?</p>', s, re.S).group(0)
new = """    <p>Everything marked REC is a real player. Each note plays a whole recording, picked for its
    length and loudness, and every instrument stays in its own range. Sounds marked SYN are
    synthesised in the browser.</p>
    <p>The orchestra's strings, winds and brass were recorded by the Philharmonia Orchestra. The
    pianos, harpsichord, organ, harp, dan tranh, recorder, ocarina, tenor sax, harmonica, mallets,
    bells, balafon, kalimba, mbira, nyunga nyunga and most hand drums come from the Versilian
    Community Sample Library (CC0). The Rhodes is jRhodes3d by Jeff Learman (CC0). The talking
    drum is a Nigerian dundun recorded by Sultan Sound. The djembe, udu and shekere are CC0
    recordings shared on Freesound by domingus, iyankc, Sassaby and jonopodmore.</p>"""
s = s.replace(old, new)
open(p, 'w').write(s)

# ------------------------------------------------ sprites and service worker
for f in glob.glob(OUT + '/*.mp3'):
    shutil.copy(f, SITE + '/smp/' + os.path.basename(f))
sw = open(SITE + '/sw.js').read()
names = sorted(os.path.basename(f) for f in glob.glob(SITE + '/smp/*.mp3'))
sw = re.sub(r'const ALL_SOUNDS = \[.*?\];', 'const ALL_SOUNDS = ' + json.dumps(names) + ';', sw)
ver = hashlib.md5(s.encode()).hexdigest()[:10]
sw = re.sub(r"const VERSION = '[^']*';", "const VERSION = '%s';" % ver, sw)
sw = sw.replace("SOUNDS = 'sgo-sounds-v1'", "SOUNDS = 'sgo-sounds-v1'")
open(SITE + '/sw.js', 'w').write(sw)
print('ok', len(names), 'sprites,', mb, 'MB total, sw', ver)
