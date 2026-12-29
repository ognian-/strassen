"""Positive power traces of known weights on full first-return layers."""

import hashlib
import json
from collections import Counter
from itertools import combinations, pairwise, product
from math import gcd, lcm, prod
from pathlib import Path

ARCHIVE = (
    Path(__file__).resolve().parents[3] / "artifacts/campaign57_pilot/calendar.json"
)
PIN = "4cd858f199d28f551e3c99ec47b39773b141cc8e1c18713fab4f885d1968f1b5"


def polynomial(roots):
    coeff = [1]
    for r in roots:
        coeff = [a - b * r for a, b in zip([0] + coeff, coeff + [0], strict=True)]
    return coeff


def value(A, x):
    return sum(a * x**i for i, a in enumerate(A))


def qbin(q, n, k):
    if k > n:
        return 0
    a, b = (
        prod(q ** (n - i) - 1 for i in range(k)),
        prod(q ** (i + 1) - 1 for i in range(k)),
    )
    assert not a % b
    return a // b


def factors(q, d, start=1):
    return [
        q ** (start * i + i * (i - 1) // 2) * prod(q**j - 1 for j in range(1, i + 1))
        for i in range(d)
    ]


def newton(q, d, start=1):
    """Check the two unimodular operations on the original d by d trace matrix."""
    D = factors(q, d, start)
    A = [[q ** ((start + i) * j) for j in range(d)] for i in range(d)]
    for i in range(d):
        f = polynomial(q**j for j in range(i))
        assert f[i] == 1
        for j in range(d):
            coeff = sum(a * A[k][j] for k, a in enumerate(f))
            assert coeff == (
                D[i] * q ** (start * (j - i)) * qbin(q, j, i) if j >= i else 0
            )
    assert all(not b % a for a, b in pairwise(D))
    return D


def omega(q, d):
    f = polynomial(q**i for i in range(1, d))
    assert f[-1] == 1 and all(f)
    T = [value(f, q**r) for r in range(1, 2 * d + 2)]
    D = factors(q, d)
    assert T == [0] * (d - 1) + [
        D[-1] * qbin(q, r - 1, d - 1) for r in range(d, 2 * d + 2)
    ]
    return {"q": q, "dimension": d, "smith": D, "coefficients": f, "traces": T}


def divisors(n):
    return [i for i in range(1, n + 1) if not n % i]


def cycles(n):
    """Expand first-return layers into signed regular polygons, by subtraction."""
    sub = {}
    for d in divisors(n):
        A = Counter({d: 1})
        for i, v in sub.items():
            if not d % i:
                A.subtract(v)
        sub[d] = {i: v for i, v in A.items() if v}
    return sub


def ramanujan(d, t, parts):
    return sum(j * c for j, c in parts[d].items() if t % j == 0)


def trace(L, q, parts, data, t):
    return sum(value(data[d], q**t) * ramanujan(d, t, parts) for d in divisors(L))


def projector_prices(q, d, e, horizon):
    """Exact minimax scalar, without factoring. Times 1,...,horizon."""
    assert horizon >= d + e and e >= 0 and d > 0
    T = range(1, horizon + 1)
    price = 1
    for J in combinations(T, d - 1):
        a = [prod(abs(q**i - q**j) for j in J) for i in T if i not in J]
        for v in combinations(a, len(a) - e):
            price = lcm(price, gcd(*v))
    return price


def earliest(q, d, e):
    return q ** (d * (d - 1) // 2 + e * (d - 1)) * lcm(
        *(prod(q**i - 1 for i in t) for t in combinations(range(1, d + e), d - 1))
    )


def cheapest(q, d, e):
    return factors(q, d)[-1] * q ** (e * (d - 1))


def surviving(q, d, e):
    a = earliest(q, d, e)
    b = cheapest(q, d, e)
    if e == 1:
        assert a == b * sum(q**i for i in range(d))
    assert a % b == 0
    last = d * (e + 1)
    series = [projector_prices(q, d, e, h) for h in range(d + e, last + 1)]
    assert series[0] == a and series[-1] == b
    assert all(not v % w for v, w in pairwise(series))
    if last > d + e:
        assert series[-2] > b
        f = polynomial(q**i for i in range(1, d))
        before = gcd(*(value(f, q**j) for j in range(1, last) if j % d))
        assert b % before
    return [q, d, e, series]


def profile(t, d):
    return [t**j for j in range(d)]


def recover(nodes, values, scale):
    """Integer Lagrange map when scale clears every denominator of this square read."""
    coeff = [0] * len(nodes)
    for i, x in enumerate(nodes):
        other = nodes[:i] + nodes[i + 1 :]
        den = prod(x - t for t in other)
        assert scale % den == 0
        for k, c in enumerate(polynomial(other)):
            coeff[k] += c * values[i] * (scale // den)
    return coeff


def calendar(panel, L, q, d):
    Q = q**L
    parts = cycles(L)
    lengths = list(parts)
    doc = panel[str(L)]
    assert doc["support"]["layers"] == len(lengths)
    # Recover the multiplicity vectors of the named primitive layers.
    # These are deterministic signed test coefficients, not observed orbit counts.
    data = {t: [(3 * t + 5 * i**2) % 11 - 4 for i in range(d)] for t in lengths}
    atoms = doc["support"]["atoms"]
    assert set(atoms) == {j for j in lengths if len(divisors(j)) == 2}
    scale = earliest(Q, d, 1)

    def trial(erased):
        diagonal = {}
        read = 0
        for t in lengths:
            times = [t + L * i for i in range(d + 1) if t + L * i != erased][:d]
            nodes = [q**i for i in times]
            vals = [trace(L, q, parts, data, i) for i in times]
            diagonal[t] = recover(nodes, vals, scale)
            read += d
        reg = {}
        for t in lengths:
            v = [L * a for a in diagonal[t]]
            for i, u in reg.items():
                if not t % i:
                    v = [a - i * b for a, b in zip(v, u, strict=True)]
            assert all(a % t == 0 for a in v)
            reg[t] = [a // t for a in v]
        got = {
            t: [sum(reg[b][j] for b in lengths if not b % t) for j in range(d)]
            for t in lengths
        }
        assert got == {k: [L * scale * c for c in v] for k, v in data.items()}
        return read

    count = 0
    for j in lengths:
        for i in range(d + 1):
            assert trial(j + i * L) == d * len(lengths)
            count += 1
    # A full regular L-cycle is the sum of *all* primitive layers in the named board.
    w = polynomial(Q**j for j in range(1, d))
    crit = {t: w for t in lengths}
    seq = [trace(L, q, parts, crit, t) for t in range(1, (d + 1) * L + 1)]
    assert [i + 1 for i, x in enumerate(seq) if x] == [L * d, L * (d + 1)]
    assert seq[L * d - 1] == L * factors(Q, d)[-1]
    price = L * cheapest(Q, d, 1)
    return {
        "period": L,
        "weights": d,
        "q": q,
        "rank": d * len(lengths),
        "one_omission_cases": count,
        "rational_until": L * (d + 1),
        "best_until": 2 * L * d,
        "early_scalar": L * scale,
        "best_scalar": price,
        "extra_ratio": L * scale // price,
        "regular_change_of_basis": [
            [parts[j].get(i, 0) for i in lengths] for j in lengths
        ],
    }


def projective(q):
    # Ordered triples over the ground field in an r-dimensional ambient space, r=3.
    a = range(q)

    def det(x, y, z):
        return sum(x[i] * (y[i - 2] * z[i - 1] - y[i - 1] * z[i - 2]) for i in range(3))

    total = sum(
        bool(det(x, y, z) % q) for x, y, z in product(product(a, repeat=3), repeat=3)
    )
    assert total == (q**3 - 1) * factors(q, 3)[-1]
    return {"full_rank": total, "projective": total // (q**3 - 1)}


LEGACY = {
    "theory202-a2-dl-count-theorem.json": "03eff37f2ecedeebafeff972121c2e2dec00b1e7ef130537380a2dfaad9b5e30",
    "theory202-a2-dl-q2.json": "7a17a87e68b3ee7988e7e855978b2db7d9244b114cd8d15f7c8fc49d0ad0bd79",
    "theory202-a2-dl-q3.json": "88198b242af7d1cfd700a0c8d8de8cb2fcfd8bc086f89702f6d7600c65c932c1",
}


def old_panel(root):
    for name, pin in LEGACY.items():
        assert hashlib.sha256((root / name).read_bytes()).hexdigest() == pin
    counts = json.loads((root / "theory202-a2-dl-count-theorem.json").read_bytes())
    for q in (2, 3):
        data = json.loads((root / f"theory202-a2-dl-q{q}.json").read_bytes())[
            "brute_rank_control"
        ]
        row = projective(q)
        assert (
            data["full_rank_triples"] == row["full_rank"]
            and data["projective_orbits"] == row["projective"]
        )
        for z, t in zip(counts[f"q{q}"], omega(q, 3)["traces"], strict=True):
            assert z["points"] == t == z["cohomological_trace"]
    return list(LEGACY)


def run():
    assert hashlib.sha256(ARCHIVE.read_bytes()).hexdigest() == PIN
    boards = json.loads(ARCHIVE.read_bytes())["clocks"]
    H = boards["70"]["support"]
    assert [2, 7, 5] in H["atom_images_preserving_table"]
    parts = cycles(70)
    gaps = [ramanujan(5, j, parts) - ramanujan(7, j, parts) for j in range(1, 11)]
    assert gaps == [0, 0, 0, 0, 5, 0, -7, 0, 0, 5]
    for a, d, t in product((2, 3, 4, 5, 9), range(1, 10), range(1, 5)):
        newton(a, d, t)
    return {
        "legacy": LEGACY,
        "clock_sha256": PIN,
        "projective": {str(q): projective(q) for q in (2, 3)},
        "power_checks": 180,
        "late": [omega(q, d) for q in (2, 3) for d in range(2, 7)],
        "horizon": [
            surviving(q, d, e) for q in (2, 3) for d in range(1, 6) for e in range(3)
        ],
        "calendar": [calendar(boards, L, 2, 3) for L in (36, 60, 70)],
        "five_minus_seven": gaps,
    }
