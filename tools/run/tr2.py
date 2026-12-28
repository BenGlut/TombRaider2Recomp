"""tr2.py: the ways through Tomb Raider II's menus that the scripts share. A route: `from tr2 import *`."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from steps import *

def go(route):
    """a number = wait that many frames; a button = press it; button:frames = hold it"""
    for s in route.split():
        if s.isdigit(): frames(int(s))
        else: b, _, hold = s.partition(':'); press(b, hold=int(hold or 6))
def connect():
    for _ in range(240):
        try: call('frame'); break
        except (OSError, ValueError): time.sleep(0.5)
    else: sys.exit('FAILED: the debug server never answered')
    put(1)
def large(name):
    """the picture at the internal resolution the game draws at (IR=4x): logs/stills/<name>.png"""
    os.makedirs(f'{W}/logs/stills', exist_ok=True)
    r = call('screenshot_hires', path=f'{W}/logs/stills/{name}.png')
    if not r.get('ok'): print(f'no large picture of {name}: {r.get("error")}')
def to_menu(): connect(); go('1500 CROSS 600 START 600 START 600 1200')
def to_level(): to_menu(); go('LEFT 200 CROSS 200 RIGHT 200 CROSS 600 START 900 900')       # New Game: The Great Wall
def to_home(): to_menu(); go('CROSS 200 CROSS 1800')                                       # the menu opens on Lara's Home: open it, then choose it
def ask(cmd, **kw):
    r = call(cmd, **kw)
    if not r.get('ok'): fail(f'{cmd}: {r}')
    return r
def state(op, slot=3):
    ask('savestate', slot=slot, op=op)
    r = call('step', frames=2, wait=True)
    if not r.get('ok'): frames(2)              # not paused: the game runs by itself
    end = time.time() + 30
    while call('savestate_status').get('pending'):
        if time.time() > end: fail(f'state {op} never happened')
        time.sleep(0.05)
def lba(): return call('cdrom_state').get('last_sector', {}).get('lba', 0)
