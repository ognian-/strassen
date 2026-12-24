"""Independent finite checks for the LI source assessment. Requires only local archives."""

import json
from collections import Counter
from fractions import Fraction
from itertools import product
from math import comb
from pathlib import Path

from .fortyfive.rival import classes, word
from .fortynine.collatz import word as descent
from .knot_pilot import inv, matrix, mul
from .rival_pilot import horizon, visits
from .route_words import magnus

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts"


def braid():
    plait = matrix("aB" * 3)
    assert plait == matrix("aabbAABB") == (13, 8, 8, 5)
    assert abs(2 - plait[0] - plait[-1]) == 16

    points = list(product(range(3), repeat=2))[1:]
    identity = tuple(range(8))

    def action(m):
        a, b, c, d = m
        return tuple(
            points.index(((a * i + b * j) % 3, (c * i + d * j) % 3)) for i, j in points
        )

    def compose(*perms):
        out = identity
        for perm in perms:
            out = tuple(out[i] for i in perm)
        return out

    def inverse(p):
        return tuple(p.index(i) for i in identity)

    def cycles(p):
        todo = set(identity)
        rows = []
        while todo:
            j = min(todo)
            row = []
            while j in todo:
                todo.remove(j)
                row.append(j)
                j = p[j]
            rows.append(row)
        return sorted(rows, key=len)

    U, V = map(action, (matrix("a"), matrix("b")))
    Z = compose(*([U, V] * 3))
    group = {
        action(m)
        for m in product(range(3), repeat=4)
        if (m[0] * m[3] - m[1] * m[2]) % 3 == 1
    }
    generated = {identity}
    while (
        step := generated | {compose(g, h) for g in generated for h in (U, V)}
    ) != generated:
        generated = step
    assert group == generated and len(group) == 24
    assert [g for g in group if g != identity and compose(g, g) == identity] == [Z]
    assert compose(U, V, U) == compose(V, U, V) and compose(U, U, U) == identity

    # Invert U by exchanging its two 3-cycles in opposite orders.
    (a,), (b,), p, q = cycles(U)
    A = list(identity)
    A[a], A[b] = b, a
    for i, x in enumerate(p):
        A[x] = q[-i]
        A[q[-i]] = x
    A = tuple(A)
    B = compose(A, U)
    assert compose(A, A) == compose(B, B) == identity
    assert compose(A, B, A) == compose(B, A, B)
    assert compose(A, inverse(B)) == U
    T = list(identity)
    for (a, b), (c, d) in zip(cycles(A), cycles(Z), strict=True):
        T[a], T[b] = c, d
    T = tuple(T)
    assert sorted(T) == list(identity) and compose(T, A, inverse(T)) == Z != identity
    assert compose(*([A, inverse(B)] * 3)) == identity
    assert mul(plait, inv(plait)) == matrix("")
    return {
        "integral": plait,
        "points": points,
        "a": A,
        "b": B,
        "u": U,
        "v": V,
        "t": T,
        "z": Z,
    }


def path(x, n, sign=1):
    """State and odd departures after t shortcut steps, including t=0."""
    j = 0
    for _ in range(n + 1):
        yield (x, j)
        j += x % 2
        x = (3 * x + sign) // 2 if x % 2 else x // 2


def lift_clocks():
    out = []
    rows = json.loads((ARCHIVE / "campaign49/collatz.json").read_text())
    for _, k, *_ in rows:
        for odd in (False, True):
            pairs = []
            for j in range(81):
                x = k + 2187 * j
                _, u, gaps, _ = descent(2 * x + 1 if odd else x)
                assert u > 1
                end = sum(gaps)
                t, _v, r = next(
                    (i, y, r) for i, (y, r) in enumerate(path(u, end)) if y < u
                )
                assert 3**r <= 2**t < 3 ** (r + 1) and r == len(gaps)
                pairs.append((u, gaps, end - t))
            x, L, _ = pairs[0]
            common = []
            for y, M, _ in pairs[1:]:
                diff = abs(y - x)
                if not diff:
                    assert L == M
                    common.append(len(L))
                    continue
                d = (diff & -diff).bit_length() - 1
                m = 0
                while m < min(len(L), len(M)) and sum(L[: m + 1]) < d:
                    m += 1
                first = next(
                    (i for i, (a, b) in enumerate(zip(L, M)) if a != b),
                    min(len(L), len(M)),
                )
                assert first == m
                common.append(m)
            out.append(
                [
                    k,
                    odd,
                    common[:2],
                    sum(c > 0 for _, _, c in pairs),
                    max(c for _, _, c in pairs),
                ]
            )
    return out


def reanchor():
    data = json.loads((ARCHIVE / "campaign46/rival.json").read_text())["data"]
    results = []
    for s, record in zip((-1, 1), data, strict=True):
        for name, rows in [("progressions", classes(s)), ("exceptions", record[1])]:
            counts = Counter()
            for x, y, *_ in rows:
                w = word(x, s, 1)[1]
                a = word(w, s, 1)
                b = word(y, s, 1)
                assert a[1] == b[1]
                gap = b[3] - a[3]
                counts[gap] += 1
                small_exp, large_exp = (w, y) if gap > 0 else (y, w)
                d = abs(gap)
                assert d > 0 and d % 2 == 0
                pad = small_exp << d
                assert large_exp == pad + s * ((2**d - 1) // 3)
                assert 2 * min(pad, large_exp) > max(pad, large_exp)
                pairs = zip(path(pad, d + 1, s), path(large_exp, d + 1, s), strict=True)
                assert [i for i, (l, r) in enumerate(pairs) if l == r] == [d + 1]
            results.append([s, name, sorted(counts.items())])
    return results


def allocation(t=9, e=4):
    q = 3**e
    out = []
    for s in (-1, 1):
        v = visits(t, s, [horizon(t)])[horizon(t)]
        buckets = []
        for i in range(q):
            a, b, c = ([x for x in range(i, len(v), q) if v[x] == k] for k in (1, 2, 3))
            buckets.append((a, b, c))
        quota = min(
            min(len(a) + len(c), len(b) + len(c), (len(a) + len(b) + len(c)) // 2)
            for a, b, c in buckets
        )
        assignments = []
        for a, b, c in buckets:
            left = (a + c)[:quota]
            right = (b + c[::-1])[:quota]
            assert not set(left) & set(right)
            assignments.append((left, right))
        used = set()
        hist = Counter()
        for i, (left, _) in enumerate(assignments):
            for j, x in enumerate(left):
                layer = j % e
                y = assignments[(i + 3**layer) % q][1][j]
                assert x not in used and y not in used and v[x] & 1 and v[y] & 2
                assert (y - x) % 3**layer == 0 and (y - x) % 3 ** (layer + 1) != 0
                used.update((x, y))
                hist[layer] += 1
        assert len(used) == 2 * quota * q
        out.append(
            [
                s,
                t,
                e,
                horizon(t),
                sorted(Counter(v).items()),
                quota,
                sorted(hist.items()),
            ]
        )
    return out


def realize(bits):
    # Plasma L14445 with k=21, M=1, initial class 4 and terminal class 1.
    n, m = 1, 2**11
    for bit in reversed(bits):
        m *= 2
        n = (2 * n - 1) * pow(3, -1, m) % m if bit == "1" else 2 * n
    q = 3**22
    x = n + m * ((4 - n) * pow(m, -1, q) % q)
    trace = list(path(x, len(bits)))
    assert x % 36 == 13 and trace[-1][0] % 2048 == 1
    assert bits == "".join(str(v % 2) for v, _ in trace[:-1])
    return trace


def crossings(trace):
    """Necessary local states for the last change from negative normalized difference."""
    bound = Fraction(1)
    for x, _ in reversed(trace[:-1]):
        bit = x % 2
        bound = (2 * bound + bit) / 3**bit
        if bound > 14:
            raise ValueError("insufficient bound for two lags")
    good = []
    seen = 0
    n = len(trace) - 1
    for i, (x, j) in enumerate(trace[:-1]):
        for lag in (1, 2):
            if j < lag:
                continue
            c = 3**lag
            for error in range(1, c // 3 + 1 - x % 2):
                y, r = divmod(x - error, c)
                if r or y <= 0 or y % 2 == 0:
                    continue
                seen += 1
                for h, (z, a) in enumerate(path(y, n - i)):
                    if trace[i + h] == (z, j - lag + a):
                        good.append([i, lag, error, i + h])
                        break
    return [seen, good]


def small_control():
    # Compare every smaller start on short paths. Some local matches need
    # not have a prehistory that starts below the reference.
    cases = positive = local_only = outside = 0
    for n in range(1, 9):
        labels = set()
        for x in range(1, 257):
            trace = list(path(x, n))
            found = trace[-1] in labels
            labels.add(trace[-1])
            try:
                _, hits = crossings(trace)
            except ValueError:
                outside += 1
                continue
            cases += 1
            positive += int(found)
            assert hits or not found
            local_only += int(bool(hits) and not found)
    return [cases, positive, local_only, outside]


def series(letters, m):
    # Dense coefficients indexed by the base-three spelling of the word.
    coeff = [[0] * (3**k) for k in range(m + 1)]
    coeff[0][0] = 1
    for a in letters:
        for k in range(m, 0, -1):
            row = coeff[k]
            for j, v in enumerate(coeff[k - 1]):
                row[3 * j + a - 1] += v
    out = {
        w: v
        for k, row in enumerate(coeff)
        for w, v in zip(product(range(3), repeat=k), row, strict=True)
        if v
    }
    if m <= 5:
        assert out == magnus(letters, m)
    return out


def order_difference(left, right, m):
    delta = Counter(series(left, m))
    delta.subtract(series(right, m))
    delta = {k: v for k, v in delta.items() if v}
    cycles = Counter()
    for k, v in delta.items():
        cycles[min(k[i:] + k[:i] for i in range(len(k)))] += v
    return [min(map(len, delta)), min(len(k) for k, v in cycles.items() if v)]


def windows():
    A, B = "110", "101"
    marker = B + A * 4 + B
    common = B + A * 4 + B * 21
    C = A * 2 + B * 9 + A * 2 + B * 21
    D = A * 2 + B * 21
    X, Y = C + D, D + C
    modulus = 2**11 * 3**22
    out = []
    expected = -36
    for d in range(5):
        sides = []
        for middle in (X, Y):
            bits = common + middle
            n = len(bits)
            trace = realize(bits)
            start = trace[0][0]
            dates = [
                i
                for i, (l, r) in enumerate(zip(trace, path(start - 3, n), strict=True))
                if l == r
            ]
            assert dates == (list(range(123, n + 1)) if middle == X else [])
            count, good = crossings(trace)
            assert good == ([[7, 2, 2, 123]] if middle == X else [])
            labels = [
                tuple(v % modulus for v, _ in trace[i : i + 20]) for i in range(n - 19)
            ]

            # Compress a residue window to three letters from its parities alone.
            def letter(w, marker=marker):
                par = "".join(str(v % 2) for v in w)
                if par.startswith(marker):
                    return 1
                return 2 if par.startswith("010") else 3

            letters = tuple(map(letter, labels))
            assert letters[0] == 1 and letters.count(1) == 1
            moments = [
                sum(comb(t, i) for t, z in enumerate(letters) if z == 2)
                for i in range(d + 2)
            ]
            marked = sum(comb(t - 1, d + 1) for t, z in enumerate(letters) if z == 2)
            sides.append((start, count, good, labels, letters, moments, marked))
        l, r = sides
        assert Counter(l[3]) == Counter(r[3])
        diff = [x - y for x, y in zip(l[5], r[5], strict=True)]
        assert diff == [0] * (d + 1) + [expected]
        assert l[6] - r[6] == expected and expected % 5
        full = order_difference(l[4], r[4], d + 3)
        assert full == [d + 2, d + 3]
        out.append(
            {
                "depth": d,
                "length": len(common + X),
                "starts": [str(x[0]) for x in sides],
                "tested": [x[1] for x in sides],
                "surviving": [x[2] for x in sides],
                "full_ternary_orders": full,
                "contrast": expected,
            }
        )
        expected *= -(2**d) * 171
        X, Y = X + Y, Y + X
    return out


if __name__ == "__main__":
    print(
        json.dumps(
            {
                "braid": braid(),
                "clocks": lift_clocks(),
                "reanchor": reanchor(),
                "allocation": allocation(),
                "crossing_control": small_control(),
                "windows": windows(),
            },
            indent=2,
        )
    )
