"""Convert integral repair for a fixed base to a finite family of observations."""

from functools import cache
from math import gcd

from sympy import primerange

from ..fiftysix.highroute import next_step, observe


class Tests:
    def __init__(self, dual, rows):
        self.dual = dual
        self.rows = rows
        self.children = cache(self.children)
        self.encode = cache(self.encode)
        probes = sorted({dual.read(a) for a in rows.values()}, key=lambda z: z.values)
        assert any(z.odd for z in probes)
        available = []

        def mask(field):
            return sum(1 << j for j, v in enumerate(field) if v)

        odd = mask([x.odd for x in probes])
        available.append((odd, (-1, 2)))
        self.limit = []
        for i in range(len(dual.basis)):
            free = i in dual.free
            values = [v.values[i] if free else v.values[i] // 2 for v in probes]
            assert gcd(*values) == 1
            ceiling = max(map(abs, values))
            self.limit.append(ceiling)
            for p in primerange(2, max(2, ceiling) + 1):
                available.append((mask(x % p for x in values), (i, int(p))))
            if not free:
                available.append(
                    (
                        mask(
                            (x % 2) ^ z.odd for x, z in zip(values, probes, strict=True)
                        ),
                        (i, 0),
                    )
                )
        self.raw = len(available)
        self.requirements = []
        keep = []
        for cells, label in sorted(available, key=lambda a: a[0].bit_count()):
            if all(b & cells != b for b in keep):
                keep.append(cells)
                self.requirements.append(label)
        self.all = (1 << len(keep)) - 1
        for j, z in enumerate(probes):
            assert self.encode(z) == mask([t >> j & 1 for t in keep])
        assert all(any(v & cells == v for v in keep) for cells, _ in available)

    def encode(self, z):
        score = 0
        for k, (i, p) in enumerate(self.requirements):
            v = z.odd
            if i >= 0:
                x = z.values[i] if i in self.dual.free else z.values[i] // 2
                v = x % p if p else (x & 1) ^ z.odd
            if v:
                score |= 1 << k
        return score

    def children(self, p, h, cap):
        result = []
        for i in range(15):
            q, g = next_step(p, i, h)
            if g <= cap:
                a = self.dual.read(observe(q, i, self.rows))
                result.append((i, q, g, self.encode(a), a.odd))
        return result

    def price(self, p, h, cap=13, limit=7):
        """Price the same extension with a loss on the old list or anywhere."""
        seen = {}
        wave = [(p, h, 0, 0, ())]
        evidence = []
        hist = []
        for _ in range(limit):
            follow = []
            best = len(self.requirements)
            for u, level, mask, old, w in wave:
                for i, q, g, x, odd in self.children(u, level, cap):
                    z = mask | x
                    a = min(2, old + odd)
                    best = min(best, (self.all ^ z).bit_count())
                    if z == self.all:
                        assert a > 0
                        if not evidence:
                            evidence.append((*w, i))
                        if a == 2:
                            return [*evidence, (*w, i)], [*hist, [len(wave), 0]]
                    items = seen.setdefault(q, [])
                    if any(z & v == z and b >= a for v, b in items):
                        continue
                    items.append((z, a))
                    follow.append((q, g, z, a, (*w, i)))
            hist.append([len(wave), best])
            wave = follow
        return evidence, hist
