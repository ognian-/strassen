"""What remains of degree seven and eight under all relabelings of the punctures?"""

from collections import Counter
from itertools import permutations, product

from ..fiftytwo.marked import half
from ._rings import (
    bracket,
    derivative,
    diff,
    forget,
    inverse,
    letter,
    material,
    parts,
    private,
    reading,
    reduce_word,
    square,
    template,
    total,
    trace,
)


def stat(p):
    n = len(p)
    r = [p.index(i) for i in range(n)]
    x = [0] * n
    y = [0] * n
    gap = turns = h = 0
    for i, j, a, b, c in square(p):
        x[i] += a
        x[j] -= a
        y[i] += b
        y[j] -= b
        gap += a * a - b * b
        turns += int(bool(a) and (r[i] < i) == (r[j] < j))
        h += int(c == -2)
    assert x == [i - r[i] for i in range(n)] and not any(y)
    q = sum(i > r[i] for i in range(n))
    assert 2 * h <= min((n - q) * (n - q - 1), q * (q + 1))
    assert gap == q + 2 * (turns - h)
    if p[0]:
        r1 = [(j - 1) % n for j in r[1:] + r[:1]]
        assert sum((j - t) ** 2 for j, t in enumerate(r1)) - sum(
            i * i for i in x
        ) == 2 * n * (n - p[0] - r[0])
    return gap, sum(i * i for i in x), q


def direct(p, marks, shared, base):
    n = len(p)
    r = [p.index(i) for i in range(n)]
    sig = [Counter() for _ in range(n)]
    for i, w in enumerate(marks):
        for x in w:
            sig[i][abs(x)] += 1 if x > 0 else -1
    D = [sig[r[i]] != sig[i] for i in range(n)]
    a, b, c = base
    if any(D):
        d = 7
        key = sum(
            (sum(sig[r[i]].values()) - sum(sig[i].values())) * (i - r[i])
            for i in range(n)
        )
        forecast = total((2 * key, a))
    else:
        d = 8
        g, rho, _ = stat(p)
        key = (g, rho)
        forecast = total((g, b), (rho - 2 * g, c))
    x, y = material(p, marks, shared)
    f = diff(x, y, d)
    assert f and forecast == forget(f)
    if d == 7:
        assert parts(x)[0] == parts(y)[0] and parts(x)[0]
    return (d, shared, bool(forecast)), (p, marks, key, len(f), len(forecast))


def ambiguity():
    p = (2, 3, 0, 1)
    X, Y = material(p, [()] * 4, False)
    rename = [8, 7, 3, 4, 6, 5, 1, 2]
    assert tuple(rename[abs(i) - 1] * (1 if i > 0 else -1) for i in X) == Y and X != Y
    x, y = material(p, [()] * 4, True)
    assert not forget(diff(X, Y, 8)) and forget(diff(x, y, 8))
    return p, rename, X, Y


def turn(w, i, j):
    """Conjugate an adjacent full twist onto the indicated zero-based pair."""
    for k in range(j, i + 1, -1):
        w = half(w, k)
    w = half(half(w, i + 1), i + 1)
    for k in range(i + 2, j + 1):
        a = []
        for b in w:
            c = abs(b)
            t = (k + 1,) if c == k else (-k - 1, k, k + 1) if c == k + 1 else (c,)
            a.extend(t if b > 0 else inverse(t))
        w = reduce_word(a)
    return w


def basing():
    # A pure full turn in the first two adjacent positions.
    basis = template(True)[0]
    a, b = private(0), private(1)
    K = (0, 0, 1, 0, 1, 2, 3)
    assert basis[K] == -1
    for L in (a, b):
        for R in (a, b):
            t = trace(bracket(letter(0), L), bracket(letter(0), R))
            for x, y in product(range(5), repeat=2):
                assert not forget(derivative(t, x, y)).get(K)
    U = total((1, a), (-1, b))
    P = trace(bracket(letter(0), U), bracket(letter(4), U))

    def pure(t, i, j):
        return total((1, derivative(t, i, j)), (1, derivative(t, j, i)))

    assert forget(derivative(P, 0, 1)) == total((-2, basis))
    # With current letter numbers s=1, h=2, x=3, y=4, t=5.
    rows = []
    changes = []
    for index, stem in enumerate(((1,), (5,), (1, 5))):

        def shift(w):
            return tuple((abs(z) + 1) * (1 if z > 0 else -1) for z in w)

        a0 = tuple(shift(t) for t in ((1, 2, -1, -2), (1, 3, -1, -3)))
        u, v = a0
        C = tuple(-i for i in reversed(stem))
        prev = stem + u + C + v
        x = tuple(-i for i in reversed(prev)) + stem + v + C + u
        y = (
            tuple(-i for i in reversed(stem + u + C))
            + stem
            + v
            + C
            + tuple(-i for i in reversed(v))
            + u
        )
        D = parts(x)[0]
        assert parts(y)[0] == D
        pairs = [(0, 1), (0, 2), (0, 4), (1, 2)] if index == 0 else [(0, 1)]
        for i, j in pairs:
            x2 = turn(x, i, j)
            assert parts(x2)[0] == D
            delta = total((1, reading(x2, 7)), (-1, reading(x, 7)))
            assert delta == pure(trace(D, D), i, j)
            F = forget(delta)
            changes.append(F)
            rows.append(
                [stem, i, j, len(F), F.get(K, 0), forget(diff(x, y, 7)).get(K, 0)]
            )
    weights = (-1, -6, 4, -6, 2, -2)
    assert total(*zip(weights, changes, strict=True)) == total((8, basis))
    return [K, rows, weights]


def run(times, inputs):
    hist = []
    check = Counter()
    examples = {}
    bases = {s: template(s) for s in (False, True)}
    for n in range(2, 10):
        weights = Counter()
        zero = Counter()
        opt = {}
        for p in permutations(range(n)):
            g, rho, _q = stat(p)
            weights[g] += 1
            if rho:
                opt.setdefault(g, p)
                # Compare one exceptional stem at 0 and a linear ramp.
                r = [p.index(i) for i in range(n)]
                zero[bool(g), bool(p[0] + r[0])] += 1
                assert sum((r[i] - i) * (i - r[i]) for i in range(n)) == -rho
                if n <= 4:
                    for shared in (False, True):
                        s = n + 2 if shared else 2 * n + 1
                        for marks in (
                            [()] * n,
                            [(s,) * i for i in range(n)],
                            [(s,)] + [()] * (n - 1),
                            [(s, s + 1) if i % 2 else (s + 1, s) for i in range(n)],
                        ):
                            key, rec = direct(p, marks, shared, bases[shared])
                            check[key] += 1
                            examples.setdefault(key, rec)
        lo = -(((n - 1) // 2) ** 2)
        hi = n * (n - 1) // 2
        assert min(weights) == lo and max(weights) == hi
        h = (n - 1) // 2
        assert weights[lo] == (1 if n % 2 else (h + 1) * (h + 2) // 2)
        r = [(i + h) % n for i in range(n)]
        assert stat(tuple(r.index(i) for i in range(n)))[0] == lo
        hist.append(
            [n, sorted(weights.items()), sorted(zero.items()), opt.get(lo), opt[hi]]
        )
    return {
        "bases": [[s, [sorted(t.items()) for t in z]] for s, z in bases.items()],
        "range": hist,
        "count": sorted(check.items()),
        "examples": sorted(examples.items()),
        "independent": basing(),
        "words": ambiguity(),
    }
