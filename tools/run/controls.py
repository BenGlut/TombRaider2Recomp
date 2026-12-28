#!/usr/bin/env python3
"""controls.py: the game's own control screen, from the main menu: pictures of each item of the ring, opened."""
from tr2 import *

to_menu()
for n in range(4):
    shot(f'item{n}'); large(f'item{n}'); press('CROSS', after=200); shot(f'item{n}-open'); large(f'item{n}-open')
    press('TRIANGLE', after=200); press('RIGHT', after=200)
report()
print('ROUTE OK: look at logs/shots for the control screen')
