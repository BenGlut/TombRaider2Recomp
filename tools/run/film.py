#!/usr/bin/env python3
"""film.py <folder>: film 30 seconds in Lara's Home: every guest picture (frames/f0000.png and up), the game's sound (sound.wav), inputs.txt,
take.txt. The same moves are played from the same save state twice: picture by picture, then at a stretch for the sound; both must end on the
same picture. EVERY=30: one picture in 30, a quick look at the moves. MOVES="UP:90 LEFT:20 ...": other moves.
Start: IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/film.py <folder>      (a player's build records no sound)"""
import filecmp, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *

OUT = os.path.abspath(sys.argv[1]); FRAMES = f'{OUT}/frames'; os.makedirs(FRAMES, exist_ok=True); EVERY = int(os.environ.get('EVERY', '1'))
NEED = 30 * 60
TO_HOME = '1500 CROSS 600 START 600 START 600 1200 CROSS 1200 START 600'
MOVES = os.environ.get('MOVES') or ('-:60 UP:150 CROSS:8 -:60 LEFT:30 UP:120 UP+SQUARE:40 UP:60 -:40 RIGHT:45 UP:150 CIRCLE:8 -:70 '
                                    'UP:120 LEFT:40 UP+SQUARE:40 UP:90 RIGHT:30 UP:120 SQUARE:10 -:60 LEFT:60 UP:150 TRIANGLE:8 -:90')
runs = [(('' if k == '-' else k), int(n)) for k, n in (m.split(':') for m in MOVES.split())]
left = NEED - sum(n for _, n in runs)
if left > 0: runs.append(('', left))
while sum(n for _, n in runs) > NEED:                        # the last moves are cut until the scene is NEED fields long
    k, n = runs.pop(); over = sum(x for _, x in runs) + n - NEED
    if n > over: runs.append((k, n - over))

for _ in range(240):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
else: sys.exit('FAILED: the debug server never answered')
put(1)
for s in TO_HOME.split():
    if s.isdigit(): frames(int(s))
    else: press(s)
r = call('pause')
if not r.get('ok'): sys.exit(f'FAILED: {r} (PSX_X_DEBUG_PAUSE=1 is missing)')
def step(n):
    r = call('step', frames=n, wait=True)
    if not r.get('ok'): fail(f'no step: {r}')
def state(op):
    r = call('savestate', slot=4, op=op)
    if not r.get('ok'): fail(f'state {op}: {r}')
    step(2); end = time.time() + 30
    while call('savestate_status').get('pending'):
        if time.time() > end: fail(f'state {op} never happened')
        time.sleep(0.02)
def tap(): return call('audio_wav', path=f'{W}/logs/one.wav', tap=0, start=-1, count=1)['tap_total']
def still(path):
    if not call('screenshot_hires', path=path).get('ok'): fail('no picture')
def play(pictures, last):
    """the scene from its save state -> the sound samples from its first field to its last; its last picture goes to <last>"""
    state('load'); at = 0; a = tap()
    for keys, n in runs:
        put(1, keys)
        if pictures:
            for _ in range(n):
                step(1)
                if at % EVERY == 0: still(f'{FRAMES}/f{at:04d}.png')
                at += 1
        else: step(n)
    b = tap(); put(1); time.sleep(0.2); still(last); return a, b

state('save'); state('load'); step(30); state('save')
play(True, f'{OUT}/end-1.png')
a, b = play(False, f'{OUT}/end-2.png')
same = filecmp.cmp(f'{OUT}/end-1.png', f'{OUT}/end-2.png', shallow=False)
r = call('audio_wav', path=f'{OUT}/sound.wav', tap=0, start=str(a), count=str(b - a))
if not r.get('ok'): fail(f'no sound: {r}')
with open(f'{OUT}/inputs.txt', 'w') as f:
    for keys, n in runs: f.write(f'{n} {keys or "-"}\n')
miss = call('dispatch_stats').get('miss_total')
open(f'{OUT}/take.txt', 'w').write(f'''Tomb Raider II (USA), build of this project on macOS: Lara's Home
pictures: frames/f0000.png to f{NEED - 1:04d}.png, every guest field, 60 a second, internal resolution {os.environ.get('IR', 'native')}
sound: sound.wav, 44100 Hz stereo, {b - a} samples, the same inputs played again from the same save state
how it was played: by a script, not a person
played again for the sound: {'the same last picture' if same else 'NOT the same last picture'}
unknown dispatches: {miss}
''')
if miss != 0: fail('code was called that nobody translated')
print('FILM OK' if same else 'FILM: the sound is not of the same play')
