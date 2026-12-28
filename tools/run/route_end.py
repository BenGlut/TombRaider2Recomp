#!/usr/bin/env python3
"""route_end.py: The Great Wall, then its end by the game's own level-skip moves (published for the American PlayStation game: with R1 held,
sidestep left, right, left, one step back, one forward; release, turn round three times, jump forward and roll in the air), the statistics, and
the second level (Venice). The level is NOT played through. The timing is tried out from a save state. Success is read on the drive: it reads
DATA/VENICE.PSX. Pictures in logs/shots, large ones in logs/stills (IR=4x)."""
import itertools
from tr2 import *
T0 = time.time()

VENICE = range(20247, 21264)
to_menu(); large('title'); go('LEFT 200 CROSS 200 RIGHT 200 CROSS 600 START 900 900')
shot('wall'); large('wall-start')
press('SELECT', after=200); large('inventory'); shot('inventory'); press('SELECT', after=200)
state('save')

def sequence(lead, hold, gap, turn_key, turn, jump, look=False):
    state('load'); frames(60)
    if lead: put(1, lead); frames(40); put(1); frames(60)
    put(1, 'R1'); frames(30)
    for i, k in enumerate(('LEFT', 'RIGHT', 'LEFT', 'DOWN', 'UP')):
        put(1, 'R1+' + k); frames(hold); put(1, 'R1'); frames(gap)
        if look: shot(f'step{i}-{k}')
    put(1); frames(40); put(1, turn_key); frames(turn); put(1); frames(60)
    if look: shot('turned')
    if jump == 'together': put(1, 'UP+SQUARE'); frames(30)
    else: put(1, 'SQUARE'); frames(8); put(1, 'UP+SQUARE'); frames(20)
    put(1, 'UP+SQUARE+CIRCLE'); frames(20); put(1)
    frames(400); press('CROSS', after=200)
    return lba()

done = None; n = 0
leads = ('', 'R1+UP', 'R1+DOWN')
for turn, lead, jump, hold, key in itertools.product((390, 430, 350, 470), leads, ('together', 'square-first'), (8, 24), ('LEFT', 'RIGHT')):
    n += 1
    at = sequence(lead, hold, 80, key, turn, jump, look=n == 1)
    if n % 8 == 1: shot(f'try{n:02d}')
    say(f'try {n}: turn {turn} {key}, lead {lead or "-"}, {jump}, step held {hold}: drive at {at}')
    if at != 22075: shot(f'try{n:02d}-moved'); large(f'try{n:02d}-moved')
    if at in VENICE or at > 22075: done = (turn, lead, jump, hold, key); break
    if time.time() - T0 > 2400: break
if not done: fail(f'the level skip did not take in {n} tries')
say(f'level skipped: {done}')
for i in range(12):
    frames(150); shot(f'next-{i:02d}'); large(f'next-{i:02d}')
    if i % 2: press('CROSS', after=20)
    if lba() in VENICE: say('the drive reads VENICE.PSX')
for i, (keys, held) in enumerate((('R1+UP', 90), ('LEFT', 30), ('R1+UP', 120), ('RIGHT', 40), ('R1+UP', 120))):
    put(1, keys); frames(held); put(1); frames(20); large(f'venice-{i}'); shot(f'venice-{i}')
report()
print('ROUTE OK: now look at logs/shots for the statistics screen and Venice')
