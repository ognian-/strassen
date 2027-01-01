"""Small residual caps for the one-step repair using an even cycle."""

from itertools import combinations, product

from ._write import emit
from .horizons_bank import pick


def trial(t, k):
    guards = [(j, (j + 1) % t) for j in range(t)]
    guards = [tuple(sorted(guards.pop()))] + guards
    rest = [
        e for l in range(2, t + 1) for e in combinations(range(t), l) if e not in guards
    ]

    def make(Y, side):
        P = [tuple(int(i in u) for i in range(t)) + ((1 - len(u)) % 3,) for u in Y]
        data = []
        for E, s in product(combinations(range(k + t + 1), 2), range(2)):
            v = pick(E, s, P, side)
            if v is None:
                return
            keep, c0 = v
            data.append(
                [
                    E,
                    s,
                    [j for j in range(k) if j not in keep],
                    [i - k for i in keep if i >= k],
                    c0,
                ]
            )
        return {"k": k, "t": t, "rows": data, "sides": side, "pairs": Y}

    p = k - t
    for extra in (rest[:p], rest[::-1][:p]):
        for n in range(0, t, 2):
            h = [0] * (k // 2) + [1] * (k // 2)
            syst = h[n:] + h[:n]
            for flags in (
                [i % 2 for i in range(t)] + [1],
                [1 - i % 2 for i in range(t)] + [1],
            ):
                side = syst + flags
                if row := make(extra + guards, side):
                    return row
    return [t, k]


def run():
    return [trial(t, k) for t in (4, 6, 8, 10) for k in range(t, 11, 2)]


if __name__ == "__main__":
    emit(run)
