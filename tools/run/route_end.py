#!/usr/bin/env python3
"""route_end.py: the end of The Great Wall, then Venice. Lara is moved onto the level's finish square: a shortcut of the test, a memory write,
NOT the player's walk. The square is read from the disc (level.py), Lara's place in memory is found by what moves when she walks; then the pad
goes on: statistics, save screen, loading, the second level. Success is read on the drive: it reads DATA/VENICE.PSX."""
import os, struct
from tr2 import *
from level import Level

VENICE = range(20247, 21264)
L = Level(); squares = L.finish()
if not squares: fail('no finish square in the level file')
fx, fy, fz, froom = squares[len(squares) // 2]; say('finish square', (fx, fy, fz), 'room', froom)
to_menu(); large('title'); go('LEFT 200 CROSS 200 RIGHT 200 CROSS 600 START 900 900')
shot('wall'); large('wall-start')
press('SELECT', after=200); large('inventory'); shot('inventory'); press('SELECT', after=200)
BASE = 0x80000000
shot('before-walk'); a = ram(BASE, 0x200000); put(1, 'UP'); frames(40); put(1); frames(90); b = ram(BASE, 0x200000); shot('after-walk')
os.makedirs(f'{W}/logs/ram', exist_ok=True); open(f'{W}/logs/ram/a.bin', 'wb').write(a); open(f'{W}/logs/ram/b.bin', 'wb').write(b)
moved = []
for o in range(0x10040, 0x200000 - 12, 4):
    if a[o:o + 12] == b[o:o + 12]: continue
    x, y, z = struct.unpack_from('<iii', a, o); u, v, w = struct.unpack_from('<iii', b, o)
    if not (1024 < x < 131072 and 1024 < z < 131072 and -30000 < y < 30000 and y): continue
    if not (40 <= abs(u - x) + abs(w - z) <= 4000 and abs(v - y) <= 600): continue
    rooms = L.around(x, y, z); half = struct.unpack_from('<24h', b, o - 48)          # half[24-k//2] is the halfword at pos-k
    if not rooms: continue
    # an item holds its object number (Lara: 0) 12 bytes before its room number
    field = [k for k in range(2, 36, 2) if half[24 - k // 2] in rooms and half[24 - (k + 12) // 2] == 0]
    say(f'candidate {BASE + o:#x}: {(x, y, z)} -> {(u, v, w)}, rooms {rooms}, room field at pos-{field}, before pos {half[-18:]}')
    moved += [(o, k, x % 1024 == 512 and z % 1024 == 512) for k in (field or [k for k in range(2, 36, 2) if half[24 - k // 2] in rooms])[:1]]
if not moved: fail('nothing in memory moved as Lara does')
moved.sort(key=lambda m: not m[2])

def poke(address, data):
    for i, v in enumerate(data): ask('write_ram', addr=hex(address + i), val=hex(v))
state('save'); done = False
for o, k, _ in moved[:8]:
    state('load'); frames(60)
    for _ in range(4): poke(BASE + o, struct.pack('<iii', fx, fy, fz)); poke(BASE + o - k, struct.pack('<h', froom))
    say(f'Lara moved through {BASE + o:#x}, room field pos-{k}')
    frames(120); shot('on-the-square'); frames(600); shot('after-10s'); large('statistics')
    for i in range(1, 14):
        press('CROSS', hold=8, after=420); shot(f'cross-{i:02d}'); large(f'cross-{i:02d}')
        say(f'press {i}: drive at {lba()}')
        if lba() in VENICE: done = True
        if done: break
    if done: break
if not done: fail('Venice was never read')
say('the drive reads VENICE.PSX')
frames(1800); shot('next'); large('next')
for i, (keys, held) in enumerate((('CROSS', 8), ('R1+UP', 90), ('LEFT', 30), ('R1+UP', 120), ('RIGHT', 40), ('R1+UP', 120))):
    put(1, keys); frames(held); put(1); frames(120 if keys == 'CROSS' else 20); large(f'venice-{i}'); shot(f'venice-{i}')
report()
print('ROUTE OK: now look at logs/shots for the statistics screen and Venice')
