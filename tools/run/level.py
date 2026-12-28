#!/usr/bin/env python3
"""level.py [file]: what the test needs from a level of the player's disc (DATA/WALL.PSX by default): the rooms, where each one is, and the
squares whose trigger ends the level (sectors of 1024 units; y grows downwards). Checked on the Great Wall: 84 rooms, every floor entry valid."""
import glob, os, struct, sys
ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))

def disc_file(name):
    f = open(glob.glob(f'{ROOT}/ISO/*Track 01).bin')[0], 'rb')
    def sector(l): f.seek(l * 2352 + 24); return f.read(2048)
    record = sector(16)[156:190]
    for part in name.split('/'):
        lba, size = struct.unpack_from('<I', record, 2)[0], struct.unpack_from('<I', record, 10)[0]
        d = b''.join(sector(lba + i) for i in range((size + 2047) // 2048)); i = 0; record = None
        while i < len(d):
            n = d[i]
            if not n: i = (i // 2048 + 1) * 2048; continue
            r = d[i:i + n]; i += n
            if r[33:33 + r[32]].split(b';')[0] == part.encode(): record = r; break
        if record is None: sys.exit(f'FAILED: {name} is not on the disc')
    lba, size = struct.unpack_from('<I', record, 2)[0], struct.unpack_from('<I', record, 10)[0]
    return b''.join(sector(lba + i) for i in range((size + 2047) // 2048))[:size]

class Level:
    def __init__(self, name='DATA/WALL.PSX'):
        data = disc_file(name)
        u16 = lambda o: struct.unpack_from('<H', data, o)[0]; u32 = lambda o: struct.unpack_from('<I', data, o)[0]
        def room(o):
            x, z, yb, yt = struct.unpack_from('<iiii', data, o)
            if x % 1024 or z % 1024 or yb % 256 or yt % 256 or not (0 <= x < 200000 and 0 <= z < 200000 and -100000 < yt < yb < 100000): return None
            words = u32(o + 16); p = o + 20 + words * 2
            if not 0 < words < 30000 or p + 4 > len(data): return None
            q = p + 2 + u16(p) * 32
            if u16(p) > 60 or q + 4 > len(data): return None
            nz, nx = u16(q), u16(q + 2)
            if not (3 <= nz <= 40 and 3 <= nx <= 40) or q + 4 + 8 * nz * nx > len(data): return None
            sectors = [struct.unpack_from('<HHBbBb', data, q + 4 + 8 * k) for k in range(nz * nx)]
            return (x, z, nz, nx, yb, yt, sectors, q + 4 + 8 * nz * nx)
        self.rooms = []; o = 0
        while o < len(data) - 64:           # the rooms follow each other, after their count
            r = room(o)
            if r and (self.rooms or u16(o - 2) > 1):
                if not self.rooms: count = u16(o - 2)
                self.rooms.append(r); o = r[7]
                if len(self.rooms) == count: break
            else: o += 2
        top = max(s[0] for r in self.rooms for s in r[6])
        at = data.find(struct.pack('<I', top + 2), self.rooms[-1][7]) + 4          # the floor table: its length, then its words
        self.floor = struct.unpack_from(f'<{top + 2}H', data, at)

    def triggers(self, i):
        """the actions of the trigger at floor index i -> [(action, parameter)]"""
        while i:
            w = self.floor[i]; i += 1; f = w & 0x1F
            if f in (1, 2, 3): i += 1
            elif f == 4:
                i += 1
                while True:
                    a = self.floor[i]; i += 1; kind = (a >> 10) & 0x1F
                    if kind == 1: a = self.floor[i]; i += 1
                    yield kind, a & 0x3FF
                    if a & 0x8000: break
            if w & 0x8000: break

    def finish(self):
        """[(x, y, z, room)] of the squares whose trigger ends the level"""
        return [(x + k // nz * 1024 + 512, s[3] * 256, z + k % nz * 1024 + 512, n)
                for n, (x, z, nz, nx, yb, yt, sectors, end) in enumerate(self.rooms)
                for k, s in enumerate(sectors) if s[0] and any(a == 7 for a, _ in self.triggers(s[0]))]

    def around(self, x, y, z):
        """the rooms that hold this point"""
        return [n for n, (rx, rz, nz, nx, yb, yt, _, _) in enumerate(self.rooms) if rx <= x < rx + nx * 1024 and rz <= z < rz + nz * 1024 and yt <= y <= yb]

if __name__ == '__main__':
    L = Level(*sys.argv[1:]); print(len(L.rooms), 'rooms, finish squares:', L.finish())
