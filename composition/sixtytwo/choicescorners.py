"""Common affine cells for seven moving offsets."""

from itertools import product
from math import lcm

from ..sixtyone import choicescontact as c
from ._write import emit
from .choicespins import F, centre, pulse


def corners(j, h):
    i = j // 2
    for ds in product([-1, 1], repeat=7):
        x = (c.centre if j % 2 else centre)(i)
        n = 0
        for k in range(8):
            if k == j + h:
                continue
            u = ds[n]
            n += 1
            if k in (j, j + 1):
                u = h if u > 0 else h - 1
            x[k] += u * F(1, 10**6)
        yield x, (c.lift if j % 2 else pulse)(i, x)


def check(j, h):
    X, W = zip(*corners(j, h))
    S = lcm(67, *(a.denominator for v in [*X, *W] for a in v))
    x = [[int(a * S) for a in c.initial()] for _ in X]
    cells = []
    for r, fees in enumerate(zip(*W, strict=True)):
        y = [
            [a + (2 - k % 2) * int(f * S) for k, a in enumerate(v)]
            for v, f in zip(x, fees)
        ]
        groups = {}
        for k, u in enumerate(zip(*y)):
            b = min(u) // S
            if max(u) > (b + 1) * S:
                return [j, h, r, k, "cell"]
            groups.setdefault(b, []).append(k)
        x = [[] for _ in X]
        signature = []
        for b, G in sorted(groups.items()):
            w = [sum(row[k] - b * S for k in G) for row in y]
            d = min(w) // S
            if max(w) > (d + 1) * S:
                return [j, h, r, b, "carry"]
            signature.append([G, b, d])
            for row, t in zip(x, w):
                if d == len(G):
                    row.extend([(b + 1) * S] * d)
                else:
                    row.extend(
                        [b * S] * (len(G) - 1 - d)
                        + [b * S + t - d * S]
                        + [(b + 1) * S] * d
                    )
        cells.append(signature)
    translates = {
        a - int(t * S) for orig, actual in zip(X, x) for t, a in zip(orig, actual)
    }
    if len(translates) != 1:
        return [j, h, "translation", len(translates)]
    t = translates.pop()
    assert t % S == 0
    return [j, h, t // S, S, cells]


def run():
    data = []
    for j in range(6):
        for h in range(2):
            row = check(j, h)
            print(row[:4], flush=True)
            data.append(row)
    return data


if __name__ == "__main__":
    emit(run)
