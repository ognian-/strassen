"""Glues on the actual cyclotomic coefficient lattice and genus-two correction."""

from collections import Counter
from itertools import combinations, product
from math import isqrt
from time import perf_counter

from ..lvii_pilot.gln import density as d


def partitions(n, least=1):
    if not n:
        yield ()
    for i in range(least, n + 1):
        for p in partitions(n - i, i):
            yield (i, *p)


def decode(q, s, t, bit):
    """s,t subtract the constant 1 + q^(2k) from each smooth count."""
    found = set()
    for cyc in partitions(6):
        f, e = d.fixed(cyc, 1), d.fixed(cyc, 2)
        if bit != (f in (1, 8)):
            continue
        b, b2 = s - f * q, t - e * q * q
        if not (-2 * q <= b <= 6 * q and -2 * q * q <= b2 <= 6 * q * q):
            continue
        if (b - f) % 2:
            continue
        m, r = divmod(b * b + 2 * q * q - b2, 2 * q)
        if r or m < 0 or isqrt(m) ** 2 != m:
            continue
        found.add((f, e, b, m))
    if len(found) != 1:
        raise ValueError(f"{len(found)} admissible corrections")
    return found.pop()


def nodes():
    checks = []
    classes = {}
    counts = Counter()
    q = 7
    # Hold the leading three coefficients fixed, vary the cubic and lower terms.
    for a0, a1, a2, a3 in product(range(q), repeat=4):
        curve = (a0, a1, a2, a3, 0, 0, 1)
        try:
            a, b, cyc = d.counts(curve, q)
        except ValueError:
            continue
        s, t = d.powers((a, b, cyc), q, 2)
        f = d.fixed(cyc, 1)
        counts[f] += 1
        assert decode(q, s, t, f in (1, 8)) == (f, d.fixed(cyc, 2), b, a * a)
        classes.setdefault(s, {}).setdefault(f, [curve, cyc, a, b, t])
    # Choose the widest collision at one smooth count.
    s = max(sorted(classes), key=lambda j: len(classes[j]))
    collision = [(f, *r) for f, r in sorted(classes[s].items())]
    for q in (7, 13, 19, 31, 37, 43):
        for c in (1, 2):
            curve = d.cubic(c)
            try:
                a, b, cyc = d.counts(curve, q)
            except ValueError:
                continue
            values = list(d.powers((a, b, cyc), q))
            f = d.fixed(cyc, 1)
            assert decode(q, *values[:2], f in (1, 8)) == (f, d.fixed(cyc, 2), b, a * a)
            checks.append([q, c, a, b, cyc, values])
    return {
        "seven": sorted(counts.items()),
        "same": s,
        "examples": collision,
        "cubic": checks,
    }


def columns(p, h):
    n = p**h
    rows = [(1,) * n]
    for i in range(1, h + 1):
        unit = p ** (i - 1)
        for r in range((p - 1) * unit):
            rows.append(
                tuple(
                    unit * (p * (j % (p * unit) == r) - (j % unit == r)) % n
                    for j in range(n)
                )
            )
    return rows


def early(p, h, a):
    n = p**h
    C = columns(p, h)
    r = n // p
    u, v = C[r], C[r + 1]
    mark = tuple(r for _ in range(n))
    defect = tuple(0 for _ in range(n))
    # Detection at the final level. The case p=2,h=2 is deliberately different.
    sizes = []

    def killed(t):
        return all(x % n == 0 for x in t)

    for k in range(p):
        for l in range(p):
            x = [(k * i + l * j) % n for i, j in zip(u, v, strict=True)]
            if killed(x):
                sizes.append((k, l))
    assert sizes == [(0, 0)]
    deltas = []
    for c in (defect, mark):
        cheap = []
        for i, j in product(range(p), repeat=2):
            w = [(c[k] + i * u[k] + j * v[k]) % n for k in range(n)]
            if len(set(w)) == 1 and not w[0] % (n // p**a):
                cheap.append((i, j))
        deltas.append(cheap)
    rank = 0
    pairs = []
    for i in range(r):
        for j in range(i):
            if (i - j) % (r // p) == 0:
                pairs.append((j, i))
    if p > 2 or h > 2:
        # Distinct residues 0 and 1 are independent on sibling differences.
        M = [((u[i] - u[j]) // r % p, (v[i] - v[j]) // r % p) for i, j in pairs]
        assert any((x * w - z * y) % p for (x, y), (z, w) in product(M, repeat=2))
        rank = 2
    else:
        rank = 1
    return {"p": p, "height": h, "a": a, "sibling_rank": rank, "repairs": deltas}


def panel(p):
    n = p * p
    # A and B here index parent cells. Each parent carries p underlying sites.
    root, *_ = columns(p, 2)
    assert root == (1,) * n
    C = columns(p, 2)
    u, v = C[p][:p], C[p + 1][:p]
    assert u == (n - p,) + (0,) * (p - 1)
    assert v == (0, n - p) + (0,) * (p - 2)
    signature = []
    labels = set()
    histories = set()
    lifts = set()
    for x, y, z in product(range(p), repeat=3):
        q = tuple((p * z - x * i - y * j) % n for i, j in zip(u, v, strict=True))
        before = tuple((q[i] - q[2]) // p % p for i in (0, 1))
        assert before == (x, y)
        after = before if z == 0 else ()
        labels.add(after)
        histories.add((before, after))
        for s in (1, p, n):
            w = [(q[i] + x * u[i] + y * v[i]) % n for i in range(p)]
            legal = len(set(w)) == 1 and not w[0] % (n // s)
            assert legal == (not z or s > 1)
            if legal:
                lifts.add((s, before))
    for k, l in product(range(p), repeat=2):
        patched = [(p + k * i + l * j) % n for i, j in zip(u, v, strict=True)]
        visible = (patched[0], patched[1], sum(patched) % n)
        signature.append(tuple(int(t == 0) for t in visible))
    assert (1, 1, 1) not in signature
    assert all(
        any(v[i] and v[j] for v in signature) for i, j in combinations(range(3), 2)
    )
    return {
        "p": p,
        "early": len(lifts) // 3,
        "late": len(labels),
        "successive": len(histories),
        "row_signatures": sorted(Counter(signature).items()),
    }


def chart(p, a):
    n = p * p
    unit = n // (p**a)

    def norm(w):
        shift = w[0] // unit * unit
        return tuple((j - shift) % n for j in w)

    C = [c[:p] for c in columns(p, 2)]
    zero = (0,) * p

    def images(gens):
        B = {zero}
        for z in gens:
            if norm(z) in B:
                continue
            B = {norm([w[i] + k * z[i] for i in range(p)]) for k in range(n) for w in B}
        return B

    Q = images(C)
    H = images(C[p : p + 2])
    mark = norm((p,) * p)
    assert len(Q) == p ** (p + 1 - a)
    measurements = []
    for denominator in (1, p, n, n * p):
        K = {norm([denominator * j for j in v]) for v in Q}
        lost = images([*K, *H])
        measurements.append([len(Q) // len(K), len(Q) // len(lost), mark not in lost])
    return {"prime": p, "lattice": p**a, "images": measurements}


def rectangle(p):
    # Nine labels, four active mixed differences and five free gauges.
    # Work in one F_p layer. Test every table for p=2 and p=3.
    result = Counter()
    for x in product(range(p), repeat=9):
        mixed = tuple(
            (x[i + j] - x[i] - x[j] + x[0]) % p for i in (3, 6) for j in (1, 2)
        )
        rev = tuple(
            (x[i + j] - x[j] - (x[i] - x[0])) % p for i in (3, 6) for j in (1, 2)
        )
        assert mixed == rev
        result[mixed] += 1
    assert len(result) == p**4 and set(result.values()) == {p**5}
    return {"p": p, "mixed": len(result), "gauge": result[(0,) * 4]}


def run(times, inputs):
    begin = perf_counter()
    correction = nodes()
    times["curves"] = perf_counter() - begin
    return {
        "nodes": correction,
        "charts": [chart(p, a) for p in (2, 3) for a in range(3)],
        "rectangles": [rectangle(p) for p in (2, 3)],
        "damaged": [panel(p) for p in (3, 5, 7)],
        "mark": [
            early(p, h, a)
            for p, h in [(2, 2), (2, 3), (3, 2), (2, 5), (3, 3), (5, 2)]
            for a in range(h + 1)
        ],
    }
