#!/usr/bin/env python3
"""Build Starglyph Orchestra sample sprites from open sample libraries.

For every pitched instrument: fetch the source recordings, measure the real
pitch of each, and for each star note (C D E G A) inside the range pick the
nearest recording and re-pitch it offline to land exactly on the note, so the
page plays it at rate 1.  Takes are packed into one mono MP3 sprite that
starts with a marker click, the format the page already reads.

Usage: build.py [key ...]     (no keys = everything)
"""
import sys, os, re, json, hashlib, subprocess, urllib.parse
from fractions import Fraction
import numpy as np
from scipy.signal import resample_poly, butter, sosfilt
sys.path.insert(0, os.path.dirname(__file__))
import specs

SR = 44100
ROOT = '/home/claude/build'
CACHE = '/home/claude/cache'
OUT = ROOT + '/out'
os.makedirs(CACHE, exist_ok=True); os.makedirs(OUT, exist_ok=True)
VCSL_FILES = open('/home/claude/libs/vcsl_files.txt').read().splitlines()
RHODES_FILES = subprocess.run(['git', '-C', '/home/claude/libs/rhodes', 'ls-tree', '-r', '--name-only', 'HEAD'],
                              capture_output=True, text=True).stdout.splitlines()
SULTAN_DIR = '/home/claude/dl/talking/x/Talking drum/'
PENTA = {0, 2, 4, 7, 9}
NOTE = {'C': 0, 'D': 2, 'E': 4, 'F': 5, 'G': 7, 'A': 9, 'B': 11}

def nm2midi(s):
    m = re.match(r'([A-Ga-g])(#|b)?(-?\d)$', s)
    n = NOTE[m.group(1).upper()] + (1 if m.group(2) == '#' else -1 if m.group(2) == 'b' else 0)
    return n + 12 * (int(m.group(3)) + 1)

def midi2nm(m):
    return ['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'][m % 12] + str(m // 12 - 1)

# ------------------------------------------------------------------ fetching
def curl(url, dest):
    r = subprocess.run(['curl', '-sL', '--fail', '--retry', '3', '-o', dest, url], capture_output=True)
    if r.returncode or not os.path.exists(dest) or os.path.getsize(dest) < 200:
        raise RuntimeError('download failed: ' + url)

def fetch(src, path):
    """Return a local file for a (source, path) pair, downloading once."""
    if src == 'sultan':
        return SULTAN_DIR + path
    if src == 'vcsl':
        url = specs.VCSL + urllib.parse.quote(path)
    elif src == 'rhodes':
        url = specs.RHODES + urllib.parse.quote(path)
    elif src == 'fs':
        sid, user, slug = path
        key = 'fs_%d' % sid
        dest = os.path.join(CACHE, key + '.mp3')
        if not os.path.exists(dest):
            html = subprocess.run(['curl', '-sL', 'https://freesound.org/people/%s/sounds/%d/' % (user, sid)],
                                  capture_output=True, text=True).stdout
            if 'Creative Commons 0' not in html:
                raise RuntimeError('freesound %d is not CC0' % sid)
            pv = re.findall(r'https://cdn\.freesound\.org/previews/[^"]+-hq\.mp3', html)
            curl(pv[0], dest)
        return dest
    else:
        raise ValueError(src)
    ext = os.path.splitext(path)[1]
    dest = os.path.join(CACHE, hashlib.md5(url.encode()).hexdigest() + ext)
    if not os.path.exists(dest):
        curl(url, dest)
    return dest

def load(fn):
    raw = subprocess.run(['ffmpeg', '-v', 'error', '-i', fn, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'],
                         capture_output=True).stdout
    return np.frombuffer(raw, np.float32).astype(np.float64)

# ------------------------------------------------------------------ analysis
def onset(x, thr_db=-36):
    pk = np.max(np.abs(x)) + 1e-12
    env = np.abs(x) / pk
    i = int(np.argmax(env > 10 ** (thr_db / 20)))
    return max(0, i - int(.004 * SR))

def tail_trim(x, thr_db=-62):
    pk = np.max(np.abs(x)) + 1e-12
    hop = 512
    n = len(x) // hop
    if n < 2: return x
    r = np.sqrt(np.mean(x[:n * hop].reshape(n, hop) ** 2, axis=1)) / pk
    alive = np.where(r > 10 ** (thr_db / 20))[0]
    end = (alive[-1] + 2) * hop if len(alive) else len(x)
    return x[:min(len(x), end)]

def yin_f0(x, fmin, fmax, t0=.06, t1=.6, W=None):
    seg = x[int(t0 * SR):int(t1 * SR)]
    W = W or (2048 if fmin > 120 else 4096)
    if len(seg) < W * 1.5: seg = x[:int(max(t1, (W * 2) / SR) * SR)]
    taumin, taumax = int(SR / fmax), min(int(SR / fmin), W - 1)
    ests = []
    for st in range(0, max(1, len(seg) - 2 * W), W // 2):
        fr = seg[st:st + 2 * W]
        if len(fr) < 2 * W: break
        if np.sqrt(np.mean(fr ** 2)) < 1e-4: continue
        # difference function via autocorrelation
        a = fr[:W]
        d = np.array([np.sum((a - fr[t:t + W]) ** 2) for t in range(taumax + 2)])
        cm = d.copy(); cm[0] = 1
        cs = np.cumsum(d[1:])
        cm[1:] = d[1:] * np.arange(1, len(d)) / np.maximum(cs, 1e-12)
        rng = cm[taumin:taumax + 1]
        below = np.where(rng < .15)[0]
        if len(below):
            i = below[0]
            while i + 1 < len(rng) and rng[i + 1] < rng[i]: i += 1
        else:
            i = int(np.argmin(rng))
        t = taumin + i
        if 1 <= t < len(cm) - 1:
            a_, b_, c_ = cm[t - 1], cm[t], cm[t + 1]
            den = a_ - 2 * b_ + c_
            t = t + (.5 * (a_ - c_) / den if den else 0)
        ests.append(SR / t)
        if len(ests) >= 8: break
    if not ests: return None
    return float(np.median(ests))

def spec_peak(x, f_lo, f_hi):
    seg = x[int(.02 * SR):int(.7 * SR)]
    if len(seg) < 2048: seg = x[:int(.7 * SR)]
    seg = seg * np.hanning(len(seg))
    N = 1 << 18
    S = np.abs(np.fft.rfft(seg, N)); fr = np.fft.rfftfreq(N, 1 / SR)
    top = S[fr > 40].max() + 1e-12
    band = (fr >= f_lo) & (fr <= f_hi)
    if not band.any(): return None, -99
    idx = np.where(band)[0]
    i = idx[np.argmax(S[idx])]
    a, b_, c = np.log(S[i - 1] + 1e-12), np.log(S[i] + 1e-12), np.log(S[i + 1] + 1e-12)
    den = a - 2 * b_ + c
    p = .5 * (a - c) / den if den else 0
    return (i + p) * SR / N, 20 * np.log10(S[i] / top + 1e-12)

def measured_midi(x, nominal, slack=.75, octfix=False):
    """Real pitch of a recording near its nominal note (fractional midi).
    The strongest spectral peak within the slack around the nominal note is
    taken as the fundamental when it is loud enough; otherwise YIN."""
    if octfix:
        lv = {}
        for o in (-12, 0, 12):
            f = 440 * 2 ** ((nominal + o - 69) / 12)
            lv[o] = spec_peak(x, f * 2 ** (-.6 / 12), f * 2 ** (.6 / 12))[1]
        # lowest octave whose fundamental is clearly present
        for o in (-12, 0, 12):
            if lv[o] > -14: nominal += o; break
    f = 440 * 2 ** ((nominal - 69) / 12)
    pf, lev = spec_peak(x, f * 2 ** (-slack / 12), f * 2 ** (slack / 12))
    if pf and lev > -30:
        return float(69 + 12 * np.log2(pf / 440)), True
    est = yin_f0(x, f * 2 ** (-1.2 / 12), f * 2 ** (1.2 / 12))
    if not est: return float(nominal), False
    m = 69 + 12 * np.log2(est / 440)
    if abs(m - nominal) <= slack: return float(m), True
    return float(nominal), False

def repitch(x, semis):
    if abs(semis) < .004: return x
    r = 2 ** (semis / 12)
    fr = Fraction(1 / r).limit_denominator(600)
    return resample_poly(x, fr.numerator, fr.denominator)

def shape(x, cap, fade=.12):
    x = tail_trim(x)
    n = int(cap * SR)
    if len(x) > n:
        x = x[:n].copy()
        f = int(min(fade if cap < 2 else .35, cap * .3) * SR)
        x[-f:] *= np.linspace(1, 0, f) ** 2
    else:
        f = min(len(x) // 4, int(.03 * SR))
        x = x.copy(); x[-f:] *= np.linspace(1, 0, f)
    return x

AW = butter(2, [180, 7000], btype='band', fs=SR, output='sos')
def loud_metric(x):
    y = sosfilt(AW, x[:int(.5 * SR)])
    return float(np.sqrt(np.mean(y ** 2)) + 1e-9)

# ------------------------------------------------------------------ sprite
def write_sprite(name, takes, bitrate):
    """takes: list of float arrays. Returns list of (start, n) relative to marker."""
    gap = np.zeros(int(.12 * SR))
    # marker: two cycles of a 1 kHz tone at .9, loud enough to survive the
    # encoder; the page takes the first sample above .3 as time zero
    mk = .9 * np.sin(2 * np.pi * 1000 * np.arange(88) / SR)
    ref = 4410 + int(np.argmax(np.abs(mk) > .3))
    parts = [np.zeros(4410), mk, np.zeros(8820 - 88)]
    pos = 4410 + 8820
    out = []
    for t in takes:
        out.append((pos - ref, len(t)))
        parts += [t, gap]; pos += len(t) + len(gap)
    y = np.concatenate(parts).astype(np.float32)
    wav = os.path.join(OUT, name + '.f32')
    y.tofile(wav)
    mp3 = os.path.join(OUT, name + '.mp3')
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', wav,
                    '-c:a', 'libmp3lame', '-b:a', bitrate, mp3], check=True)
    os.remove(wav)
    return out

# ------------------------------------------------------------------ pitched
def list_sources(sp):
    files = VCSL_FILES if sp['src'] == 'vcsl' else RHODES_FILES
    rx = re.compile(re.escape(sp['dir']) + sp['rx'] + re.escape(sp.get('ext', '.wav')) + '$')
    got = {}
    for p in files:
        m = rx.match(p)
        if not m: continue
        gd = m.groupdict()
        dyn = 'l'
        if sp.get('dyn'):
            dyn = sp['dyn'].get(gd.get('dyn'))
            if not dyn: continue
        midi = nm2midi(gd['note']) + sp.get('oct', 0)
        k = (midi, dyn)
        if k not in got: got[k] = p           # first round robin only
    return got

def talking_sources():
    out = {}
    for fn in sorted(os.listdir(SULTAN_DIR)):
        m = re.match(r'talkingdrum_(lo|mid|hi)_(\d)\.wav$', fn)
        if m: out.setdefault(m.group(1), []).append(fn)
    return out

def build_pitched(sp):
    print('==', sp['key'])
    recs = []      # dicts: midi(float), dyn, x, file
    if sp['src'] == 'sultan':
        for reg, fns in talking_sources().items():
            for fn in fns:
                x = load(fetch('sultan', fn)); x = x[onset(x):]
                # membrane pitch: strongest stable period between 70 and 420 Hz
                f = spec_peak(x, 70, 420)[0]
                if not f: continue
                pk = np.max(np.abs(x))
                recs.append(dict(midi=69 + 12 * np.log2(f / 440), dyn=None, x=x, file=fn, pk=pk, reg=reg))
        # loudest half of each register = loud takes
        for reg in ('lo', 'mid', 'hi'):
            rr = [r for r in recs if r['reg'] == reg]
            med = np.median([r['pk'] for r in rr])
            for r in rr: r['dyn'] = 'l' if r['pk'] >= med else 's'
        ms = sorted(r['midi'] for r in recs)
        print('  talking drum strokes (midi):', ' '.join('%s:%.1f' % (r['reg'], r['midi']) for r in recs))
        lo = int(np.floor(ms[0] - 2)); hi = int(np.ceil(ms[-1] + 3))
        sp['lo'], sp['hi'] = lo, hi
    else:
        for (midi, dyn), p in sorted(list_sources(sp).items()):
            x = load(fetch(sp['src'], p)); x = x[onset(x):]
            m, ok = (float(midi), False) if sp.get('nomeasure') else measured_midi(x, midi, slack=1.0 if sp.get('measure') else .6, octfix=sp.get('octfix', False))
            recs.append(dict(midi=m, nominal=midi, measured=ok, dyn=dyn, x=x, file=p, pk=np.max(np.abs(x))))
    if not recs: raise RuntimeError('no sources for ' + sp['key'])
    dyns = sorted(set(r['dyn'] for r in recs))
    # soft/loud level relation, measured where both exist on the same note
    ratio = 1.0
    if 's' in dyns and 'l' in dyns:
        pairs = {}
        for r in recs: pairs.setdefault(round(r.get('nominal', r['midi'])), {})[r['dyn']] = loud_metric(r['x'])
        rs = [v['s'] / v['l'] for v in pairs.values() if 's' in v and 'l' in v]
        ratio = float(np.clip(np.median(rs) if rs else .6, .35, .8))
    bucket = 'S' if sp['kind'] == 'pluck' else 'L'
    takes, rows, prov = [], [], []
    for tgt in range(sp['lo'], sp['hi'] + 1):
        if tgt % 12 not in PENTA: continue
        for dyn in dyns:
            cand = [r for r in recs if r['dyn'] == dyn]
            best = min(cand, key=lambda r: abs(r['midi'] - tgt))
            shift = tgt - best['midi']
            if abs(shift) > (5 if sp['src'] == 'sultan' else 3.6): continue
            y = shape(repitch(best['x'], shift), sp['cap'])
            y = y / (np.max(np.abs(y)) + 1e-12) * .89
            g = 1.0 if dyn == 'l' else ratio
            takes.append(y)
            rows.append([tgt, bucket, dyn, 0, 0, 1.0, round(g, 3)])
            prov.append(dict(note=midi2nm(tgt), dyn=dyn, file=best['file'], shift=round(shift, 2)))
    if not takes: raise RuntimeError('no takes for ' + sp['key'])
    pos = write_sprite(sp['key'], takes, '80k')
    for r, (s, n) in zip(rows, pos): r[3], r[4] = s, n
    lm = float(np.median([loud_metric(t * r[6]) for t, r in zip(takes, rows) if r[2] == dyns[-1]]))
    meta = {'kind': sp['kind'], 'lo': min(r[0] for r in rows), 'hi': max(r[0] for r in rows), 't': rows}
    if sp.get('glide'): meta['glide'] = 1
    info = dict(key=sp['key'], n=sp['n'], f=sp['f'], kind=sp['kind'], lic=sp['lic'], desc=sp['desc'],
                range=[midi2nm(meta['lo']), midi2nm(meta['hi'])], takes=len(rows), loud=lm,
                size=os.path.getsize(os.path.join(OUT, sp['key'] + '.mp3')), prov=prov,
                src_dir=sp.get('dir', ''), tuned=[(r['file'].split('/')[-1], round(r['midi'] - r.get('nominal', r['midi']), 2)) for r in recs if r.get('measured')])
    print('  %d takes, range %s-%s, %.0f KB, soft ratio %.2f' % (len(rows), info['range'][0], info['range'][1], info['size'] / 1024, ratio))
    return meta, info

# ------------------------------------------------------------------ kits
def build_kit(kp):
    print('== kit', kp['key'])
    takes, keys, prov = [], [], []
    for axis, lst in kp['slots'].items():
        for i, (src, path) in enumerate(lst[:2]):
            x = load(fetch(src, path)); x = x[onset(x, -40):]
            x = shape(x, 2.2)
            x = x / (np.max(np.abs(x)) + 1e-12) * .89
            takes.append(x); keys.append(axis + ('b' if i else ''))
            prov.append(dict(slot=axis + ('b' if i else ''), src=src, file=path if src != 'fs' else 'freesound #%d %s (%s)' % path))
    pos = write_sprite('kit_' + kp['key'], takes, '128k')
    kit = {k: {'s': s, 'n': n} for k, (s, n) in zip(keys, pos)}
    info = dict(key=kp['key'], n=kp['n'], f=kp['f'], kind='kit', lic=kp['lic'], desc=kp['desc'], prov=prov,
                size=os.path.getsize(os.path.join(OUT, 'kit_' + kp['key'] + '.mp3')))
    print('  %d hits, %.0f KB' % (len(takes), info['size'] / 1024))
    return kit, info

if __name__ == '__main__':
    want = set(sys.argv[1:])
    res = json.load(open(OUT + '/result.json')) if os.path.exists(OUT + '/result.json') else {'inst': {}, 'kit': {}, 'info': {}}
    for sp in specs.PITCHED:
        if want and sp['key'] not in want: continue
        try:
            meta, info = build_pitched(sp)
            res['inst'][sp['key']] = meta; res['info'][sp['key']] = info
        except Exception as e:
            print('  FAILED', sp['key'], e)
    for kp in specs.KITS:
        if want and kp['key'] not in want: continue
        try:
            kit, info = build_kit(kp)
            res['kit'][kp['key']] = kit; res['info']['kit_' + kp['key']] = info
        except Exception as e:
            print('  FAILED kit', kp['key'], e)
    json.dump(res, open(OUT + '/result.json', 'w'))
