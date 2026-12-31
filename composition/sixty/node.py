"""Exact node observations on projected joint groups, using LIX subgroup representatives."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from pathlib import Path

P = list(permutations(range(6)))
ONE = P[0]
SOURCE = Path("artifacts/campaign59/local.json")


@cache
def mul(x, y):
    return tuple(x[j] for j in y)


@cache
def inv(x):
    return tuple(x.index(j) for j in range(len(x)))


def closure(gens):
    G = {ONE}
    q = [ONE]
    for g in q:
        for x in gens:
            r = mul(g, x)
            if r not in G:
                G.add(r)
                q.append(r)
    return frozenset(G)


def normals(H):
    orbit = {x: frozenset(mul(mul(g, x), inv(g)) for g in H) for x in H}
    groups = [frozenset({ONE})]
    for K in groups:
        for orbit_set in set(orbit.values()):
            if orbit_set <= K:
                continue
            L = closure(K | orbit_set)
            if L not in groups:
                groups.append(L)
    return sorted(groups, key=lambda g: (len(g), sorted(g)))


def typ(x):
    orbit = set(range(len(x)))
    cycles = []
    while orbit:
        v = min(orbit)
        n = 0
        while v in orbit:
            n += 1
            orbit.remove(v)
            v = x[v]
        cycles.append(n)
    return "".join(map(str, sorted(cycles, reverse=True)))


@cache
def label(x):
    fixed = 1 + sum({a, b} == {x[a], x[b]} for a, b in combinations(range(6), 2))
    t = mul(x, x)
    return fixed + (0 if mul(t, t) == ONE else 20)


LABELS = sorted(set(map(label, P)))


def force(u, v):
    # Forced smooth mismatch or forced optional cost on a smooth agreement.
    if u == v or {u, v} == {2, 4}:
        return 0, 0
    x, y = u % 20, v % 20
    if x == y or abs(x - y) > 4 or {x, y} == {2, 4}:
        return 1, 0
    assert (x in (1, 8)) != (y in (1, 8))
    return 0, 1


def price(u, v, weight):
    a, b = force(u, v)
    return weight * a + b


def profiles():
    rows = json.loads(SOURCE.read_text())["cosets"]
    assert len(rows) == 55
    for n, G, m, _, nnormal in rows:
        if 8 * m > n:
            continue
        H = closure([P[i] for i in G])
        assert len(H) == n
        groupnormals = normals(H)
        assert len(groupnormals) == 1 + nnormal
        for K in groupnormals[1:]:
            left = set(H)
            hist = []
            quotient = []
            for g in H - K:
                if label(g) != 2:
                    continue
                q = mul(g, g)
                assert mul(q, q) in K

            while left:
                rep = min(left)
                coset = {mul(rep, k) for k in K}
                central = all(mul(mul(h, rep), inv(h)) in coset for h in H)
                order = 1
                y = rep
                while y not in K:
                    order += 1
                    y = mul(y, rep)
                quotient.append([order, central, sorted(map(label, coset))])
                left -= coset
                hist.append(sorted(map(label, coset)))

            def lower(weight, hist=hist):
                return sum(
                    min(sum(price(u, v, weight) for v in group) for u in LABELS)
                    for group in hist
                )

            raw, weighted = lower(1), lower(3)
            if 8 * raw < n or 8 * weighted <= n:
                yield [
                    G,
                    n,
                    len(K),
                    raw,
                    weighted,
                    sorted(hist),
                    sorted(Counter(map(typ, H)).items()),
                    sorted(quotient),
                ]


def sigma(*cycles):
    p = list(ONE)
    for c in cycles:
        for i, j in zip(c, c[1:] + c[:1], strict=True):
            p[i] = j
    return tuple(p)


def sylow():
    # Project onto the transpositions of one square and the remaining segment.
    a, h, c = sigma((0, 1)), sigma((0, 2), (1, 3)), sigma((4, 5))
    z = mul(mul(a, h), mul(a, h))
    H = closure((a, h, c))
    assert len(H) == 16 and z == sigma((0, 1), (2, 3))
    center = [x for x in H if all(mul(x, y) == mul(y, x) for y in H)]
    assert set(center) == {ONE, z, c, mul(c, z)}
    trans = {x for x in H if label(x) == 8}
    assert len(trans) == 3
    involutions = [x for x in H if x != ONE and mul(x, x) == ONE]
    answer = Counter()
    for x, y, t in product(involutions, involutions, center):
        if closure((x, y, t)) != H:
            continue
        images = {ONE: ONE}
        q = [ONE]
        for g in q:
            for u, v in ((a, x), (h, y), (c, t)):
                j = mul(g, u)
                w = mul(images[g], v)
                if j not in images:
                    images[j] = w
                    q.append(j)
                else:
                    assert images[j] == w
        assert set(images.values()) == H
        lost = {u for u in trans if images[u] not in trans}
        changed = {u for u in H if label(u) != label(images[u])}
        assert len(changed) == 2 * len(lost)
        if len(lost) == 1:
            assert lost == {c} and changed == {c, mul(c, z)}
        answer[len(changed)] += 1
    return {str(k): v for k, v in sorted(answer.items())}


def eval_pair(x, y):
    # Raw vertex and rotation values on two lifts of a signed axis permutation.
    def at(a):
        u, invert = a
        nodes = label(u) % 20
        tr = sum(
            1 if u[2 * i] == 2 * i else -1 if u[2 * i] == 2 * i + 1 else 0
            for i in range(3)
        )
        return nodes, (-1) ** invert * tr

    def square(a):
        return mul(a[0], a[0]), 0

    f, t = at(x)
    g, r = at(y)
    e, v = at(square(x))
    d, w = at(square(y))
    S = t + f != r + g
    T = v + e != w + d
    old = (f in (1, 8)) != (g in (1, 8))
    new = (f == 4) != (g == 4)
    return (
        S,
        old,
        new,
        S or old,
        S or new,
        S or T,
        S or T or old,
        t != r,
        t - f != r - g,
    )


def axis():
    groups = {}
    for p in permutations(range(3)):
        parity = sum(i > j for u, i in enumerate(p) for j in p[u + 1 :]) % 2
        for z in product(range(2), repeat=3):
            if (sum(z) + parity) % 2:
                continue
            for c in (0, 1):
                action = tuple(
                    2 * p[i] + (j ^ z[i] ^ c) for i in range(3) for j in range(2)
                )
                groups.setdefault((p, c), []).append((action, c))
    assert all(len(v) == 4 for v in groups.values())
    # Uniform on the common-axis fibre, optionally fixing or correlating inversion.
    modes = {
        "rotations": lambda d, c: c == 0,
        "even_signs": lambda d, c: c == d,
        "free": lambda d, c: True,
    }
    out = {}
    for name, pred in modes.items():
        laws = [
            eval_pair(x, y)
            for (a, c), cell in groups.items()
            if pred(typ(a) == "21", c)
            for x, y in product(cell, repeat=2)
        ]
        sums = [sum(col) for col in zip(*laws, strict=True)]
        out[name] = {
            "size": len(laws),
            "loss": dict(
                zip(
                    (
                        "smooth",
                        "old",
                        "new",
                        "old_joint",
                        "new_joint",
                        "base_and_square",
                        "old_and_square",
                        "singular",
                        "opposite",
                    ),
                    sums,
                    strict=True,
                )
            ),
        }
    return out


def rational():
    from ..fiftynine.nodecurves import coefficients, direct
    from ..lvii_pilot.gln.density import chi, fixed, powers

    data = json.loads(SOURCE.with_name("nodecurves.json").read_text())
    places = sorted({row[0] for vals in data.values() for row in vals["local"]})
    out = []
    for n in (3, 5, 7, 9):
        m = n * n - 2
        if n < 6:
            records = data[str(n)]["local"]
        else:
            models = [coefficients(n, t) for t in (0, 1)]
            records = [[p, *(direct(f, p) for f in models)] for p in places if m % p]
        edges = Counter()
        flagged = []
        for p, x, y in records:
            a, b = (list(powers(w, p, 12)) for w in (x, y))
            assert a == b
            first = p % 8 == 3 and chi(m, p) == 1
            if first:
                flagged.append(p)
            if a[0] == 6 * p or a[0] == 10 * p:
                edges[a[0] // p] += 1
            for j, u in enumerate(a, 1):
                f, g = (fixed(w[-1], j) for w in (x, y))
                active = first and j % 2 == 1
                assert (f != g) == active
                assert (
                    ((f in (1, 8)) != (g in (1, 8))) == active == ((f == 4) != (g == 4))
                )
                assert ((u - 2 * p**j * f) != (u - 2 * p**j * g)) == active
                if j % 2 == 1:
                    assert (6 * p**j < u < 10 * p**j) == active
        out.append(
            {
                "n": n,
                "count": len(records),
                "active": flagged,
                "endpoint6": edges[6],
                "endpoint10": edges[10],
                "new_data": records if n > 5 else [],
            }
        )
    return out


def schedules(r):
    # Pareto front of exact acquisition with arbitrary binary linear questions.
    n = 2 ** (r + 2)
    truth = sum(1 << x for x in range(n) if x % 4 == 3 and x < n - 1)
    cuts = [
        sum(1 << x for x in range(n) if (x & j).bit_count() % 2) for j in range(1, n)
    ]

    @cache
    def front(mask):
        if not truth & mask:
            return ((0, 0),)
        count = mask.bit_count()
        costs = {(count, 0)}
        for left in {mask & cut for cut in cuts} - {0, mask}:
            for (p, j), (q, k) in product(front(left), front(mask ^ left)):
                costs.add((p + q, j + k + count))
        out = []
        for pair in sorted(costs):
            if not out or pair[1] < out[-1][1]:
                out.append(pair)
        return tuple(out)

    f = front((1 << n) - 1)
    assert f == ((n // 4 - 1, 2 * n - 2), (n // 4, 3 * n // 2), (n // 2, n), (n, 0))
    return {
        "r": r,
        "size": n,
        "purchases_and_signs": f,
        "subproblems": front.cache_info().currsize,
    }


def mask_pairs():
    # A common map on the dihedral rotations and their inverted copies.
    M = sigma((0, 2, 1, 3))
    H = sigma((0, 1), (4, 5))
    I = sigma((0, 1), (2, 3), (4, 5))

    def power(x, n):
        z = ONE
        for _ in range(n):
            z = mul(z, x)
        return z

    def wave(j, d, c):
        rot = mul(power(M, j), power(H, d))
        track = mul(rot, power(I, c))
        readings = []
        for k in range(1, 13):
            r = power(rot, k)
            actual = power(track, k)
            t = sum((r[2 * i] == 2 * i) - (r[2 * i] == 2 * i + 1) for i in range(3))
            f = label(actual) % 20
            readings.append((t + f, (j * k) % 2))
        return readings, label(track) % 20

    out = []
    # Free signs c,u,v. Four candidate pairs, first and second rotations are linked.
    for c, u, v in product((0, 1), repeat=3):
        flags = []
        selected = []
        aliases = {}
        for i, (a, b) in enumerate(product((0, 1), repeat=2)):
            d = u ^ (a * c)
            for hi in (0, 2):
                j = (v ^ (b * c)) + hi
                w, f = wave(j, d, c)
                z, g = wave(j + 2 * c, d, c)
                assert w == z
                if f != g:
                    assert {f, g} == {4, 8}
                    selected.append(i)
                if w[0] == (7, 0):
                    flags.append(i)
                if c:
                    old = aliases.setdefault(b, w)
                    assert old[0] == w[0]
                    if not j % 2:
                        assert old == w
                    else:
                        assert (old[1] != w[1]) == bool(a)
        assert len(flags) == 4 * c and len(selected) == 2 * c
        if c:
            assert set(selected) == {2 * u + v} and set(flags) == {v, 2 + v}
        out.append(
            {
                "signs": [c, u, v],
                "must": sorted(set(selected)),
                "flagged": sorted(set(flags)),
            }
        )
    return out


def run():
    return {
        "projections": list(profiles()),
        "sylow": sylow(),
        "axis": axis(),
        "rational": rational(),
        "signs": [schedules(r) for r in range(1, 4)],
        "blind": mask_pairs(),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    arg = cli.parse_args()
    arg.out.write_text(json.dumps(run(), indent=2, sort_keys=True) + "\n")
