#!/usr/bin/env python3
"""hd_scenes.py: the draws replaced by HD pictures, scene by scene, for docs/hd-coverage.json (rule C29). Run it with the mod on
(tools/run/hd_scenes.sh). The counters are the engine's (applied_draws, draw_queries); each scene is the difference between its two ends. The
names the game asks for are dumped all along (pack folder, dumps/): what has no picture in the pack is what is left to read on the disc."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tr2 import *
def counts(): h = call('hd_textures'); return h.get('applied_draws', 0), h.get('draw_queries', 0), h.get('matched_draws', 0)
scenes = {}
def uploads(name):
    """what was sent to the video memory and is still there, at points of the two buffers and of the picture area"""
    seen = {str(call('hd_uploads', x=x, y=y)) for x, y in ((10, 10), (10, 266), (394, 10), (522, 266), (700, 100))}
    print('uploads', name, *sorted(seen)[:5], 'displayed', call('hd_textures').get('displayed_pictures'), flush=True)
def scene(name, picture=True):
    global last
    now = counts(); scenes[name] = [now[i] - last[i] for i in range(3)]; last = now
    print(name, 'applied %d of %d, matched %d' % tuple(scenes[name]), flush=True)
    if picture: large(name.replace(' ', '-').replace(',', '').replace("'", '')); uploads(name)
connect(); print('dump on', call('hd_textures', dump=1).get('ok')); last = counts()
go('1500'); scene('start, company pictures')
go('CROSS 600 START 600'); scene('films')
go('START 600 1200'); scene('title and ring')
go('CROSS 200'); scene("menu, Lara's Home entry")
go('CROSS 900'); scene("Lara's Home, loading")
go('900'); scene("Lara's Home, standing")
go('UP:90 RIGHT:40 UP:120 60'); scene("Lara's Home, walking")
go('SELECT 600'); scene("Lara's Home, inventory"); go('SELECT 300'); last = counts()
json.dump(scenes, open(f'{W}/logs/hd-scenes.json', 'w'), indent=1); print(call('dispatch_stats')); print('ROUTE OK')
