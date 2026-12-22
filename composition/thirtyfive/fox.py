"""Containment certificates and exact ratio breakpoints."""

from ..thirtyfour.fox import witness, split, extra, f
from .common import past, get
from fractions import Fraction as F
from itertools import combinations


def run(times, inputs):
    seeds = past(32, "net")["supports"]
    net = past(33, "net")
    d = get("fox")

    def key(i, s):
        return frozenset((a, b, h) for (a, b, _), h in zip(seeds[i], s))

    def bank(S):
        return f.bank() + extra(sorted(S))

    failed = [key(i, s) for i, s, *_ in net["failures"] + d["failures"]]
    good = [key(i, s) for i, s, *_ in net["records"] if key(i, s) not in failed]
    assert len(good) == 664 and len(failed) == 104
    dot = f.x.x.dot
    witnesses = [witness(), split(0, 1), split(1, 3)]

    def count(S):
        return [sum(bool(dot(v, t[-1])) for v in bank(S)) for t in witnesses]

    assert all(min(count(S)) <= 4 for S in failed)
    choices = sorted(set.union(*map(set, good)))
    covers = {}
    for x in choices:
        covers[x] = {j for j, S in enumerate(failed) if min(count(S | {x})) >= 5}
    local = []
    for n in range(1, 5):
        local = [
            c
            for c in combinations(choices, n)
            if len(set.union(*(covers[x] for x in c))) == len(failed)
        ]
        if local:
            break
    # Inclusion supplies a simultaneous proof over every deletion pattern.
    best = min(good, key=lambda t: sorted(t))

    def minimal(g):
        v = []
        for s in sorted(set(g), key=lambda a: (len(a), sorted(a))):
            if not any(t <= s for t in v):
                v.append(s)
        return v

    need = [minimal(t - S for t in good) for S in failed]
    active = {frozenset()}
    history = []
    for g in need:
        active = set(
            minimal(t | u for t in active for u in g if len(t | u) <= len(best))
        )
        history.append(len(active))
    best = min(active, key=lambda a: (len(a), sorted(a)))
    repaired = []
    for S in failed:
        j = next(j for j, t in enumerate(good) if t <= S | best)
        assert min(count(S | best)) >= 5
        repaired.append([sorted(S), j, count(S | best)])

    def envelope(rows, w):
        u, y, _, _, q = w
        a = [
            sum(u[i] * y[j] for i, j in {(a - 1, b - 1), (b - 1, a - 1)})
            for a, b in f.x.f.MONOMIALS
        ]
        lines = [(dot(r, a), dot(r, a) - dot(r, q)) for r in rows]
        breaks = {F(0), F(1)}
        # s = ratio/(1+ratio). Linear pieces on closed unit interval.
        for (x, y), (v, t) in combinations(lines + [(0, 0)], 2):
            for h in [-1, 1]:
                a, b = x - h * v, y - h * t
                if a * b > 0:
                    breaks.add(F(a, a + b))

        def val(s):
            a, b = s.numerator, s.denominator - s.numerator
            q = sorted([abs(x * b - y * a) for x, y in lines])
            return F(q[-5], q[-1])

        def order(s):
            p, r = s.numerator, s.denominator - s.numerator
            return sorted(
                range(len(lines)), key=lambda i: abs(lines[i][0] * r - lines[i][1] * p)
            )[-5]

        xs = sorted(breaks)
        turns = []
        for t, h in zip(xs, xs[1:]):
            i = order((t + h) / 2)
            if not turns or turns[-1][1] != i:
                turns.append([str(t), i])
        v, x = min((val(t), t) for t in xs)
        return [str(v), str(x), len(xs), turns], min(
            val(t) for t in [F(1, 3), F(1, 2), F(2, 3)]
        )

    clocks = []
    for i, s, m, _ in d["finite"]:
        g, old = zip(*(envelope(bank(key(i, s)), t) for t in witnesses))
        assert min(old) == F(m)
        clocks.append([i, s, g])
    return dict(
        local=[len(local), local[0]],
        common=sorted(best),
        history=history,
        repairs=repaired,
        clocks=clocks,
    )
