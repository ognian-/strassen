"""Exact controls for continuous Collatz representations and the LII guard."""

import json
from collections import Counter
from fractions import Fraction as Q
from math import comb
from pathlib import Path

from .collatz_guard_dimension import panel as dimension_panel
from .fiftytwo.histories import offset

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts" / "campaign52"


def step(x):
    return (3 * x + 1) // 2 if x % 2 else x // 2


def walk(x, k):
    """Include the initial state. The second entry counts odd departures."""
    out = [(x, 0)]
    odd = 0
    for _ in range(k):
        odd += x & 1
        x = step(x)
        out.append((x, odd))
    return out


def word(trace):
    return tuple(x & 1 for x, _ in trace[:-1])


def peak(bits):
    # q_i = (2**length + B(suffix))/3**weight. Track the numerator exactly.
    p = den = best = bd = 1
    for bit in reversed(bits):
        p = 2 * p + bit * den
        den *= 3 if bit else 1
        if p * bd > best * den:
            best, bd = p, den
    return Q(best, bd)


def jet(bits, m=1):
    """Scaled change of the (m+1)-st derivative normalized by the first."""
    v = 0
    odd_power = 1
    for b in bits:
        v <<= m
        if b:
            v += odd_power
            odd_power *= 3**m
    return v


def decode(v, k, s, m):
    """Recover the last odd position first from the exact integer."""
    bits = [0] * k
    for j in reversed(range(s)):
        power = (v & -v).bit_length() - 1
        assert power >= 0 and power % m == 0
        pos = k - 1 - power // m
        assert 0 <= pos < k and not bits[pos]
        bits[pos] = 1
        v -= 3 ** (m * j) << power
    assert v == 0
    return tuple(bits)


def walsh(words, k):
    """Unnormalized transform of the last parity character on raw input bits."""
    high = 1 << (k - 1)
    a = [1 - 2 * (w >> (k - 1)) for w in words]
    assert a[high:] == [-v for v in a[:high]]
    for level in range(k):
        half = 1 << level
        for base in range(0, len(a), 2 * half):
            for i in range(base, base + half):
                j = i + half
                a[i], a[j] = a[i] + a[j], a[i] - a[j]
    assert not any(a[:high]) and sum(v * v for v in a) == len(words) ** 2
    if k >= 3:
        assert all(v % 8 == 4 for v in a[high:])
    return sum(v != 0 for v in a), max(map(abs, a))


def parity_panel(depth=16):
    rows = []
    previous = [0]
    for k in range(1, depth + 1):
        m = 1 << k
        mask = m - 1
        counts = Counter()
        words = []
        leaders = set()
        inv = [pow(3**s, -1, m) for s in range(k + 1)]
        for x in range(m):
            trace = walk(x, k)
            bits = word(trace)
            code = sum(b << i for i, b in enumerate(bits))
            words.append(code)
            end, s = trace[-1]
            C = offset(bits)
            assert m * end == 3**s * x + C and -C * inv[s] % m == x
            counts[s] += 1
            leaders.add((s, C % 3**s))
            assert jet(bits) == offset(reversed(bits))
            for order in (1, 2):
                v = jet(bits, order)
                assert decode(v, k, s, order) == bits
            # Lower resolution before or after a step. Both successors at fixed depth.
            assert (code & (mask >> 1)) == previous[x % (m // 2)]
            assert code >> 1 == previous[step(x) % (m // 2)]
            assert (step(x) ^ step(x + m)) & mask == m // 2
            # Ordinary clock. Retain the intermediate 3x+1, including on the cycle.
            y = x
            t = 0
            for b, (dest, j) in zip(bits, trace[1:], strict=True):
                if b:
                    y = 3 * y + 1
                    t += 1
                assert not y % 2
                y //= 2
                t += 1
                assert y == dest
            assert t == k + s
        assert len(set(words)) == m
        assert [counts[s] for s in range(k + 1)] == [comb(k, s) for s in range(k + 1)]
        rows.append([k, m, len(leaders), max(counts.values()), *walsh(words, k)])
        previous = words
    return {
        "columns": [
            "depth",
            "words",
            "offset_classes",
            "largest_slope_class",
            "raw_walsh_support",
            "largest_absolute_walsh_coefficient",
        ],
        "rows": rows,
        "tested": sum(row[1] for row in rows),
    }


def leaderboard(k):
    """Each nonempty (weight, ternary residue) class has one greatest offset."""
    best = {}
    for mask in range(1 << k):
        s = mask.bit_count()
        C = offset((mask >> i) & 1 for i in range(k))
        entry = (s, C % 3**s)
        best[entry] = max(C, best.get(entry, -1))
    return best


def replay():
    """Find the smallest synchronized start directly from full words."""
    old = json.loads((ARCHIVE / "histories.json").read_text())
    guard = json.loads((ARCHIVE / "guard.json").read_text())
    counts = Counter()
    for k in range(1, 15):
        leaders = leaderboard(k)
        assert len(leaders) == sum(old["profiles"][k][2])
        least = {}
        for u in range(1, 4097):
            trace = walk(u, k)
            end, s = trace[-1]
            bits = word(trace)
            C = offset(bits)
            D = leaders[s, C % 3**s]
            partner = u - (D - C) // 3**s
            assert 0 < partner == least.setdefault((end, s), u)
            if peak(bits) <= 70:
                counts["covered"] += 1
                counts["smaller"] += int(partner < u)
            else:
                counts["outside"] += 1
                counts["smaller_outside"] += int(partner < u)
    tab = old["sharp"]
    assert counts["covered"] == tab["true"] + tab["negative"] + tab["local"]
    assert counts["smaller"] == tab["true"] and counts["outside"] == tab["outside"]
    a, b, p, X, Y = old["outside"]
    assert [list(pair) for pair in walk(a, 19)] == X
    assert [list(pair) for pair in walk(b, 19)] == Y and X[-1] == Y[-1]
    assert peak(word(X)) == Q(p) > 70
    for start, (w, c, q, bound) in guard["tails"].items():
        bits = tuple(map(int, w))
        assert Q(2 ** len(bits) + offset(bits), 3 ** sum(bits)) == Q(q)
        assert peak(bits) == Q(bound) <= 70
        assert len(w) == len(c)
        # Affine suffix identity from a lag -1 state with y = 3x + start.
        assert w.count("1") == c.count("1") + 1
        assert 3 ** c.count("1") * int(start) + offset(map(int, c)) == offset(bits)
    assert len(guard["tails"]) == 67
    prefixes = set()
    for K, large, small, n, _, _, _, _, M, gap in guard["meetings"]:
        u, v = int(large), int(small)
        X, Y = walk(u, n), walk(v, n)
        bits = word(X)
        assert X[-1] == Y[-1] and u - v == 17
        assert peak(bits) == Q(M) == 70 + Q(gap)
        assert bits[:9] == tuple(map(int, "101001100"))
        for k in range(1, 10):
            C = offset(bits[:k])
            s = sum(bits[:k])
            candidates = []
            for j in range(1 << k):
                if j.bit_count() != s:
                    continue
                other = tuple((j >> t) & 1 for t in range(k))
                D = offset(other)
                delta, rem = divmod(D - C, 3**s)
                if rem or delta <= 0:
                    continue
                Z = walk(u - delta, k)
                assert Z[-1] == X[k] and word(Z) == other
                date = max(
                    i
                    for i, ((x, J), (y, L)) in enumerate(zip(X, Z))
                    if 3**J * y < 3**L * x
                )
                candidates.append(
                    (delta, D, "".join(map(str, other)), date, X[date][1] - Z[date][1])
                )
            if k < 9:
                assert not candidates
            else:
                prefixes.add(tuple(sorted(candidates)))
    assert len(prefixes) == 1
    alternatives = prefixes.pop()
    assert [t[0] for t in alternatives] == [4, 5, 7, 9]
    assert all(t[-2:] == (8, 1) for t in alternatives)
    return {
        "starts": dict(counts),
        "guard_tails": len(guard["tails"]),
        "specified_meetings": len(guard["meetings"]),
        "first_date": 9,
        "columns": ["difference", "offset", "bits", "last_negative", "lag"],
        "alternatives": alternatives,
    }


def interpolate(value):
    i = value.numerator // value.denominator
    return step(i) + (value - i) * (step(i + 1) - step(i))


def subdivision(limit=16, depth=4):
    """Split exactly where an iterate reaches an integer. Never clip a segment."""
    records = [Counter() for _ in range(depth)]
    ends = [(Q(0), 0)] * depth
    lengths = [Q(0)] * depth

    def refine(l, r, a, b, d, departed):
        assert abs(b - a) == 1
        start, stop = step(a), step(b)
        slope = 1 if stop > start else -1
        dx = (r - l) / abs(stop - start)
        last = l
        for t in range(start, stop, slope):
            right = last + dx
            assert ends[d] == (last, t)
            ends[d] = (right, t + slope)
            stats = records[d]
            stats["segments"] += 1
            stats["increasing"] += int(slope > 0)
            stats["max_denominator"] = max(stats["max_denominator"], right.denominator)
            stats["max_image"] = max(stats["max_image"], t, t + slope)
            # Adjacent image endpoints are consecutive integers, so the open
            # piece is wholly inside or wholly outside the original interval.
            outside = max(t, t + slope) > limit
            stats["outside_now"] += int(outside)
            stats["first_exit"] += int(outside and not departed)
            stats["returned_now"] += int(departed and not outside)
            if departed and not outside:
                lengths[d] += dx
            if d + 1 < depth:
                refine(last, right, t, t + slope, d + 1, departed or outside)
            last = right
        assert last == r

    for i in range(limit):
        refine(Q(i), Q(i + 1), i, i + 1, 0, False)
    for d, entry in enumerate(records):
        assert ends[d] == (Q(limit), walk(limit, d + 1)[-1][0])
        entry["returned_length"] = str(lengths[d])
        entry["boundary_end"] = ends[d][1]
    assert all(interpolate(interpolate(Q(i, 64))) == Q(i, 64) for i in range(64, 129))
    vertices = [(x, [v for v, _ in walk(x, depth)]) for x in range(limit + 1)]
    return {"limit": limit, "refinements": records, "integer_vertices": vertices}


def traps():
    """Analytic disc certificates. See the derivation in the companion note."""
    pi = Q(22, 7)
    r = Q(1, 100)
    hyperbolic = 1 / (1 - 2 * pi * r)
    # F'' or the sin-perturbed F'', plus the sin^2 perturbation if present.
    cap = hyperbolic * (
        pi
        + pi * pi * (Q(5, 4) + r / 2)
        + 2 * pi * pi * (Q(1, 4) + 3 * (Q(3, 2) + r))
        + 6 * pi
    )
    assert cap < 160
    r1, r2, half = Q(1, 4000), Q(1, 2500), Q(1, 1000)
    L1, L2 = Q(3, 2) + 160 * r1, Q(1, 2) + 160 * r2
    assert L1 * r1 < r2 and L2 * r2 < r1 and L1 * L2 < 1 and 160 * half < 1
    # At zero the unperturbed and both G maps have derivative 1/2.
    assert Q(1, 2) + 160 * half < 1
    return {
        "common_second_derivative_bound": 160,
        "two_cycle_radii": [str(r1), str(r2)],
        "return_lipschitz": str(L1 * L2),
        "half_and_zero_radius": str(half),
    }


def run():
    return {
        "parity": parity_panel(),
        "history": replay(),
        "piecewise": subdivision(),
        "analytic": traps(),
        "guard_dimension": dimension_panel(),
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
