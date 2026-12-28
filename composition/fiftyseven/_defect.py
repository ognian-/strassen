"""Loss of an independent row from any determinant-two square observation."""

from dataclasses import dataclass
from functools import cache
from math import gcd

from sympy import Matrix

from ..fiftysix.highroute import next_step, observe


def canonical(a):
    return min(a, tuple(-v for v in a))


@dataclass(frozen=True)
class Probe:
    odd: int
    values: tuple


class Dual:
    def __init__(self, rows):
        self.read = cache(self.read)
        self.basis = tuple(canonical(a) for a in rows if any(a))
        self.index = {a: i for i, a in enumerate(self.basis)}
        assert len(self.index) == len(self.basis)
        B = Matrix(self.basis)
        assert abs(B.det(method="domain-ge")) == 2
        C = 2 * B.inv()
        self.C = tuple(tuple(map(int, a)) for a in C.tolist())
        assert B * Matrix(self.C) == 2 * Matrix.eye(B.rows)
        self.free = frozenset(
            i for i, a in enumerate(zip(*self.C, strict=True)) if any(x & 1 for x in a)
        )
        self.j = min(self.free)
        self.parity = tuple(a[self.j] % 2 for a in self.C)
        assert all(
            [x % 2 for x in a]
            == [int(bool(p and i in self.free)) for i in range(len(self.basis))]
            for p, a in zip(self.parity, self.C, strict=True)
        )

    def locate(self, a):
        return self.index[canonical(a)] if any(a) else -1

    def read(self, a):
        z = [0] * len(a)
        for v, c in zip(a, self.C, strict=True):
            if v:
                for k, b in enumerate(c):
                    z[k] += v * b
        return Probe(z[self.j] % 2, tuple(z))

    def advance(self, i, state, reading):
        """Return None exactly for a generating suffix."""
        g, mask = state
        if i < 0:
            return None if reading.odd else state
        w = reading.values[i]
        if i in self.free:
            g = gcd(w, g)
            return None if g == 1 else (g, 0)
        assert w % 2 == 0
        q = w // 2
        g = gcd(q, g)
        flag = (q & 1) + 2 * reading.odd
        if flag:
            mask |= 1 << flag
        return None if g == 1 and mask.bit_count() >= 2 else (g, mask)


class Repairs:
    def __init__(self, dual, rows, cap=13):
        self.children = cache(self.children)
        self.dual = dual
        self.rows = rows
        self.cap = cap

    def children(self, p, h):
        out = []
        for j in range(len(p) - 1):
            q, g = next_step(p, j, h)
            if g <= self.cap:
                out.append((j, q, g, self.dual.read(observe(q, j, self.rows))))
        return tuple(out)

    def price(self, p, h, i, limit=8):
        """All optimal first actions. Equal-depth merges propagate their union."""
        wave = {(p, h, (0, 0)): ((), 0)}
        seen = set()
        sizes = []
        for t in range(limit):
            follow = {}
            win = ()
            choices = 0
            seen.update(wave)
            sizes.append(len(wave))
            for (current, level, state), (path, old) in wave.items():
                for j, q, g, a in self.children(current, level):
                    f = old if t else 1 << j
                    residue = self.dual.advance(i, state, a)
                    if residue is None:
                        if not win:
                            win = (*path, j)
                        choices |= f
                    elif not win:
                        key = (q, g, residue)
                        if key in seen:
                            continue
                        if key in follow:
                            u, b = follow[key]
                            follow[key] = (u, b | f)
                        else:
                            follow[key] = ((*path, j), f)
            if win:
                return win, [j for j in range(len(p) - 1) if choices >> j & 1], sizes
            wave = follow
        return (), [], sizes
