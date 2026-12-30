"""Small exact sumsets and sparse-power tests for one Hecke character."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, permutations, product

from .siblings import add, det, nz, primitive, scale, shift


def labels(a, p):
    diag = {(2 * i) % p for i in a}
    rest = {(i + j) % p for i, j in combinations(a, 2)}
    assert len(diag) == len(a) and not diag & rest
    return sorted(diag | rest)


def packings():
    """All unordered packings of five four-blocks on seven points."""
    blocks = [sum(1 << j for j in b) for b in combinations(range(7), 4)]

    def search(prefix, candidates):
        if len(prefix) == 5:
            yield tuple(sorted(prefix))
            return
        for i, b in enumerate(candidates):
            yield from search(
                prefix + (b,),
                [c for c in candidates[i + 1 :] if (c & b).bit_count() <= 2],
            )

    return set(search((), blocks))


@lru_cache(None)
def block(b):
    return tuple(i for i in range(7) if b >> i & 1)


def orbit(system):
    return {
        tuple(sorted(sum(1 << perm[j] for j in block(b)) for b in system))
        for perm in permutations(range(7))
    }


def pairings(b):
    a, c, d, e = block(b)
    return (((a, c), (d, e)), ((a, d), (c, e)), ((a, e), (c, d)))


def row(pair):
    (i, j), (k, l) = pair
    return tuple(int(h in (i, j)) - int(h in (k, l)) for h in range(7))


def certificate(equations):
    """Exhibit a forced equality or a three-term progression."""
    for r in range(1, len(equations) + 1):
        for indices in combinations(range(len(equations)), r):
            for others in product((1, -1), repeat=r - 1):
                signs = (1,) + others
                v = add(
                    *(
                        scale(equations[i], s)
                        for i, s in zip(indices, signs, strict=True)
                    )
                )
                u = sorted(abs(i) for i in v if i)
                if u in ([1, 1], [2, 2], [3, 3], [4, 4], [1, 1, 2]):
                    assert sum(v) == 0
                    return {
                        "signed_rows": [
                            (j + 1) * s for j, s in zip(indices, signs, strict=True)
                        ],
                        "relation": v,
                    }
    raise AssertionError(equations)


def seven():
    live = packings()
    initial = len(live)
    cases = []
    while live:
        system = min(live)
        related = orbit(system)
        assert related <= live
        live -= related
        rules = []
        for choices in product(range(3), repeat=5):
            collisions = [pairings(b)[j] for b, j in zip(system, choices, strict=True)]
            if len({p for pair in collisions for p in pair}) < 10:
                continue
            cert = certificate([row(c) for c in collisions])
            rules.append({"orientations": choices, **cert})
        cases.append(
            {
                "representative": list(map(block, system)),
                "labelled": len(related),
                "ruled_out": len(rules),
                "certificates": rules,
            }
        )
    assert initial == 1050 and sorted(c["ruled_out"] for c in cases) == [50, 78]
    return {"labelled": initial, "cases": cases}


def collision(p, a, powers):
    """All sparse observed multisets agree. Locations per sum are unrestricted."""
    sums = labels(a, p)
    assert len(powers) + 1 == len(sums) and len(powers) >= 2
    table = [[r * s for s in sums] for r in powers]
    cols = [
        scale(det(p, [r[:j] + r[j + 1 :] for r in table]), (-1) ** j)
        for j in range(len(sums))
    ]
    assert all(primitive(c) and not sum(c) for c in cols)

    def read(data, r):
        return add(*(shift(c, r * s) for c, s in zip(data, sums, strict=True)))

    bound = max(sum(max(x, 0) for x in c) for c in cols)

    def positive(sign):
        data = []
        for c in cols:
            v = [max(0, sign * t) for t in c]
            v[0] += bound - sum(v)
            data.append(tuple(v))
        return data

    left, right = positive(1), positive(-1)
    assert all(read(left, r) == read(right, r) for r in powers)
    omitted = next(k for k in range(p) if k not in powers)
    assert read(left, omitted) != read(right, omitted)
    return {
        "prime": p,
        "exponents": a,
        "sums": sums,
        "powers": powers,
        "omitted": omitted,
        "rank": bound,
        "left": [nz(c) for c in left],
        "right": [nz(c) for c in right],
    }


def run():
    # The first d binary words read in base three. No carries in pair sums.
    a = [sum(3**j for j in range(3) if n >> j & 1) for n in range(8)]
    minima = [1, 3, 6, 9, 14, 18, 23, 27]
    rows = []
    for d, goal in enumerate(minima, 1):
        subset = a[:d]
        z = labels(subset, 29)
        assert len(z) == goal
        count = Counter(x + y for x, y in combinations(subset, 2))
        rows.append(
            {
                "d": d,
                "set": subset,
                "sumset": z,
                "size": goal,
                "nondiagonal_multiplicities": sorted(Counter(count.values()).items()),
            }
        )
    q = 23
    composite = [0, 1, 3, 4 + q, 9]
    assert len(labels(composite, 3 * q)) == 15 and len(labels(composite, q)) == 14
    return {
        "small": rows,
        "seven": seven(),
        "sparse": [
            collision(547, [0, 1, 3], powers)
            for powers in ([0, 1, 2, 3, 4], [1, 4, 9, 11, 205])
        ],
        "composite": {
            "period": 3 * q,
            "exponents": composite,
            "sums": labels(composite, 3 * q),
            "after_cubing": labels(composite, q),
        },
    }
