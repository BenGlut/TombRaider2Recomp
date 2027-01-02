#!/usr/bin/env python3
"""hd_miss.py home|wall <disc.cue>: which textured primitives of a few frames find no picture of the pack, and why. Measure build, nothing written
to the pack: the names are those tr2_textures.py makes from the disc, the primitives come from the renderer's GP0 ring (gpu_frame_dump), the pages
and palettes from video memory. For each rectangle without a picture, the level's records that name it are looked up."""
import collections, re, struct, sys
from tr2 import *
sys.path.insert(0, os.path.join(W, 'tools', 'assets'))
import tr2_textures as t
from xxh3 import xxh3

scene, cue = sys.argv[1], sys.argv[2]
disc = t.Disc(cue)
names = collections.defaultdict(list)                 # page hash -> (palette hash, x, y, w, h, first, last)
for n in t.textures(disc):
    m = re.match(r'texupload-P4-([0-9A-F]{16})-([0-9A-F]{16})-64x256-(\d+)-(\d+)-(\d+)x(\d+)-P(\d+)-(\d+)', n)
    names[m[1]].append((m[2], *map(int, m.groups()[2:])))

def peek(x, y, w, h):
    out = []
    for at in range(y, y + h, 128):
        r = ask('vram_peek', x=x, y=at, w=w, h=min(128, y + h - at)); out += [int(r['hex'][i:i + 4], 16) for i in range(0, len(r['hex']), 4)]
    return out

def primitives(frame):
    """-> (u first, u last, v first, v last, texture page word, palette word) of every textured primitive of a VBlank"""
    page = 0
    for e in ask('gpu_frame_dump', frame=frame, count=65536).get('entries', []):
        op = int(e['op'], 16); w = [int(x, 16) for x in e['w']]
        if op == 0xE1 and w: page = w[0] & 0x1FF
        elif 0x20 <= op < 0x40:
            quad, textured, shaded = op & 8, op & 4, op & 16
            if not textured: continue
            step, n = (3 if shaded else 2), (4 if quad else 3)
            uv = [w[2 + i * step] for i in range(n) if 2 + i * step < len(w)]
            if len(uv) < n: continue
            page = uv[1] >> 16 & 0x1FF
            us, vs = [x & 255 for x in uv], [x >> 8 & 255 for x in uv]
            yield min(us), max(us), min(vs), max(vs), page, uv[0] >> 16
        elif 0x60 <= op < 0x80 and op & 4:
            size = op >> 3 & 3; u, v, clut = w[2] & 255, w[2] >> 8 & 255, w[2] >> 16
            wh = {1: (1, 1), 2: (8, 8), 3: (16, 16)}.get(size) or (w[3] & 0xFFFF, w[3] >> 16)
            yield u, min(255, u + wh[0] - 1), v, min(255, v + wh[1] - 1), page, clut

pages = {}; cluts = {}
def look(p):
    u0, u1, v0, v1, page, clut = p
    if page >> 7 & 3: return 'not 4 bit', None, None
    px, py, cx, cy = (page & 15) * 64, (page >> 4 & 1) * 256, (clut & 63) * 16, clut >> 6 & 511
    if (px, py) not in pages: words = peek(px, py, 64, 256); pages[px, py] = '%016X' % xxh3(struct.pack('<16384H', *words))
    if (cx, cy) not in cluts: cluts[cx, cy] = peek(cx, cy, 16, 1)
    h, pal = pages[px, py], cluts[cx, cy]
    for ph, x, y, w, hh, first, last in names.get(h, ()):
        if x <= u1 and u0 < x + w and y <= v1 and v0 < y + hh and '%016X' % xxh3(struct.pack('<%dH' % (last + 1 - first), *pal[first:last + 1])) == ph:
            return 'picture', h, tuple(pal)
    if h not in names: return 'page not of a level', h, tuple(pal)
    return ('single texel' if u0 == u1 or v0 == v1 else 'no picture'), h, tuple(pal)

connect()
count = collections.Counter(); missing = collections.Counter()
def sample(label):
    call('pause'); f = call('frame')['frame']
    for frame in range(f - 6, f):
        for p in primitives(frame):
            kind, h, pal = look(p); count[label, kind] += 1
            if kind in ('no picture', 'single texel', 'page not of a level'): missing[kind, h, pal, p[:4]] += 1
    call('continue')

if scene == 'home':
    to_home(); sample('standing')
    for k in range(8): put(1, 'UP' if k % 3 else 'UP+RIGHT'); frames(90); sample('walking')
    put(1); press('SELECT', after=200); sample('inventory')
    level = 'DATA/ASSAULT.PSX'
else:
    to_level(); sample('standing')
    for k in range(8): put(1, 'UP' if k % 3 else 'UP+RIGHT'); frames(90); sample('walking')
    level = 'DATA/WALL.PSX'
for k, n in sorted(count.items()): print('count', k, n)

data = disc.read(level); got = t.parts(data); lp, lc, start = got
level_pages = {'%016X' % xxh3(p): i for i, p in enumerate(lp)}
level_cluts = {struct.unpack_from('<16H', lc, 32 * i): i for i in range(len(lc) // 32)}
print('level', level, 'pages', len(lp), 'palettes', len(level_cluts), 'tables from', start, 'of', len(data))
for (kind, h, pal, box), n in missing.most_common(60):
    u0, u1, v0, v1 = box; pi = level_pages.get(h); ci = level_cluts.get(pal)
    found = []
    if pi is not None and ci is not None and kind == 'no picture':
        for o in range(start, len(data) - 15, 2):
            clut, page = struct.unpack_from('<H', data, o + 2)[0], struct.unpack_from('<H', data, o + 6)[0]
            if clut != ci or page != pi: continue
            us = data[o], data[o + 4], data[o + 8], data[o + 12]; vs = data[o + 1], data[o + 5], data[o + 9], data[o + 13]
            if min(us[:3]) <= u0 and u1 <= max(us) and min(vs[:3]) <= v0 and v1 <= max(vs):
                found.append((o, o - start, struct.unpack_from('<H', data, o + 14)[0], list(zip(us, vs))))
                if len(found) == 3: break
    print(f'miss {n:4d} {kind:12s} page {pi} palette {ci} box u{u0}-{u1} v{v0}-{v1}', found if kind == 'no picture' else '')
print('OK')
