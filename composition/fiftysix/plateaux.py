"""Two routes through a Smith quotient and two arrows between precision levels."""

from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from sympy import Matrix, diag

from ..fiftyfive.ulamrank import smith
from ._signed import setup, walk


def valuation(x, p):
    k = 0
    while not x % p:
        k += 1
        x //= p
    return k


def length(factors, p, j):
    return sum(min(j, valuation(v, p)) for v in factors)


def independent(rows, p):
    pivots = {}
    for i, raw in enumerate(rows):
        v = [int(x) % p for x in raw]
        for j, (k, w) in pivots.items():
            f = v[j]
            if f:
                v = [(a - f * b) % p for a, b in zip(v, w, strict=True)]
        if any(v):
            j = next(j for j, a in enumerate(v) if a)
            t = pow(v[j], -1, p)
            pivots[j] = (i, [(t * a) % p for a in v])
    return [k + 1 for k, v in pivots.values()]


def projections(factors, G, T, entries):
    """Choose supplements before running the distance calculation."""
    s = Matrix([list(a) for _, _, a in entries])
    data = {}
    for p in (2, 3, 5, 7):
        e = valuation(factors[-1], p)
        if not e:
            continue
        j = next(i for i, v in enumerate(factors) if not v % p**e)
        A = (s * T[:, j:]).applyfunc(lambda x, p=p: int(x) % p).tolist()
        basis = independent(A, p)
        assert len(basis) == len(factors) - j

        def supply(t):
            return smith(G.col_join(s[[v - 1 for v in t], :])) if t else factors

        full = supply(basis)
        assert valuation(full[-1], p) < e
        for z in basis:
            dropped = supply([v for v in basis if v != z])
            assert valuation(dropped[-1], p) == e
        first = next(
            c
            for c in sorted({v[0] for v in entries})
            if valuation(
                supply([k for k, v in enumerate(entries, 1) if v[0] <= c])[-1], p
            )
            < e
        )
        data[str(p)] = {
            "first_all": first,
            "top": e,
            "predicted": basis,
            "first_cap": entries[basis[-1] - 1][0],
            "after": full,
            "columns": [[int(v) % p for v in T[:, i]] for i in range(j, len(factors))],
            "blind": [i + 1 for i, a in enumerate(A) if not any(a)],
        }
    return data


def prices(exe, m, cap, code, entries):
    count = sum(x <= cap for x, _, _ in entries)
    s = f"{m} {cap} {count}\n" + " ".join(
        str(abs(code.get(i, 0))) for i in range(1 << (2 * m))
    )
    lines = check_output([exe], text=True, input=s).splitlines()
    result = {}
    for line in lines[1:]:
        a, b, v, w = line.split()
        i, j = int(a), int(b)
        for closed, t in enumerate([v, w]):
            path = [ord(x) - ord("a") for x in t]
            trial = list(walk(m, code, path))
            assert {i, j} <= {abs(x) for _, x, w0, p in trial}
            assert max(y[0] for y in trial) <= cap
            assert not closed or trial[-1][0] == 0
        result[i, j] = [v, w]
    assert len(result) == count * (count - 1) // 2
    return int(lines[0]), result


def population(exe, m, caps):
    G, f, T, _X, entries, code = setup(m)
    forecast = projections(f, G, T, entries)
    menu = [(q, t, v) for q, t, v in entries if q <= max(caps)]
    # Reduce new entries in the actual invariant factor coordinates.
    s = Matrix([list(a) for _, _, a in menu]) * T
    for j, k in enumerate(f):
        for i in range(s.rows):
            s[i, j] = int(s[i, j]) % k
    H = diag(*f)

    def get(ids):
        mat = H.col_join(s[[i - 1 for i in ids], :])
        factors = tuple(smith(mat))
        assert len(factors) == len(f)
        return factors

    profiles = {}
    extras = []
    numeric = [list(map(int, a)) for a in s.tolist()]
    for i in range(1, len(menu) + 1):
        profiles[i,] = get([i])
    for i, j in combinations(range(1, len(menu) + 1), 2):
        pf = get([i, j])
        profiles[i, j] = pf
        for p in (2, 3, 5, 7):
            e = valuation(f[-1], p)
            if not e:
                continue
            j0 = next(k for k, u in enumerate(f) if not u % p**e)
            r = len(independent([list(s[v - 1, j0:]) for v in (i, j)], p))
            actual = len(f) - j0 - length(pf, p, e) + length(pf, p, e - 1)
            assert r <= actual <= 2
            if actual != r:
                extras.append([p, i, j, r, actual])
            if e == 1:
                assert r == actual
            else:
                assert p == e == 2
                # Take the whole intersection with the top elementary subgroup.
                A, B = numeric[i - 1], numeric[j - 1]
                orders = [2 ** valuation(h, 2) for h in f]
                subgroup = {
                    tuple(
                        (x * u + y * v) % o
                        for u, v, o in zip(A, B, orders, strict=True)
                    )
                    for x in range(4)
                    for y in range(4)
                }
                assert (
                    sum(
                        not any(z[:j0]) and all(not (a % 2) for a in z[j0:])
                        for z in subgroup
                    )
                    == 2**actual
                )
    index = {v: i for i, v in enumerate(sorted(set(profiles.values())))}
    panels = []
    for cap in caps:
        states, costs = prices(exe, m, cap, code, entries)
        groups = defaultdict(list)
        erased = Counter()
        all_pairs = []
        for (i, j), (a, b) in sorted(costs.items()):
            v = profiles[i, j]
            h = index[v]
            groups[h].append((len(a), len(b), i, j))
            all_pairs.append([i, j, h, a, b])
            erased[sum(profiles[t,][-1] > v[-1] for t in (i, j))] += 1
        panels.append(
            {
                "cap": cap,
                "orders": states,
                "pairs": all_pairs,
                "erasures": sorted(erased.items()),
                "ranges": [
                    [
                        h,
                        len(g),
                        min(g),
                        max(g),
                        min(x[1] for x in g),
                        max(x[1] for x in g),
                    ]
                    for h, g in sorted(groups.items())
                ],
            }
        )
    return {
        "m": m,
        "original": f,
        "supplements": forecast,
        "rows": menu,
        "profiles": list(index),
        "extra_kills": extras,
        "single": [index[profiles[i,]] for i in range(1, len(menu) + 1)],
        "trips": panels,
    }


def arrow_test(p, e, f, b):
    # The homomorphism from a cyclic source quotient to target torsion
    # is determined by the image of 1. Check both commuting rectangles.
    tests = []
    for N in range(b, b + max(e, f) + 1):
        images = set()
        for a in range(p**f):
            if (a * p ** min(e, N)) % p**f:
                continue
            scale = [a * p ** (N - i) % p**f for i in range(N + 1)]
            for j in range(1, N + 1):
                assert scale[j] * p ** min(j, e) % p**f == 0
                assert scale[j - 1] == p * scale[j] % p**f
                for x in (0, 1, p ** min(j, e) - 1):
                    assert (
                        scale[j - 1] * (x % p ** min(j - 1, e)) % p**f
                        == p * x * scale[j] % p**f
                    )
                    assert (
                        scale[j] * ((p * x) % p ** min(j, e)) % p**f
                        == scale[j - 1] * x % p**f
                    )
            images.add(scale[b])
        assert len(images) == p ** max(0, min(e, f, N) + b - N)
        tests.append(len(images))
    return tests


def shift(n):
    matrix = Matrix(n, n, lambda i, j: 2 * int(i == j) - int(i + 1 == j))
    f = smith(matrix)
    assert f == [1] * (n - 1) + [2**n]
    return [n, [length(f, 2, j) for j in range(n + 2)]]


def run(times, inputs):
    result = []
    with TemporaryDirectory() as root:
        exe = Path(root) / "pairtrip"
        check_call(
            [
                "g++",
                "-std=c++17",
                "-O3",
                str(Path(__file__).with_name("_pairtrip.cpp")),
                "-o",
                str(exe),
            ]
        )
        for m, caps in ((5, [4, 5]), (6, [3, 4, 6]), (7, [4, 6, 9])):
            t = perf_counter()
            result.append(population(exe, m, caps))
            times[str(m)] = perf_counter() - t
    return {
        "census": result,
        "arrows": [
            [e, f, b, arrow_test(2, e, f, b)]
            for e in range(1, 6)
            for f in range(1, 6)
            for b in (1, 2, 4)
        ],
        "shift": [shift(n) for n in (2, 3, 5, 13, 31)],
    }
