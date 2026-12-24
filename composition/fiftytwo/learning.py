"""Frozen decisions for incidences, pooled rows and the extra overlap sector."""

from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations

from .common import old, past


def trial():
    from ..fortyfive.quotes import run as source

    def bounds(a, b, r):
        A = max(a) + r
        B = max(x + y for x, y in zip(a, b))
        t = min(A, B)
        z = max(x + min(y, r) for x, y in zip(a, b))
        assert (z == t) == any(x + r >= t and x + y >= t for x, y in zip(a, b))
        return z, t

    controls = []
    for _, a, b, r, *_ in past(35, "quotes"):
        controls.extend([bounds(a, b, r), bounds(b, a, r)])
    out = []
    # Enlarging one of the two second charges does not raise its first
    # charge. Repeat one equality up to three times to survive one lie.
    for scale in [1, 2, 4, 8]:
        A = [scale, 6 * scale]
        B = [8 * scale, scale]
        r = 3 * scale
        q = source({}, None, True, False, examples=[[9, A, B, r]])
        for i, (a, b) in enumerate([(A, B), (B, A)]):
            low, high = bounds(a, b, r)
            assert all(low <= z[5 + i][0][0] <= high for z in q)
            costs = [[fee, z[5 + i][0][0]] for z in q for fee in [z[1]] if z[2] == 3]
            out.append([scale, i, low, high, costs])
    return [len(controls), sum(a == b for a, b in controls), out]


def fifth(pos):
    from ..thirtytwo.angles import reroot

    def clade(*bits):
        swap = {0: 14, 14: 0, 3: 10, 10: 3}
        return sum(1 << swap.get(j, j) for j in bits)

    for i, p, q, L, R in reroot(0):
        # ((v,w),(x,y)) -> (v,(w,(x,y))) at each endpoint.
        for G in (L, R):
            G.remove(clade(0, 10, 1, 6, 7, 8, 9))
            G.add(clade(6, 7, 8, 9, 2, 3, 4, 5, 11, 12, 13, 14, 15))
            assert all(not a & b or (a & b) in (a, b) for a in G for b in G)
        assert len(L ^ R) == 4
        yield i, p, q, L, R


def rows(records):
    by = defaultdict(int)
    for (pos, i, L, R, p, q, u, v, x, y, a, b), n in records:
        by[pos, i, tuple(L), tuple(R), p, q] += (a - b) * n
    for (pos, i, L, R, p, q), s in by.items():
        t = L[-1]
        z = ((p ^ q) & t).bit_count()
        k = tuple(tuple((v & t).bit_count() for v in g[1:3]) for g in (L, R))
        yield k, z, (s > 0) - (s < 0)


def angles():
    from functools import cache

    from ..fiftyone.learning import fourth
    from ..forty.angles import measure

    train = [q for _, G in past(40, "angles") for q in rows(G)]

    @cache
    def held():
        return [list(rows(measure(True, 0, 0, generator=g))) for g in (fourth, fifth)]

    base = defaultdict(Counter)
    fine = defaultdict(lambda: defaultdict(Counter))
    for k, z, x in train:
        base[k][x] += 1
        fine[k][z][x] += 1
    out = []
    for price in (1, 2):

        def choose(g, price=price):
            if not g:
                return 0, None
            x = min(g, key=lambda x: (-g[x], x))
            rent = price * g.total()
            err = 2 * (g.total() - g[x])
            return (rent, None) if rent <= err else (err, x)

        gap = {
            k: Fraction(
                choose(g)[0] - sum(choose(q)[0] for q in fine[k].values()), g.total()
            )
            for k, g in base.items()
        }
        bound = max(gap.values())
        fee = bound / 2

        def score(t, fee=fee, gap=gap, price=price, choose=choose):
            a = b = read = diff = miss = 0
            for k, z, y in t:
                u = choose(base.get(k, {}))[1]
                buy = gap.get(k, 0) > fee
                v = choose(fine.get(k, {}).get(z, {}))[1] if buy else u
                a += price if u is None else 2 * (y != u)
                b += price if v is None else 2 * (y != v)
                diff += int(u != v)
                read += buy
                miss += k not in base
            return [len(t), a, b, read, diff, miss, str(b + read * fee - a)]

        out.append(
            [price, len(gap), str(bound), str(fee), score(train), *map(score, held())]
        )
    return out


def pooled():
    import numpy as np

    held = [q for panel in past(41, "packing") for q in panel if q[0] >= 1000]
    assert len(held) == 456 and {len(q[2]) for q in held} == {2}

    def effect(q, r, t):
        g = q[2]
        price = t * (1 + q[6])
        setup = len(g) * (len(g) - 1).bit_length()
        s = r
        if setup < r:
            r -= setup
            for z in sorted(g, key=lambda x: (x[0].bit_count(), x[1].bit_length())):
                if r < z[3]:
                    r = 0
                    break
                r -= z[3]
                if z[2] is not None:
                    price = min(price, t * z[2])
                    break
        return r, price + s - r

    out = []
    for n in (2, 3, 5, 7, 9):
        P = np.array(list(permutations(range(n))), dtype=np.int16)
        for t in (2, 3, 4, 5):
            # A permutation of fewer than n rows is its restriction.
            def signature(q, t=t, n=n):
                return tuple(effect(q, r, t) for r in range(t * n + 1))

            groups = Counter(
                tuple(map(signature, held[j : j + n])) for j in range(0, len(held), n)
            )
            b = np.zeros(len(P), dtype=np.int32)
            best = 0
            rows = []
            for g, num in groups.items():
                m = len(g)
                plan = P if m == n else P[P < m].reshape(len(P), m)
                W = np.array(g, dtype=np.int16)
                r = np.full(len(P), m * t, dtype=np.int16)
                bill = np.zeros_like(r, dtype=np.int32)
                for col in plan.T:
                    r, c = W[col, r].T
                    bill += c
                b += num * bill
                best += num * int(bill.min())
                rows.append(bill)
            idx = int(b.argmin())
            first = int(b[0])
            assert [first, int(b[-1])] == old("learning")["orders"][t - 2][1][
                (2, 3, 5, 7, 9).index(n)
            ][1:3]
            out.append(
                [
                    t,
                    n,
                    len(groups),
                    first,
                    int(b[-1]),
                    int(b[idx]),
                    best,
                    P[idx].tolist(),
                    int((b == b[idx]).sum()),
                    max(int(q[idx] - q.min()) for q in rows),
                    sum((len(g) - 1) * u for g, u in groups.items()),
                ]
            )
    return out


def run(times, inputs):
    return {
        "angles": angles(),
        "incidence": trial(),
        "perturbations": perturbations(),
        "packing": pooled(),
    }


def perturbations():
    """Change one cell on each remaining nine-source, in recorded order."""
    from functools import cache

    from ..fortyfive.quotes import run as source

    @cache
    def cost(a, b, r, fee=1, rent=3):
        @cache
        def ask(live, step):
            stop = min(
                max(a[j] + b[j] for j, e in live), max(a[j] + r for j, e in live)
            )
            if all(e for j, e in live):
                stop = min(stop, max(b[j] + r + rent for j, e in live))
            if step == 3:
                return stop
            for m in set(a):
                groups = [
                    tuple(
                        (j, e + int((a[j] == m) != bool(y)))
                        for j, e in live
                        if e + int((a[j] == m) != bool(y)) <= 1
                    )
                    for y in range(2)
                ]
                if all(groups):
                    stop = min(
                        stop,
                        (fee if step else 0) + max(ask(g, step + 1) for g in groups),
                    )
            return stop

        return ask(tuple((j, 0) for j in range(len(a))), 0)

    held = [q for q in past(35, "quotes") if q[0] == 9][6:]
    rows = []
    samples = {}
    for side in range(2):
        for delta in range(1, 7):
            counts = Counter()
            for index, (_, a, b, r, *_) in enumerate(held, 6):
                assert min(max(a) + r, max(x + y for x, y in zip(a, b))) == max(
                    x + min(y, r) for x, y in zip(a, b)
                )
                for j in range(len(a)):
                    c, d = a[:], b[:]
                    (c, d)[side][j] += delta
                    F = max(x + min(y, r) for x, y in zip(c, d))
                    T = min(max(c) + r, max(x + y for x, y in zip(c, d)))
                    pay = T if F == T else cost(tuple(c), tuple(d), r)
                    assert F <= pay <= T
                    counts[T - F, T - pay] += 1
                    if F < T and (T - F, T - pay) not in samples:
                        check = source({}, None, True, False, examples=[[9, c, d, r]])
                        assert pay == next(
                            z[5][0][0] for z in check if z[1:3] == [1, 3]
                        )
                        samples[T - F, T - pay] = [
                            index,
                            side,
                            j,
                            delta,
                            c,
                            d,
                            r,
                            F,
                            T,
                            pay,
                        ]
            rows.append([side, delta, sorted(counts.items())])
    return rows, sorted(samples.items())
