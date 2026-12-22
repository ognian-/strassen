from ..thirtythree.disclosure import signals
from ..thirtytwo.disclosure import coloring
from .common import get
from itertools import combinations, product
from functools import cache


def predicates(g, code, split):
    addresses = sorted({x for x, a, b in g})
    edges = sorted({(a, b) for x, a, b in g})
    ix = {e: i for i, e in enumerate(edges)}
    graphs = dict.fromkeys(addresses, 0)
    for x, a, b in g:
        graphs[x] |= 1 << ix[a, b]

    @cache
    def check(mask):
        return coloring([e for j, e in enumerate(edges) if mask >> j & 1])

    columns = {}
    full = (1 << len(graphs)) - 1
    for j in range(64):
        v = sum(((x >> j) & 1) << i for i, x in enumerate(graphs))
        if v not in (0, full) and v ^ full not in columns:
            columns.setdefault(v, j)

    def rows(m):
        u = 0
        while m:
            i = m & -m
            m -= i
            u |= graphs[addresses[i.bit_length() - 1]]
        return u

    @cache
    def test(m):
        a, b = rows(m), rows(full ^ m)
        if a.bit_count() > b.bit_count():
            a, b = b, a
        return check(b)[0] <= 13 and check(a)[0] <= 13

    # Enumerate truth tables modulo complement. Price by raw inputs,
    # then by degree and number of ANF terms.
    logs = []
    for n in range(1, 5):
        best = None
        for C in combinations(columns, n):
            bins = [full]
            for c in C:
                bins = [q & ~c for q in bins] + [q & c for q in bins]
            if n == 4:
                tables = [1 << i for i in range(16)]
            else:
                tables = range(2, 1 << (1 << n), 2)
            for t in tables:
                m = sum(b for j, b in enumerate(bins) if t >> j & 1)
                if not m or m == full or not test(min(m, full ^ m)):
                    continue
                a = [(t >> i) & 1 for i in range(1 << n)]
                for j in range(n):
                    for i in range(1 << n):
                        if i >> j & 1:
                            a[i] ^= a[i ^ (1 << j)]
                p = [i for i in range(1, 1 << n) if a[i]]
                q = [
                    max(i.bit_count() for i in p),
                    len(p),
                    [columns[c] for c in C],
                    t,
                    p,
                ]
                if not best or q < best[0]:
                    best = [q, check(rows(m)), check(rows(full ^ m))]
        logs.append([n, test.cache_info().currsize, best])
        if best:
            break
    return [len(columns), logs]


def faces():
    out = []
    for a, c, rate, x, y, vals, k, u, v, w, b, other in get("disclosure")["faces"]:

        @cache
        def banks(u, x):
            bits = [
                1 << i for i in range(u.bit_length()) if u >> i & 1 and not x >> i & 1
            ]
            return tuple(x | sum(q) for q in combinations(bits, min(c, len(bits))))

        fees = []
        for path in product(other, repeat=3):
            for t in sorted([a, b, *other]):

                @cache
                def end(u, p):
                    if not p:
                        return [
                            (t & ~u).bit_count()
                            + rate * (t & ~u & 0x55555555).bit_count(),
                            [],
                        ]
                    j = p[0]
                    z, h = min(end(h, p[1:]) for h in banks(u, j))
                    return [z + (j & ~u).bit_count(), [j, *h]]

                fees.append(
                    [
                        path,
                        t,
                        [end(h, path)[0] + (b & ~a).bit_count() for h in banks(a, b)],
                    ]
                )
        assert [min(z) for p, t, z in fees if t == a] == vals
        # First retained bank precedes disclosure of path and terminal.
        # Also compare terminals when the path is fixed in advance.
        for path in [None, *product(other, repeat=3)]:
            data = [r for r in fees if path is None or r[0] == path]
            public = max(min(q) for p, t, q in data)
            hide, j = min((max(q), i) for i, q in enumerate(zip(*(r[2] for r in data))))
            pair = next(
                (
                    [r, s]
                    for r, s in combinations(data, 2)
                    if min(map(max, zip(r[2], s[2]))) > max(min(r[2]), min(s[2]))
                ),
                None,
            )
            out.append([a, c, rate, path, public, hide, banks(a, b)[j], pair])
    return out


def run(times, inputs):
    z = get("disclosure")
    quote = []
    for i, base, rev, rate, fixed, other, late, public in z["incidence"]:
        if i != 9:
            continue
        obs = max(
            min(
                max(arr[j] for j, q in enumerate(rev) if q == p)
                for arr in [fixed, other]
            )
            for p in set(rev)
        )
        assert obs == public
        quote.append([base, rev, rate, late - public, late, public])
    return dict(faces=faces(), quote=quote, harmonics=signals(predicates))
