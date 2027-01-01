"""One bit for a transport rule which restores every table at every return."""

from collections import Counter
from itertools import combinations, permutations
from math import factorial

from ..sixtythree.rightsets_round import read, tariffs
from ._write import emit


def emit_table(layout, loss):
    D, a, b, pos = layout
    X = set(loss)
    dedicated = []
    dual = [None, None]
    for phase in (0, 1):
        home = D[phase]
        i = pos ^ phase
        active, other = (a, b) if phase == 0 else (b, a)
        missing = {t % 14 for t in X if t // 14 == phase}
        if len(missing) == 1:
            x = next(iter(missing))
            dual[i] = (other if x == active else active) + 14 * phase
            replacement = {x: other}
        elif not missing:
            dual[i] = active + 14 * phase
            dual[1 - i] = other + 14 * phase
            replacement = {}
        else:
            absent = sorted(missing - {a, b})
            avail = sorted({a, b} - missing)
            replacement = dict(zip(absent, avail, strict=True))
        dedicated.extend(replacement.get(v, v) + 14 * phase for v in home)
    W = tuple(dedicated + dual)
    assert set(W) == set(range(28)) - X
    return W


def options(table, loss):
    A = [x for x in loss if x < 14]
    B = [x - 14 for x in loss if x >= 14]
    for pos in (0, 1):
        a, b = table[24 + pos] % 14, table[25 - pos] % 14
        if not A or not B:
            choices = [(a, b)]
        elif a == b:
            choices = [(A[0], b), (a, B[0])]
        else:
            choices = [(a, b)]
            if a == B[0] and b == A[0]:
                choices.append((A[0], B[0]))
        for x, y in choices:
            if x == y:
                continue
            D = []
            for j, t in enumerate((A, B)):
                h = [v % 14 for v in table[12 * j : 12 * (j + 1)]]
                if len(t) == 1:
                    if t[0] not in (x, y):
                        r = (x, y)[1 - j]
                        h = [t[0] if z == r else z for z in h]
                elif len(t) == 2:
                    R = dict(
                        zip(
                            sorted({x, y} - set(t)),
                            sorted(set(t) - {x, y}),
                            strict=True,
                        )
                    )
                    h = [R.get(z, z) for z in h]
                D.append(tuple(h))
            if all(set(H) == set(range(14)) - {x, y} for H in D):
                L = (tuple(D), x, y, pos)
                if emit_table(L, loss) == table:
                    yield L


def run():
    # Up to simultaneous relabeling of names and independent relabeling of
    # dedicated positions, only these orders of a,b matter for the prices.
    losses = list(combinations(range(28), 2))
    E = [
        (e, (min(a, b), max(a, b)))
        for e in losses
        for a in e
        for b in range(28)
        if b not in e
    ]
    assert len(E) == 19656
    tests = []
    for a, b in [(0, 1), (1, 0), (0, 13), (13, 0)]:
        T = tuple(x for x in range(14) if x not in (a, b))
        L = ((T, T[::-1]), a, b, 0)
        V = {D: emit_table(L, D) for D in losses}
        menu = {D: sorted(options(W, D)) for D, W in V.items()}
        assert all(1 <= len(Y) <= 2 and L in Y for Y in menu.values())
        bills = Counter(tariffs(V[X], V[Y]) for X, Y in E)
        assert all(c <= 4 and u <= 5 for c, u in bills)
        tests.append(
            [
                a,
                b,
                sorted(bills.items()),
                sorted(Counter(map(len, menu.values())).items()),
            ]
        )
    both = Counter()
    for x, y in ((0, 0), (0, 1)):
        for i, j in permutations(range(14), 2):
            T = tuple(h for h in range(14) if h not in (i, j))
            V = emit_table(((T, T), i, j, 0), (x, 14 + y))
            both[x == y, V[24], V[25]] += 1
    assert len(both) == 2 * 169 and max(both.values()) == 2
    n = factorial(12)
    return {
        "trials": tests,
        "profiles": sorted(Counter(both.values()).items()),
        "mixed": 2 * factorial(13) ** 2,
        "homogeneous": n * factorial(14),
        "sheets": 2 * 14 * 13 * n * n,
        "triangles": read("rightsets_delay", 62)["fold"]["triangles"],
    }


if __name__ == "__main__":
    emit(run)
