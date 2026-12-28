#!/usr/bin/env python3
"""film.py <wall|home> <folder>: one take, one picture every second VBlank (30 a second, the pace the game draws), its sound (sound.wav) and
take.txt, in <folder>: frames/f0000.png and up. The take is played picture by picture, then again from the same save state at a stretch for the
sound. EVERY=30: one picture in 30, a quick look at the moves. TAKE="UP:90 -:30 ...": other moves.
Start: IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh build-measure tools/run/film.py wall <folder>      (a player's build records no sound)"""
import os, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tr2 import *

SCENE, D = sys.argv[1], os.path.abspath(sys.argv[2]); EVERY = int(os.environ.get('EVERY', '1'))
# (buttons held, VBlanks). R1+UP walks and stops at an edge; UP runs.
TAKES = dict(
    wall='-:60 UP:90 LEFT:30 UP:120 RIGHT:40 UP:120 UP+SQUARE:40 UP:60 -:30 LEFT:50 UP:150 RIGHT:30 UP:120 CIRCLE:10 -:60 UP:150 LEFT:40 '
         'UP:120 UP+SQUARE:40 UP:90 RIGHT:60 UP:120 TRIANGLE:8 -:90 CROSS:60 -:40 UP:120 -:60',
    home='-:60 UP:150 CROSS:8 -:60 LEFT:30 UP:120 UP+SQUARE:40 UP:60 -:40 RIGHT:45 UP:150 CIRCLE:8 -:70 UP:120 LEFT:40 UP+SQUARE:40 UP:90 '
         'RIGHT:30 UP:120 SQUARE:10 -:60 LEFT:60 UP:150 TRIANGLE:8 -:90')
TAKE = [(('' if k == '-' else k), int(n)) for k, n in (m.split(':') for m in (os.environ.get('TAKE') or TAKES[SCENE]).split())]
shutil.rmtree(D, ignore_errors=True); os.makedirs(f'{D}/frames')

to_level() if SCENE == 'wall' else to_home()
r = call('pause')
if not r.get('ok'): fail(f'no pause (PSX_X_DEBUG_PAUSE=1 is missing): {r}')
def tap(): return ask('audio_wav', path=f'{W}/logs/one.wav', tap=0, start=-1, count=1)['tap_total']
state('save'); state('load'); ask('step', frames=30, wait=True); state('save'); state('load'); pictures = 0
for keys, n in TAKE:
    put(1, keys)
    for _ in range(n // 2):
        ask('step', frames=2, wait=True)
        if pictures % EVERY == 0: ask('screenshot_hires', path=f'{D}/frames/f{pictures:04d}.png')
        pictures += 1
    say(f'picture {pictures}: held {keys or "nothing"}')
state('load'); first = tap()
for keys, n in TAKE: put(1, keys); ask('step', frames=n // 2 * 2, wait=True)
last = tap(); ask('audio_wav', path=f'{D}/sound.wav', tap=0, start=str(first), count=str(last - first)); put(1)
# the same take a third time at the resolution of the console, for the picture that compares the two
if EVERY == 1 and not os.environ.get('NOCONSOLE'):
    os.makedirs(f'{D}/console'); r = ask('video_set', internal_resolution=1)
    if r.get('applied_internal_resolution') != 1 or r.get('restart_pending'): fail(f'the resolution did not change while running: {r}')
    state('load'); again = 0
    for keys, n in TAKE:
        put(1, keys)
        for _ in range(n // 2): ask('step', frames=2, wait=True); ask('screenshot_file', path=f'{D}/console/f{again:04d}.png'); again += 1
    put(1)
miss = call('dispatch_stats').get('miss_total')
open(f'{D}/take.txt', 'w').write(f'''Tomb Raider II (USA, SLUS-00437), {dict(wall="The Great Wall", home="Lara's Home")[SCENE]}
pictures: {pictures}, one every second VBlank, 30 a second
internal resolution: {os.environ.get('IR', 'native')} (frames/); the same take at the console's resolution in console/
sound: 44100 Hz stereo, {last - first} samples ({(last - first) / 44100:.2f} s), the same buttons played again from the same save state
played by a script, not a person, buttons only
unknown dispatches: {miss}
''')
print(open(f'{D}/take.txt').read())
if miss != 0: fail('code was called that nobody translated')
print('ROUTE OK')
