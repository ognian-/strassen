"""LX. Gaussian apertures, dated commutants, and a hidden history."""

import argparse
import json
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import pairwise
from math import comb, gcd, sin, tau
from pathlib import Path

SPLIT = {5: (2, 1), 13: (3, 2), 17: (4, 1), 29: (5, 2), 37: (6, 1), 41: (5, 4)}
TICKS = 10**18


def arctan(r):
    assert 0 < r <= Q(1, 2)
    s = sum((-1) ** i * r ** (2 * i + 1) / (2 * i + 1) for i in range(36))
    return s, s + r**73 / 73


def phase(p):
    """Certify a one-tick bracket from rational alternating series."""
    A, B = SPLIT[p]
    assert A * A + B * B == p
    l, h = arctan(Q(1, 5))
    u, v = arctan(Q(1, 239))
    lo, hi = 4 * l - v, 4 * h - u
    r = Q(B, A)
    reflected = r > Q(1, 2)
    x, y = arctan(Q(1 - r, 1 + r) if reflected else r)
    x, y = x / hi, y / lo
    if reflected:
        x, y = 1 - y, 1 - x
    neg = x > Q(1, 2)
    assert neg or y < Q(1, 2)
    if neg:
        x, y = 1 - y, 1 - x
    a = int(x * TICKS)
    assert a < TICKS * x < TICKS * y < a + 1
    assert (
        min(
            min(k, -k % (TICKS // 10))
            for j in range(1, 81)
            for k in [j * a % (TICKS // 10)]
        )
        > 10**4
    )
    return a, -1 if neg else 1


def partition(a, n, q, r):
    ends = sorted({(c - j * a) % n for c in (0, q) for j in range(r + 1)} | {0, n})
    return [
        (lo, hi, tuple(int((lo + j * a) % n < q) for j in range(r + 1)))
        for lo, hi in pairwise(ends)
    ]


def joint(a, n, q, r):
    support = sorted({j * a % n for j in range(r + 1)}) + [n]
    return sum(max(0, y - x - n + q) for x, y in pairwise(support))


def alternating(a, n, q, r):
    """Length of 1010... with r transitions."""
    b = n // 2 - a
    if r % 2:
        return max(0, min(a, q, n - q) - (r - 1) * b)
    return max(0, min(q, n - a) - max(r * b, q - a + (r - 2) * b))


def check_law(a, n, q, r, details=False):
    """All scalar work on integer ticks, including coincidences."""
    hist = Counter()
    for l, h, w in partition(a, n, q, r):
        hist[w] += h - l
    R = joint(a, n, q, r)
    C = joint(a, n, q, r - 1)
    bits = defaultdict(list)
    z = Counter()
    for w, t in hist.items():
        # Require the same observer at *all* dates.
        z[2 * int(all(w[:-1])) + 2 * int(all(w[1:]))] += t
        bits[tuple(i + j for i, j in pairwise(w))].append((w, t))
    assert z[4] == R and z[2] == 2 * (C - R) and sum(z.values()) == n
    ties = [rows for rows in bits.values() if len(rows) > 1]
    assert len(ties) <= 1
    if ties:
        assert len(ties[0]) == 2 and all(
            all(i != j for i, j in pairwise(w)) for w, t in ties[0]
        )
    tie_mass = sum(t for rows in ties for w, t in rows)
    l1, l0 = alternating(a, n, q, r), alternating(a, n, n - q, r)
    assert all(
        hist[tuple((s + i) % 2 for i in range(r + 1))] == t
        for s, t in [(1, l1), (0, l0)]
    )
    assert tie_mass == (l1 + l0 if min(l1, l0) > 0 else 0)
    if 2 * q == n:
        assert R == max(0, q - r * a)
        assert tie_mass == max(0, n - r * (n - 2 * a))
    k = r - r % 2
    if r >= 2:
        assert bool(tie_mass and R) == (
            k * (n // 2 - a) < n - q < n // 2 - (k - 1) * (n // 2 - a)
        )
    # Literal even subsets of the four inactive directions.
    betti = [
        sum(
            t * sum(comb(j, s) * comb(s, d) for s in range(0, j + 1, 2))
            for j, t in z.items()
        )
        for d in range(5)
    ]
    assert betti[0] == n + 2 * C + 5 * R and betti[-1] == R
    if details:
        rev = Counter()
        for l, h, w in partition(-a, n, q, r):
            rev[w] += h - l
        assert hist == rev
        return {
            "r": r,
            "counts": len(bits),
            "histories": len(hist),
            "real_mass": R / n,
            "complex_mass": (z[4] + z[2]) / n,
            "absolute_Bayes_bit_error": min(l1, l0) / n,
            "ambiguity": tie_mass / n,
            "betti": [t / n for t in betti],
        }
    return int(bool(tie_mass and R))


def widths(a, n, r):
    """All width events and controls, one representative between."""
    W = sorted(
        {(j * a) % n for j in range(-r, r + 1)} | {i * n // 10 for i in range(11)}
    )
    reps = [(x + y) // 2 for x, y in pairwise(W) if y - x > 1]
    return W + reps


def cosine_mark(a, n):
    return sum(
        (sin(tau * h / n) - sin(tau * l / n)) / tau
        for l, h, w in partition(a, n, n // 2, 1)
        if all(w)
    )


def entry(a, n):
    def one(q):
        # reflected coupling of the two test origins
        ends = sorted({0, q, a, (a - q) % n, n})
        refl = sum(
            h - l
            for l, h in pairwise(ends)
            if l + h < 2 * q and (2 * a - l - h) % (2 * n) < 2 * q
        )
        assert refl == joint((q - a) % n, n, q, 1)
        return {
            "q": q / n,
            "inactive": joint(a, n, q, 1) / n,
            "visible": joint(a, n, n - q, 1) / n,
            "independent": (q / n) ** 2,
            "reflected": refl / n,
            "defect": (q - joint(a, n, q, 1)) / n,
        }

    mark = cosine_mark(a, n)
    assert abs(mark + cosine_mark(-a, n)) < 1e-14
    assert abs(mark - sin(tau * a / n) / tau) < 1e-14
    return {
        "a": a / n,
        "mark": round(mark, 14),
        "one": [one(q) for q in sorted({a, n - a, n // 2, 7 * n // 10})],
        "dated": [check_law(a, n, n // 2, r, True) for r in range(1, 13)],
        "narrow": [check_law(a, n, 7 * n // 10, r, True) for r in (2, 3, 4)],
    }


def angular():
    split = {}
    rational = {}
    trials = coexist = 0
    controls = [(1, 2), (1, 3), (1, 4), (2, 5)] + [
        (s, d) for d in (15, 21, 30, 42) for s in range(1, d // 2 + 1) if gcd(s, d) == 1
    ]
    for p in SPLIT:
        a, sign = phase(p)
        row = entry(a, TICKS)
        row.update(phase_sign=sign, floor18=a)
        split[p] = row
    for s, d in controls:
        n = d * 100
        assert (n * 10) % d == 0
        row = entry(100 * s, n)
        rational[f"{s}/{d}"] = {
            "counts": [h["counts"] for h in row["dated"]],
            "real_support": [h["real_mass"] for h in row["dated"][:3]],
            "marked": row["mark"],
        }
    for a, n in [(split[p]["floor18"], TICKS) for p in SPLIT] + [
        (s * 100, d * 100) for s, d in controls
    ]:
        for r in range(1, 13):
            for w in widths(a, n, r):
                coexist += check_law(a, n, n - w, r)
                trials += 1
    special = {}
    for p in [2, 3, 7]:
        x = {(i * i + j * j) for i in range(4) for j in range(i + 1)}
        special[p] = [0.5, 0] if p in x else [1, 0]
    return {
        "split": split,
        "controls": rational,
        "special": special,
        "width_cases": trials,
        "coexist_cases": coexist,
    }


def save(result):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    arg = parser.parse_args()
    arg.out.write_text(
        json.dumps(result, sort_keys=True, allow_nan=False, indent=2) + "\n"
    )


def pooled():
    """Only supplied independent Gaussian turns, plus antipodes."""
    from itertools import combinations, product

    theta = [phase(p)[0] for p in (5, 13, 41)]

    def menu(B, indices):
        shifts = [
            w
            for w in product(range(-B, B + 1), repeat=3)
            if sum(map(abs, w)) <= B
            and all(not j or i in indices for i, j in enumerate(w))
        ]
        return {
            (sum(i * j for i, j in zip(theta, w, strict=True)) + h * TICKS // 2)
            % TICKS: (w, h)
            for w in shifts
            for h in range(2)
        }

    def separate(P):
        C = sorted(P)
        assert len({tuple((e - g) % TICKS < TICKS // 2 for g in C) for e in C}) == len(
            C
        )

    def sub(v, w):
        return tuple(i - j for i, j in zip(v, w, strict=True))

    all3 = set(range(3))
    result = []
    for B in (1, 2, 3):
        X, Y, Z = [menu(B, I) for I in ({0, 1}, {1, 2}, all3)]
        assert X.keys() & Y.keys() == menu(B, {1}).keys()
        assert (X.keys() | Y.keys() == Z.keys()) == (B == 1)
        for A in [X, Y, Z]:
            separate(A)
        # A floating origin is allowed. Compare every endpoint pair
        # and the equivalent single shift of a fixed aperture.
        pairs = {
            (j - i) % TICKS: (sub(v, w), (h - k) % 2)
            for i, (w, k) in Z.items()
            for j, (v, h) in Z.items()
        }
        assert pairs == menu(2 * B, all3)
        sep = min(j - i for i, j in pairwise([*sorted(pairs), TICKS]))
        assert sep > 1000
        result.append(
            {
                "budget": B,
                "cuts": len(Z),
                "shared": len(X.keys() & Y.keys()),
                "missing": len(Z) - len(X.keys() | Y.keys()),
                "free_origin_lengths": len(pairs),
                "least_gap_ticks": sep,
            }
        )
    # A disconnected event can do better than an arc.
    Z = menu(1, all3)
    cells = sorted(Z)
    best = (0, ())
    for i in range(1, len(cells) + 1):
        for chosen in combinations(range(len(cells)), i):
            coeff = [
                sum(
                    Z[cells[(k + 1) % len(cells)]][0][j] - Z[cells[k]][0][j]
                    for k in chosen
                )
                for j in range(3)
            ]
            best = max(best, (sum(map(abs, coeff)), chosen))
    return {"budgets": result, "disconnected_at_one": best}


if __name__ == "__main__":
    save({**angular(), "pooled": pooled()})
