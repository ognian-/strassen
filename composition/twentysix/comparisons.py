"""Bit-sliced reference counts maintain the union closure across deletions."""

from time import perf_counter
from functools import reduce, cache
from operator import or_, and_
from ..twentyfive.comparisons import (
    PRESENT,
    UNIVERSE,
    packed,
    Planner,
    acquire,
    batch,
    choose,
    full,
    population,
    rows,
)
from .common import get


@cache
def above(s):
    return reduce(and_, (col for i, col in enumerate(PRESENT) if s >> i & 1), UNIVERSE)


class Index:
    def __init__(self):
        self.by = [[] for _ in PRESENT]
        self.shapes = set()
        self.old = {}
        self.live = 1

    def change(self, s, add):
        for j, c in enumerate(self.by):
            if s >> j & 1:
                carry = above(s)
                k = 0
                while carry:
                    if k == len(c):
                        assert add
                        c.append(0)
                    c[k] ^= carry
                    carry &= ~c[k] if add else c[k]
                    k += 1

    def update(self, entries):
        shapes = {x // 16 for x, v in entries.items() if v}
        dropped = self.shapes - shapes
        new = shapes - self.shapes
        for s in dropped:
            self.change(s, False)
        for s in new:
            self.change(s, True)
        live = UNIVERSE
        for p, c in zip(PRESENT, self.by):
            live &= ~p | reduce(or_, c, 0)
        changed = {
            k // 16
            for k in self.old.keys() | entries.keys()
            if self.old.get(k, 0) != entries.get(k, 0)
        }
        dirty = live & reduce(or_, map(above, changed), 0) if self.old else live
        self.shapes = shapes
        self.old = entries.copy()
        delta = live ^ self.live
        self.live = live

        def bill(x):
            return [x.bit_count(), sum((x & c).bit_count() for c in PRESENT)]

        return [len(new), len(dropped), delta.bit_count(), *bill(live), *bill(dirty)]


def run(times, inputs):
    result = []
    for n in (1, 2, 4, 6):
        flags, work, z, w, _ = batch(list(population(26023, n, 2)))
        for mode, bills in [(2, z), (3, w)]:
            states = []
            for j in (0, 1):
                gs, rs = rows(
                    ([x >> j & ((1 << 48) - 1) for x in flags], work, bills[j : j + 48])
                )
                states.append(acquire(gs, rs))
            init = states[0]
            v = init.values
            shapes = sorted({x // 16 for x in v})
            # Remove one actual support, restore, change prices, then reverse.
            key = max(shapes, key=lambda s: sum(j // 16 == s for j in v))
            reduced = {x: y for x, y in v.items() if x // 16 != key}
            small = min((s for s in shapes if s), key=int.bit_count)
            thin = {x: y for x, y in v.items() if x // 16 != small}
            tab = [reduced, v, states[1].values, v, reduced, v, thin, v]
            index = Index()
            memo = Planner(14)
            for pos, values in enumerate(tab):
                rec = times[f"{n}/{mode}/{pos}"] = {}

                def timed(name, fn, *args):
                    t = perf_counter()
                    a = fn(*args)
                    rec[name] = perf_counter() - t
                    return a

                score = timed("index", index.update, values)
                bits, _ = timed("rebuild", packed, index.shapes)
                assert bits == index.live
                checks = []
                for cutoff in (256, 4097, 7681):
                    rule, count = timed(str(cutoff), choose, values, cutoff)
                    assert count == min(score[3], cutoff + 1)
                    checks.append([rule, count])
                base = states[int(pos == 2)].base
                a, q = timed("warm", memo.solve, base, values)
                b, t = timed("fresh", Planner(14).solve, base, values)
                assert a == b and score[3:5] == t[:2] and score[5:] == q[:2]
                if pos in (1, 2):
                    assert a == timed("dense", full, states[pos - 1])
                result.append(
                    [n, mode, pos, key if pos < 6 else small, score, checks, a]
                )
    return dict(records=result, control=get("comparisons")["limit"])
