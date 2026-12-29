#!/usr/bin/env python3
"""tr2_hdpack.py - make an HD texture pack for Tomb Raider II (PS1, 1997) from your own disc. Python 3, standard library only.

  tr2_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N]

The launcher runs it for you: Mods page, "HD Textures (from your disc)". This is the command line version.
Every texture of the level files and every full screen picture (title, legal text, loading, credits) is made 4 times larger.
Keep the pack on your machine: it is made from the game's artwork. This tool contains
no game data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card, pass 1 alone works without one."""
import os, shutil, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tr2_textures as t
import dualpass as d
VERSION = 5      # raise it when the pictures or the pack's settings change: the launcher then makes the pack again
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

COPIES = []          # (picture of the screens tool, name the engine asks for)
SHOWN = set()        # pictures of the screens tool that also go to the folder of the pictures sent straight to the screen

def screens(source, only, say):
    """the 16 bit pictures: title, legal text, loading, credits, start menu. Both passes are made of the whole picture, then each page of video
    memory the game draws it from gets its part"""
    arts = []; sheets = {}
    for w, h, data, parts in t.screens(t.Disc(source)):
        # these pictures are drawn as textures: colour 0 is a hole there too, and what lies behind shows through
        put = d.direct(w, h, list(struct.unpack('<%dH' % (w * h), data)), arts)
        for name, x, n in parts:
            part = b''.join(data[2 * (y * w + x):2 * (y * w + x + n)] for y in range(h)); crc = zlib.crc32(part)
            if crc not in sheets:
                sheets[crc] = dict(w=n, h=h, data=part, put={(2, None): {(u - x, v, a, b): i for (u, v, a, b), i in put.items() if x <= u < x + n}})
            COPIES.append(('%08x-00000000.png' % crc, name))
        # the menu's widest pictures can also be sent straight to the screen: found there by the CRC of the whole picture
        if n == w and w >= 320: SHOWN.add('%08x-00000000.png' % zlib.crc32(data))
    return arts, sheets

SCREENS = d.Tool('Tomb Raider II', 'tr2_hdpack.py', VERSION, 'screens', screens, __doc__, only=('--every', 'one texture in N, for a test'), few=100)
TOOL = d.Tool('Tomb Raider II', 'tr2_hdpack.py', VERSION, 'replacements', read, __doc__, only=('--every', 'one texture in N, for a test'), few=500, config=CONFIG)
TOOL.ours = r'tex(upload|page)-.*\.png'                    # the pages of the screen pictures are ours too: a pack made again replaces them

def main(argv):
    """the screen pictures first, in a folder of their own (a minute), then the textures (the long part), then both in replacements/"""
    at = argv.index('--out') + 1; out = argv[at]; work = os.path.join(out, 'screens-work')
    sys.argv = argv[:at] + [work] + argv[at + 1:]; d.run(SCREENS)
    sys.argv = argv; d.run(TOOL)
    images = os.path.join(out, TOOL.images); made = os.path.getmtime(os.path.join(out, TOOL.made))
    for picture, name in COPIES:
        source = os.path.join(work, SCREENS.images, picture); target = os.path.join(images, name)
        if os.path.isfile(source): shutil.copyfile(source, target); os.utime(target, (made, made))
    shown = os.path.join(out, 'screens-texture-replacements'); shutil.rmtree(shown, ignore_errors=True)
    for picture in sorted(SHOWN):
        source = os.path.join(work, SCREENS.images, picture)
        if os.path.isfile(source): os.makedirs(shown, exist_ok=True); shutil.copyfile(source, os.path.join(shown, picture))
    shutil.rmtree(work, ignore_errors=True)

if __name__ == '__main__':
    if '--out' in sys.argv[1:-1]: main(sys.argv)
    else: d.run(TOOL)                                        # --help, or a mistake: the common tool says it
