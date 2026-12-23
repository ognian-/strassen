"""Marked opposite-parity signs after the two singleton equations."""

from collections import Counter
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import isqrt, prod


def roots(f):
    c = f(0)
    b = (f(1) - f(-1)) // 2
    a = f(1) - b - c
    assert f(2) == 4 * a + 2 * b + c
    if not a:
        if b:
            return {F(-c, b)}
        return set() if c else None
    d = b * b - 4 * a * c
    if d < 0 or isqrt(d) ** 2 != d:
        return set()
    return {F(-b + j * isqrt(d), 2 * a) for j in (-1, 1)}


def run(times, inputs):
    S, T = [[s for s in product((1, -1), repeat=4) if prod(s) == v] for v in [1, -1]]
    # Translate the first edge by an even sign vector. Cyclically permute
    # the two pairs and their endpoints, fixing the negative minority mark.
    log = []
    for j in (0, 7):
        a, b = S[0], T[j]
        for kind in ("circuit", "pairs"):
            cnt = Counter()
            example = {}
            for u, v in combinations(range(1, 8), 2):
                for i, k in permutations([t for t in range(8) if t != j], 2):

                    def delta(t):
                        return [
                            [x - y + t * (z - w) for x, y, z, w in zip(s, a, r, b)]
                            for s, r in ((S[u], T[i]), (S[v], T[k]))
                        ]

                    def det(t, h, l):
                        x, y = delta(t)
                        return x[h] * y[l] - x[l] * y[h]

                    allowed = None
                    for h, l in (
                        combinations(range(4), 2)
                        if kind == "circuit"
                        else [(0, 1), (2, 3)]
                    ):
                        Q = roots(lambda t: det(t, h, l))
                        if Q is not None:
                            allowed = Q if allowed is None else Q & allowed
                        if allowed == set():
                            break
                    crit = [F(11)] if allowed is None else sorted(allowed - {0, 1, -1})
                    for t in crit:
                        x, y = delta(t)
                        z = [h + t * l for h, l in zip(a, b)]
                        if kind == "pairs":
                            if any(
                                (x[h] or x[h + 1] or y[h] or y[h + 1])
                                and (
                                    not x[h] * z[h + 1] + (-x[h + 1] * z[h])
                                    and not y[h] * z[h + 1] + (-y[h + 1] * z[h])
                                )
                                for h in (0, 2)
                            ):
                                continue
                            if any(
                                bool(d[h]) != bool(d[h + 1])
                                for d in (x, y)
                                for h in (0, 2)
                            ):
                                continue
                        else:
                            if not all(x):
                                continue
                            if max(Counter(p / q for p, q in zip(z, x)).values()) >= 3:
                                continue
                        name = "generic" if allowed is None else str(t)
                        cnt[name] += 1
                        example.setdefault(name, [u, i, v, k])
            log.append([j, kind, dict(cnt), example])
    return log
