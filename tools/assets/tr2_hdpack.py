#!/usr/bin/env python3
"""tr2_hdpack.py - make an HD texture pack for Tomb Raider II (PS1, 1997) from your own disc. Python 3, standard library only.

  tr2_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N]

The launcher runs it for you: Mods page, "HD Textures (from your disc)". This is the command line version.
Every texture of the level files and every full screen picture (title, legal text, loading, credits) is made 4 times larger.
Keep the pack on your machine: it is made from the game's artwork. This tool contains
no game data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card, pass 1 alone works without one."""
import os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tr2_textures as t
import dualpass as d
VERSION = 3      # raise it when the pictures or the pack's settings change: the launcher then makes the pack again
CONFIG = 'MaxVRAMWriteSplits: 1024\n'     # the engine's default forgets a page's textures as soon as the game rewrites a part of it

def read(source, only, say):
    found = sorted(t.textures(t.Disc(source), lambda i, n: say(.1 + .02 * i / n, 'Reading the disc: %d of %d levels' % (i, n))).items()); arts = []; names = []
    drawn = {}                                             # the levels share most drawings: one picture to make, several names
    for name, (w, h, semi, col, under) in found[::int(only or 1)]:
        n = drawn.get((w, h, tuple(col)))
        if n is None:
            pal = sorted(set(col)); at = {c: i for i, c in enumerate(pal)}
            n = drawn[w, h, tuple(col)] = len(arts); arts.append(d.texture(w, h, [at[c] for c in col], pal))
        names.append((name, n, [t.water(c) for c in sorted(set(col))] if under else None, semi))        # one picture, two sets of colours
    return arts, names

def screens(source, only, say):
    """the full screen pictures, which the game sends straight to the screen: the engine knows them by the CRC-32 of what is sent"""
    arts = []; sheets = {}; w, h = t.SCREEN
    for name, data in t.screens(t.Disc(source)):
        crc = zlib.crc32(data)
        if crc not in sheets:                              # black is drawn by nothing else: the empty colour would show the small picture
            sheets[crc] = dict(w=w, h=h, data=data, put={(2, None): d.direct(w, h, [c or 0x8000 for c in struct.unpack('<%dH' % (w * h), data)], arts)})
    return arts, sheets

# Two parts in one folder, because the engine knows the two kinds of picture in two ways. The screens first: a minute, the textures are the long part.
SCREENS = d.Tool('Tomb Raider II', 'tr2_hdpack.py', VERSION, 'screens-texture-replacements', screens, __doc__, only=('--every', 'one texture in N, for a test'), few=100)
TOOL = d.Tool('Tomb Raider II', 'tr2_hdpack.py', VERSION, 'replacements', read, __doc__, only=('--every', 'one texture in N, for a test'), few=500, config=CONFIG)
if __name__ == '__main__':
    d.run(SCREENS); d.run(TOOL)
