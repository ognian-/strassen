"""LXVI. Returned closures, exchanged marked arms and diagonal constraints."""

from itertools import combinations, permutations, product
from math import comb

from ..sixtyfive.quartic import CUTS, NEAR, PANEL, balanced, subsets
from ..sixtyfour.quartic import REAL, sector
from ..sixtytwo.quartic import modular_rank
from ._write import emit


def rank47():
    menu = ["14702" if x == "01202" else x for x in REAL]
    words = sector(3)

    def rows():
        for code in menu:
            i, j, k, m, n = map(int, code)
            for w in words:
                if (w[i], w[j], w[k]) != (-1, 0, 1):
                    continue
                row = []
                for a, b, c in permutations([-1, 0, 1]):
                    v = list(w)
                    v[i], v[j], v[k] = a, b, c
                    val = (
                        (a - b)
                        * (b - c)
                        * (c - a)
                        // 2
                        * (-1) ** (((m * b + n * c) % 4) // 2)
                    )
                    row.append((words[tuple(v)], val))
                yield row

    return modular_rank(rows(), 47)


def demands(menu, loss):
    result = []
    for t in range(1, 256):
        if t.bit_count() % 2:
            continue
        s = t.bit_count() // 2
        donors = [(c, h) for c, h in menu if balanced(t, c)]
        rows = max(0, s + 1 + loss - len(donors))
        ds = []
        for u in subsets(t, s):
            cnt = sum(bit(t, u, c, h) for c, h in donors)
            for v, w in [(0, len(donors) - cnt), (1, cnt)]:
                if w < 1 + loss:
                    ds.append((u, v))
                    rows = max(rows, 1 + loss - w)
        if rows:
            result.append((t, rows, ds))
    return result


def bit(t, u, c, h):
    return ((u & c).bit_count() + (t & h).bit_count()) & 1


def replacements():
    result = []
    for i in range(len(NEAR)):
        req = demands(NEAR[:i] + NEAR[i + 1 :], 0)
        masks = [c for c in CUTS if all(w == 1 and balanced(t, c) for t, w, _ in req)]
        feasible = []
        for c in masks:
            for h in range(128):
                if all(bit(t, u, c, h) == v for t, _, ds in req for u, v in ds):
                    feasible.append([c, h])
        result.append([len(req), masks, feasible])
    return result


def loss():
    req = demands(PANEL, 1)
    one = sum(1 << j for j in range(len(req)))
    two = sum(1 << j for j, (_, w, _) in enumerate(req) if w == 2)
    assert max(w for _, w, _ in req) <= 2
    coverage = []
    for c in CUTS:
        # Even with arbitrary signs any one new donor either balances T or misses.
        coverage.append(
            sum(1 << j for j, (t, _, _) in enumerate(req) if balanced(t, c))
        )

    def count(k, a, b, start):
        if not k:
            return int(not a)
        if k == 1:
            return 0 if b else sum(not (a & ~c) for c in coverage[start:])
        return sum(
            count(k - 1, (a & ~coverage[i]) | b, b & ~coverage[i], i)
            for i in range(start, len(CUTS))
        )

    return [
        len(req),
        two.bit_count(),
        [[k, comb(34 + k, k), count(k, one, two, 0)] for k in range(1, 6)],
    ]


def distance():
    result = []
    for j in range(4):
        rows = []
        for J in combinations(range(6), j):
            weight = 0
            for v in product((-1, 1), repeat=7 - j):
                eta = dict(zip([i for i in range(7) if i not in J], v))
                if j == 3:
                    value = all((i in J) != (i + 1 in J) for i in (0, 2, 4))
                else:
                    value = 1
                    for a in range(j):

                        def idx(i, a=a):
                            return 3 * a + i % 3

                        value *= sum(
                            eta[idx(i + 1)] - eta[idx(i - 1)]
                            for i in range(3)
                            if idx(i) in J
                            and idx(i + 1) not in J
                            and idx(i - 1) not in J
                        )
                weight += bool(value)
            if weight:
                rows.append(weight)
        result.append([j, rows, sum(rows)])
    return result


def run():
    walsh = [
        sum((-1) ** ((u & t).bit_count()) for u in range(1, 128)) for t in range(128)
    ]
    return {
        "walsh": walsh,
        "distances": distance(),
        "near": replacements(),
        "one_loss": loss(),
        "real_mod47": rank47(),
    }


if __name__ == "__main__":
    emit(run)
