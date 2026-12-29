"""Separate two actual marked histories with a simultaneous sum system."""

from math import gcd
from itertools import product

from ..fortyseven.common import get


REQUIRES = ("slopepairs",)


def ratios(data, budget, forward):
    for w in data[:budget]:
        if forward:
            yield from w["scaled_first"]
        else:
            for a, b, *_ in w["fresh"]:
                yield a, b


def slopes(D, p, h, paid):
    S = {1, p - 1}
    for a, b in ratios(D, h, paid):
        for i, j in [(a, b), (b, a)]:
            if i % p and j % p:
                t = i * pow(j, -1, p) % p
                S.update((t, p - t))
    return S


def proof(p, t):
    # Equations on 3, 6, 8, 12, 16, 19, 24. Fix x=24 to 1,
    # and y=19 to t. Enumerate each necessary case for 3.
    witness = []
    for a in range(1, p):
        b = a + a
        d = b + b
        if 2 * d % p != 1:
            continue
        f = t - a
        c = 1 - f
        w = [v % p for v in (a, b, c, d, f, t, 1)]
        if 2 * c % p == f % p and all(w):
            witness.append(w)
    return witness


def coherent():
    out = []
    for n in (4, 6, 9, 10, 12, 25, 30, 35, 36, 49, 60, 70):
        # Branches 3,8 in the equations must satisfy 8u=3v.
        free = [
            (x, y) for x, y in product(range(n), repeat=2) if not (8 * x - 3 * y) % n
        ]
        assert set(free) == {(3 * j % n, 8 * j % n) for j in range(n)}
        allmarks = {(8 * x % n, (x + 2 * y) % n) for x, y in free}
        assert len(allmarks) == n
        record = []
        for d in range(1, n + 1):
            if n % d:
                continue
            R = range(0, n, n // d)
            H = {}
            for x, y in allmarks:
                for s, t in product(R, repeat=2):
                    k = (x + s) % n, (y + t) % n
                    H[k] = H.get(k, 0) + 1
            assert len(H) == n * d and set(H.values()) == {d}
            assert all((19 * x - 24 * y) * d % n == 0 for x, y in H)
            record.append([d, len(H)])
        out.append([n, record])
    return out


def run(times, inputs):
    z = get("slopepairs", inputs)
    # Choose the first prime on which the specific simultaneous
    # separator survives all signed forward probes at six loops.
    steps = []
    t = False
    for p in range(29, 8192, 2):
        if any(not p % u for u in range(2, 1 + int(p**0.5))):
            continue
        A = slopes(z, p, 6, True)
        B = slopes(z, p, 6, False)
        r = 19 * pow(24, -1, p) % p
        if r not in A and len(A) < p - 2:
            q = next(v for v in range(1, p) if v != r and v not in A)
            t = True
            steps.append([p, len(A), len(B)])
            break
        steps.append([p, len(A), len(B)])
    assert t
    roots = [proof(p, v) for v in [r, q]]
    assert list(map(len, roots)) == [1, 0]
    for a, b in ratios(z, 6, True):
        for i, j in [(a, b), (b, a)]:
            for sign in (-1, 1):
                assert all((i + sign * j * x) % p for x in (r, q))
    return {
        "earlier": steps,
        "clock": p,
        "marks": [[1, r], [1, q]],
        "solutions": roots,
        "composite": coherent(),
    }
