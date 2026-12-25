"""Unsigned selection of a Catalan chart and signs on the held chart."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import partial
from math import comb
from random import Random

from ..fiftytwo.learning import rows
from ..forty.angles import measure
from ..thirtytwo.angles import reroot
from .common import past


def newshape(pos, branch):
    # The two untested macro parenthesizations. Additional leaf relabellings
    # are considered in fixed order only if occupancy is zero.
    from itertools import combinations

    pair = [None, *combinations(range(16), 2)][branch // 2]

    def clade(*bits):
        swap = {0: 14, 14: 0, 3: 10, 10: 3}
        return sum(1 << swap.get(j, j) for j in bits)

    def exchange(t):
        if pair is None:
            return t
        a, b = pair
        return t ^ ((1 << a) | (1 << b)) if (t >> a ^ t >> b) & 1 else t

    for i, p, q, L, R in reroot(0):
        v, w, x, y = (
            clade(0, 10, 1),
            clade(6, 7, 8, 9),
            clade(2, 3, 4, 5),
            clade(*range(11, 16)),
        )
        for G in (L, R):
            G.remove(x | y)
            if branch % 2:
                G.remove(v | w)
                G.update((w | x, w | x | y))
            else:
                G.add(v | w | x)
            assert all(not a & b or (a & b) in (a, b) for a in G for b in G)
        yield i, p, q, {exchange(t) for t in L}, {exchange(t) for t in R}


def unsigned(branch):
    covered = set()
    for i, p, q, L, R in newshape(3, branch):
        same = sorted(L & R)
        Random(33300 + i).shuffle(same)
        choices = [
            j for j in range(1, len(same)) if same[j].bit_count() == same[1].bit_count()
        ]
        if len(choices) < 2:
            continue
        for j in choices:
            t = same[j]
            a, b = (tuple(sorted(X - Y) + [same[0], t]) for X, Y in [(L, R), (R, L)])
            covered.add((i, p, q, a, b))
    for _, p, q, a, b in sorted(covered):
        t = a[-1]
        yield (
            tuple(tuple((v & t).bit_count() for v in x[1:3]) for x in (a, b)),
            ((p ^ q) & t).bit_count(),
        )


def choose(g, price):
    if not g:
        return 0, None
    x = min(g, key=lambda x: (-g[x], x))
    rent = price * g.total()
    err = 2 * (g.total() - g[x])
    return (rent, None) if rent <= err else (err, x)


def run(times, inputs):
    train = [q for _, G in past(40, "angles") for q in rows(G)]
    roll = []
    selected = {}
    for price, condition in ((1, 0), (2, 0), (1, 1), (1, 2), (1, 3)):
        base = defaultdict(Counter)
        fine = defaultdict(lambda: defaultdict(Counter))
        for k, z, x in train:
            base[k][x] += 1
            fine[k][z][x] += 1
        gaps = {
            k: Fraction(
                choose(g, price)[0]
                - sum(choose(q, price)[0] for q in fine[k].values()),
                g.total(),
            )
            for k, g in base.items()
        }
        fee = max(gaps.values()) / 2
        paid = {k for k, t in gaps.items() if t > fee}
        if not paid:
            roll.append([price, str(fee), [], [], None])
            continue
        counts = []
        for m in range(2 * 121):
            X = Counter(unsigned(m))
            mass = sum(n for (k, z), n in X.items() if k in paid)
            unknown = sum(n for (k, z), n in X.items() if k not in base)
            novel = sum(
                n for (k, z), n in X.items() if k not in base or z not in fine[k]
            )
            counts.append([m, X.total(), mass, novel, unknown])
            if mass and (
                not condition
                or condition == 1
                and novel
                or condition == 2
                and mass >= 2
                or condition == 3
                and unknown
            ):
                break
        assert mass
        if m not in selected:
            selected[m] = list(
                rows(measure(True, 0, 0, generator=partial(newshape, branch=m)))
            )
        held = selected[m]
        assert X == Counter((k, z) for k, z, _ in held)

        def record(data, base=base, fine=fine, price=price, paid=paid, fee=fee):
            costs = []
            damaged = Counter()
            for k, z, x in data:
                a = choose(base.get(k, {}), price)[1]
                buy = k in paid
                b = choose(fine[k].get(z, {}), price)[1] if buy else a
                before = price if a is None else 2 * (x != a)
                after = price if b is None else 2 * (x != b)
                costs.append((before, after, int(buy)))
                if buy:
                    damaged[k, z, x, a, b] += 1
            a, b, c = map(sum, zip(*costs))
            return [
                len(data),
                a,
                b,
                c,
                str(b + fee * c - a),
                sum(k not in base for k, z, x in data),
                sorted(damaged.items(), key=str),
            ]

        def detect(N, K):
            if not K:
                return [N, K, None, None]
            risk = [Fraction(comb(N - K, q), comb(N, q)) for q in range(N + 1)]
            return [N, K, N - K + 1, next(q for q, r in enumerate(risk) if r * 20 <= 1)]

        monitor = [
            detect(len(held), n)
            for n in (
                sum(k not in base for k, z, x in held),
                mass,
                sum((k, z) not in {(u, v) for u, v, _ in train} for k, z, x in held),
            )
        ]
        roll.append(
            [
                price,
                str(fee),
                sorted(paid),
                condition,
                counts,
                [record(train), record(held), monitor],
            ]
        )
    return roll
