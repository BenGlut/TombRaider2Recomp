#!/usr/bin/env python3
"""hd_scenes2.py: the second half of hd_scenes.py, in a new start: New Game and The Great Wall (scenes added to logs/hd-scenes.json)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tr2 import *
def counts(): h = call('hd_textures'); return h.get('applied_draws', 0), h.get('draw_queries', 0), h.get('matched_draws', 0)
P = f'{W}/logs/hd-scenes.json'; scenes = json.load(open(P)) if os.path.exists(P) else {}
def scene(name, picture=True):
    global last
    now = counts(); scenes[name] = [now[i] - last[i] for i in range(3)]; last = now
    print(name, 'applied %d of %d, matched %d' % tuple(scenes[name]), flush=True)
    if picture: large(name.replace(' ', '-').replace(',', ''))
to_menu(); print('dump on', call('hd_textures', dump=1).get('ok')); go('LEFT 200'); last = counts()
go('CROSS 200'); scene('passport')
go('RIGHT 200 CROSS 120'); scene('loading screen')
go('480 START 900 900'); scene('Great Wall, start and film')
go('600'); scene('Great Wall, standing')
go('SELECT 600'); scene('Great Wall, inventory'); go('SELECT 300'); last = counts()
go('UP:90 RIGHT:30 UP:120 TRIANGLE 40 CROSS:180 UP:120 LEFT:30 UP:180 120'); scene('Great Wall, running and firing')
json.dump(scenes, open(P, 'w'), indent=1); print(call('dispatch_stats')); print('ROUTE OK')
