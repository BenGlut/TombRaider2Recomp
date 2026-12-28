#!/usr/bin/env python3
"""route_end.py: The Great Wall, then its end by the game's own level-skip moves (published for the American PlayStation game: with R1 held,
sidestep left, right, left, one step back, one forward; release, turn round three times, jump forward and roll in the air), the statistics, and
the second level (Venice). The level is NOT played through. How long the turn is held is tried out from a save state. Success is read on the
drive: it reads DATA/VENICE.PSX. Pictures in logs/shots, large ones in logs/stills (IR=4x)."""
from tr2 import *

VENICE = range(20247, 21264)
to_menu(); large('title'); go('LEFT 200 CROSS 200 RIGHT 200 CROSS 600 START 900 900')
shot('wall'); large('wall-start')
press('SELECT', after=200); large('inventory'); shot('inventory'); press('SELECT', after=200)
state('save')
def step(keys): put(1, keys); frames(16); put(1, 'R1'); frames(70)
done = False
for turn in (370, 340, 400, 430, 310, 460, 280, 490):
    state('load'); frames(60); put(1, 'R1'); frames(30)
    for k in ('R1+LEFT', 'R1+RIGHT', 'R1+LEFT', 'R1+DOWN', 'R1+UP'): step(k)
    put(1); frames(30); put(1, 'LEFT'); frames(turn); put(1); frames(40)
    put(1, 'UP+SQUARE'); frames(14); put(1, 'UP+SQUARE+CIRCLE'); frames(14); put(1)
    frames(200); shot(f'try-{turn}')
    seen = []
    for i in range(12):
        frames(100); seen.append(lba())
        if i % 3 == 2: press('CROSS', after=20)
        if seen[-1] in VENICE: break
    say(f'turn {turn}: drive at {seen[-3:]}')
    if any(x in VENICE for x in seen): done = True; say(f'level skipped with a turn of {turn} VBlanks'); break
if not done: fail('the level skip did not take')
for i in range(10):
    frames(150); shot(f'next-{i:02d}'); large(f'next-{i:02d}')
    if i % 2: press('CROSS', after=20)
for n, (keys, held) in enumerate((('R1+UP', 90), ('LEFT', 30), ('R1+UP', 120), ('RIGHT', 40), ('R1+UP', 120))):
    put(1, keys); frames(held); put(1); frames(20); large(f'venice-{n}'); shot(f'venice-{n}')
report()
print('ROUTE OK: now look at logs/shots for the statistics screen and Venice')
