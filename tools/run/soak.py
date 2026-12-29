#!/usr/bin/env python3
"""soak.py <minutes>: from power-on a New Game into The Great Wall, then walking and turning for <minutes> at normal speed, without help.
Every minute: VBlanks a second, sound gaps, what the sound device took, unknown code, code run by the interpreter, memory; a picture every
2 minutes (logs/shots). Lara walks with R1 held (she cannot fall from an edge) and stays near the start of the level. Fails on a stop, a slow minute, a sound gap or unknown code."""
import os, random, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *

MINUTES = float(sys.argv[1]) if len(sys.argv) > 1 else 30; random.seed(1997)
NEW_GAME = '1500 CROSS 600 START 600 START 600 1200 LEFT 200 CROSS 200 RIGHT 200 CROSS 600 START 900 900'
for _ in range(240):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
else: sys.exit('FAILED: the debug server never answered')
put(1)
for s in NEW_GAME.split():
    if s.isdigit(): frames(int(s))
    else: press(s)
shot('level')
PORT = os.environ.get('TR2_PORT') or '4477'
GAME = subprocess.check_output(['lsof', '-t', f'-iTCP:{PORT}', '-sTCP:LISTEN'], text=True).split()[0]
def memory(): return int(subprocess.check_output(['ps', '-o', 'rss=', '-p', GAME], text=True)) // 1024
def sound():
    a = call('audio_stats'); taps = {x['name']: x for x in a['taps']}; h = taps['host']; o = a.get('out', {})
    return o.get('underruns', 0), h['frames'] / h['rate'], taps['spu_out']['audible'], o      # spu_out: what the game makes; 'host' is silent at volume 0
# Short steps forth and back and turns, to stay near where the level starts: further on, an animal kills her (seen after 16 minutes).
MOVES = [('UP+R1', 30, 3), ('DOWN+R1', 30, 3), ('LEFT', 30, 4), ('RIGHT', 30, 4), ('L2', 20, 1), ('R2', 20, 1), ('', 120, 2)]
start = t = time.time(); f = frame(); g0, h0, a0, out = sound(); gaps, heard, audible = g0, h0, a0; rows = []; bad = []; peak = 0
print('audio at the start:', out, flush=True)
while time.time() - start < MINUTES * 60:
    keys, long, _ = random.choices(MOVES, [m[2] for m in MOVES])[0]
    put(1, keys); frames(int(long * random.uniform(.6, 1.6))); put(1); frames(8)
    if time.time() - t < 60: continue
    now, f2 = time.time(), frame(); g, h, a, _ = sound(); d = call('dispatch_stats'); mb = memory(); peak = max(peak, mb)
    rate = (f2 - f) / (now - t); rows.append(rate)
    print(f'minute {len(rows):2d}  {rate:5.2f} VBlanks a second  gaps {g - gaps}  device took {h - heard:5.1f} s of {now - t:5.1f}  audible game samples {a - audible}  '
          f'unknown {d["miss_total"]}  interpreted {call("dirty_ram_stats").get("insns_run")}  {mb} MB', flush=True)
    if rate < 58: bad.append(f'{rate:.1f} VBlanks a second in minute {len(rows)}')
    if g != gaps: bad.append(f'{g - gaps} sound gaps in minute {len(rows)}')
    if a == audible: bad.append(f'silence in minute {len(rows)}')
    if d['miss_total']: bad.append('unknown code')
    if len(rows) % 2 == 0: shot(f'soak-{len(rows):02d}')
    t, f, gaps, heard, audible = now, f2, g, h, a
ran = time.time() - start; g, h, a, out = sound()
print(f'{ran / 60:.1f} minutes, {min(rows):.2f} to {max(rows):.2f} VBlanks a second, sound gaps {g - g0}, device took {h - h0:.0f} s of sound in {ran:.0f} s '
      f'({(h - h0) / ran:.3f}), unknown {call("dispatch_stats")["miss_total"]}, at most {peak} MB')
if (h - h0) < 0.97 * ran: bad.append('the sound device did not take the sound: the gap count says nothing')
if bad: fail('; '.join(bad[:8]))
print('SOAK OK')
