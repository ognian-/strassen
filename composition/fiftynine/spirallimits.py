"""Independent deadlines on real overlapping spiral covers."""

from collections import Counter
from itertools import combinations
from time import process_time

from ..fiftyeight.previewbook import colouring
from ..fiftyseven import aheadjoint
from ..fiftyseven.doublepower import inverse, necklaces, text
from ..fiftyseven.rightsets import read


def common():
    J, G, U, _ = aheadjoint.book()
    groups, _ = aheadjoint.audit(J, G, U)
    assert len(groups) == 1430 and sum(map(len, groups)) == 8464
    first, second = read("previewbook", 58)["refinements"]
    oldsplit = [{k: len(q) for k, q, _ in r["partial"]} for r in (first, second)]
    prices = Counter()
    witness = []
    for i, Z in enumerate(groups):
        k = oldsplit[0].get(i, 1)
        l = oldsplit[1].get(i, 1)
        if max(k, l) == 1:
            prices[k, l, 1] += 1
            continue

        def clash(x, y):
            return any(G[J[a]] >> J[b] & 1 for a, b in zip(x, y, strict=True))

        H = [sum(1 << j for j, y in enumerate(Z) if clash(x, y)) for x in Z]
        clique, parts = colouring(H, range(len(Z)))
        prices[k, l, len(clique)] += 1
        if len(clique) > max(k, l):
            witness.append([i, clique, parts])
    total = [sum(k[j] * v for k, v in prices.items()) for j in range(3)]
    assert total[:2] == [1667, 1668]
    return {"histogram": sorted(prices.items()), "total": total, "extra": witness}


def switch():
    # Coefficients of primitive polynomials at z and z², constant terms first.
    def trial(k, H):
        u = [0] * (len(H) - 1)
        for t in range(k):
            c = k - sum(q * w for q, w in zip(H[1:], reversed(u), strict=True))
            d = c % H[0]
            if d not in (0, 1, H[0] - 1):
                return t
            u = u[1:] + [(c + 1) // H[0]]
        return k if any(u) else -1

    result = []
    for H in ([4, 7, 4], [8, 10, 9, 10, 8]):
        levels = Counter(trial(k, H) for k in range(1, 2**14 + 1))
        result.append(
            [
                H,
                sorted(levels.items()),
                trial(181, H),
                [k for k in range(1, 2**14 + 1) if trial(k, H) == -1],
            ]
        )
    return result


def mixed(a, b, n):
    def stats(x):
        c = text(x, n)
        columns = [(1,) * n]
        for j in range(1, n + 1):
            columns.append(tuple(columns[-1][i] * c[(i + j - 1) % n] for i in range(n)))

        def value(j, k, t):
            return sum(u * columns[k][(i + t) % n] for i, u in enumerate(columns[j]))

        return {
            (j, k, t): value(j, k, t)
            for j in range(n + 1)
            for k in range(j, n + 1)
            for t in range(n)
        }

    x = stats(a)
    y = stats(b)
    assert all(x[j, k, t] == y[j, k, t] for j, k, t in x if j == k)
    first = min(
        (k, j, t, x[j, k, t], y[j, k, t]) for j, k, t in x if x[j, k, t] != y[j, k, t]
    )
    signed = min(
        (k, j, t, x[j, k, t], y[j, k, t])
        for j, k, t in x
        if x[j, k, t] != y[j, k, t] and (j + k) % 2 == 0
    )
    return [a, b, first, signed]


def compass():
    pairs = [(w, inverse(w, 10)) for w in necklaces(10) if w < inverse(w, 10)]
    old = read("horizons", 58)["compass"]
    return {
        "pairs": pairs,
        "contrast": [mixed(i, j, 10) for i, j in pairs],
        "old": [q[:2] for q in old["rows"]],
    }


def modulus(n, W):
    """Reduction of fiftyfive/_moments.cycle in parallel across signs."""
    from fractions import Fraction

    import numpy as np

    from ..fiftyfive._moments import stencil

    P = 100003

    def mod(x):
        f = Fraction(str(x))
        return f.numerator * pow(f.denominator, -1, P) % P

    A = np.array([text(w, n) for w in W], dtype=np.int64)
    unit = np.ones_like(A)
    state = [{(0, 0, 0): unit}]
    rho = [{0: unit}]
    logs = [{}]
    answers = []

    def add(f, key, x):
        if key in f:
            f[key] += x
        else:
            f[key] = x.copy()

    order = 10
    for k in range(1, order + 1):
        f = {}
        for i, terms in enumerate(state):
            degree = k - i
            for (m, r, h), x in terms.items():
                y = x * A if degree % 2 else x
                for p in range(degree + 1):
                    q = degree - p
                    g = m // 2 + p - q
                    b = h + p - q
                    if g % 2 or abs(b) > order - k:
                        continue
                    for R in range(max(0, r - degree), order - k + 1):
                        z = mod(stencil(m, p, q, R)[r])
                        if z:
                            add(f, (g, R, b), y * z)
        for i in range(1, k):
            for h, z in rho[i].items():
                for (m, r, d), x in state[k - i].items():
                    if r <= order - k and abs(h + d) <= order - k:
                        add(f, (m, r, d + h), -z * np.roll(x, -1, axis=1))
        g = {h: f.pop((0, 0, h)) % P for m, r, h in list(f) if m == r == 0}
        rho.append(g)
        layer = {}
        for (m, r, h), y in f.items():
            x = y % P
            if not np.any(x):
                continue
            if m:
                j = 1
                while m % 2 == 0:
                    add(
                        layer,
                        (m, r, h),
                        np.roll(x, j, axis=1) * pow(2, -(j - 1) * r, P),
                    )
                    m //= 2
                    j += 1
            else:
                assert r
                div = pow(2 ** (n * r) - 1, -1, P)
                z = np.array(
                    [pow(2, (n + 1 - i) * r, P) * div % P for i in (n, *range(1, n))]
                )
                M = np.stack([np.roll(z, j) for j in range(n)])
                # M[j,l] = coefficient at hop l-j, with zero meaning n.
                add(layer, (0, r, h), x @ M)
        state.append({key: y % P for key, y in layer.items()})
        log = {h: z.copy() for h, z in g.items()}
        for i in range(1, k):
            for h, x in logs[i].items():
                for j, y in rho[k - i].items():
                    if abs(h + j) <= order - k:
                        add(log, h + j, -(i * pow(k, -1, P) % P) * x * y)
        logs.append({h: z % P for h, z in log.items()})
        answers.append((log.get(0, 0 * unit).sum(axis=1) % P).tolist())
    return answers


def records():
    from fractions import Fraction

    from ..fiftyseven.doublepower import elements

    out = []
    for n in (10, 12, 14):
        pairs = [
            (a, b) for g in elements(n).values() for a, b in combinations(sorted(g), 2)
        ]
        assert all(inverse(a, n) == b for a, b in pairs)
        W = [w for pair in pairs for w in pair]
        result = modulus(n, W)
        codes = []
        for j, (a, b) in enumerate(pairs):
            gaps = [(row[2 * j] - row[2 * j + 1]) % 100003 for row in result]
            assert not any(gaps[:9])
            if n == 10:
                z = next(
                    Fraction(q[2])
                    for q in read("horizons", 58)["compass"]["rows"]
                    if q[:2] == [a, b]
                )
                assert (gaps[-1] * z.denominator - z.numerator) % 100003 == 0
            codes.append([a, b, gaps[-1]])
        out.append([n, codes])
    return out


def codes():
    # Build words by columns and check their actual pairwise distances.
    out = []
    for m in (6, 8):
        simplex = [
            sum(((a & u).bit_count() % 2) << a for a in range(m)) for u in range(1, 8)
        ]
        if m == 6:
            period = [1 | sum(1 << j for j in c) for c in combinations(range(1, 6), 2)]
            block = 6
        else:
            period = simplex
            block = 4
        basis = [simplex[j] for j in (0, 1, 3)]
        short = [[], basis, basis + [simplex[-1]], simplex[:-1], simplex, period[:-1]]
        charges = []
        for r in range(block + 1):
            words = period if r == block else short[r]
            price = min(
                sum((w >> i ^ w >> j) & 1 for w in words)
                for i, j in combinations(range(m), 2)
            )
            assert price == r
            N = m * m // 4
            lower = (m * (m - 1) * r // 2 + (m * (m - 2) // 4) * (r % 2) + N - 1) // N
            assert lower == len(words)
            charges.append(words)
        out.append(charges)
    return out


def run(times, inputs):
    result = {}
    for key, fn in (
        ("codes", codes),
        ("compass", compass),
        ("periods", records),
        ("switch", switch),
        ("either", common),
    ):
        t = process_time()
        result[key] = fn()
        times[key] = process_time() - t
    return result
