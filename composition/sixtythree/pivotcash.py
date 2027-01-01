"""Which live grade labels must be paid for on the recursive tape?"""

from functools import cache

import numpy as np

from ..sixtyone.spinorgames import bank, histories, past
from ._write import emit


@cache
def leaves(t, m):
    if not t:
        return 1
    if not m:
        return 2**t
    return max(2 * leaves(t - 1, m), leaves(t - 1, m) + 2 * leaves(t - 1, m - 1))


def tree(questions, budget):
    full = (1 << 42) - 1

    @cache
    def solve(P, t, m):
        if not P:
            return -1
        if not P & (P - 1):
            return P.bit_length() - 1
        if not t or P.bit_count() > leaves(t, m):
            return
        options = []
        seen = set()
        for i, j, U, V in questions:
            z = P & ~(U | V)
            x = P & U
            y = P & V
            for buy in range(1 + bool(m)):
                parts = (z, x, y) if buy else (z, x | y)
                k = max(v.bit_count() for v in parts)
                signature = (buy, z if buy else 0, tuple(sorted(v for v in parts if v)))
                if k == P.bit_count() or signature in seen:
                    continue
                seen.add(signature)
                options.append((k, buy, i, j, parts))
        for _, buy, i, j, parts in sorted(options):
            a = []
            for h, p in enumerate(parts):
                x = solve(p, t - 1, m - int(h != 0 and buy))
                if x is None:
                    break
                a.append(x)
            else:
                return [i, j, buy, a]

    return solve(full, 4, budget)


def run():
    labels, M, frames = histories()
    bank0 = bank("recursive")
    prices = []
    tapes = {}
    records = {}
    used = []
    panel = past(62, "pivotgrade")["available"]
    for i in sorted({0, *[a for x, y, _ in panel for a in (x, y)]}):
        f = frames[i][0]
        a, b, c = [X[:, f, :][:, :, f].reshape(392, 64) for X in bank0]
        v = (M.reshape(21, 64) @ a.T) * (M.transpose(0, 2, 1).reshape(21, 64) @ b.T)
        assert np.array_equal(
            v @ c, np.tile(np.eye(8, dtype=int).reshape(1, 64), (21, 1))
        )
        raw = tapes[i] = np.vstack([v, -v])
        q = {}
        for k, r in enumerate(raw.T):
            if not np.any(r):
                continue
            u, w = [
                sum(1 << int(i) for i in np.flatnonzero(r * s > 0)) for s in [1, -1]
            ]
            if (w, u) not in q:
                q.setdefault((u, w), k)
        records[i] = [(i, j, u, w) for (u, w), j in q.items()]
    for a, b, _ in panel:
        tests = records[0] + records[a] + records[b]
        costs = []
        for budget in (2, 3, 4):
            answer = tree(tests, budget)
            costs.append([budget, answer is not None])
            if answer is not None:
                break
        assert answer
        prices.append([a, b, costs])
        if not used or budget < used[0]:
            paths = []
            for r in range(42):
                pay = 0
                t = answer
                calls = []
                while isinstance(t, list):
                    i, j, k, children = t
                    z = int(tapes[i][r, j])
                    calls.append([i, j, z, k])
                    t = children[0] if not z else children[1 + (k and z < 0)]
                    pay += int(bool(k * z))
                assert t == r and pay <= budget
                paths.append([pay, calls])
            used = [budget, a, b, answer, paths]
    print([(a, b, z[-1][0]) for a, b, z in prices], flush=True)
    return {"labels": labels, "bills": prices, "tree": used}


if __name__ == "__main__":
    emit(run)
