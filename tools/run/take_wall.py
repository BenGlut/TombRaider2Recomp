#!/usr/bin/env python3
"""take_wall.py <folder>: the sound and two stills of the site's film from The Great Wall. From a New Game, Lara is put by a memory write (a shortcut of
the test, not a player's walk) on a square whose trigger starts one of the level's music pieces; sound.wav: 30 s of the level's own sound from there.
The first piece that the drive plays for more than 20 of the 30 s is kept. Run like take.py."""
import os, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tr2 import *
from level import Level

T = os.path.abspath(sys.argv[1]); LARA, SOUND, SLOT = 0x8019CF64, 1800, 2; os.makedirs(f'{T}/stills', exist_ok=True)
L = Level('DATA/WALL.PSX'); squares = {}
for n, (x, z, nz, nx, yb, yt, sectors, end) in enumerate(L.rooms):
    for k, s in enumerate(sectors):
        for a, p in (L.triggers(s[0]) if s[0] else ()):
            if a == 8: squares.setdefault(p, []).append((x + k // nz * 1024 + 512, s[3] * 256, z + k % nz * 1024 + 512, n))
def large(path): say('still', path, ask('screenshot_hires', path=path).get('ok'))
def life(): return struct.unpack('<h', ram(LARA - 18, 2))[0]
def poke(address, data):
    for i, v in enumerate(data): ask('write_ram', addr=hex(address + i), val=hex(v))
def tap(): return ask('audio_wav', path=f'{T}/one.wav', tap=0, start=-1, count=1)['tap_total']
def audible(): return {t['name']: t['audible'] for t in call('audio_stats')['taps']}
to_level(); call('dithering', mode=0); ask('hd_textures', replacements=1); frames(30)
if life() != 1000: fail('Lara is not where the test reads her')
large(f'{T}/stills/great-wall-start.png'); state('save', SLOT); call('continue')
kept = None
for track in (56, 53, 42, 57):
    if track not in squares: continue
    x, y, z, room = squares[track][0]; state('load', SLOT); call('continue'); frames(30)
    a0 = audible(); s0 = tap()
    for _ in range(4): poke(LARA, struct.pack('<iii', x, y, z)); poke(LARA - 28, struct.pack('<h', room))
    for keys, n in (('', 300), ('LEFT', 40), ('', 200), ('UP', 40), ('', 200), ('RIGHT', 60), ('', 960)): put(1, keys); frames(n)
    put(1); n = tap() - s0; a1 = audible(); heard = {k: round((a1[k] - a0[k]) / 44100, 1) for k in a1}
    say(f'music square of track {track} in room {room}: {n / 44100:.1f} s, audible by tap {heard}, life {life()}')
    if heard.get('cd_in', 0) > 20 and life() > 0:
        ask('audio_wav', path=f'{T}/sound.wav', tap=0, start=str(s0), count=str(n)); kept = track; break
os.remove(f'{T}/one.wav')
if not kept: fail('no music square gave music')
open(f'{T}/take.txt', 'a').write(f'sound.wav: 30 s of The Great Wall, 44100 Hz stereo, with the level\'s music of its trigger {kept}; Lara was put on that square by a memory write\n'
                                 f'sound-home.wav: 30 s of Lara\'s Home, the same kind of walk as in the take\n')
print('WALL OK')
