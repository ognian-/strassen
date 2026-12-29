"""The permutation sign on real six-release status tables. Purely finite chain maps."""

import hashlib
import json
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations, product
from pathlib import Path

from .monodromy import fraction_free_rank

SOURCE = Path(__file__).resolve().parents[3] / "artifacts/campaign57/freezepath.json"
PIN = "0d9483545593eaf22b80c7bfc33aeabd8bd1db0943a2ac605da4bc45a6504486"
SWAP = (1, 0, 2, 3, 4, 5)


def moved(s, p):
    return sum(1 << j for i, j in enumerate(p) if s >> i & 1)


def loops(p):
    left = set(range(len(p)))
    out = []
    while left:
        i = min(left)
        bits = 0
        while i in left:
            left.remove(i)
            bits |= 1 << i
            i = p[i]
        out.append(bits)
    return tuple(out)


def koszul(s, p):
    z = [p[i] for i in range(len(p)) if not s >> i & 1]
    return (-1) ** sum(a > b for a, b in combinations(z, 2))


def incidence(s, i):
    assert not (s >> i & 1)
    return (-1) ** (i - ((s & ((1 << i) - 1)).bit_count()))


def diagonal(h, p):
    cycles = loops(p)
    return {
        i
        for i in range(1 << len(cycles))
        if sum(u for j, u in enumerate(cycles) if i >> j & 1) in h
    }


def trace(h, p, signed=True):
    return sum(
        (-1) ** (len(p) - a.bit_count()) * (koszul(a, p) if signed else 1)
        for a in h
        if moved(a, p) == a
    )


def moebius(h, n):
    t = [int(j in h) for j in range(1 << n)]
    for i in range(n):
        for j in range(1 << n):
            if j >> i & 1:
                t[j] -= t[j ^ (1 << i)]
    return t


def cost(h, n):
    @lru_cache(None)
    def visit(known, values):
        k = 0
        for a in h:
            if a & known == values:
                k += 1
        if not k or k == 1 << (n - known.bit_count()):
            return 0
        return 1 + min(
            max(visit(known | u, values), visit(known | u, values | u))
            for i in range(n)
            if not known & (u := 1 << i)
        )

    d = visit(0, 0)
    return {
        "minimum": d,
        "children": [[visit(1 << i, 0), visit(1 << i, 1 << i)] for i in range(n)],
    }


def columns(h, n, active):
    return {
        s: {
            s | 1 << i: incidence(s, i)
            for i in range(n)
            if not s >> i & 1 and (s, s | 1 << i) in active
        }
        for s in h
    }


def apply_d(z, D):
    v = Counter()
    for s, a in z.items():
        for u, w in D[s].items():
            v[u] += a * w
    return {a: w for a, w in v.items() if w}


def chain_map(h, p, D):
    for s in h:
        lhs = {moved(t, p): a * koszul(t, p) for t, a in D[s].items()}
        rhs = {t: a * koszul(s, p) for t, a in D[moved(s, p)].items()}
        if lhs != rhs:
            return False
    return True


def betti(h, n, D):
    ranks = [
        fraction_free_rank([D[s] for s in h if n - s.bit_count() == i])
        for i in range(n + 1)
    ] + [0]
    return [
        sum(n - s.bit_count() == i for s in h) - ranks[i] - ranks[i + 1]
        for i in range(n + 1)
    ]


def edges(h, n):
    return sorted(
        (s, s | 1 << i)
        for s in h
        for i in range(n)
        if not s >> i & 1 and (s | 1 << i) in h
    )


def shuffles(h):
    E = edges(h, 6)
    assert E == [(24, 56), (36, 44), (44, 60), (56, 60)]
    assert all(moved(s, SWAP) == s for s in h)
    cases = []
    diag = columns(h, 6, E)
    failures = [[s, t, x] for s in sorted(h) for t, x in apply_d(diag[s], diag).items()]
    assert len(failures) == 2
    for flags in product((0, 1), repeat=len(E)):
        act = [e for i, e in enumerate(E) if flags[i]]
        D = columns(h, 6, act)
        if any(apply_d(c, D) for c in D.values()):
            continue
        assert chain_map(h, SWAP, D)
        b = betti(h, 6, D)
        # All six active vertices are fixed. Split by sign before taking kernels.
        signs = {}
        for w in (-1, 1):
            sector = {s for s in h if koszul(s, SWAP) == w}
            signs[w] = betti(sector, 6, D)
        assert all(m == p + q for m, p, q in zip(b, signs[-1], signs[1]))
        assert (
            sum(
                (-1) ** i * (p - q) for i, (p, q) in enumerate(zip(signs[1], signs[-1]))
            )
            == -2
        )
        cases.append({"arrows": act, "betti": b, "plus": signs[1], "minus": signs[-1]})
    assert Counter(sum(r["betti"]) for r in cases) == {2: 3, 4: 5, 6: 1}
    chosen = next(r for r in cases if r["arrows"] == E[:2])
    assert chosen["betti"] == [0, 0, 1, 1, 0, 0, 0]
    fused = diagonal(h, SWAP)
    assert len(fused) == 6
    m = moebius(fused, 5)
    assert m[-1] == -2
    return {
        "naive_d_squared": failures,
        "all": cases,
        "fused_masks": sorted(fused),
        "fused_cost": cost(fused, 5),
        "fused_top": m[-1],
    }


def variation(h, n):
    def one(p):
        a = 0
        total = 0
        for i in p:
            b = a | 1 << i
            total += (a in h) != (b in h)
            a = b
        return total

    c = Counter(one(p) for p in permutations(range(n)))
    return {str(k): v for k, v in sorted(c.items())}


def row(data):
    full = data["profiles"]
    h = {j for j, z in enumerate(full) if z[1] != full[0][1]}
    assert len(full) == 64
    mob = moebius(h, 6)
    info = Counter()
    autos = 0
    nonconstant = 0
    for p in permutations(range(6)):
        if not all(moved(a, p) in h for a in h):
            continue
        autos += 1
        if not all(full[moved(a, p)] == v for a, v in enumerate(full)):
            nonconstant += 1
        t = trace(h, p)
        assert t == moebius(diagonal(h, p), len(loops(p)))[-1]
        assert t == sum(
            c for a, c in enumerate(mob) if c and all(a & l for l in loops(p))
        )
        info[t, trace(h, p, False)] += 1
    return {
        "order": data["release"],
        "masks": sorted(h),
        "top": mob[-1],
        "next": [mob[63 ^ (1 << i)] for i in range(6)],
        "degree": max((i.bit_count() for i, c in enumerate(mob) if c), default=None),
        "cost": cost(h, 6),
        "automorphisms": autos,
        "fail_full_status": nonconstant,
        "signed_unsigned_counts": [[a, b, z] for (a, b), z in sorted(info.items())],
        "variation": variation(h, 6),
    }


def run():
    assert hashlib.sha256(SOURCE.read_bytes()).hexdigest() == PIN
    data = json.loads(SOURCE.read_bytes())
    all_rows = {k: row(v) for k, v in data.items()}
    key = "3.11.shuffle.2"
    r = all_rows[key]
    assert r["order"] == [1, 3, 4, 7, 8, 9] and r["masks"] == [7, 24, 36, 44, 56, 60]
    assert r["automorphisms"] == 2 and not r["fail_full_status"]
    assert r["top"] == 0 and r["next"] == [-1, -1, 0, 0, 1, 0]
    assert r["degree"] == 5 and r["cost"]["minimum"] == 6
    assert r["signed_unsigned_counts"] == [[-2, 0, 1], [0, 0, 1]]
    assert max(map(int, r["variation"])) == 4
    samples = {x[0]: Fraction(x[3]) for x in data[key]["samples"]}
    assert samples[1] != samples[2]
    control = set(all_rows["3.10.euler.2"]["masks"])
    D = columns(control, 6, edges(control, 6))
    assert not any(apply_d(v, D) for v in D.values())
    assert not any(betti(control, 6, D))
    return {
        "archive_sha256": PIN,
        "all_tables": all_rows,
        "key": key,
        "first_cumulants": [str(samples[i]) for i in (1, 2)],
        "cofiber": shuffles(set(r["masks"])),
        "pullback_betti": betti(control, 6, D),
    }
