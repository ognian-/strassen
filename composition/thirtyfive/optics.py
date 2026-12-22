from ..thirtythree.optics import previous, p, instruments
from .common import get, past
from collections import Counter
from itertools import product, combinations
from functools import cache


def game(loss, b, c, known):
    histories = [
        t for t in product(range(3), repeat=3) if t[0] != t[1] and t[1] != t[2]
    ]

    @cache
    def step(old, U, d):
        if d == 3:
            return max(v for _, v in U)

        def action(V):
            return min(
                c * (k != old) + step(k, tuple((t, v + q[t[d]]) for t, v in V), d + 1)
                for k, q in enumerate(loss)
            )

        parts = [tuple((t, v) for t, v in U if (t[d] == 2) == s) for s in (0, 1)]
        return min(action(U), b + max(action(V) for V in parts if V))

    if known:
        return max(
            min(
                step(k, tuple((t, 0) for t in histories if t[0] == i), 1)
                for k, q in enumerate(loss)
                if q[i] == min(x[i] for x in loss)
            )
            for i in range(3)
        )
    return min(step(k, tuple((t, 0) for t in histories), 1) for k in range(len(loss)))


def jets(edges):
    def col(m):
        return sum(((x & m == m) ^ (y & m == m)) << i for i, (x, y) in enumerate(edges))

    target = (1 << len(edges)) - 1
    table = {}
    for n in range(1, 11):
        for ids in combinations(range(10), n):
            v = 0
            for i in ids:
                v ^= col(1 << i)
            if v == target:
                return ["linear", ids]
    terms = [(1 << i) for i in range(10)] + [
        (1 << i) | (1 << j) for i, j in combinations(range(10), 2)
    ]
    for m in terms:
        x = col(m)
        g = {m}
        while x:
            k = x.bit_length()
            if k not in table:
                table[k] = x, g
                break
            y, u = table[k]
            x ^= y
            g ^= u
    x = target
    g = set()
    while x:
        k = x.bit_length()
        if k not in table:
            return ["inconsistent", len(table), x]
        y, u = table[k]
        x ^= y
        g ^= u
    return ["quadratic", sorted(g)]


def run(times, inputs):
    z = get("optics")
    assert all(
        [game([(0, 0, 10), (10, 10, 0)], b, c, k) for k in [False, True]] == r
        for b, c, *r in z["phase"]
    )
    clocks, *_ = p.source()
    S = clocks["scale"]
    phase = []
    for fee, masks, _, regimes in previous("optics")["phase"]:
        if fee != 4096:
            continue
        loss = sorted(
            set(
                zip(
                    *[
                        [
                            tuple(
                                p.old.bounds(
                                    tuple(x - y for x, y in zip(u, t[1])), clocks
                                )
                            )
                            for u in t[-1]
                        ]
                        for t in regimes
                    ]
                )
            )
        )
        results = []
        for b, c in product([0, 256, 1024, 4096], repeat=2):
            bounds = []
            for j in [0, 1]:
                ds = [tuple(v[j] for v in row) for row in loss]
                bounds.append([game(ds, b * S, c * S, k) for k in [False, True]])
            results.append([b, c, bounds])
        phase.append([masks, S, loss, results])
    qs, prices = instruments()
    a, b = sorted(past(32, "optics")["optical"]["pair"], key=lambda j: -prices[j][0])
    decoder = {v: i for i, v in enumerate(zip(qs[a], qs[b]))}
    trials = Counter()
    for i in range(len(decoder)):
        for lost in combinations(range(-2, 7), 2):
            for bad in range(-1, 7):
                if bad in lost and bad >= 0:
                    continue
                paid = k = 0
                done = False
                out = []
                for x in (a, b):
                    replies = []
                    while len(replies) < (1 if done else 2) or (
                        len(replies) == 2 and len(set(replies)) == 2
                    ):
                        if k not in lost:
                            replies.append(qs[x][i] + (k == bad))
                        k += 1
                        paid += prices[x][0]
                    if len(replies) == 3:
                        done = True
                    out.append(Counter(replies).most_common(1)[0][0])
                assert decoder[tuple(out)] == i
                trials[paid] += 1
    return dict(
        jets=jets(z["jets"]),
        phase=phase,
        erasure=sorted(trials.items()),
        fibres=z["cheap"],
    )
