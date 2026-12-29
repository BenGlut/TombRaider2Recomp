#!/usr/bin/env python3
"""A kit's HD switch, on: New Game, then the draws of the first level that take a picture of the pack (kit_trial.sh)."""
from tr2 import *

connect(); to_level()
h = call('hd_textures'); large('kit-hd')
print('applied_draws', h.get('applied_draws'), 'draw_queries', h.get('draw_queries'))
print('ROUTE OK' if h.get('applied_draws', 0) > 0 else 'FAILED: no draw in HD')
sys.exit(0 if h.get('applied_draws', 0) > 0 else 1)
