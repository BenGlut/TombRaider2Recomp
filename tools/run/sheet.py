#!/usr/bin/env python3
"""sheet.py <out.png> <picture.png>...: the pictures side by side, four in a row, 320 wide each: to look at a long test or a take at a glance."""
import struct, sys, zlib
def read(p):
    d = open(p, 'rb').read(); i, z = 8, b''
    while i < len(d):
        n, k = struct.unpack('>I4s', d[i:i + 8]); c = d[i + 8:i + 8 + n]; i += 12 + n
        if k == b'IHDR': w, h, depth, kind = struct.unpack('>IIBB', c[:10])
        elif k == b'IDAT': z += c
    q = 4 if kind == 6 else 3; raw = zlib.decompress(z); line = w * q; old = bytearray(line); rows = []
    for y in range(h):
        t = raw[y * (line + 1)]; r = bytearray(raw[y * (line + 1) + 1:(y + 1) * (line + 1)])
        if t:
            for x in range(line):
                a = r[x - q] if x >= q else 0; b = old[x]; c = old[x - q] if x >= q else 0
                if t == 1: p = a
                elif t == 2: p = b
                elif t == 3: p = (a + b) // 2
                else: p = min((abs(b - c), 0, a), (abs(a - c), 1, b), (abs(a + b - 2 * c), 2, c))[2]
                r[x] = (r[x] + p) & 255
        old = r; rows.append(r)
    return w, h, q, rows
def chunk(k, c): return struct.pack('>I', len(c)) + k + c + struct.pack('>I', zlib.crc32(k + c))
out, files = sys.argv[1], sys.argv[2:]; tiles = []
for f in files:
    w, h, q, rows = read(f); th = h * 320 // w
    tiles.append([bytes(b for x in range(320) for b in rows[y * h // th][(x * w // 320) * q:(x * w // 320) * q + 3]) for y in range(th)])
th = max(map(len, tiles)); W, H = 4 * 320, (len(tiles) + 3) // 4 * th; img = [bytearray(W * 3) for _ in range(H)]
for i, t in enumerate(tiles):
    for y, row in enumerate(t): img[i // 4 * th + y][i % 4 * 960:(i % 4 + 1) * 960] = row
open(out, 'wb').write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', W, H, 8, 2, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(b''.join(b'\0' + bytes(r) for r in img))) + chunk(b'IEND', b''))
