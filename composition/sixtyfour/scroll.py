"""All active degree-37 trinomials, including a third term in another sector."""

from collections import Counter
from itertools import chain, combinations, permutations
from math import comb, prod

import numpy as np

from ..sixtyone.orbit import P, V
from ..sixtythree.scroll import compositions, failure, last_pair
from ..sixtythree.scroll import rows as two
from ._write import emit


def grouping(k):
    x = compositions(k)
    shift = x[:, 0] * 7 % 33
    b = (x[:, 1:5] - shift[:, None] * V[1][1:5]) % 33
    key = b @ np.array([33**i for i in range(4)], dtype=np.int32)
    best = np.ones(len(x), bool)
    for r in range(1, 5):
        y = np.roll(x[:, :5], -r, axis=1)
        h = y[:, 0] * 7 % 33
        b = (y[:, 1:5] - h[:, None] * V[1][1:5]) % 33
        code = b @ np.array([33**i for i in range(4)], dtype=np.int32)
        best &= key <= code
    x = x[best]
    key = key[best]
    ix = np.argsort(key, kind="stable")
    x = x[ix]
    key = key[ix]
    shift = x[:, 0] * 7 % 33
    g = np.array(
        [
            [sum(1 << t for t, v in V.items() if v[j] + m <= 32) for m in range(38)]
            for j in range(6)
        ],
        dtype=np.int64,
    )
    mask = np.bitwise_and.reduce([g[j, x[:, j]] for j in range(6)])
    mask = (
        (mask << shift.astype(np.int64)) | (mask >> (33 - shift).astype(np.int64))
    ) & ((1 << 33) - 1)
    count = np.diff(np.r_[0, np.flatnonzero(key[1:] != key[:-1]) + 1, len(key)])
    start = np.cumsum(count) - count
    triples = []
    pairs = []
    for size in range(2, max(count) + 1):
        q = start[count == size]
        if len(q) == 0:
            continue
        for i, j in combinations(range(size), 2):
            p = q[(mask[q + i] == mask[q + j]) & (mask[q + i] > 0)]
            pairs.append(np.column_stack((p + i, p + j)))
        for i, j, l in combinations(range(size), 3):
            a, b, c = mask[q + i], mask[q + j], mask[q + l]
            p = q[(((a | b | c) > 0) & ((a | b | c) == ((a & b) | (b & c) | (c & a))))]
            triples.append(np.column_stack((p + i, p + j, p + l)))
    triples = np.vstack(triples)
    return (
        x[triples].tolist(),
        x[np.vstack(pairs)].tolist(),
        np.bincount(count).tolist(),
    )


def rows(x, n):
    r = {}
    for i in range(n + 1):
        for j in range(n - i + 1):
            a, b, c = x
            v0 = i * a[5] + j * b[5] + (n - i - j) * c[5]
            for t, v in V.items():
                r0 = i * a[0] + j * b[0] + (n - i - j) * c[0] + v[0]
                z = r0 // 33 + (v0 + v[5]) // 33
                for k in (1, 2, 3, 4):
                    if z >= n:
                        break
                    z += (i * a[k] + j * b[k] + (n - i - j) * c[k] + v[k]) // 33
                if z >= n:
                    continue
                l = [
                    (i * a[k] + j * b[k] + (n - i - j) * c[k] + v[k]) // 33
                    for k in range(6)
                ]
                l[0] += n - 1 - z
                cost = (
                    comb(n, i)
                    * comb(n - i, j)
                    * prod(
                        33 * r - v[axis]
                        for axis, u in enumerate(l)
                        for r in range(1, u + 1)
                    )
                )
                r.setdefault(r0 % 33, []).append(((i, j, n - i - j), t, cost))
    return sorted(r.values(), key=len)


def pars(row):
    return [next((t for c, t, m in row if c[i]), 0) for i in range(3)]


def wedge(a, b):
    return [
        [(1, tuple(sorted((a[i - 2], b[i - 1]))))] * int(bool(a[i - 2] * b[i - 1]))
        + [(-1, tuple(sorted((a[i - 1], b[i - 2]))))] * int(bool(a[i - 1] * b[i - 2]))
        for i in range(3)
    ]


def poly(row, w):
    m = Counter()
    for c, t, q in row:
        o = [(q, (t,))]
        for i, l in enumerate(c):
            if not l:
                continue
            a, tag = w[i][0]
            if len(w[i]) == 1:
                o = [(k * a**l, u + tag * l) for k, u in o]
            else:
                b, v = w[i][1]
                o = [
                    (k * a**h * b ** (l - h) * comb(l, h), u + tag * h + v * (l - h))
                    for k, u in o
                    for h in range(l + 1)
                ]
        for k, u in o:
            m[tuple(sorted(u))] += k
    return [(v, x) for x, v in m.items() if v]


def v3(k):
    c = 0
    while k % 3 == 0:
        k //= 3
        c += 2
    return c


def reject(m):
    if not m:
        return False
    if len(m) == 1:
        return True
    if len(m) == 2:

        def norm(k, u):
            return (
                k**6
                * 3 ** (3 * sum(P[t] for t in u))
                * 11 ** sum(t % 3 == 2 for t in u)
            )

        return norm(*m[0]) != norm(*m[1])
    v = [(v3(k), sum(P[t] for t in u)) for k, u in m]
    z, q = min((a + b, b) for a, b in v)
    if sum(a + b == z for a, b in v) == 1 and min(b for a, b in v) == q:
        return True

    def v11(k):
        c = 0
        while k % 11 == 0:
            k //= 11
            c += 6
        return c

    e = [v11(k) + sum(t % 3 == 2 for t in u) for k, u in m]
    return e.count(min(e)) == 1


def weight(m):
    h = 0
    while m % 11 == 0:
        m //= 11
        h += 1
    return h, m % 11


def remain(r):
    if not r:
        return set(range(10))
    b = [
        (
            6 * weight(q)[0] + sum(t % 3 == 2 for t in a),
            weight(q),
            prod(a) % 11,
            sum(P[t] for t in a),
        )
        for q, a in r
    ]
    mi = min(t[0] for t in b)
    group = [(c, t, p) for d, c, t, p in b if d == mi]
    if len({c[0] for c, t, p in group}) > 1:
        return set(range(10))
    return {
        a for a in range(10) if not sum(m * t**a * 6**p for (_, m), t, p in group) % 11
    }


def resultant(f, g):
    n, m = max(f), max(g)
    slots = [(j, f) for j in range(m)] + [(j, g) for j in range(n)]
    p = Counter()
    for pi in permutations(range(n + m)):
        sig = (-1) ** sum(a > b for h, a in enumerate(pi) for b in pi[h + 1 :])
        val = [(sig, ())]
        for (j, h), k in zip(slots, pi):
            val = [(a * b, s + t) for a, s in val for b, t in h.get(k - j, [])]
        for a, s in val:
            p[tuple(sorted(s))] += a
    return [(v, x) for x, v in p.items() if v]


def silent(x):
    for t in range(11):
        r = [(u + t * v) % 11 for u, v in zip(x, V[1])]
        if sum(r) > 37:
            continue
        for extra in compositions((37 - sum(r)) // 11).tolist():
            z = [i + 11 * u for i, u in zip(r, extra)]
            if all(
                any(
                    (u + v) % 33
                    for u, v in zip(
                        [i - l for i, l in zip(z, x)], [(s * k) % 33 for k in V[1]]
                    )
                )
                for s in range(33)
            ) and all(
                (sum((n * i + j) // 33 for i, j in zip(z, k)) >= n)
                for k in V.values()
                for n in (1, 2)
            ):
                yield z


def merged(p, n):
    r = {}
    for c, t, m in chain.from_iterable(rows(p, n)):
        h = tuple(
            (sum(a * b for a, b in zip(c, j)) + v) % 33 for j, v in zip(zip(*p), V[t])
        )
        r.setdefault(h, []).append((c, t, m))
    return list(r.values())


def single_chart(x):
    first = rows(x, 1)
    if any(not any(pars(r)[j] for r in first) for j in range(3)):
        return silent_chart(x, first)
    for a, b in combinations(first, 2):
        w = wedge(pars(a), pars(b))
        if not all(w) or not any(reject(m) for m in w):
            continue
        residues = set(range(10))
        for n in range(1, 7):
            for row in first if n == 1 else rows(x, n):
                q = poly(row, w)
                if reject(q):
                    return "cofactor", n
                residues &= remain(q)
                if not residues:
                    return "cofactor-residue", n
        break
    raise AssertionError(x)


def substitute(row, h, k):
    """Substitute (-c_h,c_k) on the first and last terms. Middle coefficient c_k T."""
    out = {}
    for (i, j, l), t, m in row:
        out.setdefault(j, []).append((m * (-1) ** i, (t,) + (h,) * i + (k,) * (l + j)))
    return out


def silent_chart(x, first):
    omitted = pars(first[0]).index(0)
    residues = set(range(10))
    for a, b in combinations(first, 2):
        q = wedge(pars(a), pars(b))[omitted]
        if reject(q):
            return "silent-minor", 1
        residues &= remain(q)
        if not residues:
            return "silent-minor-residue", 1
    if len(first) == 1:
        assert pars(first[0]) == [29, 0, 16]
        polys = [substitute(t, 16, 29) for n in (2, 3) for t in rows(x, n)]
        for f, g in combinations(polys, 2):
            if max(f) > 2:
                continue
            if reject(resultant(f, g)):
                return "resultant", max(max(f), max(g))
    else:
        assert omitted == 0 and set(map(tuple, map(pars, first))) == {
            (0, 8, 2),
            (0, 31, 25),
        }
        if x[0] == [0, 3, 5, 3, 4, 22]:
            square = rows(x, 2)
            assert [
                ((0, 1, 1), 28, 4),
                ((0, 2, 0), 1, 20),
                ((2, 0, 0), 29, 22),
            ] in square
            assert [
                ((0, 0, 2), 25, 20),
                ((0, 1, 1), 31, 10),
                ((0, 2, 0), 4, 14),
                ((2, 0, 0), 32, 22),
            ] in square
            assert reject(
                [
                    (4, (28, 2, 8, 32)),
                    (-20, (1, 2, 2, 32)),
                    (10, (25, 8, 8, 29)),
                    (14, (4, 2, 2, 29)),
                ]
            )
            return "silent-minor", 2
        assert any(
            sorted(t)
            == sorted(
                [
                    ((0, 0, 2), 5, 4),
                    ((0, 2, 0), 17, 10),
                    ((1, 0, 1), 25, 22),
                    ((1, 1, 0), 31, 22),
                ]
            )
            for t in rows(x, 2)
        )
        assert reject([(4, (5, 8, 8)), (10, (17, 2, 2))])
        return "silent-linear", 2
    raise AssertionError(x)


def other_chart(x, y):
    base = two(x, y, 1)
    i, j = next(iter(base.values()))[1][1], next(iter(base.values()))[0][1]
    if any(
        (P[q] - P[t], (q % 3 == 1) - (t % 3 == 1))
        != (P[j] - P[i], (j % 3 == 1) - (i % 3 == 1))
        for (_, q, _), (_, t, _) in base.values()
    ):
        return None
    n, *_ = failure(x, y, i, j)
    if n == 2:
        return None
    if not n:
        n = last_pair(i, j, x, y)[4]
    assert 3 <= n <= 5
    log = []
    for z in silent(x):
        square = merged((x, y, z), 2)
        mixed = [t for t in square if any(c[2] for c, k, l in t)]
        if any(
            len(t) == 1
            or (
                len(t) == 2
                and t[0][2] != t[1][2]
                and (t[0][1], t[1][1]) in [(l[0][1], l[1][1]) for l in base.values()]
            )
            for t in mixed
        ):
            log.append([z, "square"])
            continue
        p = (x, y, z)
        terms = merged(p, n)
        if not any(
            min(c[2] for c, k, l in t) == 0 and max(c[2] for c, k, l in t) >= 3
            for t in terms
        ):
            log.append([z, "untouched"])
            continue
        assert z == [5, 5, 4, 0, 1, 22]
        assert {tuple(pars(t)) for t in merged(p, 1)} == {(8, 2, 0), (31, 25, 0)}

        def dyad(n, p=p):
            (row,) = merged(p, n)
            assert all(c[2] in (0, 3) for c, t, m in row)
            d = {}
            for (a, b, c), t, m in row:
                d.setdefault(c // 3, []).append(
                    (m * (-1) ** a, (t,) + (2,) * a + (8,) * (b + c))
                )
            return d

        res = resultant(dyad(3), dyad(4))
        a = remain([(1, (2, 31)), (-1, (8, 25))])
        b = remain(res)
        assert not a & b
        log.append([z, "resultant", sorted(a), sorted(b)])
    return [x, y, n, log]


def run():
    x, y, bins = grouping(37)
    single = Counter(single_chart(u) for u in x)
    doubles = [v for a, b in y if (v := other_chart(a, b)) is not None]
    assert len(x) == 2479 and len(y) == 1294 and len(doubles) == 7
    return {
        "class_sizes": bins,
        "three_terms": len(x),
        "same_sector": sorted(single.items()),
        "active_pairs": len(y),
        "second_pass": doubles,
    }


if __name__ == "__main__":
    emit(run)
