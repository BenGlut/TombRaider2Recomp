#!/usr/bin/env python3
"""take.py <folder>: the take of the site's film (rule C24). In Lara's Home: a save state made with HD on, then from it the same 15 s of play twice
by the same inputs: hd/ (HD textures, no dithering) and original/ (pack off, the console's dithering), one picture for two VBlanks, 16:9 (the middle
of the 4:3 picture, nothing stretched), the first 2 s after the load left out. stills/ in HD: the menu's ring, the loading screen, the inventory's
ring and the Home. sound-home.wav: 30 s of the Home. Lara's place is read in memory. take_wall.py adds the Great Wall's music (sound.wav).
Run on a program with the debug tools: IR=4x PSX_X_DEBUG_PAUSE=1 tools/run/run.sh <build> tools/run/take.py <folder>."""
import math, os, shutil, struct, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tr2 import *
from level import Level

T = os.path.abspath(sys.argv[1]); PICTURES, AFTER_LOAD, SOUND, SLOT, BASE = 450, 120, 1800, 1, 0x80000000
for d in ('hd', 'original', 'stills'): os.makedirs(f'{T}/{d}', exist_ok=True)

def picture_169(path):
    """the game's picture at the internal resolution (1456 x 960: a television shows it 4:3); take.sh cuts it to 16:9, 1280 x 720"""
    return bool(call('screenshot_hires', path=path).get('ok'))
def still(name): say('still', name, 'taken' if picture_169(f'{T}/stills/{name}.png') else 'not readable')
def drawn(): return call('hd_textures').get('applied_draws', 0)

def step(n):
    while n > 0:
        k = min(n, 200); r = call('step', frames=k, wait=True); n -= k
        if not r.get('ok'): fail(f'step: {r}')
def savestate(op):
    """always 30 VBlanks after the request, so that both passes stand at the same place"""
    was = call('savestate_status').get('generation'); put(1)
    ask('savestate', op=op, slot=SLOT); step(30); s = call('savestate_status')
    if s.get('generation') == was or s.get('pending') or not s.get('last_ok'): fail(f'state {op} not done: {s}')

def find_lara():
    """the address of her position: the item with object 0 and full life that moves when she walks"""
    a = ram(BASE, 0x200000); put(1, 'UP'); frames(40); put(1); frames(90); b = ram(BASE, 0x200000)
    for o in range(0x10040, 0x200000 - 16, 4):
        if a[o:o + 12] == b[o:o + 12] or struct.unpack_from('<h', b, o - 40)[0] or struct.unpack_from('<h', b, o - 18)[0] != 1000: continue
        x, y, z = struct.unpack_from('<iii', a, o); u, v, w = struct.unpack_from('<iii', b, o)
        if 1024 < x < 131072 and 1024 < z < 131072 and -30000 < y < 30000 and 40 <= abs(u - x) + abs(w - z) <= 4000 and abs(v - y) <= 600:
            say(f'Lara at {BASE + o:#x}: {(x, y, z)} -> {(u, v, w)}'); return BASE + o
    fail('nothing in memory moved as Lara does')
def pos(): return struct.unpack('<iii', ram(LARA, 12))
def life(): return struct.unpack('<h', ram(LARA - 18, 2))[0]

def walker():
    """one input for two VBlanks, for ever: she runs, turns when a wall stops her, turns a little now and then, jumps once in a while"""
    k, turning, way, halted, old = 0, 0, 'RIGHT', 0, None
    while True:
        k += 1; x, _, z = pos(); moved = math.hypot(x - old[0], z - old[1]) if old else 99; old = (x, z)
        if turning: turning -= 1; yield way; continue
        halted = halted + 1 if moved < 12 else 0
        if halted >= 8: turning, halted, way = 14, 0, ('LEFT' if (k // 150) % 2 else 'RIGHT'); continue
        if 100 < k % 150 <= 112: yield 'UP+' + ('LEFT' if way == 'RIGHT' else 'RIGHT')
        elif k % 190 > 178: yield 'UP+SQUARE'
        else: yield 'UP'

def tap(): return ask('audio_wav', path=f'{T}/one.wav', tap=0, start=-1, count=1)['tap_total']
def audible(): return {t['name']: t['audible'] for t in call('audio_stats')['taps']}
def record(name, play):
    a0, s0 = audible(), tap(); play(); n = tap() - s0; a1 = audible()
    ask('audio_wav', path=f'{T}/{name}', tap=0, start=str(s0), count=str(n)); os.remove(f'{T}/one.wav')
    heard = {k: round((a1[k] - a0[k]) / 44100, 1) for k in a1}; say(name, f'{n / 44100:.1f} s, audible seconds by tap {heard}'); return heard

# the menu's ring, then the Home: the loading screen is looked at on the way
to_menu(); still('ring-title')
go('CROSS 200 CROSS')
frames(270); still('loading'); frames(90)
frames(1500)
LARA = find_lara(); frames(300)
if life() != 1000: fail('Lara is not where the test reads her')
press('SELECT', after=200); still('ring-inventory'); press('SELECT', after=200)
if not call('pause').get('ok'): fail('no pause: PSX_X_DEBUG_PAUSE=1 is missing')
call('dithering', mode=0); savestate('save')
# the HD pass plays straight on from the save: a state load drops the HD pictures until the next level load. The other pass loads the state.
step(AFTER_LOAD); before = drawn(); step(2 * 15); done = []; w = walker()
if drawn() == before: fail('no HD picture is drawn: the take would be worth nothing')
while len(done) < PICTURES:
    keys = next(w); put(1, keys); step(2)
    if not picture_169(f'{T}/hd/f{len(done):04d}.png'): fail('no picture')
    done.append((keys, pos()))
    if life() <= 0: fail('Lara died during the take')
put(1); hd_draws = drawn() - before; say('take, hd:', len(done), 'pictures, HD draws', hd_draws, 'end', pos(), 'life', life())
savestate('load'); ask('hd_textures', replacements=0); ask('dithering', mode=1); step(AFTER_LOAD); before = drawn(); step(2 * 15); apart = 0
for k, (keys, p) in enumerate(done):
    put(1, keys); step(2)
    if not picture_169(f'{T}/original/f{k:04d}.png'): fail('no picture')
    apart += pos() != p
put(1); off_draws = drawn() - before
say('take, original:', len(done), 'pictures, HD draws', off_draws, 'places that differ from the HD pass:', apart)
if apart or not hd_draws or off_draws: fail('the two passes are not the same play with and without the pack')
open(f'{T}/inputs.txt', 'w').write(''.join(f'2 {k}\n' for k, _ in done))
for n in (30, 160, 300, 420): shutil.copy(f'{T}/hd/f{n:04d}.png', f'{T}/stills/home-{n:04d}.png')

# the Home's own sound
savestate('load'); step(AFTER_LOAD)
def walk_home():
    w = walker()
    for _ in range(SOUND // 2): put(1, next(w)); step(2)
    put(1)
home = record('sound-home.wav', walk_home)

m = call('dispatch_stats').get('miss_total')
open(f'{T}/take.txt', 'w').write(f'''Tomb Raider II (USA, SLUS-00437), Lara's Home, version {open(f"{W}/VERSION").read().strip()}: built from its source on macOS with the debug tools; take of rule C24
pictures: hd/ and original/ f0000.png to f{PICTURES - 1:04d}.png, 29.97 a second (one for two VBlanks), internal resolution 4x, the middle 16:9 of the 4:3 picture
hd: HD textures on ({hd_draws} draws replaced), dithering off; original: pack off, the console's dithering; same save state, same inputs (inputs.txt), same places
played by a script, not a person; unknown dispatches {m}
''')
if m != 0: fail('code was called that nobody translated')
print('TAKE OK')
