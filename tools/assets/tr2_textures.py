"""tr2_textures.py: the textures of Tomb Raider II (PlayStation, 1997), read from the player's own disc. Python 3, standard library only.

A level file DATA/*.PSX holds its sound samples, then the level: somewhere in it a u32 count of texture pages, the pages (256 x 256 dots in 16
colours, stored as the game sends them to the video memory: 64 x 256 words), a u16 count of palettes, the palettes of 16 colours, and after them
the tables of 16-byte records, as in the first Tomb Raider:
  a face of the level or of a model: (u0 v0, palette) (u1 v1, page) (u2 v2, -) (u3 v3, kind); a triangle's fourth pair means nothing,
  a sprite:                          (left top right bottom, four s16) (palette, page) (u0 v0 u1 v1).
Far away the game draws a face with the half size copy of its texture, which no record names: at (128 + u/2, 128 + v/2) of the same page, with the
same palette (far()).

The full screen pictures (PIX/*.RAW, PIXUS/*.RAW: title, legal text, loading, credits) are packed; unpack() is the game's own routine
(TOMB2.EXE, 0x63720) and gives 384 x 256 dots of 15 bits, of which the screen shows the 240 lines from the ninth."""
import collections, os, struct
from xxh3 import xxh3

class Disc:
    """the files of a raw disc image (2352 bytes a sector): a .cue or its data track"""
    def __init__(self, path):
        if path.lower().endswith('.cue'):
            import re
            with open(path, encoding='utf-8', errors='replace') as f: name = re.search(r'FILE\s+"([^"]+)"', f.read())
            if not name: raise ValueError('no data file in ' + path)
            path = os.path.join(os.path.dirname(os.path.abspath(path)), name[1])
        self.f = open(path, 'rb'); top = self.sector(16)
        if top[1:6] != b'CD001': raise ValueError('not a disc image this tool can read: ' + path)
        self.files = {}; self.walk(struct.unpack_from('<I', top, 158)[0], struct.unpack_from('<I', top, 166)[0], '', 0)
    def sector(self, n):
        self.f.seek(n * 2352); s = self.f.read(2352); o = 24 if s[15:16] == b'\x02' else 16
        return s[o:o + 2048]
    def walk(self, lba, size, folder, depth):
        for n in range((size + 2047) // 2048):
            s = self.sector(lba + n); o = 0
            while o + 33 < len(s) and s[o]:
                length, flags = s[o + 32], s[o + 25]; name = s[o + 33:o + 33 + length]
                if name not in (b'\x00', b'\x01'):
                    at, big = struct.unpack_from('<I', s, o + 2)[0], struct.unpack_from('<I', s, o + 10)[0]
                    path = folder + name.decode('ascii', 'replace').split(';')[0]
                    if flags & 2:
                        if depth < 4: self.walk(at, big, path + '/', depth + 1)
                    else: self.files[path] = at, big
                o += s[o]
    def read(self, path):
        lba, size = self.files[path]
        return b''.join(self.sector(lba + n) for n in range((size + 2047) // 2048))[:size]

PAGE = 32768
def parts(data):
    """-> (the pages, the palettes, where the level's tables start), or None when this is not a level file"""
    if len(data) < 8: return None
    n, = struct.unpack_from('<I', data, 0)
    q = 4 + 4 * n
    if n > 4096 or q + 4 > len(data): return None
    q += 4 + struct.unpack_from('<I', data, q)[0]                 # past the sound samples
    for o in range(q, len(data) - PAGE - 34, 2):
        count, = struct.unpack_from('<I', data, o)
        if not 0 < count <= 40: continue
        e = o + 4 + count * PAGE
        if e + 36 > len(data): continue
        c, = struct.unpack_from('<I', data, e); end = e + 4 + 32 * c         # a u32 here (the first Tomb Raider has a u16)
        if not 16 <= c <= 2048 or end > len(data): continue
        # a palette colour has its top bit set, or is 0 (a hole)
        if all(x == 0 or x & 0x8000 for x in struct.unpack_from('<%dH' % (16 * c), data, e + 4)):
            return [data[o + 4 + i * PAGE:o + 4 + (i + 1) * PAGE] for i in range(count)], data[e + 4:end], end
    return None

def face(d, o, pages, palettes):
    clut, = struct.unpack_from('<H', d, o + 2); page, = struct.unpack_from('<H', d, o + 6); kind, = struct.unpack_from('<H', d, o + 14)
    if page >= pages or clut >= palettes or kind > 2: return None
    us = d[o], d[o + 4], d[o + 8], d[o + 12]; vs = d[o + 1], d[o + 5], d[o + 9], d[o + 13]
    if len(set(zip(us[:3], vs[:3]))) < 3: return None
    n = 3 if (us[3], vs[3]) == (0, 0) and min(us[:3]) > 1 else 4      # a triangle's fourth pair is empty
    return page, clut, [(min(us[:n]), min(vs[:n]), max(us[:n]), max(vs[:n]))]

def sprite(d, o, pages, palettes):
    l, t, r, b, clut, page = struct.unpack_from('<hhhhHH', d, o)
    u0, v0, u1, v1 = d[o + 12:o + 16]
    if page >= pages or clut >= palettes or not (l < r and t < b and u0 < u1 and v0 < v1) or r - l > 1024 or b - t > 1024: return None
    return page, clut, [(u0, v0, u1, v1)]

def far(box):
    """where the half size copy of a rectangle of a page lies, or None for a rectangle that is itself among the copies"""
    u0, v0, u1, v1 = box
    return None if u0 >= 128 and v0 >= 128 else (128 + u0 // 2, 128 + v0 // 2, 128 + u1 // 2, 128 + v1 // 2)

def tables(d, start, parse, least, *limits):
    """every record of the runs of at least `least` records that parse: the tables have no fixed place"""
    for phase in range(0, 16, 2):
        run = []
        for o in range(start + phase, len(d) - 15, 16):
            r = parse(d, o, *limits)
            if r: run.append(r)
            else:
                if len(run) >= least: yield from run
                run = []
        if len(run) >= least: yield from run

def water(c):
    """a colour as the game shows it under water: it makes a second set of palettes, red x 178/256, green and blue x 230/256"""
    return c and ((c & 31) * 178 >> 8 | ((c >> 5 & 31) * 230 >> 8) << 5 | ((c >> 10 & 31) * 230 >> 8) << 10 or 0x8000)

def textures(disc, progress=lambda done, total: None):
    """-> {name under which the engine asks for it: (width, height, see-through, 15-bit colours, seen under water)}; a colour of 0 is a hole.
    For a name seen under water the colours are those of the dry drawing: the caller gives each of them water()"""
    files = sorted(p for p in disc.files if p.upper().startswith('DATA/') and p.upper().endswith('.PSX'))
    out = {}; seen = set()
    for i, path in enumerate(files):
        progress(i, len(files)); data = disc.read(path); got = parts(data)
        if not got: continue
        pages, cluts, start = got
        hashes = ['%016X' % xxh3(p) for p in pages]; words = [struct.unpack('<%dH' % (PAGE // 2), p) for p in pages]
        # the title's objects have a few faces each, far apart: no run of them to wait for there
        for parse, least in ((face, 1), (sprite, 1)) if path.upper().endswith('TITLE.PSX') else ((face, 40), (sprite, 12)):
            for page, clut, boxes in tables(data, start, parse, least, len(pages), len(cluts) // 32):
                if parse is face: boxes = boxes + [b for b in map(far, boxes) if b]
                for u0, v0, u1, v1 in boxes:
                    x = u0 // 4 * 4; w = (u1 // 4 + 1) * 4 - x; y = v0; h = v1 + 1 - y
                    if w < 4 or h < 2: continue
                    pal = struct.unpack_from('<16H', cluts, clut * 32)
                    at = hashes[page], cluts[clut * 32:clut * 32 + 32], x, y, w, h
                    if at in seen: continue
                    seen.add(at); m = words[page]
                    index = [m[(y + j) * 64 + (x + k) // 4] >> ((x + k) % 4 * 4) & 15 for j in range(h) for k in range(w)]
                    high = max(index); semi = False             # the face, not the palette, says see-through: the ordinary name serves both
                    colours = [0 if pal[v] == 0 else pal[v] & 0x7fff or 0x8000 for v in index]
                    if not any(colours): continue
                    wet = [v and v & 0x8000 | water(v & 0x7fff or 0x8000) & 0x7fff for v in pal]
                    for under, words16 in ((False, pal), (True, wet)):
                        name = 'texupload-P4-%s-%016X-64x256-%d-%d-%dx%d-P0-%d.png' % (hashes[page], xxh3(struct.pack('<%dH' % (high + 1), *words16[:high + 1])), x, y, w, h, high)
                        if not under or name not in out: out[name] = w, h, semi, colours, under
    return out

def unpack(src):
    """the game's picture packing: a stream of bits saying 'a plain byte' or 'bytes seen before', with the bytes in between"""
    out = bytearray(); at = 0; buf = 0x80000000
    def byte():
        nonlocal at
        at += 1; return src[at - 1]
    def bit():
        nonlocal buf
        if buf == 0x80000000:
            c = byte(); buf = (c << 25 | 0x01000000) & 0xffffffff; return c >> 7
        top = buf >> 31; buf = buf << 1 & 0xffffffff; return top
    bit(); bit()                                                   # the first two bits are not used
    while True:
        if not bit(): out.append(byte()); continue
        far = True
        if not bit():
            length = 4 | bit()
            if bit():
                length = (length - 1) << 1 | bit()
                if length == 9:                                    # a run of plain words
                    n = 0
                    for _ in range(4): n = n << 1 | bit()
                    for _ in range((n + 3) * 4): out.append(byte())
                    continue
        elif not bit(): length, far = 2, False
        elif not bit(): length = 3
        else:
            length = byte()
            if not length:
                if bit(): continue
                return bytes(out)
            length += 8
        high = 0
        if far and bit():                                          # the high part of the distance
            high = bit()
            if bit():
                high = high << 1 | bit() | 4
                if not bit(): high = high << 1 | bit()
            elif not high: high = 2 | bit()
        distance = high << 8 | byte(); back = len(out) - distance - 1
        if length & 1: out.append(out[back]); back += 1
        if distance:
            for i in range(back, back + (length & ~1), 2): out += bytes((out[i], out[i + 1]))
        else: out += bytes([out[back]]) * (length & ~1)

PAGE_WORDS = 256                    # a screen is drawn as 16 bit textures: a page holds 256 words across
def screens(disc):
    """the 16 bit pictures the game draws whole -> [(width, height, words, [(name the engine asks for, x, width of that part)])]; a word = a dot"""
    out = []; w, h = 384, 240
    for path in sorted(p for p in disc.files if p.upper().startswith('PIX') and p.upper().endswith('.RAW')):
        data = unpack(disc.read(path))
        if len(data) != 2 * w * 256: continue
        data = data[2 * w * 8:2 * w * (8 + h)]; parts = []
        # named by page, not by upload: the bytes the game sends after the picture are whatever the memory held
        for x in range(0, w, PAGE_WORDS):
            n = min(PAGE_WORDS, w - x); part = b''.join(data[2 * (y * w + x):2 * (y * w + x + n)] for y in range(h))
            parts.append(('texpage-C16-%016X-256x256-0-0-%dx%d.png' % (xxh3(part), n, h), x, n))
        out.append((w, h, data, parts))
    return out + list(menu(disc))

def menu(disc):
    """the disc's start menu (MENU.FF): a table of 40 byte entries (name, sectors, first sector), its pictures plain PlayStation TIM files.
    The 16 bit ones are sent as they are, so the upload names them"""
    if 'MENU.FF' not in disc.files: return
    m = disc.read('MENU.FF'); count, = struct.unpack_from('<I', m, 0)
    for i in range(min(count, 64)):
        size, at = struct.unpack_from('<II', m, 36 + 40 * i); d = m[at * 2048:(at + size) * 2048]; o = d.find(b'\x10\0\0\0\x02\0\0\0')
        while o >= 0 and o % 4 == 0 and o + 20 <= len(d):
            n, _, _, w, h = struct.unpack_from('<IHHHH', d, o + 8)
            if 0 < w <= 640 and 0 < h <= 512 and n == 12 + w * h * 2 and o + 20 + w * h * 2 <= len(d):
                data = d[o + 20:o + 20 + w * h * 2]
                yield w, h, data, [('texupload-C16-%016X-%dx%d-0-0-%dx%d.png' % (xxh3(data), w, h, w, h), 0, w)]
            o = d.find(b'\x10\0\0\0\x02\0\0\0', o + 4)
