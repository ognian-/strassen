"""Two exact splits targeted at a column violating all three masks."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..twentyeight.double import freeze, tensor
from .common import past


def outer(y, z):
    return sum(z << (9 * j) for j in range(9) if y >> j & 1)


def run(times, inputs, extend=None):
    seeds = [
        freeze([(t & 511, t >> 9 & 511, t >> 18) for t in s])
        for s in past(45, "large")["short"]["19"]
    ]
    tests = next(q[5] for q in past(45, "duals") if q[:2] == [19, 0])
    _, _, v, _, (_, _, T) = next(r for r in past(44, "lift") if r[:2] == [19, 0])
    goal = 0
    for x, y, z in T:
        if x & v:
            goal ^= outer(y, z)

    @cache
    def mark(y, z):
        w = outer(y, z)
        return sum(((w & t).bit_count() % 2) << j for j, t in enumerate(tests))

    def escape(s):
        return all(any(mark(y, z) >> j & 1 for _, y, z in s) for j in range(3))

    def merge(s):
        for (i, a), (j, b) in combinations(enumerate(s), 2):
            D = [t for t in range(3) if a[t] != b[t]]
            if len(D) != 1:
                continue
            u = list(a)
            u[D[0]] ^= b[D[0]]
            yield freeze([x for k, x in enumerate(s) if k not in (i, j)] + [tuple(u)])

    def repair(s):
        # With one product left, require a rank-one residual or zero.
        cols = [outer(y, z) for _, y, z in s]
        q = goal
        seen = {q: 0}
        for j, x in enumerate(cols):
            seen.update({a ^ x: b | 1 << j for a, b in seen.items()})
        for a, b in seen.items():
            rows = {a >> (9 * i) & 511 for i in range(9)} - {0}
            if len(rows) <= 14 - len(s):
                W = [
                    (x | (v if b >> i & 1 else 0), y, z)
                    for i, (x, y, z) in enumerate(s)
                ]
                if rows:
                    W.append(
                        (
                            v,
                            sum(1 << j for j in range(9) if a >> (9 * j) & 511),
                            next(iter(rows)),
                        )
                    )
                assert tensor(W) == tensor(T)
                return W

    log = Counter()
    first = None
    win = None
    seen = set()

    @cache
    def target(u, z):
        return next((k for k in range(1, 512) if k != z and mark(u, k) == 7), None)

    for s in seeds:
        assert len(s) == 13 and not escape(s)
        # Prefer sparse additions. Split a second axis of the same term,
        # creating three products. Keep the two complementary pieces.
        for j, (x, y, z) in enumerate(s):
            candidates = (i for i in range(1, 512) if i != y and i.bit_count() <= 2)
            for u in candidates:
                h = target(u, z)
                if h is None:
                    continue
                q = freeze(
                    [a for i, a in enumerate(s) if i != j]
                    + [(x, y ^ u, z), (x, u, h), (x, u, z ^ h)]
                )
                assert tensor(q) == tensor(s) and escape(q)
                log["split"] += 1
                if first is None:
                    first = [s, q]
                for r in merge(q):
                    if escape(r) and r not in seen:
                        seen.add(r)
                        assert tensor(r) == tensor(s)
                        log["merged"] += 1
                        if contains(r, goal):
                            log["zero"] += 1
                            win = repair(r)
                        # Scan pairs touching a column that can cancel a
                        # nonzero entry of the exact omitted slice.
                        for left, right in combinations(range(len(r)), 2):
                            targeted = any(
                                outer(*r[k][1:]) & goal for k in (left, right)
                            )
                            for d in range(3):
                                if r[left][d] != r[right][d]:
                                    continue
                                for h, k in ((1, 2), (2, 1)):
                                    a, b = list(r[left]), list(r[right])
                                    a[(h + d) % 3] ^= b[(h + d) % 3]
                                    b[(k + d) % 3] ^= a[(k + d) % 3]
                                    if not all(a) or not all(b):
                                        continue
                                    flipped = freeze(
                                        [
                                            w
                                            for slot, w in enumerate(r)
                                            if slot not in (left, right)
                                        ]
                                        + [tuple(a), tuple(b)]
                                    )
                                    assert tensor(flipped) == tensor(r)
                                    log["exchange" if targeted else "control"] += 1
                                    if extend and targeted:
                                        extend(flipped, log, escape, merge, repair)
                                    for t in merge(flipped):
                                        if not escape(t):
                                            continue
                                        log[
                                            "short" if targeted else "control_short"
                                        ] += 1
                                        assert tensor(t) == tensor(s)
                                        if w := repair(t):
                                            win = w
                        for t in merge(r):
                            if escape(t):
                                assert tensor(t) == tensor(s)
                                log["short"] += 1
                                if w := repair(t):
                                    win = w
    return {"counts": dict(log), "example": first, "winner": win}


def contains(r, goal):
    basis = {}
    for _, y, z in r:
        v = outer(y, z)
        while v:
            i = v.bit_length()
            if i not in basis:
                basis[i] = v
                break
            v ^= basis[i]
    while goal:
        i = goal.bit_length()
        if i not in basis:
            return False
        goal ^= basis[i]
    return True
