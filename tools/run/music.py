#!/usr/bin/env python3
"""music.py: the main menu's CD track: 10 s of the CD's sound as the drive gives it, compared with the same place of the disc's audio track.
Prints the likeness (1 = the same samples) and the level (1 = the disc's own), and writes logs/music.txt."""
import array, math, os, re, struct, sys, wave
from tr2 import *

to_menu(); frames(300)
a = lba(); r = ask('audio_wav', path=f'{W}/logs/music-cd.wav', tap=1, start=-1, count=441000); b = lba()
w = wave.open(f'{W}/logs/music-cd.wav'); n = w.getnframes(); got = array.array('h', w.readframes(n))[0::2]
# the disc: one file per track, in order
cue = [f for f in os.listdir(f'{W}/ISO') if f.endswith('.cue')][0]
files = re.findall(r'FILE\s+"([^"]+)"', open(f'{W}/ISO/{cue}', encoding='utf-8', errors='replace').read())
start = 0; tracks = []
for name in files:
    size = os.path.getsize(f'{W}/ISO/{name}') // 2352; tracks.append((start, start + size, name)); start += size
track = [t for t in tracks if t[0] <= b - 1 < t[1]][0]
pcm = array.array('h', open(f'{W}/ISO/{track[2]}', 'rb').read())[0::2]
# a loud window of the record, looked for near the drive's place
W0 = 4096
best = max(range(0, len(got) - W0, W0), key=lambda i: sum(abs(x) for x in got[i:i + W0:8]))
x = got[best:best + W0]; here = (b - track[0]) * 588 - (n - best)
def like(off, step):
    y = pcm[off:off + W0]
    if len(y) < W0: return -1, 0
    sxy = sum(x[i] * y[i] for i in range(0, W0, step)); sxx = sum(x[i] * x[i] for i in range(0, W0, step)); syy = sum(y[i] * y[i] for i in range(0, W0, step))
    return (sxy / math.sqrt(sxx * syy), math.sqrt(sxx / syy)) if sxx and syy else (-1, 0)
def search(lo, hi, stride, step): return max(range(max(0, lo), max(1, hi), stride), key=lambda o: like(o, step)[0])
o = search(here - 3 * 44100, here + 3 * 44100, 1, 64); o = search(o - 64, o + 64, 1, 1)
c, level = like(o, 1)
text = f'CD music at the main menu: {track[2]}, sector {b}, likeness {c:.4f}, level {level:.3f} of the disc\n'
open(f'{W}/logs/music.txt', 'w').write(text); print(text, end='')
if c < 0.99: fail('the recorded sound is not found on the disc')
print('ROUTE OK')
