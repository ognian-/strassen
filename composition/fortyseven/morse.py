"""Exact local spectra, channel perturbations and labelled cubical collapses."""

from collections import Counter
from fractions import Fraction


def measure(row, offers, split_addresses):
    addr, n, k, p, l, _, (g, e, c) = row
    comp = {}
    d = 0
    for i in range(n):
        if i in comp:
            continue
        comp[i] = d
        Q = [i]
        for j in Q:
            for t in e[j]:
                assert c[t] != c[j]
                if t not in comp:
                    comp[t] = d
                    Q.append(t)
                assert comp[t] == d
        d += 1
    bits = {}
    for i, q in enumerate(g):
        for j, r in enumerate(q):
            while r:
                v = r & -r
                r -= v
                bits.setdefault((j, v), set()).add((comp[i], c[i]))
    modes = Counter()
    terms = []
    for group in bits.values():
        u = sum((1 << j) for j, b in group)
        assert len({j for j, b in group}) == len(group)
        if len(group) < 2:
            continue
        minus = sum(1 << j for j, b in group if b)
        terms.append((u, minus))
        # delta_mixed = 1 - delta_monochrome
        modes[0] += 1
        z = u
        while True:
            if z.bit_count() % 2 == 0:
                modes[z] -= Fraction(
                    (-1) ** ((z & minus).bit_count()), 1 << (len(group) - 1)
                )
            if not z:
                break
            z = (z - 1) & u

    # compare the exact local overlap to the Walsh decomposition.
    def bill(m):
        return sum(((m ^ v) & u) not in (0, u) for u, v in terms)

    assert sum(modes.values()) == bill(0) == p
    low = {v for v in range(1 << d) if bill(v) <= p}
    assert all(bill(v) == p for v in low)

    def components(vertices):
        free = set(vertices)
        sizes = []
        while free:
            q = [free.pop()]
            for v in q:
                for i in range(d):
                    u = v ^ (1 << i)
                    if u in free:
                        q.append(u)
                        free.remove(u)
            sizes.append(len(q))
        return sorted(sizes)

    C = components(low)
    # Fill every cube all of whose vertices attain the local minimum.
    cells = {(v, 0) for v in low}
    layer = cells.copy()
    while layer:
        layer = {
            (v, m | b)
            for v, m in layer
            for b in [1 << i for i in range(d)]
            if not (v | m) & b and (v | b, m) in layer
        }
        cells.update(layer)

    def cofaces(v, m):
        for i in range(d):
            b = 1 << i
            if not m & b and (v & ~b, m | b) in cells:
                yield (v & ~b, m | b)

    # Check that the minima separate into the two colour-swapped copies.
    seen = {0}
    Q = [0]
    for v in Q:
        for i in range(d):
            x = v ^ (1 << i)
            if x in low and x not in seen:
                Q.append(x)
                seen.add(x)
    inverse = (1 << d) - 1
    assert {v ^ inverse for v in seen} == low - seen
    # Greedy elementary collapses in one copy. Its complement gives the
    # equivariant sequence on the entire minimum complex.
    cells = {(v, m) for v, m in cells if v in seen}

    # Independent exhaustive integer Walsh transform and inverse quadratic projection.
    def fwht(v):
        a = v[:]
        for j in range(d):
            h = 1 << j
            for i in range(0, len(v), 2 * h):
                for t in range(i, i + h):
                    a[t], a[t + h] = a[t] + a[t + h], a[t] - a[t + h]
        return a

    values = [bill(v) for v in range(1 << d)]
    spectrum = fwht(values)
    assert {i: q for i, q in enumerate(spectrum) if q} == {
        i: q * (1 << d) for i, q in modes.items() if q
    }
    quadratic = fwht([v if i.bit_count() <= 2 else 0 for i, v in enumerate(spectrum)])
    mn = min(quadratic)
    approx = {i for i, v in enumerate(quadratic) if v == mn}

    def packed(m):
        z = [[0] * 4, [0] * 4]
        for j, q in enumerate(g):
            b = c[j] ^ (m >> comp[j] & 1)
            for i, v in enumerate(q):
                z[b][i] |= v
        return tuple(sorted(map(tuple, z)))

    def children(p):
        dest = set()
        for block in p:
            for x, fee, u, v, t in offers(tuple(addr)):
                for y, skip in ((u, 1), (v, 0)):
                    if y is None:
                        continue
                    a = [0] * 4
                    for i in range(skip, 4):
                        a[i - skip] = (block[i] & (-1 << t[i])) >> fee
                    if any(a):
                        dest.add((y, tuple(a)))
        return frozenset(dest)

    profiles = []
    for only_splits in [False, True]:

        def trace(v):
            return frozenset(
                (y, b)
                for y, b in children(packed(v))
                if not only_splits or y in split_addresses
            )

        labels = {v: sorted(trace(v)) for v in sorted(low)}
        names = sorted(set(map(str, labels.values())))
        profiles.append({v: names.index(str(x)) for v, x in labels.items()})
    assert approx <= low and all(L[v] == L[v ^ inverse] for L in profiles for v in low)

    def vertices(x):
        v, m = x
        t = m
        while True:
            yield v | t
            if not t:
                break
            t = (t - 1) & m

    whole = cells.copy()

    def collapse(L):
        cells.clear()
        cells.update(whole)
        moves = []
        while True:
            for x in sorted(cells, key=lambda x: (-x[1].bit_count(), x)):
                cf = list(cofaces(*x))
                if len(cf) != 1:
                    continue
                y = cf[0]
                assert not list(cofaces(*y))
                if L and len({L[v] for v in vertices(y)}) > 1:
                    continue
                moves.append([x, y])
                cells.remove(x)
                cells.remove(y)
                break
            else:
                break
        return [moves, sorted(cells)]

    import numpy as np

    # Double each active channel-bit in isolation. For an r-fold mixed
    # indicator its degree-two part (up to a constant) is k(r-k)/2^(r-2).
    x = np.arange(1 << d, dtype=np.int64)
    fees = np.array(values)
    q = np.array(quadratic)
    changes = []
    for u, v in terms:
        r = u.bit_count()
        k = np.bitwise_count((x ^ v) & u).astype(np.int64)
        price = fees + ((k > 0) & (k < r))
        fit = q + ((k * (r - k)) << (d + 2 - r))
        keep = fit == fit.min()
        changes.append(
            [
                u,
                v,
                int(price.min()),
                int(keep.sum()),
                int((keep & (price == price.min())).sum()),
                int(price[keep].max()),
            ]
        )
    return dict(
        addr=addr,
        dim=d,
        fee=p,
        components=C,
        walsh=[[i, str(a)] for i, a in sorted(modes.items()) if a],
        approx=sorted(approx),
        cells=sorted(whole),
        labels=[[v, *[L[v] for L in profiles]] for v in sorted(seen)],
        collapse=[collapse(L) for L in [None, *profiles]],
        perturb=changes,
    )


def run(times, inputs):
    from ..twentynine.rdic import engine
    from .common import past

    _, offers, _ = engine(3)
    rows = past(44, "rdic")[0][1][-1][-1]
    addrs = {tuple(t[0]) for t in rows}
    return [measure(t, offers, addrs) for t in rows if t[3] > t[4] and t[2] == 2]
