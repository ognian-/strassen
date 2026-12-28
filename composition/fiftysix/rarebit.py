"""Pay for a rare-event signal when one service position survives the whole stream."""

from itertools import product

import numpy as np

from ..fiftyfive import changebill as old

# Quarter ticks. Include old rates, advance purchase, and a costly target.
PRICES = ((3, 1, 2, 4), (3, 1, 2, 100), (1, 2, 1, 4), (4, 1, 0, 100))


class Book:
    def __init__(self, rule, rates, dual):
        t, u, s, self.f = rates
        self.rule = rule
        J, A, B, F = old.edges(rule)
        self.n = 840
        J, A, B, F = (x[: self.n] for x in (J, A, B, F))
        # Invalid rows of the padded rectangular arrays point to zero.
        assert J.max() < self.n
        self.J = J
        W = old.rates(dual)
        cost = np.where(F < 0, old.INF, s * W[A] * F)
        self.early = t * old.D[A, B] + cost
        self.middle = u * old.D[A, B] + cost
        self.final = []
        for d, req in zip((0, 1, 1), ([4], [5], [2, 5]), strict=True):
            feasible = np.array([set(req) <= {a, b} for a, b, h in old.V[: self.n]])
            self.final.append(np.where(feasible[J], 4 * old.L[d, A, B] + cost, old.INF))
        self.lose = int(s * W[4])
        self.trip = 4 * int(old.L[1, 4, 2] + old.L[0, 2, 4])

    def step(self, tail, l, signal):
        # Information dates at P, Q and R. Each minimization chooses a legal move.
        J = self.J
        a, b, c = [
            (z + tail[max(0, l - (i == 2))][J]).min(axis=1)
            for i, z in enumerate(self.final)
        ]
        if not l:
            c = np.zeros_like(c)

        def advance(x):
            return (self.early + x[J]).min(axis=1)

        def resale(x):
            return (self.middle + x[J]).min(axis=1)

        A, B, C = map(resale, (a, b, c))
        M = np.maximum
        if not signal:
            # Compulsory purchase at Q is weakly dominated by the same fee at P.
            target = M(advance(A), advance(resale(M(b, c))))
            unpaid = advance(resale(M(M(a, b), c)))
        else:
            target = M(advance(A), advance(M(B, C)))
            later = np.minimum(resale(M(a, b)), self.f + M(A, B))
            unpaid = advance(M(C, later))
        return np.minimum(unpaid, self.f + target)

    def settle(self, signal, L):
        # Lock 5 and move 4 to 2 on c, back on a. At most L round trips.
        cap = self.lose + L * self.trip + 1
        tail = np.zeros((L + 1, self.n), dtype=np.int64)
        rows = []
        while True:
            new = np.stack([self.step(tail, l, signal) for l in range(L + 1)])
            new = np.minimum(new, cap)
            assert np.all(new >= tail)
            p = new[:, :210]
            v = p.min(axis=1)
            assert v.max() < cap
            rows.append(
                [
                    [int(t), int(np.count_nonzero(q == t)), old.V[int(q.argmin())][:2]]
                    for t, q in zip(v, p, strict=True)
                ]
            )
            if np.array_equal(new, tail):
                return rows, cap
            tail = new


def example(rule, rates, dual, L=2):
    B = Book(rule, rates, dual)
    off, cap = B.settle(False, L)
    on, _ = B.settle(True, L)
    h = max(len(off), len(on))
    profiles = []
    for l in range(L + 1):
        a, b = (
            [r[l][0] for r in seq] + [seq[-1][l][0]] * (h - len(seq))
            for seq in (off, on)
        )
        z = [x - y for x, y in zip(a, b, strict=True)]
        assert min(z) >= 0
        if not l:
            assert max(a) == max(b) == 0
        profiles.append([a, b, z])
    return {
        "prices": rates,
        "weight": int(dual),
        "rule": rule,
        "stop": [len(off), len(on)],
        "cap": cap,
        "curves": profiles,
        "initial": [off[0], on[0]],
        "final": [off[-1], on[-1]],
    }


def run(times, inputs):
    old.matching()
    out = [example(*p) for p in product(("locked", "survive"), PRICES, (False, True))]
    for i, r in enumerate(out[: len(out) // 2]):
        s = out[i + len(out) // 2]
        for x, y in zip(r["curves"], s["curves"], strict=True):
            for a, b in zip(x[:2], y[:2], strict=True):
                assert a[-1] >= b[-1]
    return out
