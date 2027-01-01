"""Both mass orientations, retaining the actual degree histogram and the inserted-site count."""

from collections import Counter
from itertools import combinations

from ..sixtyfour import movement_unpaired as f
from ._write import emit

C = f.C


def formulas(m, q, l):
    # All three types; allow any contraction-valid multiplicities by construction.
    T = q + l
    floor = C(m - 1) + C(q)

    def hist(*pairs):
        b = Counter()
        for d, t in pairs:
            if t:
                b[d] += t
        assert (
            b.total() == m + T
            and floor in b
            and sum(x * y for x, y in b.items()) % 3 == 0
        )
        return tuple(sorted(b.items()))

    for x in (0, *range(2, m - 1)):
        E = C(x)
        yield (
            0,
            hist(
                (floor, m - x),
                (floor + (x - 1) * T, x),
                (C(q) + E, l),
                (C(q) + E + (q - 1) * (m + l - 1), q),
            ),
        )
        if not l:
            for y in range(x, m - x):
                if x and y >= 2:
                    E = C(x) + C(y)
                    yield (
                        0,
                        hist(
                            (floor, m - x - y),
                            (floor + (x - 1) * T, x),
                            (floor + (y - 1) * T, y),
                            (C(q) + E + (q - 1) * (m - 1), q),
                        ),
                    )
    for b in range(3, l + 1):
        yield (
            2,
            hist(
                (floor, m),
                (C(q), l - b),
                (C(q) + C(b - 1), b),
                (C(q) + (q - 1) * (m + l - 1), q),
            ),
        )
    for b in range(1, l + 1):
        for h in range(m - 1):
            if not h and b < 2:
                continue
            for x in (0, *range(2, m - h - int(not h))):
                if l > b and h > 1 and x:
                    continue
                A = C(q) + C(h) + C(x)
                X = floor + (x - 1) * T
                H = floor + (h - 1) * T + q * b + C(b)
                Y = A + q * (b - 1) + C(b - 1) + h * (q + b - 1)
                Z = Y + (q - 1) * (m - h + l - b)
                if q > m:
                    assert Z > floor and Z > Y and (not x or Z > X) and (not h or Z > H)
                if l == b and h:
                    assert H - Y == C(m - 1) - C(h) - C(x) + h - 1 > 0
                yield (
                    1,
                    hist(
                        (floor, m - x - h), (H, h), (X, x), (Y, b), (Z, q), (A, l - b)
                    ),
                )


def run():
    old = f.run()
    out = []
    examples = []
    for n in range(7, 26):
        count = Counter()
        for a, M in combinations(range(3, n - 2), 2):
            l = n - a - M
            if l < 0:
                continue
            one = set()
            for index, (m, q) in enumerate(((M, a), (a, M))):
                for kind, h in formulas(m, q, l):
                    count["large" if not index else "small"] += 1
                    if index:
                        assert h not in one
                    else:
                        one.add(h)
                    where = dict(h)
                    if C(a - 1) + C(M) in where and C(M - 1) + C(a) in where:
                        count[f"both-{index}"] += 1
                        if h[-1][1] == M:
                            count[f"high-{index}"] += 1
                            if not index and len(examples) < 5:
                                examples.append([a, M, l, kind, h])
        out.append([n, count])
    return {"terms": out, "both": examples, "installed": old}


if __name__ == "__main__":
    emit(run)
