#!/usr/bin/env python3
"""music.py: 10 s of the CD's sound at the main menu, looked for sample by sample in the disc's audio tracks. Writes logs/music.txt."""
import glob, re, sys, wave
from tr2 import *

to_menu(); frames(300)
# the ring keeps 95 s: ask for the last 10, not the oldest
end = ask('audio_wav', path=f'{W}/logs/music-cd.wav', tap=1, start=-1, count=1)['tap_total']
ask('audio_wav', path=f'{W}/logs/music-cd.wav', tap=1, start=str(end - 441000), count=441000)
got = wave.open(f'{W}/logs/music-cd.wav').readframes(441000)
# 1024 bytes of the record that are not silence
at = next((i for i in range(0, len(got) - 1024, 4096) if len(set(got[i:i + 1024])) > 64), None)
if at is None: fail('the CD was silent')
tracks = sorted(glob.glob(f'{W}/ISO/*.bin'), key=lambda p: int((re.findall(r'Track (\d+)', p) or ['1'])[-1]))
for p in tracks[1:]:
    pcm = open(p, 'rb').read(); o = pcm.find(got[at:at + 1024])
    if o >= 0: break
else: fail('the recorded sound is not found on the disc')
n = min(len(got) - at, len(pcm) - o); a, b = got[at:at + n], pcm[o:o + n]
same = sum(a[i:i + 4] == b[i:i + 4] for i in range(0, n - 3, 4)) / (n // 4)
text = f'CD music at the main menu: {p.split("/")[-1]}, {n / 176400:.1f} s compared, {100 * same:.2f} % of the samples identical to the disc\n'
open(f'{W}/logs/music.txt', 'w').write(text); print(text, end='')
if same < 0.99: fail('the sound differs from the disc')
print('ROUTE OK')
