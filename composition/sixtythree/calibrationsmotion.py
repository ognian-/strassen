"""Choose a pair before learning a budget. Buy a polarity after the first actual jump."""

from collections import Counter
from functools import cache
from itertools import product

from ..sixtyone.calibrationsflags import S, statistics
from ..sixtyone.calibrationsjets import bits, budgets, old, prev, project
from ..sixtytwo.calibrationsflags import quote
from ._write import emit


@cache
def game(n, a, mark, cap, G, mode):
    pairs = [(mark ^ (1 << i)) & a for i in bits(mark)]
    # Forbid an empty surviving pair in modes with a star.
    if mode.endswith("*"):
        pairs = [p for p in pairs if p]
    full = (1 << (1 << n)) - 1
    levels = []
    while True:
        valid = [[prev(n, a, k, cap, g) for k in pairs] for g in G]

        def joint(indices, valid=valid):
            if mode.startswith("after"):
                x = full
                for i in indices:
                    v = 0
                    for y in valid[i]:
                        v |= y
                    x &= v
                return x
            x = 0
            for j in range(len(pairs)):
                v = full
                for i in indices:
                    v &= valid[i][j]
                x |= v
            return x

        levels.append(joint(range(len(G))))
        nxt = tuple(
            v & joint([j for j in range(len(G)) if j != i]) for i, v in enumerate(G)
        )
        if nxt == G or not levels[-1]:
            break
        G = nxt
    return levels[0], levels[min(1, len(levels) - 1)], levels[-1]


def jets():
    data = []
    for name, n, G in budgets()[1]:
        counts = Counter()
        examples = {}
        modes = ("after", "before", "after*", "before*")
        for prefix, *_ in old(60, "calibrationsjets")["prefixes"][name]["prices"]:
            W = project(prefix, G)
            for marked, cap in product(
                [i for i in range(1 << n) if i.bit_count() == 3], range(1, n + 1)
            ):
                records = []
                for mode in modes:
                    levels = [(1 << (1 << n)) - 1] * 3
                    for a, g in W:
                        for k, val in enumerate(game(n, a, marked, cap, g, mode)):
                            levels[k] &= val
                    counts[mode, cap, -1] += 1
                    for k, v in enumerate(levels):
                        counts[mode, cap, k] += int(bool(v))
                    records.append(levels)
                for j, k in ((0, 1), (0, 2), (2, 3), (1, 3)):
                    assert all(
                        not x & ~y for x, y in zip(records[k], records[j], strict=True)
                    )
                    if records[j][-1] and not records[k][-1]:
                        examples.setdefault(
                            modes[j] + "/" + modes[k], [prefix, marked, cap, records]
                        )
        data.append(
            [
                name,
                [
                    [mode, c, [counts[mode, c, j] for j in range(-1, 3)]]
                    for c in range(1, n + 1)
                    for mode in modes
                ],
                examples,
            ]
        )
    return data


def rates(H, D, M):
    A = {}
    n = len(H)
    for t in reversed(range(n)):
        X = {}
        for (u, v), prior in H[t].items():
            j = (t - u - v) % 2

            def price(f, g, mode, A=A, t=t, j=j, u=u, v=v):
                stop = max(0, max(g * G - f * L for G, L, *_ in M))
                if t + 1 == n:
                    return stop
                left = A[u + 1 - j, v + j][mode]
                right = A[u, v][mode]
                if mode == 7 and t == u + v:
                    right = A[u, v][8]
                if mode == 3:
                    right = A[u, v][4]
                return max(stop, left + right - S * (f + g))

            k = tuple(price(f, g, i) for i, (f, g) in enumerate(prior))
            f, g = map(sum, zip(*prior, strict=True))
            ask = sum(k) - S * (f + g)
            unrestricted = price(f, g, 2)
            jump = price(f, g, 3)
            seen = t > u + v
            first = ask if t - u - v == 1 else 0
            X[u, v] = (
                *k,
                max(unrestricted, ask),
                jump,
                max(jump, ask),
                max(unrestricted, ask) if seen else price(f, g, 5),
                max(price(f, g, 6), first),
                price(f, g, 7),
                max(price(f, g, 7), first),
            )
        A = X
    stop = max(0, max(G - L for G, L, *_ in M) * D)

    def score(w):
        return max(stop, w - 2 * S * D) // (2 * D) - S

    ref = quote(H, D, M)
    z = [score(w) for w in A[0, 0][2:]]
    assert z[0] == ref[2] and ref[1] <= z[1] <= z[3] <= z[0] and ref[1] <= z[4] <= z[3]
    assert ref[1] <= z[5] <= min(z[1], z[4])
    return [ref[1], z[5], z[4], z[1], z[3], z[0]]


def flags():
    cases = {v[0]: v for v in old(60, "calibrationsreset")}
    out = []
    for row in old(61, "calibrationsflags"):
        if not row["dates"]:
            continue
        x, y, *_ = cases[row["x"]]
        H, D = statistics(x, y, cases[x][6], 32)
        for k, m, M, _ in row["dates"]:
            out.append([x, k, m, rates(H, D, M)])
    return out


def run():
    return {"jets": jets(), "flags": flags()}


if __name__ == "__main__":
    emit(run)
