from ..thirtythree.optics import instruments
from .common import get, past
from collections import Counter
from itertools import product
from functools import cache


def game(loss, b, c, known, thresholds=(2,)):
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

        return min(
            action(U),
            *(
                b
                + max(
                    action(V)
                    for s in (0, 1)
                    if (V := tuple((t, v) for t, v in U if (t[d] >= cut) == s))
                )
                for cut in thresholds
            ),
        )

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


def run(times, inputs):
    binary = past(34, "optics")["phase"]
    assert all(
        [game([(0, 0, 10), (10, 10, 0)], b, c, k, (1, 2)) for k in (0, 1)] == r
        for b, c, *r in binary
    )
    phase = []
    for masks, S, loss, results in get("optics")["phase"]:
        table = []
        for b, c, base in results:

            def bounds(cuts):
                return [
                    [
                        game(
                            [tuple(v[j] for v in row) for row in loss],
                            b * S,
                            c * S,
                            k,
                            cuts,
                        )
                        for k in (False, True)
                    ]
                    for j in (0, 1)
                ]

            assert base == bounds((2,))
            table.append([b, c, bounds((1,)), bounds((1, 2))])
        phase.append([masks, S, table])
    qs, prices = instruments()
    a, b = sorted(past(32, "optics")["optical"]["pair"], key=lambda j: -prices[j][0])
    decoder = {v: i for i, v in enumerate(zip(qs[a], qs[b]))}
    assert [prices[x][0] for x in (a, b)] == [9, 8] and len(decoder) == len(qs[a])
    # Insert arbitrary numbers of flagged attempts before each successful read.
    hist = [Counter() for _ in range(7)]
    post = [0] * 7
    from math import comb

    for i, bad in product(range(len(decoder)), range(-1, 5)):
        k = 0
        done = False
        path = []
        out = []
        for x in (a, b):
            replies = []
            while len(replies) < (1 if done else 2) or (
                len(replies) == 2 and len(set(replies)) == 2
            ):
                path.append([prices[x][0], done or len(set(replies)) > 1])
                replies.append(qs[x][i] + (k == bad))
                k += 1
            if len(replies) == 3:
                done = True
            out.append(Counter(replies).most_common(1)[0][0])
        assert decoder[tuple(out)] == i
        if bad >= k:
            continue
        n = sum(p == 9 for p, _ in path)
        m = k - n
        for f, H in enumerate(hist):
            for j in range(f + 1):
                H[9 * (n + j) + 8 * (m + f - j)] += comb(n + j - 1, j) * comb(
                    m + f - j - 1, f - j
                )
            post[f] += comb(k + f - 1, f) - comb(k - sum(t for _, t in path) + f - 1, f)
    assert all(max(h) == 42 + 9 * f for f, h in enumerate(hist))
    return dict(
        binary=len(binary),
        phase=phase,
        erasure=[sorted(c.items()) for c in hist],
        post=post,
    )
