#!/usr/bin/env python3
"""soak.py <minutes>: from power-on a New Game into The Great Wall, then walking and turning for <minutes> at normal speed, without help.
Only real play counts (rule C98). Every half minute: Lara's life and place in memory; the half minute is played when she is alive and she walked.
Dead, or three half minutes without walking: the state saved at the start of the level is loaded, and that time is not counted.
Every minute: VBlanks a second, sound gaps, what the sound device took, unknown code, code run by the interpreter, memory; a picture every
2 minutes and at each death (logs/shots). Lara walks with R1 held (she cannot fall from an edge) and stays near the start of the level.
The last figure line: "played X of Y minutes, N deaths, sound heard Z s". Fails on a stop, a slow minute, a sound gap, unknown code or silence."""
import os, random, struct, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tr2 import *

MINUTES = float(sys.argv[1]) if len(sys.argv) > 1 else 20; random.seed(1997)
LARA = 0x8019CF64   # her position (x, y, z) in The Great Wall after a New Game (route_end.py finds it by what moves when she walks)
def lara():
    """her object number (0 = Lara), her life (1000 = full, 0 or less = dead) and her place"""
    d = ram(LARA - 40, 52)
    return struct.unpack_from('<h', d, 0)[0], struct.unpack_from('<h', d, 22)[0], struct.unpack_from('<iii', d, 40)

to_level(); shot('level')
obj, hp, place = lara()
if obj != 0 or hp != 1000: fail(f'Lara is not where the test reads her: object {obj}, life {hp}, place {place}')
state('save')
PORT = os.environ.get('TR2_PORT') or '4477'
GAME = subprocess.check_output(['lsof', '-t', f'-iTCP:{PORT}', '-sTCP:LISTEN'], text=True).split()[0]
def memory(): return int(subprocess.check_output(['ps', '-o', 'rss=', '-p', GAME], text=True)) // 1024
def sound():
    a = call('audio_stats'); taps = {x['name']: x for x in a['taps']}; h = taps['host']; s = taps['spu_out']; o = a.get('out', {})
    return o.get('underruns', 0), h['frames'] / h['rate'], s['audible'] / s['rate'], o       # spu_out: what the game makes; 'host' is silent at volume 0
# Short steps forth and back and turns, to stay near where the level starts: further on, an animal kills her (seen after about 15 minutes).
MOVES = [('UP+R1', 30, 3), ('DOWN+R1', 30, 3), ('LEFT', 30, 4), ('RIGHT', 30, 4), ('L2', 20, 1), ('R2', 20, 1), ('', 120, 2)]
start = t = time.time(); f = frame(); g0, h0, a0, out = sound(); gaps, heard_dev, audible = g0, h0, a0; rows = []; bad = []; peak = 0
mark, mark_audible, walked = start, a0, 0; played = heard = 0.0; deaths = stills = loads = 0; old = place
print('audio at the start:', out, flush=True)
def count(ok):
    """close a piece of the run: counted only when it was play"""
    global played, heard, mark, mark_audible, walked
    now, a = time.time(), sound()[2]
    if ok: played += now - mark; heard += a - mark_audible
    mark, mark_audible, walked = now, a, 0
def alive(obj, hp): return obj == 0 and hp > 0
def walk_from(p): return abs(p[0] - old[0]) + abs(p[2] - old[2])
def reload(why):
    global loads, old
    shot(why); state('load'); frames(30); loads += 1; old = lara()[2]; count(False)
    print(f'{(time.time() - start) / 60:.1f} min: {why}, state loaded', flush=True)
while time.time() - start < MINUTES * 60:
    if MINUTES < 5 and not loads and time.time() - start > 30: count(False); reload('test-load')     # a short run proves that the state loads
    keys, long, _ = random.choices(MOVES, [m[2] for m in MOVES])[0]
    put(1, keys); frames(int(long * random.uniform(.6, 1.6))); put(1); frames(8)
    obj, hp, place = lara()
    if not alive(obj, hp):                      # dead, or the level is gone
        deaths += 1; count(False); reload(f'death-{deaths}')
    else:
        walked = max(walked, walk_from(place))
        if time.time() - mark >= 30:
            moved = walked > 64; count(moved); old = place
            stills = 0 if moved else stills + 1
            if stills >= 3: stills = 0; reload(f'still-{loads + 1}')
    if time.time() - t < 60: continue
    now, f2 = time.time(), frame(); g, h, a, _ = sound(); d = call('dispatch_stats'); mb = memory(); peak = max(peak, mb)
    rate = (f2 - f) / (now - t); rows.append(rate)
    print(f'minute {len(rows):2d}  {rate:5.2f} VBlanks a second  gaps {g - gaps}  device took {h - heard_dev:5.1f} s of {now - t:5.1f}  audible {a - audible:5.1f} s  '
          f'unknown {d["miss_total"]}  interpreted {call("dirty_ram_stats").get("insns_run")}  {mb} MB  played {played / 60:.1f} min  deaths {deaths}', flush=True)
    if rate < 58: bad.append(f'{rate:.1f} VBlanks a second in minute {len(rows)}')
    if g != gaps: bad.append(f'{g - gaps} sound gaps in minute {len(rows)}')
    if a - audible <= 0: bad.append(f'silence in minute {len(rows)}')
    if d['miss_total']: bad.append('unknown code')
    if len(rows) % 2 == 0: shot(f'soak-{len(rows):02d}')
    t, f, gaps, heard_dev, audible = now, f2, g, h, a
obj, hp, place = lara(); count(alive(obj, hp) and max(walked, walk_from(place)) > 64)
g, h, a, out = sound(); ran = time.time() - start; shot('end')
print(f'{ran / 60:.1f} minutes, {min(rows):.2f} to {max(rows):.2f} VBlanks a second, sound gaps {g - g0}, device took {h - h0:.0f} s of sound in {ran:.0f} s '
      f'({(h - h0) / ran:.3f}), unknown {call("dispatch_stats")["miss_total"]}, at most {peak} MB, {loads} states loaded')
hd = call('hd_textures'); print('HD pictures drawn', hd.get('applied_draws', 0), 'of', hd.get('draw_queries', 0), 'asked')
print(f'played {played / 60:.1f} of {ran / 60:.1f} minutes, {deaths} deaths, sound heard {heard:.0f} s')
if (h - h0) < 0.97 * ran: bad.append('the sound device did not take the sound: the gap count says nothing')
if played < 0.8 * ran: bad.append('less than 80 % of the run was play')
if bad: fail('; '.join(bad[:8]))
print('SOAK OK')
