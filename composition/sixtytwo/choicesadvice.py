"""Fixed-list advance hints for two new outsider names."""

from itertools import product

from ..fortyseven.common import past
from ._write import emit


def tariff(V, p, change, order):
    pairs = [(a, b) for a, b in product(range(3), repeat=2) if a != b or not change]
    vals = []
    for z, g, T, _, A in V:

        def cost(i, j, g=g, T=T, A=A, z=z):
            return 2 * (g + T + A[i][0] + A[j][1]) + p * sum(z)

        v = [max(cost(a, b), cost(b, a)) if not order else cost(a, b) for a, b in pairs]
        vals.append((z, v))
    levels = []
    full = (1 << len(pairs)) - 1
    best = full + 1
    for t in sorted({v for z, row in vals for v in row}):
        cover = {}
        for z, row in vals:
            m = sum(1 << i for i, w in enumerate(row) if w <= t)
            cover.setdefault(m, z)
        if sum(1 for i in range(len(pairs)) if any(m >> i & 1 for m in cover)) != len(
            pairs
        ):
            continue
        queue = {0: []}
        for m, z in cover.items():
            for n, path in list(queue.items()):
                if n | m not in queue or len(queue[n | m]) > len(path) + 1:
                    queue[n | m] = path + [[m, z]]
        d = len(queue[full])
        if d < best:
            levels.append([t, d, queue[full]])
            best = d
        if d == 1:
            break
    return levels


def run():
    data = []
    for unit, mode, j, V, *_ in past(61, "choicesrenew")["prices"]:
        if unit or mode == "end":
            continue
        for p in [8, 10] if mode == "verified" else [5]:
            for change in (False, True):
                for order in (True, False):
                    answer = tariff(V, p, change, order)
                    if j == 0:
                        print(mode, p, change, order, answer)
                    data.append([mode, p, j, change, order, answer])
    return data


if __name__ == "__main__":
    emit(run)
