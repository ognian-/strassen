"""Trade reverse visits against initialization, address and data traffic."""

import json
from fractions import Fraction as Q
from functools import cache
from pathlib import Path
from time import perf_counter

from . import _pages as pg
from ._slices import check


class Packed:
    def __init__(self, choices):
        self.address = {}
        size = 0
        for a in sorted(choices):
            w, c, *_ = pg.page(*a)
            self.address[a] = (size, w)
            size += c
        self.bytes = bytearray((size + 7) // 8)
        self.width = (size - 1).bit_length() if size else 0
        words = fee = 0
        for n, s in sorted(choices):
            start, w = self.address[n, s]
            for z in pg.scan(n, s):
                words += 1
                r = z % 3**s
                fee += w + self.width
                if self.get(n, s, r) < z:
                    fee += 2 * (w + self.width)
                    for i in range(w):
                        t = start + w * r + i
                        self.bytes[t >> 3] &= 255 ^ (1 << (t % 8))
                        self.bytes[t >> 3] |= (((z + 1) >> i) & 1) << (t % 8)
                    assert self.get(n, s, r) == z
        assert (len(self.bytes) * 8, words, self.width, fee) == pg.priced(choices)

    def get(self, n, s, r):
        j, w = self.address[n, s]
        x = 0
        for k in range(j + w * (r + 1) - 1, j + w * r - 1, -1):
            x = x * 2 + ((self.bytes[k >> 3] >> (k % 8)) & 1)
        return x - 1


def replay(choices, W):
    table = Packed(choices)

    @cache
    def query(n, s, r):
        if not s:
            return 0, 1, 0, 0
        if (n, s) in choices:
            return table.get(n, s, r), 1, 1, pg.layer(n)[0]
        visits = 1
        reads = fee = 0
        best = -1
        for a, b, w in pg.children(n, s, r):
            v, x, y, z = query(a, b, w)
            visits += x
            reads += y
            fee += z
            if v >= 0:
                best = max(best, v if s == b else 3 * v + (1 << a))
        return best, visits, reads, fee

    size, words, addr, build = pg.priced(choices)
    totals = [0, 0, 0]
    for (n, s, r), v in W.items():
        z, *counts = query(n, s, r)
        assert z == pg.page(n, s)[4][r]
        for j, h in enumerate(counts):
            totals[j] += h * v
    steps, reads, bits = totals
    return {
        "bits": size,
        "build": words,
        "addr": addr,
        "setup_bits": build,
        "visits": steps,
        "reads": reads,
        "data": bits,
        "charge": [steps + words, reads * addr + bits + build],
    }


def layers(W):
    profiles = {}
    for mask in range(128):
        choices = {
            (n, s) for n in range(1, 8) if mask >> (n - 1) & 1 for s in range(n + 1)
        }
        profiles[mask] = replay(choices, W)
    return profiles


def envelope(rows):
    out = []
    for label, (v, t) in rows.items():
        lo = Q(0)
        hi = None
        for a, b in rows.values():
            if b == t:
                if a < v:
                    hi = -1
                    break
            elif b > t:
                lo = max(lo, Q(v - a, b - t))
            else:
                r = Q(a - v, t - b)
                hi = r if hi is None else min(hi, r)
        if hi is None or lo <= hi:
            out.append((label, str(lo), str(hi) if hi is not None else "inf"))
    return sorted(out)


def run(times, inputs):
    W = pg.workload()
    T = pg.cover(W)
    assert sum(T.values()) == 2217629
    start = perf_counter()
    L = layers(W)
    times["layers"] = perf_counter() - start
    cases = json.loads(Path(__file__).with_name("_slices.json").read_text())
    solved = {}
    graphs = []
    for b in pg.CAPS[1:]:
        options = {
            str(i): p["charge"] for i, p in L.items() if p["bits"] + pg.ACTIVE <= b
        }
        joint = options.copy()
        for fee in (0, 112):
            target, raw = cases[str(b - fee)]
            items = {tuple(p) for p in raw}
            start = perf_counter()
            n = check(T, b - fee, target, items)
            result = replay(items, W)
            assert result["charge"][0] + target == sum(T.values())
            assert result["bits"] + fee + pg.ACTIVE <= b
            times[str(b - fee)] = [perf_counter() - start, n]
            solved[b - fee] = {"pages": sorted(items), "gain": target, "table": result}
            joint["pages_" + str(fee)] = result["charge"]
        graphs.append([b, envelope(options), envelope(joint)])
    return {
        "queries": sum(W.values()),
        "paths": len(T),
        "keys": len(W),
        "layers": L,
        "winners": solved,
        "tariffs": graphs,
    }
