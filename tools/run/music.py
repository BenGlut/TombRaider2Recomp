#!/usr/bin/env python3
"""music.py [record.wav]: the CD's sound at the main menu against the disc's audio tracks. Without a file, the last 10 s are recorded from the
running game (logs/music-cd.wav) first; with one, only the comparison. The game sets its own CD volume, so the record is the disc's track
times a factor: what is measured is that factor and the share of samples that are the disc's times it. Writes logs/music.txt."""
import array, glob, math, os, sys, wave
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
STEP = 882                                                                        # 20 ms

def compare(path):
    got = array.array('h', wave.open(path).readframes(441000))
    env = lambda pcm: [sum(map(abs, pcm[2 * i:2 * (i + STEP):8])) for i in range(0, len(pcm) // 2 - STEP, STEP)]
    e = env(got)
    at = next((i for i in range(0, len(e) - 150, 50) if sum(e[i:i + 150]) > 150 * 100000), 0); w = e[at:at + 150]     # 3 s with sound
    mean = sum(w) / len(w); c = [v - mean for v in w]; size = math.sqrt(sum(v * v for v in c)) or 1
    best = (0, None, 0)
    for track in sorted(glob.glob(f'{ROOT}/ISO/*.bin'))[1:]:
        pcm = array.array('h'); pcm.frombytes(open(track, 'rb').read()); t = env(pcm)
        for o in range(len(t) - len(w)):
            u = t[o:o + len(w)]; m = sum(u) / len(u); s = sum(v * v for v in u) - len(u) * m * m
            if s > 0:
                k = sum(a * b for a, b in zip(c, u)) / (size * math.sqrt(s))
                if k > best[0]: best = (k, track, o)
        if best[0] > 0.999: break
    if best[0] < 0.9: sys.exit('FAILED: the recorded sound is not found on the disc')
    _, track, o = best
    pcm = array.array('h'); pcm.frombytes(open(track, 'rb').read())
    a = at * STEP; x = got[2 * a:2 * a + 8000:2]; xx = math.sqrt(sum(v * v for v in x)) or 1
    def like(j):
        y = pcm[2 * j:2 * j + 8000:2]
        if len(y) < len(x): return -1
        return sum(p * q for p, q in zip(x, y)) / (xx * (math.sqrt(sum(v * v for v in y)) or 1))
    j = max(range(max(0, o * STEP - 1500), o * STEP + 1500), key=like)
    off = j - a; first = max(0, -off); n = min(len(got) // 2, len(pcm) // 2 - off) - first
    p = got[2 * first:2 * (first + n)]; q = pcm[2 * (first + off):2 * (first + off + n)]
    r = sorted(p[i] / q[i] for i in range(0, len(p), 97) if abs(q[i]) > 3000); f = r[len(r) // 2]                 # the game's CD volume
    same = sum(abs(i - max(-32768, min(32767, j * f))) <= 2 for i, j in zip(p, q))                              # loud peaks stop at full scale
    k = same / len(p); name = os.path.basename(track).split('(')[-1].split(')')[0]
    text = f'CD music at the main menu: disc {name}, {len(p) // 2 / 44100:.1f} s compared, {100 * k:.2f} % of the samples are the disc\'s times {f:.4f} (the game\'s CD volume)\n'
    os.makedirs(f'{ROOT}/logs', exist_ok=True); open(f'{ROOT}/logs/music.txt', 'w').write(text); print(text, end='')
    if k < 0.99: sys.exit('FAILED: the sound differs from the disc')

if len(sys.argv) > 1: compare(sys.argv[1])
else:
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from tr2 import *
    to_menu(); frames(300)
    end = ask('audio_wav', path=f'{W}/logs/music-cd.wav', tap=1, start=-1, count=1)['tap_total']      # the ring keeps 95 s
    ask('audio_wav', path=f'{W}/logs/music-cd.wav', tap=1, start=str(end - 441000), count=441000)
    compare(f'{W}/logs/music-cd.wav'); print('ROUTE OK')
