"""Exchange two families of planes and compare three-board prices."""

from itertools import product

from ._triangle import S, box, decode, subsets
from .planes import partitions
from .triangles import reveal


def placed(prefix):
    return {
        "parents": len(set(prefix.values())),
        "leaves": len(prefix),
        "paths": reveal([(p, q) for q, p in prefix.items()]),
    }


def crossed(k):
    rows, cols = partitions()
    family = tuple(product(rows, repeat=k))
    bars = tuple(product(cols, repeat=k))
    e, f = (rows[0],) * k, (rows[1],) * k
    first = tuple(map(decode, ("acd", "adf", "abe", "bce")))
    second = tuple(map(decode, ("bcd", "bde", "adf", "aef")))
    assert first[0] != second[1] and first[1] != second[0]
    paths = {}

    def place(w):
        assert w not in paths
        paths[w] = tuple(subsets(t, 2)[0] for t in w)

    def bind(w, v):
        paths[w] = paths[v] = tuple(
            subsets(x & y, 2)[0] for x, y in zip(w, v, strict=True)
        )

    for a, h in product(family, family):
        if a == h and a in (e, f):
            continue
        r = h == e or a == f
        c = h == f or a == e
        assert not (r and c)
        for t in cols if c else rows:
            if (h == e and t == first[0]) or (h == f and t == second[0]):
                continue
            if (a == e and t == first[1]) or (a == f and t == second[1]):
                continue
            place((t, *a, *h))
    for origin, (u, v, w, bad) in ((e, first), (f, second)):
        assert S[u] | S[v] | S[w] | S[bad] == 511
        last = [(t, *origin, *origin) for t in (w, bad)]
        for t in last:
            place(t)
        bind(*last)
        n = 0
        for z in bars:
            l, r = (u, *z, *origin), (v, *origin, *z)
            place(l)
            place(r)
            if all((t & x).bit_count() >= 2 for t, x in zip(z, origin, strict=True)):
                n += 1
                bind(l, r)
        assert n == 2**k
    d = 2 * k + 1
    assert len(paths) == 3**d + 2 and len(set(paths.values())) <= 3**d - 2 ** (k + 1)
    if k <= 2:
        union = 0
        for w in paths:
            union |= box(w)
        assert union.bit_count() == 9**d
    return paths


REQUIRES = ("triangles", "triangle_reverse", "planes", "nine")

# Upper witnesses found by adding parents and minimizing a binary cover.
# The first six letters of each line give the three purchases in sequence.
SEEDS = {
    9: """
ababab abdabdabf abdabfabe abeabeabd abfabdabe abfabfabf
ababcd abdabfbcd abdabfcdf abeabecde abeabecdf abfabdacd abfabdcde
abcdab abdcdeabf abdcdfabd abebcdabd abecdfabe abfcdeabe abfcdfabf
abcdcd abdacdcdf abdcdecdf abdcdfcde abeacdbcd abebcdcde abecdfcdf abfbcdacd abfcdebcd
cdabab acdabeabf bcdabeabd cdeabeabf cdeabfabe cdfabfabe
cdabcd acdabecde bcdabecdf cdeabecde cdeabfbcd cdfabeacd cdfabfbcd
cdadad cdeadfadf cdfadeabd cdfadfadf
cdcdab bcdacdabe bcdcdeabe cdebcdabf cdfbcdabd cdfbcdabe cdfcdfabe
cdcdcd acdbcdcdf bcdbcdbcd cdebcdcdf cdecdfbcd cdfbcdcde cdfcdfbcd
""",
    10: """
ababab abdabeabe abdabeabf abeabdabf abeabeabe abfabfabf
ababcd abdabecde abdabfacd abeabeacd abfabdacd abfabecde
abadbd abdadfbde abfadfbde
abcdab abdbcdabd abdcdfabf abebcdabe abfacdabf abfcdeabf
abcdcd abdacdacd abdbcdbcd abdbcdcdf abecdeacd abfbcdcde abfcdfacd
cdabab acdabeabf bcdabdabf bcdabfabe cdeabfabd cdfabdabf cdfabfabe
cdabcd acdabdacd acdabfcde cdeabeacd cdeabfbcd cdeabfcdf cdfabeacd
cdbebe cdebdebde cdfbdebde
cdcdab acdbcdabf cdeacdabd cdeacdabe cdecdeabf cdfacdabd cdfcdfabf
cdcdcd acdacdcde bcdcdeacd cdeacdbcd cdeacdcdf cdfbcdacd cdfcdfacd
""",
    13: """
ababab abdabeabe abeabeabe abfabdabf abfabeabd
ababcd abdabebcd abfabecde abfabecdf abfabfacd
abadbd abfadfbde
abcdab abdbcdabe abfbcdabd abfbcdabe abfcdfabf
abcdcd abdbcdbcd abfbcdcde abfbcdcdf abfcdfacd
bdadbe bdeadfbce bdeadfbef
bdbead bdebceadf bdebefadf
beadad bdeabdadf bdeacdacd bdeadfabd
cdabab acdabdabf acdabfabd cdfabeabf
cdabcd acdabdacd acdabecdf acdabfcde cdeabebcd
cdbebe cdeabeabe acdbdebde
cdcdab acdacdabe acdcdeabf acdcdfabf cdebcdabe
cdcdcd acdacdcde acdcdeacd acdcdfacd cdebcdbcd
""",
    14: """
ababab abfabdabf abfabeabe abfabeabf
ababcd abfabdacd abfabecde abfabfacd
abadbd abfadfbde
abcdab abfbcdabd abfcdeabf abfcdfabf
abcdcd abdbcdbcd abfacdacd abfbcdcde abfcdeacd
bdadbe bdeabdabe bdeadfbce bdeadfbef
bdbead bdeabeabd bdeabeacd bdebceadf
beadad bdeacdadf bdeadfabd bdeadfadf
bebebe bdeabebce bdeabebef bdebceabe
cdabab acdabdabf acdabfabe acdabfabf
cdabcd acdabdacd acdabfacd acdabfcde
cdbebe acdbdebde
cdcdab acdacdabe acdacdabf acdcdeabf
cdcdcd acdacdcde acdcdeacd acdcdfacd cdebcdbcd
""",
}


def compose(inputs):
    import json

    def load(name):
        return json.loads((inputs / (name + ".json")).read_text())

    def translated(m):
        return [tuple(tuple(decode(t) for t in e) for e in z) for z in m]

    def attach(one, bank):
        pp = sorted({p for p, w in one})
        assert len(pp) == len(bank)
        return [
            (v + p, x + w)
            for i, v in enumerate(pp)
            for y, x in one
            if v == y
            for p, w in bank[i]
        ]

    def add(a):
        e = len({p for p, w in a})
        if e not in plans or len(plans[e]) > len(a):
            plans[e] = a

    def seed(s):
        for line in s.strip().splitlines():
            y, *z = line.split()
            p = tuple(decode(y[i : i + 2]) for i in range(0, 6, 2))
            for w in z:
                yield p, tuple(decode(w[i : i + 3]) for i in range(0, 9, 3))

    plans = {}
    one = [
        translated(
            [
                (("ab",), ("abe",)),
                (("ab",), ("abf",)),
                (("cd",), ("acd",)),
                (("cd",), ("cde",)),
            ]
        ),
        [((subsets(t, 2)[0],), (t,)) for t in partitions()[0]],
    ]
    assert all(
        len({j for p, (x,) in a for j in range(9) if S[x] >> j & 1}) == 9 for a in one
    )
    tri = load("triangles")
    two = {
        x["parents"]: translated(x["paths"]) for x in tri[:2] + load("triangle_reverse")
    }
    for q in one:
        for u in product(one, repeat=len({p for p, w in q})):
            a = attach(q, u)
            e = len({p for p, w in a})
            if e not in two or len(two[e]) > len(a):
                two[e] = a
    assert [len(two[t]) for t in range(4, 10)] == [15, 13, 12, 11, 10, 9]
    for q in one:
        for u in product(two.values(), repeat=len({p for p, w in q})):
            add(attach(q, u))
    for q in two.values():
        for u in product(one, repeat=len({p for p, w in q})):
            add(attach(q, u))
    baseline = sorted((k, len(v)) for k, v in plans.items())
    add(translated(tri[2]["paths"]))
    add(translated(load("planes")["odd"][0]["paths"]))
    for k, s in SEEDS.items():
        a = list(seed(s))
        assert len({p for p, w in a}) == k
        add(a)
    out = []
    for k in (1, 2, 3):
        q = crossed(k)
        out.append([2 * k + 1, len(set(q.values())), len(q)])
        if k == 1:
            add([(p, w) for w, p in q.items()])
    return plans, baseline, out


def run(times, inputs):
    import json

    nine = json.loads((inputs / "nine.json").read_text())
    plans, baseline, totals = compose(inputs)
    table = []
    record = []
    for e in range(8, 28):
        price = max(27, 54 - (5 * e) // 3, 69 - (10 * e) // 3)
        low = max(
            price,
            55
            if e == 8
            else nine["lower"]
            if e == 9
            else 29
            if e <= 24
            else 28
            if e <= 26
            else 27,
        )
        r = min(range(8, e + 1), key=lambda j: len(plans[j]))
        best = plans[r]
        union = 0
        for p, q in best:
            union |= box(q)
            assert all(
                x.bit_count() == 2 and y.bit_count() == 3 and x & y == x
                for x, y in zip(p, q, strict=True)
            )
        assert union.bit_count() == 729 and low <= len(best)
        table.append([e, price, low, len(best), r])
        if e == r:
            record.append({"parents": r, "leaves": len(best), "paths": reveal(best)})
    return {
        "by_slices": baseline,
        "bounds": table,
        "controllers": record,
        "crossed": totals,
    }
