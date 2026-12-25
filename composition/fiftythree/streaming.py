"""Bit-packed prefix layers and a stack-free reverse walk over suffix choices."""

from collections import Counter, defaultdict
from itertools import combinations
from math import comb

from ..collatz_fractal import step

LIMITS = (1024, 8192, 65536)
ACTIVE = 512


def scan(k, s):
    for positions in combinations(range(k), s):
        v = 0
        for i in positions:
            v = 3 * v + (1 << i)
        yield v


def layer(n):
    w = (3**n).bit_length()
    return w, w * ((3 ** (n + 1) - 1) // 2)


class Index:
    def __init__(self, cap):
        self.depth = 0
        size = 0
        while size + layer(self.depth + 1)[1] <= cap - ACTIVE:
            self.depth += 1
            size += layer(self.depth)[1]
        self.data = bytearray((size + 7) // 8)
        self.build = Counter()
        self.count = 0
        self.writes = 0
        for n in range(1, self.depth + 1):
            for s in range(n + 1):
                for z in scan(n, s):
                    pos, w = self.address(n, s, z % 3**s)
                    self.count += 1
                    self.build["bitsRead"] += w
                    self.build["digits"] += s
                    self.build["addresses"] += (size - 1).bit_length()
                    if self.read(pos, w) < z:
                        self.writes += 1
                        self.build["bitsWritten"] += w
                        self.build["bitsVerified"] += w
                        self.build["addresses"] += 2 * (size - 1).bit_length()
                        for j in range(w):
                            x = pos + j
                            if (z + 1) >> j & 1:
                                self.data[x >> 3] |= 1 << (x % 8)
                            else:
                                self.data[x >> 3] &= 255 ^ (1 << (x % 8))
                        assert self.read(pos, w) == z
        self.size = size
        assert ACTIVE + len(self.data) * 8 <= cap

    def address(self, n, s, r):
        width = layer(n)[0]
        offset = sum(layer(t)[1] for t in range(1, n))
        return offset + width * ((3**s - 1) // 2 + r), width

    def read(self, pos, w):
        t = 0
        for i in range(pos + w - 1, pos - 1, -1):
            t = 2 * t + ((self.data[i >> 3] >> (i % 8)) & 1)
        return t - 1


def reverse(n, s, r, idx):
    # Suffix offset is already shifted by the prefix length. The return
    # edge is determined by the low bit of the retained suffix word.
    k = n
    f = 1
    trail = deposit = 0
    best = -1
    reads = visited = leaves = data = addresses = 0
    done = False
    while True:
        if not done:
            visited += 1
            if not s:
                best = max(best, deposit)
                leaves += 1
            elif k <= idx.depth:
                addr, w = idx.address(k, s, r)
                z = idx.read(addr, w)
                reads += 1
                addresses += (idx.size - 1).bit_length()
                data += w
                if z >= 0:
                    best = max(best, deposit + z * f)
                    leaves += 1
            elif k > s:
                k -= 1
                trail *= 2
                continue
            else:
                done = True
        if done and s and k > idx.depth and (r - (1 << (k - 1))) % 3 == 0:
            s -= 1
            k -= 1
            r = ((r - (1 << k)) // 3) % 3**s
            trail = 2 * trail + 1
            deposit += (1 << k) * f
            f *= 3
            done = False
            continue
        while k < n and trail & 1:
            f //= 3
            s += 1
            deposit -= (1 << k) * f
            r = (3 * r + (1 << k)) % 3**s
            trail //= 2
            k += 1
        if k == n:
            break
        k += 1
        trail //= 2
        done = True
    assert best >= 0 and not trail and f == 1 and not deposit
    return best, (visited, leaves, reads, data, addresses)


def run(times, inputs):
    # Evaluation counters, external ground truth and traces do not answer queries.
    T = [Index(b) for b in (ACTIVE, *LIMITS)]
    load = {
        k: [i.depth, i.size, len(i.data) * 8, i.count, i.writes]
        for k, i in zip((ACTIVE, *LIMITS), T, strict=True)
    }
    stats = defaultdict(Counter)
    comp = defaultdict(Counter)
    example = {}
    maxbits = Counter()
    for n in range(1, 15):
        ground = {}
        for start in range(1, 4097):
            x = start
            m = v = s = 0
            for i in range(n):
                b = x & 1
                if b:
                    v = 3 * v + (1 << i)
                    s += 1
                x = step(x)
                m = 2 * m + b
            # Stream the guard backward using the stored parity word.
            p = q = 1
            code = m
            region = 0
            for _ in range(n):
                b = code & 1
                p = 2 * p + b * q
                q *= 1 + 2 * b
                region = max(region, 2 if p > 94 * q else int(p > 70 * q))
                code >>= 1
            assert q == 3**s
            first = ground.setdefault((x, s), start)
            tag = (region, int(first < start))
            hist = stats[tag]
            hist["queries"] += 1
            hist["forward_words"] += comb(n, s)
            hist["forward_digits"] += s * comb(n, s)
            hist["walk"] += n
            hist["verify"] += n
            for key, val in (("x", x), ("p", p), ("q", q), ("B", v), ("test", q * 94)):
                maxbits[key] = max(maxbits[key], val.bit_length())
            expected = v + (start - first) * q
            reference = max(u for u in scan(n, s) if u % q == v % q)
            assert reference == expected < 3**n
            for idx in T:
                z, paid = reverse(n, s, v % q, idx)
                assert z == reference
                key = f"d{idx.depth}"
                for cost, r in zip(
                    ("states", "hits", "reads", "valueBits", "addressBits"),
                    paid,
                    strict=True,
                ):
                    hist[key + cost] += r
                comp[n][key] += paid[0]
                if tag not in example or (n, -start) > tuple(example[tag][:2]):
                    example[tag] = [n, -start, x, s, v, first, expected]
            # One explicit physical replay for every recovered witness.
            y = start - (reference - v) // q
            odds = 0
            assert y == first > 0
            for _ in range(n):
                odds += y & 1
                y = step(y)
            assert (y, odds) == (x, s)
    assert sum(c["queries"] for c in stats.values()) == 57344
    assert len(stats) == 6
    return {
        "layers": load,
        "build": [t.build for t in T],
        "sizes": maxbits,
        "records": [[t, example[t], dict(u)] for t, u in sorted(stats.items())],
        "buildComparison": [[n, v] for n, v in comp.items()],
    }
